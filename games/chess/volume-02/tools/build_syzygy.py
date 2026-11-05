#!/usr/bin/env python3
"""Chess Codex II: exact LOCAL Syzygy WDL/DTZ production.

Requires a complete, verified local Syzygy 3-4-5 tablebase set.
Never silently falls back to unbounded HTTP requests or Stockfish estimates.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path
import sys

import chess
import chess.syzygy

import build_endgames as b

# The final book is deliberately <=5 men so this entire edition can be
# certified from one small, local Syzygy set. The 6-piece book remains
# a prospective future expansion, not part of this certified collection.
b.MATERIAL = b.MATERIAL[:9] + (
    ("bishop-versus-rook", "Rook and Bishop Against Rook",
     ("R", "B"), ("r",)),
)
b.TEACHING = b.TEACHING[:9] + (
    "Rook-and-bishop against rook can feature durable fortresses and defensive "
    "checks. Verify the actual endgame result and 50-move implications; "
    "material superiority alone is not a forced win.",
)
b.API_VERSION = "local-Syzygy-3-4-5/python-chess"
b.API = "syzygy-local://3-4-5"
b.MAINLINE_API = "syzygy-local://3-4-5/mainline"

MAP = {-2: "loss", -1: "blessed-loss", 0: "draw",
        1: "cursed-win", 2: "win"}


def checksum_tables(path):
    root = Path(path)
    files = sorted(root.glob("*.rtb[zw]"))
    if len(files) < 10:
        raise RuntimeError("Incomplete Syzygy directory: "+str(root)+
                           "; found "+str(len(files))+" files")
    summary = hashlib.sha256()
    lines=[]
    for file in files:
        digest=hashlib.sha256()
        with file.open("rb") as raw:
            for chunk in iter(lambda:raw.read(1024*1024),b""):
                digest.update(chunk)
        record=digest.hexdigest()+"  "+file.name
        lines.append(record)
        summary.update((record+"\n").encode())
    return {"count":len(files),
            "manifest_sha256":summary.hexdigest(),
            "files":lines}


def local_probe(tb, board):
    wdl=tb.probe_wdl(board)
    if wdl not in MAP:
        raise RuntimeError("Invalid WDL code")
    try: dtz=tb.probe_dtz(board)
    except (KeyError, ValueError): dtz=None
    rows=[]
    for move in board.legal_moves:
        san=board.san(move)
        zero=board.is_zeroing(move)
        board.push(move)
        child_wdl=tb.probe_wdl(board)
        try: child_dtz=tb.probe_dtz(board)
        except (KeyError,ValueError): child_dtz=None
        board.pop()
        rows.append({
           "uci":move.uci(), "san":san,
           "category":MAP[child_wdl], "dtz":child_dtz,
           "precise_dtz":child_dtz,
           "dtm":None, "zeroing":zero,
        })
    # At a fixed WDL, smaller |DTZ| gives a reproducible practical
    # preference, not a proof of minimum DTM.
    expected=b.EXPECTED_REPLY.get(MAP[wdl])
    rows.sort(key=lambda x:(
        0 if x["category"]==expected else 1,
        abs(x["dtz"]) if isinstance(x["dtz"],int) else 9999,
        x["uci"]))
    return {
        "category":MAP[wdl], "dtz":dtz,
        "precise_dtz":dtz, "dtm":None,
        "moves":rows,
    }


def local_line(tb, origin):
    """Finite tablebase-consistent study line, not necessarily DTM-optimal."""
    board=origin.copy(stack=False)
    answer=[]
    for ply in range(16):
        if board.is_game_over(): break
        current=local_probe(tb,board)
        cats=MAP[tb.probe_wdl(board)]
        inverse={"win":"loss","loss":"win","draw":"draw",
                 "cursed-win":"blessed-loss",
                 "blessed-loss":"cursed-win"}
        moves=[x for x in current["moves"]
               if x["category"]==inverse.get(cats)]
        if not moves: break
        # local_probe has already sorted WDL-preserving candidates by DTZ.
        nextmove=moves[0]
        answer.append({"uci":nextmove["uci"],"san":nextmove["san"],
                       "dtz":nextmove["dtz"],"dtm":None})
        board.push(chess.Move.from_uci(nextmove["uci"]))
    return answer


def make_backend(tb):
    def query(board,mainline=False):
        if mainline:
            result={"mainline":local_line(tb,board)}
            return result,b.MAINLINE_API+"?fen="+board.fen()
        return local_probe(tb,board),b.API+"?fen="+board.fen()
    return query


def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--syzygy-dir",required=True)
    ap.add_argument("--target-per-book",type=int,default=100)
    ap.add_argument("--mainlines-per-book",type=int,default=10)
    ap.add_argument("--seed",type=int,default=20261105)
    ap.add_argument("--out",default="games/chess/build/endgames-full")
    args=ap.parse_args(argv)
    if args.target_per_book<=0 or args.mainlines_per_book<0:
        ap.error("Invalid counts")
    evidence=checksum_tables(args.syzygy_dir)
    with chess.syzygy.open_tablebase(args.syzygy_dir) as tb:
        b.tablebase=make_backend(tb)
        books,qa=b.build_catalogue(
            target=args.target_per_book, seed=args.seed,
            mainlines_per_book=args.mainlines_per_book)
    qa["syzygy_source"]="tablebase 3-4-5 (local files, hashes in manifest)"
    qa["syzygy_files_count"]=evidence["count"]
    qa["syzygy_file_manifest_sha256"]=evidence["manifest_sha256"]
    qa["syzygy_file_sha256"]=evidence["files"]
    qa["external_http_requests"]=0
    qa["wdl_and_dtz_verified_against"]="local Syzygy via python-chess"
    qa["dtm_evidence"]="unavailable; not asserted"
    b.export(books,qa,args.out)
    from print_endgames import render_editions
    render_editions(books,args.out)
    # Distribute the complete original monograph and source policy.
    source=Path(__file__).resolve().parents[1]
    for rel in ("editorial/THEORY_OF_ENDGAMES.md",
                "BOOK_EDITORIAL_NOTES.md","SOURCES.md","README.md"):
        shutil.copy2(source/rel,Path(args.out)/Path(rel).name)
    b.checksums(args.out)
    print(json.dumps({"books":qa["counts"],"total":qa["total"],
        "exact_wdl":qa["tablebase_probed_and_validated"],
        "tablebase_files":qa["syzygy_files_count"],
        "tablebase_manifest":qa["syzygy_file_manifest_sha256"],
        "publication_ready":False},indent=2))
    return 0


if __name__=="__main__":
    sys.exit(main())
