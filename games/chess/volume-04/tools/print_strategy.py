"""A4 structural study books, answers and 4-up duplex cut cards.

All diagrams are rendered from independently validated FENs.
"""
from pathlib import Path
import sys
from xml.sax.saxutils import escape
import json

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,KeepTogether
from reportlab.pdfgen import canvas

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"tools"))
from print_editions import BoardFlowable,board_picture,font_name
from features import BOOKS

def summarize_witness(record,maxchars=260):
    items=record["motif"]["witnesses"]
    text=json.dumps(items[:2],ensure_ascii=False,sort_keys=True)
    if len(text)>maxchars:text=text[:maxchars-3]+"..."
    return text

def to_pdf(records,path,title,solutions=False):
    font=font_name()
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(
      name="StrategyTitle",parent=styles["Title"],fontName=font,
      fontSize=17,leading=23,spaceAfter=10))
    styles.add(ParagraphStyle(
      name="StrategyBody",parent=styles["BodyText"],fontName=font,
      fontSize=9.1,leading=13,spaceAfter=5))
    styles.add(ParagraphStyle(
      name="StrategySmall",parent=styles["Normal"],fontName=font,
      fontSize=7.8,leading=11.3,spaceAfter=5))
    doc=SimpleDocTemplate(str(path),pagesize=A4,
      leftMargin=16*mm,rightMargin=16*mm,
      topMargin=17*mm,bottomMargin=17*mm,
      title="Chess Codex IV - "+title,
      author="Chess Codex",invariant=1)
    mode="EVIDENCE AND ANSWERS" if solutions else "STRUCTURAL STUDIES"
    story=[
      Paragraph("Chess Codex IV: "+escape(title),styles["StrategyTitle"]),
      Paragraph(mode,styles["StrategyBody"]),
      Paragraph("Positions are legally reconstructed from CC0 games. "
         "A structural label is a verifiable board fact, not proof of "
         "the strongest plan. An observed next move is not necessarily optimal.",
         styles["StrategySmall"]),
      Spacer(1,12),
    ]
    for index,p in enumerate(records,1):
        header=str(index).zfill(4)+" · "+p["id"]+" · "+p["side_to_move"]+" to move"
        content=[Paragraph(escape(header),styles["StrategyBody"])]
        if solutions:
            content.extend([
                Paragraph(escape("Structural evidence: "+summarize_witness(p)),
                          styles["StrategySmall"]),
                Paragraph(escape("Historically played: "+p["played_move_san"]+
                          " ("+p["played_move_uci"]+")."),styles["StrategySmall"]),
            ])
            engine=p.get("search_evidence")
            if engine:
                a,b=engine["engine_candidates"][:2]
                content.append(Paragraph(escape(
                   "Finite-depth candidate A: "+a["first_san"]+
                   "; reply: "+str(a["first_defensive_san"])+
                   ". Candidate B: "+b["first_san"]+
                   "; reply: "+str(b["first_defensive_san"])+
                   ". Search depth "+str(engine["depth_requested"])+
                   "; not a proof."),styles["StrategySmall"]))
            else:
                content.append(Paragraph(
                    "No independent engine move evaluation for this record. "
                    "Human causal analysis pending.",styles["StrategySmall"]))
            content.append(Spacer(1,8))
        else:
            content.extend([
                BoardFlowable(p["fen"],160,font),
                Paragraph(escape(
                    "Theme: "+p["theme"]+
                    ". Identify the feature, candidate plan, alternative "
                    "plan and strongest counterplan."),styles["StrategySmall"]),
                Spacer(1,9),
            ])
        story.append(KeepTogether(content))
    def footer(canv,doc):
        canv.saveState()
        canv.setFont(font,8)
        canv.drawString(16*mm,10*mm,"Chess Codex / IV / "+title[:31])
        canv.drawRightString(A4[0]-16*mm,10*mm,str(doc.page))
        canv.restoreState()
    doc.build(story,onFirstPage=footer,onLaterPages=footer)

def to_cards(records,path,title):
    font=font_name()
    w,h=A4
    margin=14
    cw=(w-2*margin)/2
    ch=(h-2*margin)/2
    pdf=canvas.Canvas(str(path),pagesize=A4,invariant=1)
    pdf.setTitle("Chess Codex IV - "+title+" - printed cards")
    for start in range(0,len(records),4):
        batch=records[start:start+4]
        for reverse in (False,True):
            for j,p in enumerate(batch):
                idx=j^1 if reverse else j
                col,row=idx%2,idx//2
                x=margin+col*cw
                y=h-margin-(row+1)*ch
                pdf.setStrokeColor(colors.HexColor("#737373"))
                pdf.rect(x,y,cw,ch,fill=0,stroke=1)
                pdf.setFillColor(colors.HexColor("#232323"))
                pdf.setFont(font,9)
                pdf.drawString(x+10,y+ch-20,
                  "STRATEGY / "+str(start+j+1).zfill(4))
                pdf.setFont(font,7.8)
                pdf.drawString(x+10,y+ch-38,p["side_to_move"]+
                    " to move / "+p["source_game_id"])
                if reverse:
                    pdf.setFont(font,7.5)
                    pdf.drawString(x+10,y+ch-58,"Verified structural witness:")
                    witness=summarize_witness(p,maxchars=50)
                    pdf.drawString(x+10,y+ch-76,witness)
                    pdf.drawString(x+10,y+ch-98,
                        "Played: "+p["played_move_san"])
                    eng=p.get("search_evidence")
                    if eng:
                        first=eng["engine_candidates"][0]
                        second=eng["engine_candidates"][1]
                        pdf.drawString(x+10,y+ch-119,
                            "Engine A/B: "+first["first_san"]+
                            " / "+second["first_san"])
                        pdf.drawString(x+10,y+ch-138,
                            "Depth "+str(eng["depth_requested"])+
                            " (finite; not a proof)")
                    else:
                        pdf.drawString(x+10,y+ch-119,
                             "No engine plan certified")
                    pdf.setFont(font,7)
                    pdf.drawString(x+10,y+24,
                        "Expert strategic commentary pending.")
                else:
                    pdf.drawString(x+10,y+ch-54,p["theme"][:38])
                    size=min(185,cw-23,ch-105)
                    board_picture(pdf,p["fen"],x+10,y+ch-65-size,size,font)
                    pdf.setFont(font,7)
                    pdf.drawString(x+10,y+20,
                        "Feature / plan / alternative / defense?")
            pdf.showPage()
    pdf.save()

def print_all(grouped,out):
    base=Path(out)
    for book,records in enumerate(grouped):
        if not records:continue
        path=base/("book-"+str(book+1).zfill(2)+"-"+BOOKS[book][0])
        path.mkdir(exist_ok=True)
        title=BOOKS[book][1]
        to_pdf(records,path/"problems.pdf",title,solutions=False)
        to_pdf(records,path/"solutions.pdf",title,solutions=True)
        to_cards(records,path/"cards.pdf",title)
