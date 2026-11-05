"""Print-ready A4 chess exercises, answer books and duplex cut cards."""
from pathlib import Path
from xml.sax.saxutils import escape

import chess
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, KeepTogether, Flowable,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

SYMBOLS = dict(zip(
    "PNBRQKpnbrqk",
    ("\u2659","\u2658","\u2657","\u2656","\u2655","\u2654",
     "\u265f","\u265e","\u265d","\u265c","\u265b","\u265a")
))


def font_name():
    for filename in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/local/share/fonts/DejaVuSans.ttf",
    ):
        if Path(filename).exists():
            if "CodexFont" not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont("CodexFont",filename))
            return "CodexFont"
    return "Helvetica"


def board_picture(c, fen, x, y, extent, font):
    """White at bottom; a1 dark, h1 light."""
    board = chess.Board(fen)
    square = extent / 8
    for rank in range(8):
        for file in range(8):
            color = "#bd9069" if (file+rank)%2 == 0 else "#f3e6c9"
            c.setFillColor(HexColor(color))
            c.rect(x+file*square,y+rank*square,square,square,
                   fill=1,stroke=0)
            piece = board.piece_at(chess.square(file,rank))
            if piece:
                c.setFillColor(HexColor("#181818"))
                c.setFont(font,square*.82)
                c.drawCentredString(x+(file+.5)*square,
                                    y+(rank+.13)*square,
                                    SYMBOLS[piece.symbol()])
    # Coordinates sit in the corners; the board still fits its bounding box.
    c.setFont(font,max(5,square*.23))
    for file in range(8):
        c.setFillColor(HexColor("#faf7f0") if file%2==0
                       else HexColor("#242424"))
        c.drawRightString(x+(file+.91)*square,y+1.4,
                          "abcdefgh"[file])
    for rank in range(8):
        c.setFillColor(HexColor("#faf7f0") if rank%2==0
                       else HexColor("#242424"))
        c.drawString(x+1.4,y+(rank+.72)*square,str(rank+1))
    c.setStrokeColor(HexColor("#666666"))
    c.rect(x,y,extent,extent,stroke=1,fill=0)
    c.setFillColor(HexColor("#222222"))


class BoardFlowable(Flowable):
    def __init__(self, fen, width, font):
        super().__init__()
        self.fen, self.width, self.font = fen, width, font
        self.height = width + 8

    def draw(self):
        board_picture(self.canv,self.fen,0,8,self.width,self.font)


def printable_book(group, filename, title, solutions=False):
    font = font_name()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="CodexTitle",parent=styles["Title"],fontName=font,
        fontSize=19,leading=25,spaceAfter=15))
    styles.add(ParagraphStyle(
        name="CodexBody",parent=styles["BodyText"],fontName=font,
        fontSize=9,leading=13,spaceAfter=5))
    styles.add(ParagraphStyle(
        name="CodexSmall",parent=styles["Normal"],fontName=font,
        fontSize=7.8,leading=11,spaceAfter=5))
    doc = SimpleDocTemplate(
        str(filename),pagesize=A4,leftMargin=17*mm,rightMargin=17*mm,
        topMargin=18*mm,bottomMargin=17*mm,title=title,
        author="Chess Codex",invariant=1)
    story = [
      Paragraph(escape(title),styles["CodexTitle"]),
      Paragraph("Volume I / Encyclopedia of Chess Tactics — "+
                ("Solution Key" if solutions else "Problem Edition"),styles["CodexBody"]),
      Paragraph("Positions and answer sequences derived from the Lichess CC0 "
                "puzzle export. Legal reconstruction is verified separately "
                "from engine quality and human editorial review.",styles["CodexSmall"]),
      Spacer(1,10),
    ]
    for i,p in enumerate(group,1):
        title_line = ("Puzzle "+str(i).zfill(4)+" | "+p["id"]+
                      " | "+p["side_to_move"]+" to move | "+str(p["rating"]))
        elements=[Paragraph(escape(title_line),styles["CodexBody"])]
        if solutions:
            from build import describe
            elements.extend([
              Paragraph(escape("SAN: "+" ".join(p["solution_san"])),styles["CodexBody"]),
              Paragraph(escape(describe(p)),styles["CodexSmall"]),
              Paragraph(escape("Engine: "+p["verification"]["engine"]+
                        "; editorial: "+p["verification"]["editorial"]),
                        styles["CodexSmall"]),
              Spacer(1,8)])
        else:
            elements.extend([
              BoardFlowable(p["fen"],155,font),
              Paragraph("Candidate: __________________________  "
                        "Defense: __________________________",styles["CodexSmall"]),
              Spacer(1,9)])
        story.append(KeepTogether(elements))
    def page_footer(c, doc):
        c.saveState()
        c.setFont(font,8)
        c.drawString(17*mm,10*mm,"Chess Codex / Vol. I / "+title[:30])
        c.drawRightString(A4[0]-17*mm,10*mm,str(doc.page))
        c.restoreState()
    doc.build(story,onFirstPage=page_footer,onLaterPages=page_footer)


def printable_cards(group, filename, title):
    """A4: four A6 cards, alternating front/back sheets, duplex long-edge."""
    font = font_name()
    page_w,page_h=A4
    c = pdfcanvas.Canvas(str(filename),pagesize=A4,invariant=1)
    c.setTitle(title+" — Tactical Cards")
    margin=14
    card_w=(page_w-2*margin)/2
    card_h=(page_h-2*margin)/2
    for offset in range(0,len(group),4):
        batch=group[offset:offset+4]
        for reverse in (False,True):
            for k,p in enumerate(batch):
                # Horizontal mirroring aligns reverse with each front for
                # duplex long-edge printing; verify with a printer proof.
                spot=k^1 if reverse else k
                col,row=spot%2,spot//2
                x=margin+col*card_w
                y=page_h-margin-(row+1)*card_h
                c.setStrokeColor(HexColor("#777777"))
                c.rect(x,y,card_w,card_h,fill=0,stroke=1)
                c.setFillColor(HexColor("#222222"))
                c.setFont(font,10)
                c.drawString(x+12,y+card_h-20,
                    "CHESS CODEX  "+str(offset+k+1).zfill(4)+" / "+p["id"])
                if reverse:
                    c.setFont(font,9)
                    c.drawString(x+12,y+card_h-43,"ANSWER")
                    tokens = p["solution_san"]
                    for j in range(0,len(tokens),5):
                        c.drawString(x+12,y+card_h-64-16*(j//5),
                                     " ".join(tokens[j:j+5])[:50])
                    c.setFont(font,7.3)
                    c.drawString(x+12,y+23,"Full commentary: companion answer book.")
                else:
                    c.setFont(font,9)
                    c.drawString(x+12,y+card_h-42,
                        p["side_to_move"]+" to move | Rating "+str(p["rating"]))
                    size=min(card_w-24,card_h-100,193)
                    board_picture(c,p["fen"],x+12,y+card_h-58-size,size,font)
                    c.setFont(font,7.3)
                    c.drawString(x+12,y+24,"Find the forcing idea and best defense.")
            c.showPage()
    c.save()


def print_editions(groups, output):
    from build import BOOKS
    base=Path(output)
    for i,(slug,title,_) in enumerate(BOOKS):
        group=groups[i]
        if not group: continue
        folder=base/("book-"+str(i+1).zfill(2)+"-"+slug)
        printable_book(group,folder/"problems.pdf",title,solutions=False)
        printable_book(group,folder/"solutions.pdf",title,solutions=True)
        printable_cards(group,folder/"cards.pdf",title)
