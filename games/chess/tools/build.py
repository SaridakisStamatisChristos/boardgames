#!/usr/bin/env python3
"""Chess Codex: source-faithful tactical puzzles, verifications, and editions.

Lichess FEN is BEFORE the opponent's final move. The first UCI move
must be applied to obtain the actual exercise position. All subsequent
UCI moves are the published solution variation.
"""
from __future__ import annotations

import argparse
import csv
from contextlib import contextmanager
import hashlib
import io
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

import chess
import chess.engine
import chess.pgn
import zstandard as zstd

BOOKS = (
 ("forks-pins-skewers", "Forks, Pins and Skewers", {"fork", "pin", "skewer"}),
 ("discovered-attacks", "Discovered Attacks and Double Checks", {"discoveredAttack", "doubleCheck"}),
 ("deflections-decoys", "Deflections and Decoys", {"deflection", "attraction", "capturingDefender"}),
 ("interference", "Interference and Overloading", {"interference", "xRayAttack", "trappedPiece"}),
 ("clearance", "Clearance, Intermezzo and Quiet Moves", {"clearance", "intermezzo", "quietMove"}),
 ("mating-nets", "Mating Nets and King Attacks", {"mate", "mateIn1", "mateIn2", "mateIn3", "kingsideAttack"}),
 ("pawn-tactics", "Pawn Tactics and Promotion", {"promotion", "underPromotion", "advancedPawn"}),
 ("sacrifices", "Sacrifices and Material Imbalances", {"sacrifice", "crushing", "advantage"}),
 ("defense", "Defensive Tactics and Counterplay", {"defensiveMove", "equality", "hangingPiece"}),
 ("calculation", "Compound Combinations and Calculation", {"long", "veryLong", "middlegame", "endgame"}),
)
PIECE = {chess.PAWN:"pawn",chess.KNIGHT:"knight",chess.BISHOP:"bishop",
         chess.ROOK:"rook",chess.QUEEN:"queen",chess.KING:"king"}


class HashStream(io.RawIOBase):
    def __init__(self, stream, sha):
        super().__init__()
        self.stream = stream
        self.sha = sha
        self.bytes_read = 0

    def readable(self):
        return True

    def readinto(self, b):
        piece = self.stream.read(len(b))
        if not piece: return 0
        b[:len(piece)] = piece
        self.sha.update(piece)
        self.bytes_read += len(piece)
        return len(piece)


@contextmanager
def read_source(source):
    remote = source.startswith(("https://","http://"))
    raw = (urlopen(Request(source,headers={"User-Agent":"ChessCodex/1.0"}),timeout=120)
           if remote else open(source,"rb"))
    sha = hashlib.sha256()
    reader = HashStream(raw, sha)
    binary = io.BufferedReader(reader,buffer_size=1024*1024)
    plain = (zstd.ZstdDecompressor().stream_reader(binary)
             if source.lower().split("?")[0].endswith(".zst") else binary)
    text = io.TextIOWrapper(plain,encoding="utf-8",newline="")
    try:
        yield csv.DictReader(text), reader, sha
    finally:
        text.close()
        raw.close()


def rating_band(n):
    if 900 <= n < 1500: return 0
    if 1500 <= n < 2000: return 1
    if 2000 <= n <= 2600: return 2
    return None


