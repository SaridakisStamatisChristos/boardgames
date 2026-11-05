"""Chess Codex III: reproducible A4 opening books, answer keys and cards.

The printed source continuation is a route-identification exercise;
it must never be labelled the only objectively good move.
"""
from __future__ import annotations
from pathlib import Path
import sys
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, KeepTogether, Spacer,
)
from reportlab.pdfgen import canvas

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"tools"))
from print_editions import BoardFlowable, board_picture, font_name
from build_openings import BOOKS, format_san

def book_pdf(records,path,title,answer=False):
    font=font_name()
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="OpeningTitle",parent=styles["Title"],fontName=font,
        fontSize=18,leading=25,spaceAfter=15))
    styles.add(ParagraphStyle(
        name="OpeningBody",parent=styles["BodyText"],fontName=font,
        fontSize=9.0,leading=13,spaceAfter=6))
    styles.add(ParagraphStyle(
        name="OpeningSmall",parent=styles["Normal"],fontName=font,
        fontSize=7.7,leading=11.0,spaceAfter=5))
    doc=SimpleDocTemplate(str(path),pagesize=A4,
        leftMargin=17*mm,rightMargin=17*mm,topMargin=17*mm,
        bottomMargin=17*mm,title="Chess Codex III: "+title,
        author="Chess Codex",invariant=1)
    mode="CATALOGUE ANSWERS" if answer else "ROUTE STUDY EXERCISES"
    story=[
        Paragraph("Chess Codex III",styles["OpeningTitle"]),
        Paragraph(escape(title),styles["OpeningTitle"]),
        Paragraph(mode,styles["OpeningBody"]),
        Paragraph(
          "Puzzles ask for a documented move on the way to a specific named "
          "opening. They do not assert a forced line, a unique best move, "
          "or the current engine's top preference.",
          styles["OpeningSmall"]),
        Spacer(1,10),
    ]
    for number,p in enumerate(records,1):
        header=(str(number).zfill(4)+" · "+p["eco"]+
                " · "+p["target_opening"])
        summary=p["side_to_move"]+" to move · route ply "+str(p["ply"])
        elems=[
            Paragraph(escape(header),styles["OpeningBody"]),
            Paragraph(escape(summary),styles["OpeningSmall"]),
        ]
        if answer:
            evidence=p.get("engine_evidence")
            engine_line=(
                "Finite-depth engine sample: top move "+str(evidence["engine_best_uci"])+
                ", compared with catalogue "+str(evidence["source_next_uci"])+
                ", agreement="+str(evidence["agrees_with_source"])+"."
                if evidence else "No engine evaluation of this record is claimed.")
            elems.extend([
                Paragraph(escape(
                  "Named-route next move: "+p["catalogued_next_san"]+
                  " ("+p["catalogued_next_uci"]+")."),styles["OpeningBody"]),
                Paragraph(escape(
                  "The source graph offers "+
                  str(p["documented_continuation_count"])+
                  " different catalogued next moves at this board state. "
                  "The printed move is one source-defined route, not "
                  "necessarily optimal."),styles["OpeningSmall"]),
                Paragraph(escape(engine_line),styles["OpeningSmall"]),
                Spacer(1,12),
            ])
        else:
            elems.extend([
                BoardFlowable(p["fen"],160,font),
                Paragraph(escape(
                  "Reconstruct the next move on the source line toward "+
                  p["target_opening"]+"; then consider plausible alternatives."),
                  styles["OpeningSmall"]),
                Spacer(1,10),
            ])
        story.append(KeepTogether(elems))
    def footer(c,d):
        c.saveState()
        c.setFont(font,7.7)
        c.drawString(17*mm,10*mm,"Chess Codex III / "+title[:34])
        c.drawRightString(A4[0]-17*mm,10*mm,str(d.page))
        c.restoreState()
    doc.build(story,onFirstPage=footer,onLaterPages=footer)

def cards_pdf(records,path,title):
    font=font_name()
    w,h=A4
    margin=14
    cw=(w-2*margin)/2
    ch=(h-2*margin)/2
    pdf=canvas.Canvas(str(path),pagesize=A4,invariant=1)
    pdf.setTitle("Chess Codex III — "+title+" cut cards")
    for offset in range(0,len(records),4):
        page=records[offset:offset+4]
        for reverse in (False,True):
            for j,p in enumerate(page):
                spot=(j^1) if reverse else j
                col,row=spot%2,spot//2
                x=margin+col*cw
                y=h-margin-(row+1)*ch
                pdf.setStrokeColor(colors.HexColor("#777777"))
                pdf.rect(x,y,cw,ch,fill=0,stroke=1)
                pdf.setFillColor(colors.HexColor("#202020"))
                pdf.setFont(font,9)
                pdf.drawString(x+10,y+ch-19,
                    "CHESS CODEX III / "+str(offset+j+1).zfill(4))
                pdf.setFont(font,8)
                pdf.drawString(x+10,y+ch-37,"ECO "+p["eco"]+
                    " · "+p["side_to_move"]+" to move")
                # Large names live in the companion answer book; on cards
                # they are abbreviated to prevent overflow past cut lines.
                display=p["target_opening"]
                if len(display)>42: display=display[:39]+"..."
                pdf.drawString(x+10,y+ch-54,display)
                if reverse:
                    pdf.setFont(font,10)
                    pdf.drawString(x+10,y+ch-88,
                         "CATALOGUE: "+p["catalogued_next_san"])
                    pdf.setFont(font,8)
                    pdf.drawString(x+10,y+ch-112,
                        "UCI: "+p["catalogued_next_uci"])
                    pdf.drawString(x+10,y+ch-132,
                        "Other documented next moves: "+
                        str(max(0,p["documented_continuation_count"]-1)))
                    pdf.setFont(font,7)
                    pdf.drawString(x+10,y+25,
                        "Not necessarily unique or engine-optimal.")
                else:
                    span=min(cw-22,ch-111,186)
                    board_picture(pdf,p["fen"],x+10,y+ch-67-span,span,font)
                    pdf.setFont(font,7)
                    pdf.drawString(x+10,y+22,
                        "Continue the source-named route.")
            pdf.showPage()
    pdf.save()

def render_editions(groups,out):
    base=Path(out)
    for i,records in enumerate(groups):
        if not records: continue
        folder=base/("book-"+str(i+1).zfill(2)+"-"+BOOKS[i][0].lower())
        title=BOOKS[i][1]
        book_pdf(records,folder/"problems.pdf",title,answer=False)
        book_pdf(records,folder/"solutions.pdf",title,answer=True)
        cards_pdf(records,folder/"cards.pdf",title)
