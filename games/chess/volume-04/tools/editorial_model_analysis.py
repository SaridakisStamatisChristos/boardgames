#!/usr/bin/env python3
"""Prepare actual bounded chess-engine evidence for selected model studies.

All candidate lines are machine-produced, not grandmaster annotations.
Original game continuation is recorded but never called the correct plan.
"""
import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

import chess
import chess.engine

BOOKS=[
"Isolated Pawns and the Logic of Blockade",
"Doubled Pawns, Files, and Compensation",
"Passed Pawns and Restraint",
"Wing Majorities and Minority Play",
"Open Files, Entry Squares, and Rook Activity",
"Knight Outposts and Weak-Square Control",
"The Bishop Pair, Color Complexes, and Exchanges",
"King Shelter, Attack, and Defensive Priorities",
"Central Pawn Tension, Breaks, and the Timing of Exchanges",
"Pawn Islands, Fixed Weaknesses, and Endgame Transitions",
]

def source_board(fen):
    b=chess.Board(fen)
    if not b.is_valid():raise RuntimeError("Invalid original FEN")
    return b

def strict_pawn_contact(row):
    board=source_board(row["fen"])
    for w in row["motif"]["witnesses"]:
        move=chess.Move.from_uci(w["legal_uci"])
        if move not in board.legal_moves or not board.is_capture(move):continue
        if board.is_en_passant(move):return True
        p=board.piece_at(move.to_square)
        if p is not None and p.piece_type==chess.PAWN:
            return True
    return False

def get_chapters(zip_path):
    with zipfile.ZipFile(zip_path) as z:
        names=sorted(x for x in z.namelist() if re.fullmatch(
           r"book-\d\d-[^/]+/positions.jsonl",x))
        if len(names)!=10:raise RuntimeError("Missing original strategy chapters")
        out=[]
        for k,name in enumerate(names,1):
            rows=[json.loads(y) for y in z.read(name).splitlines() if y.strip()]
            rows=[r for r in rows if "Classical" in r["source_event"]
                  and r.get("white_elo","").isdigit()
                  and r.get("black_elo","").isdigit()]
            rows.sort(key=lambda r:(
                min(int(r["white_elo"]),int(r["black_elo"])),
                max(int(r["white_elo"]),int(r["black_elo"]))),reverse=True)
            if k==9:rows=[r for r in rows if strict_pawn_contact(r)]
            chosen=rows[:3]
            if len(chosen)!=3:raise RuntimeError("Fewer than three candidate model studies")
            out.append(chosen)
    return out

def san_variation(board,pv,max_ply=9):
    b=board.copy()
    san=[]
    for move in pv[:max_ply]:
        if move not in b.legal_moves:
            raise RuntimeError("Engine suggested an illegal move")
        san.append(b.san(move));b.push(move)
    return san

def evaluation(entry,turn):
    s=entry["score"].pov(turn)
    return {"centipawns":s.score(mate_score=None),"mate_in":s.mate()}

def analyze(engine,board,played):
    ret=engine.analyse(board,chess.engine.Limit(time=0.65),multipv=3,info=chess.engine.INFO_ALL)
    if not isinstance(ret,list):ret=[ret]
    lines=[]
    for rank,e in enumerate(ret):
        pv=e.get("pv",[])
        if not pv:raise RuntimeError("No PV returned")
        lines.append({
           "search_rank":rank+1,
           "pv_san":san_variation(board,pv),
           "pv_uci":[m.uci() for m in pv[:9]],
           "evaluation_for_side_to_move":evaluation(e,board.turn),
           "depth":e.get("depth"),"seldepth":e.get("seldepth"),
           "nodes":e.get("nodes"),
        })
    # Query actual historic choice separately so we do not silently treat
    # a poorly-rated historical move as a valid strategic prescription.
    m=chess.Move.from_uci(played)
    if m not in board.legal_moves:raise RuntimeError("Recorded game move not legal")
    played_analysis=engine.analyse(board,chess.engine.Limit(time=0.28),
                    root_moves=[m],info=chess.engine.INFO_ALL)
    return {
       "multipv_engine_samples":lines,
       "historic_move_search":{
           "uci":played,"san":board.san(m),
           "evaluation_for_side_to_move":evaluation(played_analysis,board.turn),
           "depth":played_analysis.get("depth"),
           "notes":"Independent root-constrained finite-time search; values may differ from non-root-constrained sample.",
       },
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--archive",required=True)
    p.add_argument("--engine",default="/usr/games/stockfish")
    p.add_argument("--output",required=True)
    args=p.parse_args()
    zip_path=Path(args.archive)
    root_sha=hashlib.sha256(zip_path.read_bytes()).hexdigest()
    chapters=get_chapters(zip_path)
    target=Path(args.output)
    target.parent.mkdir(parents=True,exist_ok=True)
    payload={"model_study_count":30,
             "scope":"Original high-rated classical-source samples for ten books; bounded engine evidence, not certified unique best strategic plan",
             "source_archive_sha256":root_sha,
             "engine_settings":{"time_per_multipv_call_seconds":0.65,
                 "time_per_historical_move_seconds":0.28,
                 "MultiPV":3,"Threads":1,"Hash_mb":128},
             "books":[]}
    with chess.engine.SimpleEngine.popen_uci(args.engine) as engine:
        engine.configure({"Threads":1,"Hash":128})
        ident=engine.id
        payload["engine_identity"]=ident
        for k,chapter in enumerate(chapters,1):
            cases=[]
            for j,row in enumerate(chapter,1):
                board=source_board(row["fen"])
                evidence=analyze(engine,board,row["played_move_uci"])
                cases.append({
                  "book":k,"book_name":BOOKS[k-1],
                  "study_label":f"{k:02d}.{j:02d}",
                  "source_id":row["id"],
                  "source_game_url":row["source_game_url"],
                  "fen":row["fen"],
                  "side_to_move":row["side_to_move"],
                  "historic_move":row["played_move_san"],
                  "original_source_event":row["source_event"],
                  "structural_witness":row["motif"]["witnesses"],
                  "engine_evidence":evidence,
                  "analytical_accuracy_note":"Limited-time computer search candidates, NOT a human-authored plan-and-counterplan explanation or forced proof",
                })
            payload["books"].append({"book":k,"name":BOOKS[k-1],"studies":cases})
            print(f"BOOK {k}: analyzed {len(cases)} case studies",flush=True)
    target.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    print("Analysed",sum(len(x["studies"]) for x in payload["books"]),
        "source-grounded studies; engine",ident,flush=True)

if __name__=="__main__":
    main()
