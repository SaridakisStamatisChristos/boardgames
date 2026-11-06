#!/usr/bin/env python3
"""Editorial polishing of Book 1 of Chess Codex Volume I.

Changes the reading experience, NOT the selected Lichess puzzles, source IDs,
legal continuations, positions, ratings, or difficulty order. Keeps the other
nine books byte-identical at the archived member level. Rebuilds the original
Book 1 problem/solution PDFs from source chess records and hash-updates the
published distribution.

The supplied Lichess variation is never called a uniquely forced or strongest
defense unless independently proved; chess observations are factual and scoped.
"""
from __future__ import annotations

import argparse
from collections import Counter
from html import escape as html_escape
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile

import chess
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether, PageBreak

from print_editions import BoardFlowable, font_name

ROOT=Path(__file__).resolve().parents[1]
EDITION=ROOT/"editions/volume-01"
ARCHIVE=EDITION/"Chess_Codex_Volume_I_10000_Legal_Draft.zip"
PREFIX="book-01-forks-pins-skewers/"
STAGES=[
    (1,"Foundation — see the double attack"),
    (334,"Development — anticipate the reply"),
    (668,"Advanced — calculate the transformation"),
]
MOTIF_LABELS={"fork":"fork","pin":"pin","skewer":"skewer"}
VALUABLE={chess.KNIGHT,chess.BISHOP,chess.ROOK,chess.QUEEN,chess.KING}

def sha(data:bytes)->str:
    return hashlib.sha256(data).hexdigest()

def high_value_targets(b,at_square,solver):
    items=[]
    for sq in b.attacks(at_square):
        piece=b.piece_at(sq)
        if piece and piece.color!=solver and piece.piece_type in VALUABLE:
            items.append((piece.piece_type,sq,piece.symbol().upper()))
    items.sort(key=lambda x:(-x[0],x[1]))
    return items

def pin_squares(b,side):
    return {sq for sq,p in b.piece_map().items()
            if p.color==side and b.is_pinned(side,sq)}

def notation(piece,sq):
    return piece+" on "+chess.square_name(sq)

def comments(p):
    """Short, position-specific, testable observations; no forcedness claims."""
    b=chess.Board(p["fen"])
    solver=b.turn
    verified=[]
    for i,mstr in enumerate(p["solution_uci"]):
        m=chess.Move.from_uci(mstr)
        if m not in b.legal_moves:
            raise ValueError("Illegal move while writing "+p["id"])
        before_pin=pin_squares(b,not solver)
        b.push(m)
        if i%2:continue
        hits=high_value_targets(b,m.to_square,solver)
        if len(hits)>=2 and not any(x.startswith("Fork geometry:") for x in verified):
            hits=hits[:3]
            verified.append("Fork geometry: "+
                p["solution_san"][i]+" attacks "+
                ", ".join(notation(x[2],x[1]) for x in hits)+".")
        new_pins=pin_squares(b,not solver)-before_pin
        if new_pins and not any(x.startswith("Absolute pin:") for x in verified):
            squares=", ".join(chess.square_name(x) for x in sorted(new_pins))
            verified.append("Absolute pin: opposing piece"+
                           ("s" if len(new_pins)>1 else "")+
                           " on "+squares+" cannot move off the king's line.")
    # All tactical comments below report only what actually occurs in the line.
    notes=p["move_notes"]
    labels=[x for x in ("fork","pin","skewer") if x in p["themes"]]
    first=notes[0]
    lead="The line begins "+p["solution_san"][0]
    if first["mate"]:lead+=" (checkmate)."
    elif first["check"]:lead+=" with check."
    elif first["capture"]:lead+=" by capturing "+first["capture"]+"."
    else:lead+="."
    captures=[(i,n) for i,n in enumerate(notes)
              if n["role"]=="solver" and n["capture"]]
    outcomes=[]
    if captures:
        i,n=captures[-1]
        outcomes.append(p["solution_san"][i]+" captures "+
                        n["capture"]+".")
    if notes[-1]["mate"] and not any("checkmate" in s for s in outcomes):
        outcomes.append("The supplied line ends in checkmate.")
    if any(n["promotion"] for n in notes if n["role"]=="solver"):
        outcomes.append("The supplied line includes promotion.")
    # Make the key tactical geometry more visible than generated move-by-move prose.
    return {
        "tags":", ".join(labels) if labels else "mixed tactics",
        "key":lead,
        "geometry":verified[:2],
        "outcome":" ".join(outcomes),
    }

def stage(i):
    return next((v for v,t in STAGES if v==i),None)

