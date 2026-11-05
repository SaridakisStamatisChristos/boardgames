#!/usr/bin/env python3
"""Independent release audit for Chess Codex IV strategy exercise editions.

Checks reconstructability from EACH complete UCI route prefix rather than
trusting the publisher's stored FEN, strict structural witnesses, all PGNs,
the alternative engine PV legality, 30 PDFs and file SHA-256 integrity.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import chess
import chess.pgn
from pypdf import PdfReader

from features import BOOKS,evaluate

def sha_file(path):
    digest=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            digest.update(block)
    return digest.hexdigest()

def audit(root,per_book=1000,strict=True):
    root=Path(root)
    q=json.loads((root/"qa_manifest.json").read_text(encoding="utf8"))
    if q["target_per_book"]!=per_book or q["selected_counts"]!=[per_book]*10:
        raise AssertionError("Incorrect strict book counts")
    if not q["source"].get("sha256") or len(q["source"]["sha256"])!=64:
        raise AssertionError("Source SHA-256 not recorded")
    all_ids=set()
    all_games=set()
    all_keys=set()
    full=0
    pv_verified=0
    witness_verified=0
    pgn_verified=0
    all_pdf=[]
    by_book=[]
    for book,(slug,_) in enumerate(BOOKS,1):
        folder=root/("book-"+str(book).zfill(2)+"-"+slug)
        if not folder.is_dir():raise AssertionError("Book missing "+str(book))
        positions=[
           json.loads(line)
           for line in (folder/"positions.jsonl").read_text(encoding="utf8").splitlines()
           if line.strip()
        ]
        if len(positions)!=per_book:
            raise AssertionError("Incorrect JSONL record count "+str(book))
        book_ids=set()
        for item in positions:
            full+=1
            if item["book"]!=book:raise AssertionError("Book index mismatch")
            if item["id"] in all_ids:raise AssertionError("Duplicate exercise ID")
            if item["source_game_id"] in all_games:
                raise AssertionError("Source game contributes twice")
            all_ids.add(item["id"])
            all_games.add(item["source_game_id"])
            b=chess.Board()
            for uci in item["source_prefix_uci"]:
                move=chess.Move.from_uci(uci)
                if move not in b.legal_moves:
                    raise AssertionError("Illegal historical prefix")
                b.push(move)
            if b.fen(en_passant="legal")!=item["fen"]:
                raise AssertionError("Stored FEN differs from source route")
            canonical=" ".join(b.fen(en_passant="legal").split()[:4])
            if canonical!=item["canonical_position_key"]:
                raise AssertionError("Canonical key mismatch")
            if canonical in all_keys:
                raise AssertionError("Duplicate canonical board state")
            all_keys.add(canonical)
            played=chess.Move.from_uci(item["played_move_uci"])
            if played not in b.legal_moves or b.san(played)!=item["played_move_san"]:
                raise AssertionError("Played move is not legal or SAN mismatches")
            recomputed=evaluate(b).get(book-1)
            if not recomputed:
                raise AssertionError("Claimed positional theme absent")
            if recomputed["witnesses"]!=item["motif"]["witnesses"] or (
                recomputed["predicate"]!=item["motif"]["predicate"]):
                raise AssertionError("Structural witness is inconsistent")
            if item["verification"]["human_annotation"]=="approved":
                raise AssertionError("Human approval cannot be asserted without separate evidence")
            witness_verified+=1
            evid=item.get("search_evidence")
            if evid:
                pv_verified+=1
                lines=evid.get("engine_candidates",[])
                if len(lines)!=2:raise AssertionError("Missing two engine plans")
                if lines[0]["first_uci"]==lines[1]["first_uci"]:
                    raise AssertionError("Two 'alternatives' begin with same move")
                for line in lines:
                    walk=b.copy()
                    for uci,san in zip(line["uci"],line["san"]):
                        move=chess.Move.from_uci(uci)
                        if move not in walk.legal_moves or walk.san(move)!=san:
                            raise AssertionError("Engine PV move or SAN illegal")
                        walk.push(move)
                    if not line["uci"]:
                        raise AssertionError("Empty engine PV")
            book_ids.add(item["id"])
        # Re-open every PGN with independent parser and compare setup and move.
        with (folder/"positions.pgn").open(encoding="utf8") as f:
            while True:
                g=chess.pgn.read_game(f)
                if g is None:break
                if g.errors:raise AssertionError("Exported PGN errors")
                sid=g.headers.get("StrategyId")
                if sid not in book_ids:
                    raise AssertionError("Exported PGN ID missing in JSONL")
                item=next(x for x in positions if x["id"]==sid)
                if g.board().fen(en_passant="legal")!=item["fen"]:
                    raise AssertionError("Exported PGN FEN differs")
                moves=list(g.mainline_moves())
                if len(moves)!=1 or moves[0].uci()!=item["played_move_uci"]:
                    raise AssertionError("Exported PGN differs from played move")
                pgn_verified+=1
        for name in ("problems.pdf","solutions.pdf","cards.pdf"):
            file=folder/name
            pdf=PdfReader(str(file))
            if len(pdf.pages)<1:raise AssertionError("Unreadable PDF")
            if name=="cards.pdf" and len(pdf.pages)!=2*((per_book+3)//4):
                raise AssertionError("Duplex card page count mismatch")
            if not (pdf.pages[0].extract_text() or ""):
                raise AssertionError("No searchable PDF text")
            all_pdf.append({"file":str(file.relative_to(root)),
                "pages":len(pdf.pages),"size_bytes":file.stat().st_size})
        by_book.append({"book":book,"records":len(positions)})
    if pgn_verified!=full:
        raise AssertionError("PGN count is not equal to JSONL count")
    if witness_verified!=full or len(all_games)!=full or len(all_keys)!=full:
        raise AssertionError("Corpus identity/witness audit failed")
    if pv_verified!=q["engine_reviewed"]:
        raise AssertionError("Unexpected engine coverage")
    if len(all_pdf)!=30:raise AssertionError("Expected thirty PDF books")
    indexed={}
    for line in (root/"SHA256SUMS").read_text(encoding="utf8").splitlines():
        digest,_,rel=line.partition("  ")
        if not rel or digest!=sha_file(root/rel):
            raise AssertionError("Distribution SHA256 mismatch: "+rel)
        indexed[rel]=digest
    actual={str(file.relative_to(root)) for file in root.rglob("*")
        if file.is_file() and file.name not in (
            "SHA256SUMS","INDEPENDENT_AUDIT.json","INDEPENDENT_AUDIT.md")}
    if actual!=set(indexed):
        raise AssertionError("SHA256SUMS does not cover exactly all files")
    report={
        "result":"PASS",
        "source_sha256":q["source"]["sha256"],
        "unique_id_count":len(all_ids),
        "unique_game_count":len(all_games),
        "unique_position_count":len(all_keys),
        "verified_source_route_fens":full,
        "verified_structural_witnesses":witness_verified,
        "verified_exported_pgn_games":pgn_verified,
        "verified_engine_two_pv_records":pv_verified,
        "pdf_files":all_pdf,
        "book_counts":by_book,
        "file_sha256_entries":len(indexed),
        "publication_ready":False,
        "human_editorial_reviewed":0,
        "limitations":"Structural and legal integrity verified, not strategic plan optimality.",
    }
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--in",dest="input",required=True)
    parser.add_argument("--per-book",type=int,default=1000)
    args=parser.parse_args()
    result=audit(args.input,args.per_book)
    root=Path(args.input)
    (root/"INDEPENDENT_AUDIT.json").write_text(
        json.dumps(result,sort_keys=True,indent=2)+"\n",encoding="utf8")
    (root/"INDEPENDENT_AUDIT.md").write_text(
        "# Chess Codex IV — independent structural-corpus audit\n\n"
        "Status: PASS. "+str(result["unique_id_count"])+" unique IDs, "+
        str(result["unique_game_count"])+" distinct real-game sources and "+
        str(result["unique_position_count"])+" distinct canonical FENs.\n\n"
        "Each source UCI prefix was replayed to its exact saved position. "
        "All structural witnesses were recomputed, all historical next "
        "moves and PGNs were re-checked, "+str(result["verified_engine_two_pv_records"])+
        " two-alternative engine PVs replayed legally, and 30 PDF files "
        "parsed and checksummed.\n\n"
        "**Not certified:** that the Stockfish candidate is a human-optimal "
        "long-term plan, expert per-position commentary, comprehensive "
        "layout/duplex physical proof and final publication approval.\n",
        encoding="utf8")
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
