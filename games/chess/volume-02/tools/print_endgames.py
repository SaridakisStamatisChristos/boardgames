"""A4 endgame exercises and exact WDL keys, plus duplex long-edge cut cards.

Uses the Chess Codex shared board renderer; White at bottom and a1 dark.
"""
from pathlib import Path
import sys
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, KeepTogether,
)
from reportlab.pdfgen import canvas as pdfcanvas

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"tools"))
from print_editions import BoardFlowable, board_picture, font_name
from build_endgames import MATERIAL


def endgame_pdf(group, path, title, answer=False):
    font=font_name()
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="EGTitle",parent=styles["Title"],fontName=font,
        fontSize=17,leading=23,spaceAfter=12))
    styles.add(ParagraphStyle(
        name="EGText",parent=styles["BodyText"],fontName=font,
        fontSize=9,leading=13,spaceAfter=6))
    styles.add(ParagraphStyle(
        name="EGSmall",parent=styles["Normal"],fontName=font,
        fontSize=8.1,leading=11.5,spaceAfter=5))
    doc=SimpleDocTemplate(
        str(path),pagesize=A4,leftMargin=16*mm,rightMargin=16*mm,
        topMargin=19*mm,bottomMargin=17*mm,author="Chess Codex",
        title="Chess Codex II — "+title,invariant=1)
    kind="ANSWER EDITION" if answer else "EXERCISE EDITION"
    story=[
        Paragraph("Chess Codex II",styles["EGTitle"]),
        Paragraph(escape(title+" — "+kind),styles["EGTitle"]),
        Paragraph(
          "Generated positions. Exact tablebase WDL certificates are "
          "cross-checked against chess legality; human causal explanations "
          "and full editorial release checks remain pending.",
          styles["EGSmall"]),
        Spacer(1,12),
    ]
    for n,p in enumerate(group,1):
        head=("Exercise "+str(n).zfill(4)+" · "+p["id"]+
              " · "+p["side_to_move"]+" to move")
        elements=[Paragraph(escape(head),styles["EGText"])]
        if answer:
            cat=p["result_for_side_to_move"]
            count=p["preserving_count"]
            k=p["key_san"]
            elements.extend([
                Paragraph(escape("Tablebase result: "+cat.upper()+
                    " · WDL-preserving move: "+k),styles["EGText"]),
                Paragraph(escape(
                    "There are "+str(count)+" WDL-preserving moves among "+
                    str(p["legal_move_count"])+" legal moves. "+
                    ("A single WDL-preserving move exists." if count==1
                     else "Alternatives: "+", ".join(p["preserving_san"][1:])+".")
                ),styles["EGSmall"]),
                Paragraph(escape(
                    "Reported DTZ: "+str(p["tablebase"]["dtz"])+
                    " · Precise DTZ: "+str(p["tablebase"]["precise_dtz"])+
                    " · DTM: "+str(p["tablebase"]["dtm"])
                ),styles["EGSmall"]),
                Paragraph(escape(
                    "Teaching focus: "+p["teaching_note"]),
                    styles["EGSmall"]),
            ])
            if p.get("mainline"):
                elements.append(Paragraph(escape(
                    "Tablebase continuation (up to 16 plies): "+
                    " ".join(z["san"] for z in p["mainline"])
                ),styles["EGSmall"]))
            elements.append(Spacer(1,10))
        else:
            elements.extend([
                BoardFlowable(p["fen"],178,font),
                Paragraph("Classify the result (win or draw); find a move that "
                    "preserves it. Record a losing/drawing alternative if "
                    "one exists.",styles["EGSmall"]),
                Spacer(1,11),
            ])
        story.append(KeepTogether(elements))

    def footer(c,d):
        c.saveState()
        c.setFont(font,8)
        c.drawString(16*mm,10*mm,"Chess Codex II · "+title[:30])
        c.drawRightString(A4[0]-16*mm,10*mm,str(d.page))
        c.restoreState()
    doc.build(story,onFirstPage=footer,onLaterPages=footer)


def endgame_cards(group, path, title):
    font=font_name()
    w,h=A4
    margin=14
    card_w=(w-2*margin)/2
    card_h=(h-2*margin)/2
    c=pdfcanvas.Canvas(str(path),pagesize=A4,invariant=1)
    c.setTitle("Chess Codex II — "+title+" — cards")
    for offset in range(0,len(group),4):
        batch=group[offset:offset+4]
        for reverse in (False,True):
            for j,p in enumerate(batch):
                loc=j^1 if reverse else j
                col,row=loc%2,loc//2
                x=margin+col*card_w
                y=h-margin-(row+1)*card_h
                c.setStrokeColor(colors.HexColor("#666666"))
                c.rect(x,y,card_w,card_h,fill=0,stroke=1)
                c.setFillColor(colors.HexColor("#222222"))
                c.setFont(font,9)
                c.drawString(x+12,y+card_h-22,
                    "CHESS CODEX II · "+str(offset+j+1).zfill(4))
                if reverse:
                    c.setFont(font,9)
                    c.drawString(x+12,y+card_h-45,
                         "WDL: "+p["result_for_side_to_move"].upper())
                    c.drawString(x+12,y+card_h-63,
                         "Move: "+p["key_san"]+" ("+p["key_uci"]+")")
                    c.drawString(x+12,y+card_h-82,
                         "Preserving moves: "+str(p["preserving_count"])+
                         " / "+str(p["legal_move_count"]))
                    c.setFont(font,7)
                    c.drawString(x+12,y+24,
                         "Complete tablebase evidence in solution book.")
                else:
                    c.drawString(x+12,y+card_h-43,
                         p["side_to_move"]+" to move · "+p["material"])
                    extent=min(card_w-28,card_h-115,180)
                    board_picture(c,p["fen"],x+12,y+card_h-61-extent,
                                  extent,font)
                    c.setFont(font,7.5)
                    c.drawString(x+12,y+23,
                         "Win or draw? Find a result-preserving move.")
            c.showPage()
    c.save()


def render_editions(groups,out):
    base=Path(out)
    for i,(slug,title,_,_) in enumerate(MATERIAL):
        if not groups[i]: continue
        folder=base/("book-"+str(i+1).zfill(2)+"-"+slug)
        endgame_pdf(groups[i],folder/"problems.pdf",title,answer=False)
        endgame_pdf(groups[i],folder/"solutions.pdf",title,answer=True)
        endgame_cards(groups[i],folder/"cards.pdf",title)