def md_rows(rows,answer=False):
    title="Forks, Pins and Skewers — "+("Answers" if answer else "Exercises")
    head=["# "+title,""]
    if answer:
        head += [
          "Work from the numbered diagram in the exercise book. These are",
          "the recorded Lichess puzzle continuations, not a claim that every",
          "defensive alternative has been independently proved inferior.",
          "Short notes identify chess facts that can be checked on the board.",
          "Complete machine-readable source lines and game links are retained.",
          ""]
    else:
        head += [
          "1,000 real puzzle positions, arranged in increasing rating order.",
          "Solve without seeing the motif tag: find the tactical idea,",
          "calculate a testing reply, and write the continuation before",
          "turning to the separate numbered answer key.",
          ""]
    for i,p in enumerate(rows,1):
        st=next((name for index,name in STAGES if i==index),None)
        if st:head.extend(["# "+st,""])
        head.extend([
          "## "+str(i).zfill(4)+" — "+p["id"],"",
          "**"+p["side_to_move"]+" to move** · rating "+str(p["rating"]),
          "",
          "FEN: "+p["fen"],"",
          "Source: https://lichess.org/training/"+p["id"],"",
        ])
        if not answer:
            head.extend(["Find the tactical continuation. Calculate a testing",
                         "defensive response before checking the supplied line.",
                         "","---",""])
            continue
        data=comments(p)
        head.extend([
          "**Recorded line (SAN):** "+" ".join(p["solution_san"]),"",
          "**Recorded line (UCI):** "+" ".join(p["solution_uci"]),"",
          "**Theme after solving:** "+data["tags"],"",
          "**Tactical note:** "+data["key"]+
              (" "+data["outcome"] if data["outcome"] else ""),"",
        ])
        for item in data["geometry"]:head.extend([item,""])
        head.extend(["---",""])
    return "\n".join(head).encode("utf8")

def pdf(rows,out,answer=False):
    font=font_name()
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ChessTitle",parent=styles["Title"],
       fontName=font,fontSize=18,leading=22,spaceAfter=10))
    styles.add(ParagraphStyle(name="ChessBody",parent=styles["BodyText"],
       fontName=font,fontSize=9,leading=12.5,spaceAfter=4))
    styles.add(ParagraphStyle(name="ChessSmall",parent=styles["Normal"],
       fontName=font,fontSize=7.9,leading=11.3,spaceAfter=4))
    styles.add(ParagraphStyle(name="ChessStage",parent=styles["Heading2"],
       fontName=font,fontSize=12,leading=16,spaceBefore=11,spaceAfter=7))
    styles.add(ParagraphStyle(name="ChessAnswer",parent=styles["Normal"],
       fontName=font,fontSize=8.5,leading=12.2,spaceAfter=4))
    stage_labels={n:label for n,label in STAGES}
    title="Forks, Pins and Skewers"
    doc=SimpleDocTemplate(str(out),pagesize=A4,leftMargin=17*mm,
        rightMargin=17*mm,topMargin=18*mm,bottomMargin=17*mm,
        title=title+" — "+("Answers" if answer else "Exercises"),
        author="Chess Codex",invariant=1)
    story=[
        Paragraph(html_escape(title),styles["ChessTitle"]),
        Paragraph("VOLUME I · "+("ANSWER KEY" if answer else "PUZZLE WORKBOOK"),styles["ChessBody"]),
        Paragraph(
            ("Numbered solutions correspond to numbered exercises. The line "
             "is the Lichess puzzle continuation; a single recorded reply "
             "is not proof of best defense." if answer else
             "1,000 puzzles in increasing difficulty. Calculate candidate "
             "moves and defensive replies before opening the answer key."),
             styles["ChessSmall"]),
        Spacer(1,8),
    ]
    for i,p in enumerate(rows,1):
        if i in stage_labels:
            story.append(Paragraph(html_escape(stage_labels[i]),styles["ChessStage"]))
        header="Puzzle "+str(i).zfill(4)+"  ·  "+p["id"]+"  ·  "+p["side_to_move"]+" to move  ·  "+str(p["rating"])
        elems=[Paragraph(html_escape(header),styles["ChessBody"])]
        if answer:
            detail=comments(p)
            elems.append(Paragraph("<b>Line:</b> "+
               html_escape(" ".join(p["solution_san"])),styles["ChessAnswer"]))
            elems.append(Paragraph("<b>Theme:</b> "+
               html_escape(detail["tags"]),styles["ChessSmall"]))
            if detail["geometry"]:
                elems.append(Paragraph(
                   html_escape(" ".join(detail["geometry"])),styles["ChessSmall"]))
            elems.append(Paragraph(html_escape(detail["key"]+
                        (" "+detail["outcome"] if detail["outcome"] else "")),
                        styles["ChessSmall"]))
            elems.append(Spacer(1,4))
        else:
            elems.extend([
                BoardFlowable(p["fen"],155,font),
                Paragraph("Your line: ______________________________    "
                          "Defense: _________________________",styles["ChessSmall"]),
                Spacer(1,9)])
        story.append(KeepTogether(elems))
    def page_footer(c,d):
        c.saveState()
        c.setFont(font,8)
        c.drawString(17*mm,10*mm,
           "Chess Codex · Vol. I · Book 1 · "+
           ("Answers" if answer else "Exercises"))
        c.drawRightString(A4[0]-17*mm,10*mm,str(d.page))
        c.restoreState()
    doc.build(story,onFirstPage=page_footer,onLaterPages=page_footer)

