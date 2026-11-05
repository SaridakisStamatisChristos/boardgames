#!/usr/bin/env python3
"""Reproducibly typeset Volume IV's original monograph from Git-tracked Markdown.

Publication is a computational draft; the output does not claim expert
position-specific annotations or finalized publisher rights.
"""
from pathlib import Path
import html
import re
from reportlab.platypus import BaseDocTemplate,PageTemplate,Frame,Paragraph,Spacer,PageBreak
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/"editions"/"volume-04"
OUT.mkdir(parents=True,exist_ok=True)
PDF=OUT/"Chess_Codex_Volume_IV_Theory_and_Editorial_Guide_Draft.pdf"
MARKDOWN=OUT/"Chess_Codex_Volume_IV_Theory_and_Editorial_Guide_Draft.md"
paths=[
 ROOT/"editorial"/"THEORY_OF_STRATEGY.md",
 ROOT/"BOOK_EDITORIAL_NOTES.md",
 ROOT/"SOURCES_AND_METHOD.md",
]
sections=[f.read_text(encoding="utf-8") for f in paths]
MARKDOWN.write_text("\n\n---\n\n".join(sections)+"\n",encoding="utf-8")

for name,path in (
 ("CodexSerif","/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"),
 ("CodexSerifBold","/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"),
 ("CodexSans","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
):
    pdfmetrics.registerFont(TTFont(name,path))
pdfmetrics.registerFontFamily("CodexSerif",
    normal="CodexSerif",bold="CodexSerifBold")
ink=HexColor("#25201c")
accent=HexColor("#6e4635")
muted=HexColor("#625e5a")
styles={
 "cover":ParagraphStyle("cover",fontName="CodexSerifBold",
            fontSize=26,leading=34,alignment=TA_CENTER,textColor=ink),
 "subtitle":ParagraphStyle("subtitle",fontName="CodexSerif",
            fontSize=14,leading=22,alignment=TA_CENTER,textColor=accent),
 "status":ParagraphStyle("status",fontName="CodexSans",
            fontSize=10.5,leading=17,alignment=TA_CENTER,textColor=muted),
 "part":ParagraphStyle("part",fontName="CodexSerifBold",fontSize=18,
            leading=25,textColor=accent,spaceBefore=22,spaceAfter=13,keepWithNext=True),
 "chapter":ParagraphStyle("chapter",fontName="CodexSerifBold",fontSize=14.2,
            leading=20,textColor=ink,spaceBefore=19,spaceAfter=9,keepWithNext=True),
 "section":ParagraphStyle("section",fontName="CodexSerifBold",fontSize=11.6,
            leading=16,textColor=ink,spaceBefore=14,spaceAfter=7,keepWithNext=True),
 "body":ParagraphStyle("body",fontName="CodexSerif",fontSize=10,leading=16,
            textColor=ink,spaceAfter=10,allowWidows=0,allowOrphans=0),
 "small":ParagraphStyle("small",fontName="CodexSans",
            fontSize=8.4,leading=12,textColor=muted,spaceAfter=8),
 "bullet":ParagraphStyle("bullet",fontName="CodexSerif",fontSize=9.7,
            leading=15,textColor=ink,leftIndent=16,firstLineIndent=-10,spaceAfter=6),
}

class Book(BaseDocTemplate):
    def __init__(self,filename):
        super().__init__(filename,pagesize=A4,leftMargin=19*mm,
            rightMargin=19*mm,topMargin=19*mm,bottomMargin=18*mm,
            title="Chess Codex IV — The Encyclopedia of Chess Strategy",
            author="Chess Codex",allowSplitting=1)
        frame=Frame(self.leftMargin,self.bottomMargin,self.width,self.height,
            leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
        self.addPageTemplates(PageTemplate(id="book",frames=[frame],onPage=self.footer))
    def footer(self,c,doc):
        c.saveState()
        if doc.page>1:
            c.setStrokeColor(HexColor("#cac5bb"))
            c.line(19*mm,15.5*mm,A4[0]-19*mm,15.5*mm)
            c.setFont("CodexSans",8)
            c.setFillColor(muted)
            c.drawString(19*mm,11.5*mm,"CHESS CODEX / IV / STRATEGY")
            c.drawRightString(A4[0]-19*mm,11.5*mm,str(doc.page))
        c.restoreState()
    def afterFlowable(self,flowable):
        if isinstance(flowable,Paragraph) and getattr(flowable,"toc_level",None) is not None:
            self.notify("TOCEntry",
                (flowable.toc_level,flowable.getPlainText(),self.page))

def mark(s):
    s=html.escape(s,quote=False)
    s=re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",s)
    s=re.sub(r"\*(.+?)\*",r"<i>\1</i>",s)
    return s

story=[
 Spacer(1,47*mm),
 Paragraph("THE ENCYCLOPEDIA<br/>OF CHESS STRATEGY",styles["cover"]),
 Spacer(1,16),
 Paragraph("Chess Codex — Volume IV<br/>Pawn Structure · Plans · Prophylaxis · Counterplans · Evidence",styles["subtitle"]),
 Spacer(1,24*mm),
 Paragraph("Original instructional monograph and ten-book editorial guide",styles["status"]),
 Spacer(1,10),
 Paragraph("Working critical-edition draft · 5 November 2026",styles["status"]),
 Spacer(1,13*mm),
 Paragraph("The computational companion is designed for 10,000 real-game strategic studies, each with verified geometry. No geometric feature proves the recommended plan. Specialist position-by-position review remains outstanding.",styles["status"]),
 PageBreak(),Paragraph("Contents",styles["part"])
]
toc=TableOfContents()
toc.levelStyles=[
 ParagraphStyle("toc1",fontName="CodexSerif",fontSize=10,leading=16,
                leftIndent=4,spaceBefore=5,textColor=ink),
 ParagraphStyle("toc2",fontName="CodexSerif",fontSize=9.4,leading=14,
                leftIndent=19,textColor=muted),
]
story.extend([toc,PageBreak()])
for index,section in enumerate(sections):
    if index>0:story.append(PageBreak())
    if index==1:
        entry=Paragraph("Appendix A — Ten Strategy-Book Guides",styles["part"])
        entry.toc_level=0
        story.append(entry)
    if index==2:
        entry=Paragraph("Appendix B — Sources and Evidence",styles["part"])
        entry.toc_level=0
        story.append(entry)
    paragraph=[]
    def flush():
        if paragraph:
            text=" ".join(paragraph).strip()
            paragraph.clear()
            if text:story.append(Paragraph(mark(text),styles["body"]))
    for line in section.splitlines():
        value=line.strip()
        if not value or value.startswith("---"):
            flush()
            continue
        if value.startswith("#"):
            flush()
            level=len(value)-len(value.lstrip("#"))
            title=value[level:].strip()
            if index==0 and level<=2 and (
                    title.startswith("The Encyclopedia") or
                    title.startswith("Volume IV")):
                continue
            style=styles["chapter"] if level==3 else (
                styles["part"] if level<=2 else styles["section"])
            heading=Paragraph(mark(title),style)
            if (index==0 and level==3) or (index>0 and level<=2):
                heading.toc_level=1 if index>0 else 0
            story.append(heading)
        elif value.startswith("- ") or re.match(r"^\d+\.\s",value):
            flush()
            text=re.sub(r"^\d+\.\s|^-\s","",value)
            story.append(Paragraph("•  "+mark(text),styles["bullet"]))
        elif value.startswith("|"):
            flush()
            story.append(Paragraph(mark(value),styles["small"]))
        else:
            paragraph.append(value)
    flush()
Book(str(PDF)).multiBuild(story,maxPasses=8)
print("Monograph created:",PDF,PDF.stat().st_size,"bytes")