def quotas(n):
    return [n//3, n//3+(n%3>=1), n//3+(n%3>=2)]


def classify(row):
    tags = set(row.get("Themes","").split())
    return [i for i,(_,_,family) in enumerate(BOOKS) if tags & family]


def normalize(row):
    before = chess.Board(row["FEN"].strip())
    if not before.is_valid(): raise ValueError("Invalid source FEN")
    sequence = row["Moves"].strip().split()
    if len(sequence)<2: raise ValueError("Missing setup or solution")
    setup = chess.Move.from_uci(sequence[0])
    if setup not in before.legal_moves: raise ValueError("Illegal setup move")
    setup_san = before.san(setup)
    before.push(setup)
    if not before.is_valid(): raise ValueError("Invalid reader-facing FEN")
    fen = before.fen()
    solver = before.turn
    san, uci, notes = [], [], []
    for symbol in sequence[1:]:
        move = chess.Move.from_uci(symbol)
        if move not in before.legal_moves:
            raise ValueError("Illegal solution move "+symbol)
        moved = before.piece_at(move.from_square)
        captured = (before.piece_at(move.to_square)
                    if before.is_capture(move) else None)
        note = {
          "role": "solver" if before.turn==solver else "defender",
          "side": "White" if before.turn else "Black",
          "piece": PIECE[moved.piece_type],
          "move": before.san(move),
          "capture": (PIECE[captured.piece_type] if captured else
                      "en-passant pawn" if before.is_en_passant(move) else None),
          "promotion": PIECE.get(move.promotion),
        }
        before.push(move)
        note["check"] = before.is_check()
        note["mate"] = before.is_checkmate()
        san.append(note["move"])
        uci.append(symbol)
        notes.append(note)
    return {
      "id":row["PuzzleId"].strip(),
      "fen":fen, "side_to_move":"White" if solver else "Black",
      "setup_move_uci":sequence[0],"setup_move_san":setup_san,
      "solution_uci":uci,"solution_san":san,"move_notes":notes,
      "original_fen":row["FEN"],
      "rating":int(row["Rating"]),"rating_deviation":int(row["RatingDeviation"]),
      "popularity":int(row["Popularity"]),"nb_plays":int(row["NbPlays"]),
      "themes":sorted(set(row.get("Themes","").split())),
      "source_game_url":row.get("GameUrl",""),
      "opening_tags":row.get("OpeningTags",""),
      "provenance":"Lichess CC0 puzzle database",
      "verification":{"legal":True,"engine":"not_run","editorial":"pending"},
    }


def describe(p):
    """Verified move-by-move observations; NOT invented causal explanations."""
    s = [("The last played move was "+p["setup_move_san"]+
          "; "+p["side_to_move"]+" must now calculate.")]
    for n in p["move_notes"]:
        part = (n["side"]+" "+("answers with " if n["role"]=="defender"
                                    else "chooses ")+n["move"]+
                " ("+n["piece"]+")")
        facts = []
        if n["capture"]: facts.append("captures "+n["capture"])
        if n["promotion"]: facts.append("promotes to "+n["promotion"])
        if n["mate"]: facts.append("is checkmate")
        elif n["check"]: facts.append("gives check")
        if facts: part += ": "+", ".join(facts)
        s.append(part+".")
    s.append("The source tags "+", ".join(p["themes"])+
      " suggest candidate tactical motifs; neither labels nor a single "
      "legal continuation prove that the defense is forced. "
      "Compare checks, captures, and threats against the strongest defense.")
    return " ".join(s)


def review_engine(engine, p, depth):
    board = chess.Board(p["fen"])
    try:
        info = engine.analyse(board,chess.engine.Limit(depth=depth),multipv=2)
        best = info[0]["pv"][0].uci() if info and info[0].get("pv") else None
        status = ("agrees_with_top" if best==p["solution_uci"][0]
                  else "disagrees_with_top")
        return {"status":status,"best_uci":best,
                "published_uci":p["solution_uci"][0],
                "candidate_uci":[i["pv"][0].uci() for i in info if i.get("pv")],
                "score_pov_solver":str(info[0]["score"].pov(board.turn))
                    if info and "score" in info[0] else None,
                "depth_requested":depth,"depth_reported":info[0].get("depth")
                    if info else None,"multipv":2}
    except Exception as e:
        return {"status":"engine_error","message":str(e)}


def select(source, n, partial=False, engine_path=None, depth=12, engine_limit=0):
    chosen = [[] for _ in BOOKS]
    bands = [[0,0,0] for _ in BOOKS]
    target = quotas(n)
    seen = set()
    qa = {"source":source,"records_scanned":0,"rejected_filter":0,
          "invalid_solution":0,"invalid_examples":[],"duplicate_candidates":0,
          "target":n*len(BOOKS)}
    with read_source(source) as (rows, reader, digest):
        for row in rows:
            qa["records_scanned"] += 1
            try:
                rating,rd,pop,plays = (int(row[k]) for k in
                    ("Rating","RatingDeviation","Popularity","NbPlays"))
                band = rating_band(rating)
                if band is None or rd>150 or pop<60 or plays<80:
                    qa["rejected_filter"] += 1
                    continue
                eligible = [b for b in classify(row) if bands[b][band]<target[band]]
                if not eligible: continue
                if row["PuzzleId"] in seen:
                    qa["duplicate_candidates"] += 1
                    continue
                try: p=normalize(row)
                except (ValueError,KeyError,chess.InvalidMoveError) as exc:
                    qa["invalid_solution"] += 1
                    if len(qa["invalid_examples"])<30:
                        qa["invalid_examples"].append(
                            {"id":row.get("PuzzleId"),"error":str(exc)})
                    continue
                book = min(eligible,key=lambda b:(bands[b][band]/max(1,target[band]),
                                                    len(chosen[b]),b))
                p["book"] = book+1
                p["difficulty"] = ("foundation","intermediate","advanced")[band]
                chosen[book].append(p)
                bands[book][band] += 1
                seen.add(p["id"])
            except (ValueError,KeyError,TypeError):
                qa["rejected_filter"] += 1
        qa["source_sha256"] = digest.hexdigest()
        qa["source_hashed_bytes"] = reader.bytes_read
        qa["source_hash_scope"] = "whole compressed/source file"
    for group in chosen: group.sort(key=lambda p:(p["rating"],p["id"]))
    qa["counts"] = [len(b) for b in chosen]
    qa["rating_bands"] = bands
    qa["legal_verified"] = sum(qa["counts"])
    qa["full_selection"] = all(k==n for k in qa["counts"])
    if not partial and not qa["full_selection"]:
        raise RuntimeError("Unable to fill all books: "+str(qa["counts"]))

    qa["engine_checked"] = 0
    qa["engine_agreeing"] = 0
    qa["engine_disagreements"] = []
    if engine_path:
        with chess.engine.SimpleEngine.popen_uci(engine_path) as engine:
            settings = {}
            if "Threads" in engine.options: settings["Threads"]=1
            if "Hash" in engine.options: settings["Hash"]=64
            if settings: engine.configure(settings)
            digest = hashlib.sha256()
            with open(engine_path,"rb") as binary:
                for block in iter(lambda: binary.read(1024*1024),b""):
                    digest.update(block)
            qa["engine"] = {"id":engine.id,"depth":depth,
                             "threads":1,"hash_mb":64,"multipv":2,
                             "path":engine_path,"binary_sha256":digest.hexdigest(),
                             "review_scope":"round-robin selection across ten books"}
            # Round-robin coverage across every book, not just Book 1.
            maximum = max((len(group) for group in chosen), default=0)
            limit = qa["legal_verified"] if engine_limit==0 else min(
                engine_limit, qa["legal_verified"])
            for position in range(maximum):
                for group in chosen:
                    if position >= len(group): continue
                    if qa["engine_checked"] >= limit: break
                    p = group[position]
                    evidence = review_engine(engine,p,depth)
                    p["engine_evidence"] = evidence
                    p["verification"]["engine"] = evidence["status"]
                    qa["engine_checked"] += 1
                    if evidence["status"]=="agrees_with_top":
                        qa["engine_agreeing"]+=1
                    else:
                        qa["engine_disagreements"].append(
                          {"book":p["book"],"id":p["id"],"evidence":evidence})
                if qa["engine_checked"] >= limit: break
    qa["editorially_verified"]=0
    qa["publication_ready"]=False
    return chosen, qa


def emit(picks, qa, out):
    """Write replayable raw data and answer text; printer layout is separate."""
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    for i,(slug,title,_) in enumerate(BOOKS):
        group=picks[i]
        folder=out/("book-"+str(i+1).zfill(2)+"-"+slug)
        folder.mkdir(parents=True,exist_ok=True)
        with (folder/"puzzles.jsonl").open("w",encoding="utf8") as j, \
             (folder/"problems.md").open("w",encoding="utf8") as q, \
             (folder/"solutions.md").open("w",encoding="utf8") as a, \
             (folder/"puzzles.pgn").open("w",encoding="utf8") as pg:
            q.write("# "+title+" — Exercises\n\nLichess CC0 source; legal "
                    "verification is not engine/editorial verification.\n\n")
            a.write("# "+title+" — Answer Book\n\nAnalysis status is shown "
                    "in each puzzle record and in the overall QA manifest.\n\n")
            for index,p in enumerate(group,1):
                j.write(json.dumps(p,sort_keys=True,ensure_ascii=False)+"\n")
                prefix=("## "+str(index).zfill(4)+" — "+p["id"]+"\n\n"+
                        "**"+p["side_to_move"]+" to move** · rating "+
                        str(p["rating"])+"\n\nFEN: "+p["fen"]+"\n\n"+
                        "Source: https://lichess.org/training/"+p["id"]+"\n\n")
                q.write(prefix+"Find the strongest continuation and the "
                        "opponent's strongest defense.\n\n---\n\n")
                a.write(prefix+"**SAN:** "+" ".join(p["solution_san"])+
                        "\n\n**UCI:** "+" ".join(p["solution_uci"])+
                        "\n\n**Replay observations:** "+describe(p)+
                        "\n\n**Engine:** "+p["verification"]["engine"]+
                        " · **Human editorial:** pending\n\n---\n\n")
                game=chess.pgn.Game()
                board=chess.Board(p["fen"])
                game.setup(board)
                game.headers["Event"]="Chess Codex tactical exercise"
                game.headers["Site"]=p["source_game_url"] or "?"
                game.headers["Round"]="?"
                game.headers["White"]="White"
                game.headers["Black"]="Black"
                game.headers["Result"]="*"
                game.headers["PuzzleId"]=p["id"]
                node=game
                for m in p["solution_uci"]:
                    move=chess.Move.from_uci(m)
                    if move not in board.legal_moves:
                        raise RuntimeError("Internal PGN error for "+p["id"])
                    node=node.add_variation(move)
                    board.push(move)
                print(game,file=pg,end="\n\n")
    qa["generated_books"]=[{"book":i+1,"count":len(g),"name":BOOKS[i][1]}
                           for i,g in enumerate(picks)]
    (out/"qa_manifest.json").write_text(
        json.dumps(qa,sort_keys=True,indent=2)+"\n",encoding="utf8")
    return out/"qa_manifest.json"


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source",required=True)
    ap.add_argument("--out",default="games/chess/build/full")
    ap.add_argument("--count-per-book",type=int,default=1000)
    ap.add_argument("--allow-partial",action="store_true")
    ap.add_argument("--engine")
    ap.add_argument("--depth",type=int,default=12)
    ap.add_argument("--engine-limit",type=int,default=0)
    args=ap.parse_args()
    if args.count_per_book<1 or args.depth<1 or args.engine_limit<0:
        ap.error("Counts/depth must be positive; engine-limit >= 0")
    groups,qa=select(args.source,args.count_per_book,
       partial=args.allow_partial,engine_path=args.engine,depth=args.depth,
       engine_limit=args.engine_limit)
    manifest=emit(groups,qa,args.out)
    from print_editions import print_editions
    print_editions(groups,args.out)
    # Output checksum file is produced AFTER PDF generation.
    output = Path(args.out)
    file_lines = []
    for file in sorted(output.rglob("*")):
        if file.is_file() and file.name != "SHA256SUMS":
            digest = hashlib.sha256()
            with file.open("rb") as binary:
                for block in iter(lambda: binary.read(1024*1024),b""):
                    digest.update(block)
            file_lines.append(digest.hexdigest()+"  "+str(file.relative_to(output)))
    (output/"SHA256SUMS").write_text("\n".join(file_lines)+"\n",encoding="utf8")
    print(json.dumps({"manifest":str(manifest),"counts":qa["counts"],
      "legal_verified":qa["legal_verified"],"engine_checked":qa["engine_checked"],
      "publication_ready":qa["publication_ready"]},indent=2))


if __name__=="__main__":
    main()
