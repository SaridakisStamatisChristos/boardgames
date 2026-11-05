#!/usr/bin/env python3
"""Independent evidence-gated audit of the six collected Chess Codex drafts.

Uses only pinned original source archives, the published combined editions,
and python-chess as an independent legal-move oracle. Not a strength test,
external Syzygy re-probe, scholarly source audit, or formal theorem prover.
"""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile
import chess

ROOT=Path(__file__).resolve().parents[1]
EXERCISE=ROOT/"collected-editions"
EDITIONS=ROOT/"editions"
ROMAN="I II III IV V VI".split()
HEAD=re.compile(r"(?m)^## (\d{5})\s+[—·]\s+(\S+)\s*$")
UCI=re.compile(r"^[a-h][1-8][a-h][1-8][qrbn]?$")
DS={1:"puzzles.jsonl",2:"endgames.jsonl",
    3:"route_moments.jsonl",4:"positions.jsonl"}

def digest(data:bytes):
    return hashlib.sha256(data).hexdigest()

def sha_file(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()

def expected_manifest(archive):
    manifest_name="SHA256SUMS"
    if manifest_name not in archive.namelist():
        raise ValueError("Source original archive lacks its own SHA256SUMS")
    expectation={}
    for row in archive.read(manifest_name).decode().splitlines():
        if not row.strip():continue
        checksum,sep,name=row.partition("  ")
        if not sep or len(checksum)!=64:
            raise ValueError("Malformed original SHA256SUMS")
        expectation[name]=checksum
    return expectation

def sections(text):
    first=text.index("# Exercises\n")
    second=text.index("# Solutions\n",first)
    pieces=[text[first:second],text[second:]]
    parsed=[]
    for part in pieces:
        matches=list(HEAD.finditer(part))
        if len(matches)!=10000:
            raise ValueError("Expected 10000 headings, got "+str(len(matches)))
        ids=[int(x.group(1)) for x in matches]
        if ids!=list(range(1,10001)):
            raise ValueError("Non-continuous 00001-10000 sequence")
        parsed.append((part,matches))
    if [m.group(2) for m in parsed[0][1]]!=[
       m.group(2) for m in parsed[1][1]]:
        raise ValueError("Problems and answers have different source IDs")
    return parsed

def contents_for(p,m,i):
    start=m[i].end()
    end=m[i+1].start() if i+1<len(m) else len(p)
    return p[start:end]

def check_solution_text(n,record,text):
    if n==1:choices=record["solution_uci"]
    elif n==2:choices=[record["key_uci"]]
    elif n==3:choices=[record["catalogued_next_uci"]]
    else:choices=[record["played_move_uci"]]
    return bool(choices) and all(UCI.fullmatch(x) for x in choices) and (
        choices[0] in text)

def valid_fen(raw):
    board=chess.Board(raw)
    if not board.is_valid():
        raise ValueError("Invalid chess board FEN "+raw)
    return board

def step(board,uci,claimed_san=None):
    if not UCI.fullmatch(uci):
        raise ValueError("Malformed UCI: "+str(uci))
    move=chess.Move.from_uci(uci)
    if move not in board.legal_moves:
        raise ValueError("Illegal UCI "+uci+" at "+board.fen())
    computed=board.san(move)
    if claimed_san is not None and computed!=claimed_san:
        raise ValueError(f"Wrong SAN: {claimed_san} computed {computed}")
    board.push(move)
    return computed

def equal_fen(board,expected):
    # Full FEN fields, unlike only checking an initial diagram.
    if board.fen(en_passant="legal")!=expected:
        raise ValueError(f"Replay FEN differs: got {board.fen()} expected {expected}")

def verify_record(n,row):
    board=valid_fen(row["fen"])
    if ("White" if board.turn else "Black")!=row["side_to_move"]:
        raise ValueError("Side-to-move mismatch")
    if n==1:
        preceding=valid_fen(row["original_fen"])
        step(preceding,row["setup_move_uci"],row["setup_move_san"])
        equal_fen(preceding,row["fen"])
        san=row["solution_san"]
        uci=row["solution_uci"]
        if not san or len(san)!=len(uci):
            raise ValueError("Incomplete SAN/UCI tactical solution")
        for move,move_san in zip(uci,san):step(board,move,move_san)
        return {"puzzle_solution_plies":len(uci)}
    if n==2:
        legal={x.uci() for x in board.legal_moves}
        if len(legal)!=row["legal_move_count"]:
            raise ValueError("Tablebase claimed legal move count disagrees")
        listed=row["tablebase"]["moves"]
        by_uci={x["uci"] for x in listed}
        if by_uci!=legal or len(listed)!=len(legal):
            raise ValueError("Tablebase record does not list exact legal move set")
        for record in listed:
            m=chess.Move.from_uci(record["uci"])
            if board.san(m)!=record["san"]:
                raise ValueError("Tablebase SAN wrong")
        root=row["result_for_side_to_move"]
        if root not in ("win","draw","loss"):
            raise ValueError("Unrecognized tablebase root WDL category")
        desirable={"win":"loss","draw":"draw","loss":"win"}[root]
        preserving={e["uci"] for e in listed if e["category"]==desirable}
        if set(row["preserving_uci"])!=preserving:
            raise ValueError("WDL preserving alternatives mismatch own evidence")
        if row["preserving_count"]!=len(preserving):
            raise ValueError("preserving_count mismatch")
        if row["key_uci"] not in preserving:
            raise ValueError("Printed key not WDL-preserving under supplied labels")
        if board.san(chess.Move.from_uci(row["key_uci"]))!=row["key_san"]:
            raise ValueError("Tablebase key SAN wrong")
        line_board=board.copy()
        line=row.get("mainline")
        if line is None:
            if row["analysis"]["mainline"]!="not_queried":
                raise ValueError("Absent continuation unexpectedly marked validated")
            return {"tablebase_legal_moves_checked":len(listed),
                    "full_mainline_records_checked":0,"mainline_plies":0,
                    "full_mainline_records_not_available":1}
        if row["analysis"]["mainline"]!="validated":
            raise ValueError("Available continuation does not claim validation")
        for entry in line:
            step(line_board,entry["uci"],entry["san"])
        return {"tablebase_legal_moves_checked":len(listed),
                "full_mainline_records_checked":1,"mainline_plies":len(line),
                "full_mainline_records_not_available":0}
    if n==3:
        prefix=chess.Board()
        for move in row["route_prefix_uci"]:step(prefix,move)
        equal_fen(prefix,row["fen"])
        board=prefix.copy()
        step(board,row["catalogued_next_uci"],row["catalogued_next_san"])
        equal_fen(board,row["after_fen"])
        # The first remaining catalogue move must be the displayed answer.
        remaining=row["remaining_uci"]
        if not remaining or remaining[0]!=row["catalogued_next_uci"]:
            raise ValueError("Next named route move misaligned")
        for move in remaining[1:]:step(board,move)
        equal_fen(board,row["terminal_fen"])
        if row["source_next_is_best_move"]!="not established":
            raise ValueError("Source catalogue incorrectly claims best engine move")
        return {"route_prefix_plies":len(row["route_prefix_uci"]),
                "catalogue_remaining_plies":len(remaining)}
    if n==4:
        prefix=chess.Board()
        for move in row["source_prefix_uci"]:step(prefix,move)
        equal_fen(prefix,row["fen"])
        step(prefix,row["played_move_uci"],row["played_move_san"])
        if row["motif"]["witness_count"]!=len(row["motif"]["witnesses"]):
            raise ValueError("Strategy motif witness count differs")
        if not row["motif"]["predicate_verified"]:
            raise ValueError("Structural witness explicitly unverified")
        if row["motif"].get("strategic_merit")=="established":
            raise ValueError("Unjustified claim that geometry implies a good plan")
        return {"source_game_prefix_plies":len(row["source_prefix_uci"]),
                "motif_witnesses":len(row["motif"]["witnesses"])}
    raise ValueError("Unknown volume")

def full_audit():
    total=0
    reports=[]
    for n in range(1,5):
        name=ROMAN[n-1]
        archive_list=list((EDITIONS/f"volume-{n:02d}").glob("*.zip"))
        if len(archive_list)!=1:
            raise ValueError(f"Volume {name}: expected one canonical original ZIP, got {archive_list}")
        archive_path=archive_list[0]
        collected=EXERCISE/f"Chess_Codex_Volume_{name}_Collected_Draft.md"
        text=collected.read_text(encoding="utf8")
        source_doc=sections(text)
        counts=Counter()
        failures=[]
        fen_seen=set()
        ids_seen=set()
        with zipfile.ZipFile(archive_path) as z:
            digest_expect=expected_manifest(z)
            for k,sha in digest_expect.items():
                if digest(z.read(k))!=sha:
                    raise ValueError("Original member hash mismatch "+k)
            names=sorted(p for p in z.namelist() if re.fullmatch(
                rf"book-\d\d-[^/]+/{DS[n]}",p))
            if len(names)!=10:
                raise ValueError(f"Volume {name}: expected 10 source jsonl files")
            idx=0
            for book,path in enumerate(names,1):
                with z.open(path) as file:
                    for line in file:
                        if not line.strip():continue
                        row=json.loads(line)
                        idx+=1
                        counts["records_examined"]+=1
                        if idx>10000:raise ValueError("Too many source studies")
                        try:
                            if row["book"]!=book:
                                raise ValueError("Wrong source internal-book ordinal")
                            if row["id"] in ids_seen:
                                raise ValueError("Duplicate source ID")
                            ids_seen.add(row["id"])
                            fen_seen.add(row["fen"])
                            for side,(piece,headings) in zip(
                               ("question","answer"),source_doc):
                                span=headings[idx-1]
                                if span.group(2)!=row["id"]:
                                    raise ValueError("Source ID differs from displayed "+side)
                                text_chunk=contents_for(piece,headings,idx-1)
                                if row["fen"] not in text_chunk:
                                    raise ValueError("Source FEN not printed in "+side)
                                if side=="answer" and not check_solution_text(n,row,text_chunk):
                                    raise ValueError("Answer key UCI missing/malformed")
                            counts["printed_fens_and_answers_matched"]+=1
                            metrics=verify_record(n,row)
                            counts["legal_oracle_replay_passed"]+=1
                            for k,v in metrics.items():counts[k]+=v
                        except Exception as exc:
                            failures.append({"number":idx,"source_id":row.get("id"),
                                             "message":str(exc)[:450]})
                if idx!=book*1000:
                    raise ValueError("Not exactly 1000 source studies per internal book")
        if idx!=10000:
            raise ValueError("Not exactly 10000 total records for Volume "+name)
        report={"volume":name,"records":idx,
                "independent_legal_chess_oracle":"python-chess 1.11.2",
                "all_members_sha256_verified":len(digest_expect),
                "source_zip_sha256":sha_file(archive_path),
                "distinct_source_ids":len(ids_seen),
                "distinct_exact_fens":len(fen_seen),
                "checks":dict(counts),
                "failed_records":len(failures),
                "example_failures":failures[:30],
                "analysis_not_proved":{
                    "I":"Tactical best defense or depth-unlimited forced line",
                    "II":"Independent WDL/DTZ tablebase reprobe; this checked recorded WDL internal consistency only",
                    "III":"Opening-name scholarship and unique best move (not claimed)",
                    "IV":"Strategic quality of human plans or objective move strength",
                }[name]}
        reports.append(report)
        total+=idx
        print(name,"legal",counts["legal_oracle_replay_passed"],
              "failures",len(failures),"source SHA members",len(digest_expect),
              flush=True)
    return reports,total

def source_notes():
    historical=json.loads((EDITIONS/"volume-05"/"QA_MANIFEST.json").read_text())
    math=json.loads((EDITIONS/"volume-06"/"QA_MANIFEST.json").read_text())
    return {
      "V":{"books":historical.get("books"),"claims":historical.get("claims"),
           "verified_original_page_pinpoints":historical.get("claim_pinpoints_verified"),
           "scholarly_page_audit_complete":historical.get("scholarly_page_level_audit_complete"),
           "automatically_verified_here":False},
      "VI":{"books":math.get("books"),
            "machine_formal_proof_certified":math.get("machine_formal_proof_certified"),
            "publication_ready":math.get("publication_ready"),
            "automatically_verified_here":False},
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",default=str(ROOT/"build"/"independent-content-audit"))
    args=p.parse_args()
    out=Path(args.out)
    out.mkdir(parents=True,exist_ok=True)
    reports,total=full_audit()
    notes=source_notes()
    failures=sum(x["failed_records"] for x in reports)
    data={"audit_date_utc":datetime.now(timezone.utc).isoformat(),
          "audit_scope":"all 40,000 source rows, independent full chess rules/replay and exact combined Markdown correspondence",
          "reference_tool":"python-chess v"+chess.__version__,
          "record_count":total,
          "failed_record_count":failures,
          "volumes":reports,
          "historical_and_mathematical":notes,
          "not_proved_by_this_audit":[
             "FIDE-complete retroactive verification of tournament outcomes",
             "independent Syzygy WDL/DTZ repack / re-probe",
             "engine-best tactical continuations for every one of 10000 tactical puzzles",
             "human-quality strategic advice in 10000 structural exercises",
             "opening name historical attribution, transposition route scholarship",
             "fact-by-fact original historical page-pinpoint proof of Volume V",
             "proof assistant certification / independent proof of Volume VI",
             "readability and typography of every one of 20040 PDF pages",
             "human expert editorial approval or print publication readiness"
          ],
          "conclusion":"PASS bounded structural+legal check" if not failures else
                       "FAIL observed legal/source mismatches"}
    (out/"AUDIT.json").write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")
    lines=["# Chess Codex — independent full-corpus content audit","",
       "**Scope:** Every source study row in the four 10,000-study volumes "
       "was checked against source ZIP member hashes, both continuous-numbered "
       "combined Markdown records and a separate python-chess legality/replay "
       "oracle. No material source file was changed.","",
       "| Volume | Studies | Exact source FENs | Legal/replay successes | Failures |",
       "|---|---:|---:|---:|---:|"]
    for v in reports:
        lines.append("| "+v["volume"]+" | "+str(v["records"])+" | "+
         str(v["distinct_exact_fens"])+" | "+
         str(v["checks"]["legal_oracle_replay_passed"])+" | "+
         str(v["failed_records"])+" |")
    lines+=["","**Result:** "+data["conclusion"]+".","",
       "Important: zero detected errors is not proof that every chess "
       "recommendation or historical statement is correct.","",
       "## Outstanding independent checks (not silently passed)",""]
    lines.extend("- "+v for v in data["not_proved_by_this_audit"])
    lines+=["","## Historiography and mathematics","",
            "Volume V original page-level verified pinpoints: "+
            str(notes["V"]["verified_original_page_pinpoints"])+".",
            "Volume VI formal machine proof verified: "+
            str(notes["VI"]["machine_formal_proof_certified"])+".",
            "Review the detailed JSON report and original source audit ledgers.",
            ""]
    (out/"AUDIT.md").write_text("\n".join(lines))
    print(json.dumps({"total":total,"failures":failures,"status":data["conclusion"]}))
    if failures:sys.exit(1)

if __name__=="__main__":
    main()
