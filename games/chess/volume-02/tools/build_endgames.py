#!/usr/bin/env python3
"""Chess Codex II: reproducible original positions with exact remote WDL evidence.

No invented tablebase outcomes: every accepted generated record requires a
complete valid response from Lichess, validated against local legal moves.
No server? No release; demo fixtures are explicitly mock evidence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import sys
import time
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

import chess
import chess.pgn

MATERIAL = (
    ("queen-versus-king", "Queen Against a Lone King", ("Q",), ()),
    ("rook-versus-king", "Rook Against a Lone King", ("R",), ()),
    ("bishop-knight-mate", "The Bishop-and-Knight Mate", ("B", "N"), ()),
    ("two-bishop-mate", "The Two-Bishop Mate", ("B", "B"), ()),
    ("single-pawn", "King and Single Pawn", ("P",), ()),
    ("pawn-race", "Opposed Pawns and the King", ("P",), ("p",)),
    ("rook-and-pawn", "Rook and Pawn Against Rook", ("R", "P"), ("r",)),
    ("bishop-and-pawn", "Bishop and Pawn Against Bishop", ("B", "P"), ("b",)),
    ("queen-and-pawn", "Queen and Pawn Against Queen", ("Q", "P"), ("q",)),
    ("practical-rook-endings", "Rook and Two Pawns Against Rook",
     ("R", "P", "P"), ("r",)),
)
API = "https://tablebase.lichess.org/standard"
MAINLINE_API = "https://tablebase.lichess.org/standard/mainline"
ACCEPTED_ROOT = {"win", "draw"}
EXPECTED_REPLY = {"win": "loss", "draw": "draw"}
API_VERSION = "lichess-lila-tablebase/standard"
TEACHING = (
    "Constrict the defender's king without losing the queen or ending the game by stalemate. "
    "Combine the queen's control of ranks and files with the approaching friendly king.",
    "Use the rook to restrict the king to a smaller area while the friendly king takes critical squares. "
    "Repeated checks alone do not prove the conversion.",
    "Coordinate the bishop's diagonal, the knight's distinctive control and your king's opposition. "
    "The relevant mating corner has the bishop's color; an exact WDL result does not by itself supply the full method.",
    "Opposite-color bishops control complementary diagonals. Drive the defender to the board edge "
    "without interrupting the cooperation of the pieces.",
    "Calculate king access, the pawn's square, promotion timing, and stalemate. "
    "A pawn advantage is not sufficient evidence of a win.",
    "Count the pawn race, king-entry squares, capture sequence, and the effect of whose turn it is. "
    "A single pawn move can reverse the theoretical evaluation.",
    "Compare checking distance, rook activity, king shelter and pawn advancement. "
    "Do not mistake a rook-and-pawn position for a named theoretical setup without independent verification.",
    "Check the bishops' color complexes, wrong-rook-pawn exceptions, blockade squares and pawn tempos.",
    "Find the safe king route and test perpetual checks or forced queen exchanges before promoting.",
    "Examine active rook play, competing pawn advances, lateral checks and exchange transitions. "
    "The number of extra pawns does not certify a win.",
)


def material_name(pieces):
    return "K" + "".join(x.upper() for x in pieces)


def position(seed, book, serial):
    """Generate only legal FENs, with no inherited castling or en-passant rights."""
    rng = random.Random(seed + book * 1000003 + serial * 7919)
    _, _, white, black = MATERIAL[book]
    board = chess.Board(None)
    chosen = rng.sample(range(64), 2 + len(white) + len(black))
    wk, bk = chosen[:2]
    board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    for symbol, square in zip(white + black, chosen[2:]):
        if symbol.lower() == "p" and chess.square_rank(square) in (0, 7):
            return None
        board.set_piece_at(square, chess.Piece.from_symbol(symbol))
    # For mating tutorials the stronger side plays; otherwise vary the turn.
    board.turn = chess.WHITE if book < 5 else (
        chess.WHITE if rng.randrange(3) else chess.BLACK)
    board.castling_rights = 0
    board.ep_square = None
    board.halfmove_clock = 0
    board.fullmove_number = 1
    if book == 3:
        squares = [sq for sq, p in board.piece_map().items()
                   if p.color == chess.WHITE and p.piece_type == chess.BISHOP]
        if len(squares) != 2 or (
            (chess.square_file(squares[0])+chess.square_rank(squares[0])) % 2
            == (chess.square_file(squares[1])+chess.square_rank(squares[1])) % 2):
            return None
    if not board.is_valid() or board.is_game_over():
        return None
    return board


def all_legal_uci(board):
    return {move.uci() for move in board.legal_moves}


def validated_result(board, response):
    """Return a tablebase certificate or reject, rather than silently repairing data."""
    if not isinstance(response, dict):
        raise ValueError("Non-object response")
    category = response.get("category")
    if category not in ACCEPTED_ROOT:
        raise ValueError("Unsupported WDL category: "+str(category))
    moves = response.get("moves")
    if not isinstance(moves, list) or len(moves) == 0:
        raise ValueError("Missing tablebase moves")
    found = set()
    legal = all_legal_uci(board)
    translated = []
    for source_move in moves:
        if not isinstance(source_move, dict):
            raise ValueError("Non-object move")
        uci = source_move.get("uci")
        if not isinstance(uci, str) or uci in found or uci not in legal:
            raise ValueError("Duplicate, missing or illegal UCI")
        found.add(uci)
        action = chess.Move.from_uci(uci)
        expected_san = board.san(action)
        if source_move.get("san") != expected_san:
            raise ValueError("SAN mismatch for "+uci)
        translated.append({
            "uci": uci,
            "san": expected_san,
            "category": source_move.get("category"),
            "dtz": source_move.get("dtz"),
            "precise_dtz": source_move.get("precise_dtz"),
            "dtm": source_move.get("dtm"),
            "zeroing": source_move.get("zeroing"),
        })
    if found != legal:
        raise ValueError("Incomplete tablebase legal-move enumeration")
    maintain = [m for m in translated
                if m["category"] == EXPECTED_REPLY[category]]
    if not maintain:
        raise ValueError("No move preserves expected root WDL")
    # Do not assume the first move is the only winning/drawing move.
    key = maintain[0]
    return {
        "root_category": category, "dtz": response.get("dtz"),
        "precise_dtz": response.get("precise_dtz"),
        "dtm": response.get("dtm"),
        "preserving_moves": maintain, "all_moves": translated,
        "key_move": key, "preserving_count": len(maintain),
        "legal_count": len(legal),
    }


def transport(url, timeout=35):
    """Sequential network access, bounded retry on 429/5xx with Retry-After."""
    for attempt in range(6):
        req = Request(url, headers={"User-Agent": "ChessCodex/2.0 (research archive)",
                                    "Accept": "application/json"})
        try:
            with urlopen(req, timeout=timeout) as response:
                payload = response.read(128 * 1024)
                if response.read(1):
                    raise RuntimeError("Tablebase response exceeds 128 KiB")
                return json.loads(payload.decode("utf-8"))
        except HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < 5:
                try: pause = min(30.0, float(exc.headers.get("Retry-After","0")))
                except (TypeError, ValueError): pause = 0
                time.sleep(max(1.5 * (2 ** attempt), pause))
                continue
            raise
        except (TimeoutError, URLError) as exc:
            if attempt == 5: raise
            time.sleep(1.5*(2**attempt))
    raise RuntimeError("Tablebase fetch failed")


def tablebase(board, mainline=False):
    target = MAINLINE_API if mainline else API
    url = target+"?"+urlencode({"fen": board.fen()})
    result = transport(url)
    # Respectful, single-threaded API client; no burst fan-out.
    time.sleep(0.20)
    return result, url


def certificate(board, source, book, serial, seed):
    data = validated_result(board, source)
    digest = hashlib.sha256(board.fen().encode()).hexdigest()
    return {
       "id": "EG"+str(book+1).zfill(2)+"-"+digest[:14],
       "book": book+1,
       "family": MATERIAL[book][1],
       "material": material_name(MATERIAL[book][2])+"v"+
                   material_name(MATERIAL[book][3]),
       "fen": board.fen(),
       "side_to_move": "White" if board.turn else "Black",
       "result_for_side_to_move": data["root_category"],
       "key_uci": data["key_move"]["uci"],
       "key_san": data["key_move"]["san"],
       "preserving_count": data["preserving_count"],
       "preserving_uci": [m["uci"] for m in data["preserving_moves"]],
       "preserving_san": [m["san"] for m in data["preserving_moves"]],
       "legal_move_count": data["legal_count"],
       "tablebase": {
          "backend": API_VERSION, "api":API,
          "root_category":data["root_category"],
          "dtz":data["dtz"],
          "precise_dtz":data["precise_dtz"],
          "dtm":data["dtm"],
          "moves":data["all_moves"],
       },
       "provenance": {
          "kind":"original_algorithmic_position",
          "seed":seed,"serial":serial,"material_book":book+1,
       },
       "analysis": {
          "outcome":"tablebase_verified",
          "causal_explanation":"pending_expert_review",
          "mainline":"not_queried",
       },
       "teaching_note":TEACHING[book],
    }


def verify_mainline(puzzle, response):
    """Store an optional exact line with full move validation, without inventing it."""
    moves = response.get("mainline")
    if not isinstance(moves, list):
        raise ValueError("Mainline missing")
    if not moves:
        return []
    if moves[0].get("uci") not in puzzle["preserving_uci"]:
        raise ValueError("Mainline opens with WDL-worsening move")
    board=chess.Board(puzzle["fen"])
    line=[]
    for item in moves:
        uci=item.get("uci")
        move=chess.Move.from_uci(uci)
        if move not in board.legal_moves:
            raise ValueError("Illegal mainline move")
        san=board.san(move)
        if item.get("san") != san:
            raise ValueError("Inconsistent mainline SAN")
        line.append({
            "uci":uci,"san":san,
            "dtz":item.get("dtz"),"dtm":item.get("dtm"),
        })
        board.push(move)
        if len(line)>=16: break
    return line


def build_catalogue(target=100, seed=20261105, mainlines_per_book=10,
                    max_attempt_multiplier=100, progress=True):
    if target<1 or mainlines_per_book<0:
        raise ValueError("Invalid counts")
    groups=[[] for _ in MATERIAL]
    seen=set()
    qa={
      "target_per_book":target,"rng_seed":seed,
      "candidate_attempts":[0]*len(MATERIAL),
      "valid_generated":[0]*len(MATERIAL),
      "probes":[0]*len(MATERIAL),
      "discarded_unsupported":{},
      "discarded_response_error":0,
      "provenance_source":API,
      "verification_standard":"legal-FEN + full WDL move enumeration",
    }
    for idx in range(len(MATERIAL)):
        serial=0
        while len(groups[idx])<target:
            if serial >= max(500,target*max_attempt_multiplier):
                raise RuntimeError("Book "+str(idx+1)+" exhausted candidates: "+
                                   str(len(groups[idx]))+"/"+str(target))
            qa["candidate_attempts"][idx] += 1
            candidate=position(seed,idx,serial)
            serial += 1
            if candidate is None: continue
            qa["valid_generated"][idx] += 1
            fen=candidate.fen()
            if fen in seen: continue
            result, url=tablebase(candidate)
            qa["probes"][idx] += 1
            try:
                record=certificate(candidate,result,idx,serial-1,seed)
            except ValueError as exc:
                reason=str(exc)
                if reason.startswith("Unsupported WDL category"):
                    qa["discarded_unsupported"][reason]=(
                        qa["discarded_unsupported"].get(reason,0)+1)
                    continue
                qa["discarded_response_error"] += 1
                raise RuntimeError("Invalid exact tablebase response for "+
                                   fen+" at "+url+": "+reason) from exc
            record["provenance"]["tablebase_url"]=url
            record["provenance"]["probed_at_utc"]=(
                datetime.now(timezone.utc).isoformat())
            groups[idx].append(record)
            seen.add(fen)
            if progress and len(groups[idx])%10 == 0:
                print("Book",idx+1,len(groups[idx]),"/",target,flush=True)
        # Mainline variations are supplementary and never a proof substitute.
        for record in groups[idx][:mainlines_per_book]:
            board=chess.Board(record["fen"])
            result, url=tablebase(board,mainline=True)
            try:
                record["mainline"]=verify_mainline(record,result)
                record["analysis"]["mainline"]=(
                    "validated" if record["mainline"] else "empty")
                record["provenance"]["mainline_url"]=url
            except (KeyError,TypeError,ValueError) as exc:
                # An apparent inconsistency cannot be presented as verified.
                raise RuntimeError("Mainline discrepancy for "+
                                   record["id"]+": "+str(exc)) from exc
    qa["counts"]=[len(group) for group in groups]
    qa["total"]=sum(qa["counts"])
    qa["unique_fens"]=len(seen)
    qa["tablebase_probed_and_validated"]=qa["total"]
    qa["all_target_counts_met"]=all(x==target for x in qa["counts"])
    qa["root_results"]=[
      {"win":sum(p["result_for_side_to_move"]=="win" for p in group),
       "draw":sum(p["result_for_side_to_move"]=="draw" for p in group),
       "unique_preserving_move":sum(p["preserving_count"]==1 for p in group),
       "has_mainline":sum(bool(p.get("mainline")) for p in group)}
      for group in groups
    ]
    qa["editorially_reviewed"]=0
    qa["publication_ready"]=False
    qa["completed_at_utc"]=datetime.now(timezone.utc).isoformat()
    return groups,qa


def explanation(p):
    s = (
      "Exact tablebase outcome with "+p["side_to_move"]+" to move: **"+
      p["result_for_side_to_move"].upper()+"**. "+
      "The legal move "+p["key_san"]+" ("+p["key_uci"]+") preserves that result. "+
      str(p["preserving_count"])+" of "+str(p["legal_move_count"])+
      " legal moves preserve the same win–draw–loss class."
    )
    if p["preserving_count"]==1:
        s+=" This is the sole WDL-preserving move in the complete returned legal move set."
    else:
        s+=" Other WDL-preserving SAN moves: "+", ".join(p["preserving_san"][1:])+"."
    tb=p["tablebase"]
    if tb.get("dtz") is not None:
        s+=" Root DTZ reported by the tablebase: "+str(tb["dtz"])+"."
        if tb.get("precise_dtz") is None:
            s+=" Precise DTZ was not supplied; no unsupported precision is inferred."
        else:
            s+=" Precise DTZ: "+str(tb["precise_dtz"])+"."
    if tb.get("dtm") is not None:
        s+=" Reported DTM: "+str(tb["dtm"])+"."
    if p.get("mainline"):
        s+=(" Verified tablebase continuation (first up to 16 plies): "+
            ", ".join(z["san"] for z in p["mainline"])+".")
    return s+" Teaching focus: "+p["teaching_note"]+" Detailed causal annotation awaits editorial review."


def export(groups,qa,out):
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    for index,(slug,title,_,_) in enumerate(MATERIAL):
        group=groups[index]
        folder=out/("book-"+str(index+1).zfill(2)+"-"+slug)
        folder.mkdir(parents=True,exist_ok=True)
        with (folder/"endgames.jsonl").open("w",encoding="utf-8") as jf, \
             (folder/"problems.md").open("w",encoding="utf-8") as pf, \
             (folder/"solutions.md").open("w",encoding="utf-8") as sf, \
             (folder/"endgames.pgn").open("w",encoding="utf-8") as pg:
            pf.write("# Volume II, Book "+str(index+1)+": "+title+
                     " — Exercise Edition\n\n"
                     "Original algorithmically generated legal positions; "
                     "the solution evidence is in the separately printed answer book.\n\n")
            sf.write("# Volume II, Book "+str(index+1)+": "+title+
                     " — Tablebase Answer Book\n\n"
                     "Syzygy tablebase WDL evidence is exact for the supported "
                     "states but is not a human-reviewed explanation. See the "
                     "QA manifest and source notes.\n\n")
            for number,p in enumerate(group,1):
                jf.write(json.dumps(p,sort_keys=True,ensure_ascii=False)+"\n")
                pre=("## "+str(number).zfill(4)+" — "+p["id"]+"\n\n"+
                     p["side_to_move"]+" to move.\n\n"+
                     "FEN: `"+p["fen"]+"`\n\n")
                pf.write(pre+"Determine the theoretical result, select a move "
                         "that preserves it, and identify any tempting error.\n\n---\n\n")
                sf.write(pre+explanation(p)+"\n\n---\n\n")
                game=chess.pgn.Game()
                board=chess.Board(p["fen"])
                game.setup(board)
                game.headers["Event"]="Chess Codex Volume II Exercise"
                game.headers["Site"]="https://tablebase.lichess.org/"
                game.headers["Round"]="?"
                game.headers["White"]="White"
                game.headers["Black"]="Black"
                game.headers["Result"]="*"
                game.headers["EndgameId"]=p["id"]
                game.headers["Source"]="Algorithmic composition + Lichess TB"
                node=game
                route=p.get("mainline") or [{"uci":p["key_uci"]}]
                for action in route:
                    move=chess.Move.from_uci(action["uci"])
                    if move not in board.legal_moves:
                        raise RuntimeError("PGN replay error "+p["id"])
                    node=node.add_variation(move)
                    board.push(move)
                print(game,file=pg,end="\n\n")
    qa["distribution_directory"]=str(out)
    qa["book_files_generated"]=len(groups)
    (out/"qa_manifest.json").write_text(
        json.dumps(qa,sort_keys=True,indent=2)+"\n",encoding="utf-8")


def checksums(out):
    out=Path(out)
    lines=[]
    for file in sorted(out.rglob("*")):
        if not file.is_file() or file.name=="SHA256SUMS": continue
        digest=hashlib.sha256()
        with file.open("rb") as f:
            for part in iter(lambda:f.read(1024*1024),b""):
                digest.update(part)
        lines.append(digest.hexdigest()+"  "+str(file.relative_to(out)))
    (out/"SHA256SUMS").write_text("\n".join(lines)+"\n",encoding="utf-8")


def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--target-per-book",type=int,default=100)
    ap.add_argument("--mainlines-per-book",type=int,default=10)
    ap.add_argument("--seed",type=int,default=20261105)
    ap.add_argument("--out",default="games/chess/build/endgames-full")
    args=ap.parse_args(argv)
    if args.target_per_book<1 or args.mainlines_per_book<0:
        ap.error("Positive target, nonnegative mainline count required")
    groups,qa=build_catalogue(args.target_per_book,args.seed,
                              args.mainlines_per_book)
    export(groups,qa,args.out)
    from print_endgames import render_editions
    render_editions(groups,args.out)
    checksums(args.out)
    print(json.dumps({
        "total":qa["total"],
        "book_counts":qa["counts"],
        "source":API_VERSION,
        "tablebase_verified":qa["tablebase_probed_and_validated"],
        "editorially_reviewed":qa["editorially_reviewed"],
        "publication_ready":qa["publication_ready"]},indent=2))
    return 0


if __name__=="__main__":
    sys.exit(main())
