#!/usr/bin/env python3
"""Build Chess Codex IV from independently replayed CC0 real-game PGNs.

Structural witnesses are exact under ten documented predicates. Recorded game
moves and finite-depth engine PVs are never described as uniquely best plans.
A single source game contributes at most one selected exercise, and canonical
board-state duplicates are removed across all ten book selections.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime,timezone
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import sys
import time
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError

import chess
import chess.pgn
import zstandard as zstd

from features import BOOKS,evaluate

SOURCE_URL=(
 "https://database.lichess.org/standard/"
 "lichess_db_standard_rated_2013-01.pgn.zst"
)
SOURCE_BYTES=17761302
SOURCE_MONTH="2013-01"
CHESS_SOURCE_LICENSE="Lichess database CC0"
SEED=20261105

def sha256_file(file):
    h=hashlib.sha256()
    with Path(file).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()

def fingerprint(value):
    return hashlib.sha256(value.encode("utf8")).hexdigest()[:20]

def game_identity(game,moves):
    site=game.headers.get("Site","")
    match=re.search(r"lichess\.org/([A-Za-z0-9]{8})",site)
    if match:return match.group(1)
    return fingerprint(game.headers.get("Date","")+"|"+
        game.headers.get("WhiteElo","")+"|"+
        game.headers.get("BlackElo","")+"|"+
        " ".join(m.uci() for m in moves))

def download_source(directory,source_path=None):
    directory=Path(directory)
    directory.mkdir(parents=True,exist_ok=True)
    target=Path(source_path) if source_path else (
        directory/"lichess_db_standard_rated_2013-01.pgn.zst")
    if source_path and not target.is_file():
        raise FileNotFoundError(str(target))
    if not source_path and not target.exists():
        for attempt in range(3):
            temp=target.with_name(target.name+".part")
            try:
                req=Request(SOURCE_URL,headers={
                     "User-Agent":"ChessCodex-4.0/archival-research"})
                with urlopen(req,timeout=180) as response, temp.open("wb") as f:
                    bytes_received=0
                    for block in iter(lambda:response.read(1024*1024),b""):
                        f.write(block)
                        bytes_received+=len(block)
                if bytes_received!=SOURCE_BYTES:
                    raise RuntimeError("Compressed source size changed; expected "+
                        str(SOURCE_BYTES)+" received "+str(bytes_received))
                temp.replace(target)
                break
            except (URLError,HTTPError,OSError,TimeoutError) as e:
                temp.unlink(missing_ok=True)
                if attempt==2:raise
                time.sleep(2**attempt)
    if target.stat().st_size!=SOURCE_BYTES:
        raise RuntimeError("Source size unexpected: "+str(target.stat().st_size))
    return target,{
        "source_url":SOURCE_URL,
        "source_month":SOURCE_MONTH,
        "cc0_notice":"https://database.lichess.org/",
        "source_license":CHESS_SOURCE_LICENSE,
        "compressed_bytes":target.stat().st_size,
        "sha256":sha256_file(target),
    }

def open_games(path):
    raw=Path(path).open("rb")
    zrd=zstd.ZstdDecompressor().stream_reader(raw)
    text=io.TextIOWrapper(zrd,encoding="utf8",errors="replace")
    try:
        while True:
            game=chess.pgn.read_game(text)
            if game is None:break
            yield game
    finally:
        text.close()

def canonical_key(board):
    return " ".join(board.fen(en_passant="legal").split()[:4])

def eligible_positions(game,game_id):
    """One best descriptive witness for each eligible theme within this game.

    Eligibility is geometric, not based on player outcome or subjective merit.
    """
    if game.errors:return {}
    if game.headers.get("Variant","Standard") not in ("Standard","Chess"):
        return {}
    board=game.board()
    if board.chess960 or not board.is_valid():return {}
    moves=list(game.mainline_moves())
    if len(moves)<35:return {}
    route=[]
    candidates={}
    for ply,move in enumerate(moves,1):
        if move not in board.legal_moves:
            return {}
        if 24<=ply<=76 and ply%4==0 and not board.is_check():
            if len(list(board.legal_moves))>=9:
                motifs=evaluate(board)
                for book,motif in motifs.items():
                    if book in candidates:continue
                    played=board.san(move)
                    candidate={
                       "id":"ST-"+fingerprint(game_id+"|"+str(ply)+"|"+str(book)),
                       "book":book+1, "theme":BOOKS[book][1],
                       "source_game_id":game_id,
                       "source_game_url":game.headers.get("Site",""),
                       "source_date":game.headers.get("UTCDate",
                                                    game.headers.get("Date","")),
                       "source_event":game.headers.get("Event",""),
                       "white_elo":game.headers.get("WhiteElo",""),
                       "black_elo":game.headers.get("BlackElo",""),
                       "source_result":game.headers.get("Result","*"),
                       "source_ply":ply,
                       "source_prefix_uci":list(route),
                       "fen":board.fen(en_passant="legal"),
                       "canonical_position_key":canonical_key(board),
                       "side_to_move":"White" if board.turn else "Black",
                       "played_move_uci":move.uci(),
                       "played_move_san":played,
                       "motif":motif,
                       "verification":{
                         "real_game_source":"Lichess CC0",
                         "legal_replay":True,
                         "predicate":True,
                         "human_annotation":"pending",
                         "engine":"not_analyzed",
                       },
                    }
                    candidates[book]=candidate
        board.push(move)
        route.append(move.uci())
        if ply>76:break
    return candidates

def game_filter(game,min_elo):
    w=game.headers.get("WhiteElo","")
    b=game.headers.get("BlackElo","")
    try:return min(int(w),int(b))>=min_elo
    except ValueError:return False

def select_games(path,per_book=1000,min_elo=1200,game_limit=0):
    if per_book<=0:raise ValueError("Invalid exercise target")
    selected=[[] for _ in BOOKS]
    existing=set()
    game_ids=set()
    stats=Counter()
    eligible=Counter()
    for idx,game in enumerate(open_games(path),1):
        stats["games_read"]+=1
        if game_limit and idx>game_limit:break
        if game.errors:
            stats["games_invalid_pgn"]+=1
            continue
        if not game_filter(game,min_elo):
            stats["games_rejected_rating"]+=1
            continue
        moves=list(game.mainline_moves())
        if len(moves)<35:
            stats["games_too_short"]+=1
            continue
        gid=game_identity(game,moves)
        if gid in game_ids:
            stats["duplicate_game_ids"]+=1
            continue
        offered=eligible_positions(game,gid)
        stats["eligible_games_scanned"]+=1
        for book in offered:
            eligible[str(book+1)]+=1
        available=[
           b for b,p in offered.items()
           if len(selected[b])<per_book
           and p["canonical_position_key"] not in existing
        ]
        if not available:continue
        # Balance the ten books to prioritize rare structures while keeping
        # one source game and one canonical position per exercise.
        book=min(available,key=lambda b:(len(selected[b]),eligible[str(b+1)],b))
        item=offered[book]
        selected[book].append(item)
        existing.add(item["canonical_position_key"])
        game_ids.add(gid)
        stats["positions_selected"]+=1
        if stats["positions_selected"]%1000==0:
            print("Selected",stats["positions_selected"],"of",per_book*10,
                  "from",idx,"games",flush=True)
        if all(len(group)==per_book for group in selected):
            break
    stats["games_eligible_per_theme"]=dict(eligible)
    stats["selected_counts"]=[len(group) for group in selected]
    stats["selected_position_keys"]=len(existing)
    stats["selected_distinct_games"]=len(game_ids)
    stats["target_per_book"]=per_book
    stats["target_complete"]=all(len(x)==per_book for x in selected)
    if not stats["target_complete"]:
        raise RuntimeError("Source exhausted before strict ten-book target: "+
                           json.dumps(dict(stats),sort_keys=True))
    return selected,dict(stats)

def build_engine_evidence(grouped,engine_path,depth,per_book,stats):
    if not engine_path or per_book<1:
        stats.update({"engine_reviewed":0,"engine_depth":None,
                      "engine_multipv":None,"editorially_reviewed":0})
        return
    import chess.engine
    stats["engine_binary_sha256"]=sha256_file(engine_path)
    stats["engine_depth"]=depth
    stats["engine_multipv"]=2
    stats["engine_threads"]=1
    stats["engine_hash_mb"]=64
    stats["engine_reviewed"]=0
    stats["engine_played_move_agreements"]=0
    stats["engine_candidate_records"]=[]
    with chess.engine.SimpleEngine.popen_uci(engine_path) as engine:
        settings={}
        if "Threads" in engine.options:settings["Threads"]=1
        if "Hash" in engine.options:settings["Hash"]=64
        if settings:engine.configure(settings)
        stats["engine_identity"]=engine.id
        for book,group in enumerate(grouped,1):
            limit=min(len(group),per_book)
            # Interleave across the book, never cherry-pick only dramatic
            # examples that happen to agree with the original player's move.
            indices=sorted({min(len(group)-1,(i*len(group)+len(group)//2)//limit)
                            for i in range(limit)})
            for index in indices:
                item=group[index]
                board=chess.Board(item["fen"])
                evaluated=engine.analyse(board,chess.engine.Limit(depth=depth),
                                        multipv=2)
                if not isinstance(evaluated,list):
                    evaluated=[evaluated]
                if len(evaluated)<2:
                    raise RuntimeError("Expected two PV choices for "+item["id"])
                lines=[]
                for rank,entry in enumerate(evaluated[:2],1):
                    position=board.copy()
                    san=[]
                    uci=[]
                    for move in entry["pv"][:8]:
                        if move not in position.legal_moves:
                            raise RuntimeError("Engine returned illegal principal variation")
                        san.append(position.san(move))
                        uci.append(move.uci())
                        position.push(move)
                    if not san:
                        raise RuntimeError("Engine candidate missing")
                    score=entry["score"].pov(board.turn)
                    lines.append({
                        "rank":rank,"depth_reported":entry.get("depth"),
                        "score_cp":score.score(mate_score=None),
                        "mate_in":score.mate(),
                        "uci":uci,"san":san,
                        "first_uci":uci[0],"first_san":san[0],
                        "first_defensive_san":san[1] if len(san)>1 else None,
                    })
                agree=lines[0]["first_uci"]==item["played_move_uci"]
                item["search_evidence"]={
                    "engine_candidates":lines,
                    "best_agrees_with_historical_move":agree,
                    "depth_requested":depth,
                    "engine_is_exact":False,
                    "evaluation_role":"bounded search alternatives, NOT a theorem or a complete human plan",
                }
                item["verification"]["engine"]="multipv2_depth"+str(depth)
                stats["engine_reviewed"]+=1
                if agree:stats["engine_played_move_agreements"]+=1
                if stats["engine_reviewed"]%100==0:
                    print("Engine evaluations:",stats["engine_reviewed"],flush=True)
    stats["editorially_reviewed"]=0
    stats["engine_coverage_by_book"]=[
       sum("search_evidence" in rec for rec in group) for group in grouped]

def source_observation(p):
    witnesses=p["motif"]["witnesses"]
    return (
       "Deterministic structural feature: "+p["theme"]+". "
       "The listed witness squares/files are directly reconstructable "
       "from the FEN. This alone does not establish which player is "
       "better or which plan is correct. Evidence: "+
       json.dumps(witnesses,ensure_ascii=False,sort_keys=True)+". "
    )

def note(p):
    entry=p.get("search_evidence")
    if entry:
        lines=entry["engine_candidates"]
        a=lines[0]
        b=lines[1]
        return (
         "Finite-depth Stockfish candidate A: "+a["first_san"]+
         " (reply: "+str(a["first_defensive_san"])+"). "+
         "Alternative candidate B: "+b["first_san"]+
         " (reply: "+str(b["first_defensive_san"])+"). "+
         "Both are depth-"+str(entry["depth_requested"])+
         " searches, not proofs of optimal play. "
         "Ask how each changes the structural witness and how the "
         "defender could preserve or transform the imbalance."
        )
    return (
       "No engine evaluation of this record was performed. "
       "The historical move is a documented choice by the player, "
       "not a recommended or uniquely best strategic plan. "
       "Propose one plan and a serious counterplan before using an engine."
    )

def export(grouped,stats,source_meta,out):
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    metadata={
      **stats, "source":source_meta,
      "book_families":[list(pair) for pair in BOOKS],
      "generated_at_utc":datetime.now(timezone.utc).isoformat(),
      "validation":"legal real-game replay + deterministic board predicates",
      "selected_unique_real_game_ids":len({z["source_game_id"] for g in grouped for z in g}),
      "selected_unique_canonical_positions":len({z["canonical_position_key"] for g in grouped for z in g}),
      "human_editorial_approved":0,
      "publication_ready":False,
      "distribution_category":"computational structural atlas; not peer reviewed",
      "historical_move_is_optimal":"NOT CLAIMED",
      "structural_theme_implies_good_plan":"NOT CLAIMED",
    }
    base=Path(__file__).resolve().parents[1]
    editor=out/"editorial"
    editor.mkdir(exist_ok=True)
    for name in ("README.md","SOURCES_AND_METHOD.md","BOOK_EDITORIAL_NOTES.md",
                 "editorial/THEORY_OF_STRATEGY.md"):
        shutil.copy2(base/name,editor/Path(name).name)
    for book,group in enumerate(grouped):
        folder=out/("book-"+str(book+1).zfill(2)+"-"+BOOKS[book][0])
        folder.mkdir(exist_ok=True)
        with (folder/"positions.jsonl").open("w",encoding="utf8") as data, \
             (folder/"problems.md").open("w",encoding="utf8") as problem, \
             (folder/"solutions.md").open("w",encoding="utf8") as answer, \
             (folder/"positions.pgn").open("w",encoding="utf8") as pgn:
            problem.write("# Chess Codex IV · Book "+str(book+1)+" · "+
                 BOOKS[book][1]+"\n\nIdentify the verified structural feature. "
                 "Formulate a plan for the player to move and an opposing "
                 "counterplan. Do not assume the historical move was best.\n\n")
            answer.write("# Chess Codex IV · Book "+str(book+1)+" · "+
                 BOOKS[book][1]+" · Answers\n\nStructural witness is objective "
                 "under the stated predicate; any engine candidates are "
                 "finite-depth only. Specific strategic merit needs human review.\n\n")
            for num,item in enumerate(group,1):
                data.write(json.dumps(item,sort_keys=True,ensure_ascii=False)+"\n")
                header=("## "+str(num).zfill(4)+" · "+item["id"]+"\n\n"+
                        item["side_to_move"]+" to move · Source game "+
                        item["source_game_id"]+" · Ply "+str(item["source_ply"])+
                        " · FEN "+item["fen"]+"\n\n")
                problem.write(header+
                    "Identify the structural witness. Propose a useful plan, "
                    "an alternative plan and the defender's counterplan.\n\n---\n\n")
                answer.write(header+source_observation(item)+"\n\n"+
                    "Historically played: "+item["played_move_san"]+
                    " ("+item["played_move_uci"]+").\n\n"+note(item)+
                    "\n\nHuman specialist explanation: PENDING.\n\n---\n\n")
                game=chess.pgn.Game()
                b=chess.Board(item["fen"])
                game.setup(b)
                game.headers["Event"]="Chess Codex IV strategic position"
                game.headers["Site"]=item["source_game_url"]
                game.headers["White"]="White"
                game.headers["Black"]="Black"
                game.headers["Result"]="*"
                game.headers["SourceGameId"]=item["source_game_id"]
                game.headers["StrategyId"]=item["id"]
                game.headers["Structure"]=BOOKS[book][1]
                played=chess.Move.from_uci(item["played_move_uci"])
                if played not in b.legal_moves:
                    raise ValueError("Illegal historically recorded move during export")
                game.add_variation(played)
                print(game,file=pgn,end="\n\n")
    (out/"qa_manifest.json").write_text(
        json.dumps(metadata,indent=2,sort_keys=True,ensure_ascii=False)+"\n",
        encoding="utf8")
    return metadata

def checksum_release(out):
    path=Path(out)
    hashes=[]
    for f in sorted(path.rglob("*")):
        if f.is_file() and f.name!="SHA256SUMS":
            hashes.append(sha256_file(f)+"  "+str(f.relative_to(path)))
    (path/"SHA256SUMS").write_text("\n".join(hashes)+"\n",encoding="utf8")

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-dir",default="games/chess/build/strategy-source")
    p.add_argument("--source-path")
    p.add_argument("--target-per-book",type=int,default=1000)
    p.add_argument("--min-elo",type=int,default=1200)
    p.add_argument("--max-games",type=int,default=0)
    p.add_argument("--engine")
    p.add_argument("--engine-per-book",type=int,default=25)
    p.add_argument("--depth",type=int,default=12)
    p.add_argument("--out",default="games/chess/build/strategy-full")
    args=p.parse_args(argv)
    if (args.target_per_book<1 or args.depth<1 or args.engine_per_book<0
        or args.min_elo<0 or args.max_games<0):
        p.error("Invalid requested numeric limits")
    source,source_meta=download_source(args.source_dir,args.source_path)
    print("Input archive SHA256:",source_meta["sha256"],flush=True)
    grouped,stats=select_games(
        source,per_book=args.target_per_book,
        min_elo=args.min_elo,game_limit=args.max_games)
    build_engine_evidence(grouped,args.engine,args.depth,
                          args.engine_per_book,stats)
    qa=export(grouped,stats,source_meta,args.out)
    from print_strategy import print_all
    print_all(grouped,args.out)
    checksum_release(args.out)
    print(json.dumps({
      "books":qa["selected_counts"],
      "unique_games":qa["selected_unique_real_game_ids"],
      "unique_positions":qa["selected_unique_canonical_positions"],
      "engine_reviewed":qa["engine_reviewed"],
      "source_archive_sha256":qa["source"]["sha256"],
      "publication_ready":False
    },indent=2))
    return 0

if __name__=="__main__":
    sys.exit(main())