def run():
    ap=argparse.ArgumentParser()
    ap.add_argument("--archive",type=Path,default=ARCHIVE)
    ap.add_argument("--dry-run",action="store_true")
    args=ap.parse_args()
    source=args.archive
    with zipfile.ZipFile(source) as z:
        # Preserve only regular member files. ZIP directory placeholders
        # are not content and must never appear in CONTENT_SHA256SUMS.txt.
        original={info.filename:z.read(info.filename)
                  for info in z.infolist()
                  if not info.is_dir() and info.filename!="SHA256SUMS"}
    puzzle_key=PREFIX+"puzzles.jsonl"
    rows=[json.loads(line) for line in original[puzzle_key].splitlines() if line.strip()]
    if len(rows)!=1000:raise ValueError("Book 1 must have exactly 1000 studies")
    if any(row["verification"]["legal"] is not True for row in rows):
        raise ValueError("Unverified legal row")
    if len({r["id"] for r in rows})!=1000:
        raise ValueError("Not 1000 distinct study IDs")
    if [r["rating"] for r in rows]!=sorted(r["rating"] for r in rows):
        raise ValueError("Difficulty order unexpectedly changed")
    old_hash={name:sha(data) for name,data in original.items()}
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d)
        original[PREFIX+"problems.md"]=md_rows(rows)
        original[PREFIX+"solutions.md"]=md_rows(rows,answer=True)
        problems=tmp/"problems.pdf"
        solutions=tmp/"solutions.pdf"
        pdf(rows,problems)
        pdf(rows,solutions,answer=True)
        original[PREFIX+"problems.pdf"]=problems.read_bytes()
        original[PREFIX+"solutions.pdf"]=solutions.read_bytes()
        # QA flags live in metadata, not inside the reader-facing book.
        qa=json.loads(original["qa_manifest.json"])
        qa["book_01_editorial_polish"]={
          "study_count":1000,
          "recorded_solution_line_unchanged":True,
          "exercise_prompt_does_not_claim_proven_best_defense":True,
          "solution_keys_provide_specific_chess_observations":True,
          "human_editorial_review_complete":False,
          "engine_comprehensive_review_complete":False,
        }
        original["qa_manifest.json"]=(json.dumps(qa,indent=2,sort_keys=True)+"\n").encode()
        modified={n for n in original if sha(original[n])!=old_hash[n]}
        allowed={PREFIX+"problems.md",PREFIX+"solutions.md",
                 PREFIX+"problems.pdf",PREFIX+"solutions.pdf","qa_manifest.json"}
        if modified-allowed:
            raise ValueError("Unexpected modifications: "+repr(modified-allowed))
        if not modified.issubset(allowed):
            raise ValueError("Changed source material outside approved Book 1 files")
        if args.dry_run:
            print("Dry-run repaired",len(rows),"puzzles; changed",sorted(modified))
            return
        manifest="".join(sha(b)+"  "+name+"\n" for name,b in sorted(original.items()))
        built=tmp/"revised.zip"
        with zipfile.ZipFile(built,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for name,data in sorted(original.items()):
                z.writestr(name,data)
            z.writestr("SHA256SUMS",manifest.encode("utf8"))
        with zipfile.ZipFile(built) as z:
            assert z.testzip() is None
            assert all(z.read(n)==b for n,b in original.items())
        source.write_bytes(built.read_bytes())
    (source.parent/"qa_manifest.json").write_bytes(original["qa_manifest.json"])
    (source.parent/"CONTENT_SHA256SUMS.txt").write_text(manifest,encoding="utf8")
    relative=source.relative_to(ROOT.parent.parent) if ROOT.parent.parent in source.parents else source
    (source.parent/(source.name+".sha256")).write_text(
        sha(source.read_bytes())+"  "+str(relative)+"\n",encoding="utf8")
    print("PASS polished Book 1, 1000 exact source rows, other 9 books byte-identical")
    print("Archive:",source,"SHA-256:",sha(source.read_bytes()))

if __name__=="__main__":
    run()
