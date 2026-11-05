#!/usr/bin/env python3
"""Reproducible, rights-conscious ten-book publisher for Chess Codex V.

The product is a historical research draft; it does NOT claim an independent
page-level edition audit, copied archival images, or expert game annotations.
"""
import argparse
import hashlib
import html
import json
import re
import shutil
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate,PageTemplate,Frame,Paragraph,PageBreak,Spacer
from reportlab.platypus.tableofcontents import TableOfContents

ROOT=Path(__file__).resolve().parents[1]
OUTPUT_STEM="Chess_Codex_Volume_V_The_Evolution_of_Chess_Thought_Draft"
INK=HexColor("#24201c")
ACCENT=HexColor("#624733")
MUTED=HexColor("#6b665f")

def hash_file(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

def prepare():
    books=sorted((ROOT/"books").glob("[0-9][0-9]_*.md"))
    if len(books)!=10 or [p.name[:2] for p in books]!=[
        str(i).zfill(2) for i in range(1,11)]:
        raise RuntimeError("Ten separate numbered original history books required")
    source=json.loads((ROOT/"research"/"SOURCES.json").read_text(encoding="utf8"))
    claims=json.loads((ROOT/"research"/"CLAIMS.json").read_text(encoding="utf8"))
    ids=[s["id"] for s in source["sources"]]
    if len(ids)!=25 or len(set(ids))!=25:
        raise RuntimeError("25 independent source IDs required")
    assert len(claims["claims"])==32
    assert len(set(c["id"] for c in claims["claims"]))==32
    if not any(c["verification_status"]=="CONFLICT_OPEN" for c in claims["claims"]):
        raise RuntimeError("Disagreement between historical sources was erased")
    for c in claims["claims"]:
        if not c["source_ids"] or not set(c["source_ids"]).issubset(ids):
            raise RuntimeError("Unknown claim source "+c["id"])
        if c["pinpoint_verified"] is not False:
            raise RuntimeError("Unverified primary page cannot claim full verification")
    for s in source["sources"]:
        if not s["url"].startswith("https://") or (
           s["edition_page_verified"] is not False or
           s["full_original_text_read"] is not False):
            raise RuntimeError("Source catalogue status was elevated without proof")
    for book in books:
        text=book.read_text(encoding="utf8")
        refs=set(re.findall(r"\bH\d{2}\b",text))
        if len(text)<6500 or len(refs)<2 or not refs.issubset(ids):
            raise RuntimeError("Missing substantive original manuscript or source: "+book.name)
    return books,source,claims

def register_font():
    names=(
       ("CodexSerif","/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"),
       ("CodexBold","/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"),
       ("CodexSans","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    )
    for name,path in names:
        if not Path(path).is_file():raise RuntimeError("Required rendering font unavailable")
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name,path))
    pdfmetrics.registerFontFamily("CodexSerif",normal="CodexSerif",bold="CodexBold")

def styles():
    return {
     "cover":ParagraphStyle("cov",fontName="CodexBold",fontSize=23,leading=32,
              alignment=TA_CENTER,textColor=INK),
     "subtitle":ParagraphStyle("sub",fontName="CodexSerif",fontSize=12.5,
              leading=20,alignment=TA_CENTER,textColor=ACCENT),
     "small":ParagraphStyle("sml",fontName="CodexSans",fontSize=8.1,
              leading=12,spaceAfter=7,textColor=MUTED),
     "center":ParagraphStyle("cen",fontName="CodexSans",fontSize=8.7,
              leading=14,alignment=TA_CENTER,textColor=MUTED),
     "part":ParagraphStyle("pt",fontName="CodexBold",fontSize=17,leading=24,
              spaceBefore=20,spaceAfter=13,keepWithNext=True,textColor=ACCENT),
     "chapter":ParagraphStyle("ch",fontName="CodexBold",fontSize=13,leading=20,
              spaceBefore=16,spaceAfter=10,keepWithNext=True,textColor=INK),
     "section":ParagraphStyle("sec",fontName="CodexBold",fontSize=10.6,leading=17,
              spaceBefore=12,spaceAfter=8,keepWithNext=True,textColor=INK),
     "body":ParagraphStyle("body",fontName="CodexSerif",fontSize=9.45,
              leading=15.1,spaceAfter=10,textColor=INK,
              allowWidows=0,allowOrphans=0),
     "bullet":ParagraphStyle("bull",fontName="CodexSerif",fontSize=9.3,
              leading=14.5,leftIndent=16,firstLineIndent=-9,
              spaceAfter=7,textColor=INK),
    }

def markup(text):
    t=escape(text)
    t=re.sub(r"\*\*(.*?)\*\*",r"<b>\1</b>",t)
    t=re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)",r"<i>\1</i>",t)
    return t

class Document(BaseDocTemplate):
    def __init__(self,path,label):
        super().__init__(str(path),pagesize=A4,
            leftMargin=19*mm,rightMargin=19*mm,
            topMargin=19*mm,bottomMargin=18*mm,
            title="Chess Codex V - "+label,
            author="Chess Codex",allowSplitting=1,invariant=1)
        self.seq_no=0
        f=Frame(self.leftMargin,self.bottomMargin,self.width,self.height,
                leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
        self.addPageTemplates(PageTemplate(id="p",frames=[f],onPage=self.footer))
    def footer(self,canv,doc):
        canv.saveState()
        if doc.page>1:
            canv.setStrokeColor(HexColor("#d8d0c7"))
            canv.line(19*mm,15.5*mm,A4[0]-19*mm,15.5*mm)
            canv.setFillColor(MUTED)
            canv.setFont("CodexSans",7.4)
            canv.drawString(19*mm,11.5*mm,"CHESS CODEX   /   V   /   INTELLECTUAL HISTORY")
            canv.drawRightString(A4[0]-19*mm,11.5*mm,str(doc.page))
        canv.restoreState()
    def afterFlowable(self,p):
        if isinstance(p,Paragraph) and hasattr(p,"toc_level"):
            # Stable TOC identity across ReportLab's multipass layout.
            # A pass-accumulating bookmark counter would prevent convergence.
            self.notify("TOCEntry",(p.toc_level,p.getPlainText(),self.page))

def parse_md(text,S,toc=False):
    out=[]
    buf=[]
    def flush():
        if buf:
            para=" ".join(buf).strip()
            buf.clear()
            if para:out.append(Paragraph(markup(para),S["body"]))
    for line in text.splitlines():
        item=line.strip()
        if not item or item=="---":
            flush()
            continue
        if item.startswith("#"):
            flush()
            n=len(item)-len(item.lstrip("#"))
            heading=item[n:].strip()
            st=S["part"] if n==1 else S["chapter"] if n==2 else S["section"]
            para=Paragraph(markup(heading),st)
            if toc and n in (1,2,3):
                para.toc_level=0 if n==1 else 1
            out.append(para)
        elif re.match(r"^(\d+\.\s|-\s)",item):
            flush()
            out.append(Paragraph("•  "+markup(re.sub(r"^(\d+\.\s|-\s)","",item)),S["bullet"]))
        elif item.startswith("|"):
            flush()
            cells=[x.strip() for x in item.strip("|").split("|")]
            if all(re.fullmatch(r"[-: ]+",x or "-") for x in cells):
                continue
            out.append(Paragraph(markup(" · ".join(cells)),S["small"]))
        else:buf.append(item)
    flush()
    return out

def make_source_index(sources):
    t=["# Twenty-five source records",
       "","**Every status is a catalogue or institutional-report check, not a full primary-edition reading.**",""]
    for s in sources["sources"]:
        t.extend(["## "+s["id"]+" — "+s["title"],"",
            s["institution"]+" | "+s["source_type"],
            "",
            "Web address: "+s["url"],"",
            "Scope: "+s["scope"],"",
            "Verified: "+s["verification"],"",
            "Primary original page pinpoint: NOT VERIFIED.",""])
    return "\n".join(t)+"\n"

def make_claim_index(claims):
    t=["# Thirty-two dated claim investigations",""]
    for c in claims["claims"]:
        t.extend(["## "+c["id"]+" — "+c["claim"],"",
            "Source record IDs: "+", ".join(c["source_ids"]), "",
            "Status: "+c["verification_status"]+"; exact primary pinpoint NOT checked.","",
            "Qualification: "+c["limitation"],""])
    return "\n".join(t)+"\n"

def book_pdf(path,subtitle,parts,sources,S):
    intro=[
        Spacer(1,43*mm),
        Paragraph("THE EVOLUTION<br/>OF CHESS THOUGHT",S["cover"]),
        Spacer(1,16),
        Paragraph("Chess Codex · Volume V",S["subtitle"]),
        Spacer(1,12),
        Paragraph(markup(subtitle),S["subtitle"]),
        Spacer(1,22*mm),
        Paragraph("Original historical research draft · November 2026",S["center"]),
        Spacer(1,9),
        Paragraph("Edition/source metadata has been checked. "
          "Original historical page pinpoints, independent full archival audits "
          "and specialist publication approval remain pending.",S["center"]),
        PageBreak(),
    ]
    intro.append(Paragraph("Contents",S["part"]))
    toc=TableOfContents()
    toc.levelStyles=[
       ParagraphStyle("toc0",fontName="CodexSerif",fontSize=9.3,
           leading=15,leftIndent=3,spaceBefore=3,textColor=INK),
       ParagraphStyle("toc1",fontName="CodexSans",fontSize=7.5,
           leading=11.5,leftIndent=16,textColor=MUTED)]
    intro.extend([toc,PageBreak()])
    for i,(name,text) in enumerate(parts):
        if i:intro.append(PageBreak())
        intro.extend(parse_md(text,S,toc=True))
    if sources:
        intro.append(PageBreak())
        intro.extend(parse_md(sources,S,toc=False))
    Document(path,subtitle).multiBuild(intro,maxPasses=8)

def publish(out):
    books,source,claims=prepare()
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    register_font()
    S=styles()
    source_txt=make_source_index(source)
    claim_txt=make_claim_index(claims)
    (out/"SOURCE_INDEX.md").write_text(source_txt,encoding="utf8")
    (out/"CLAIM_INDEX.md").write_text(claim_txt,encoding="utf8")
    shutil.copy2(ROOT/"research"/"SOURCES.json",out/"SOURCE_REGISTRY.json")
    shutil.copy2(ROOT/"research"/"CLAIMS.json",out/"CLAIM_REGISTRY.json")
    for orig,new in (
       ("research/TIMELINE.md","HISTORICAL_TIMELINE.md"),
       ("research/CLAIM_LEDGER.md","CRITICAL_CLAIM_AUDIT.md"),
       ("SOURCES_AND_METHOD.md","SOURCES_AND_METHOD.md")):
        shutil.copy2(ROOT/orig,out/new)
    original=out/"original_manuscripts"
    original.mkdir(exist_ok=True)
    ordered=[]
    for i,book in enumerate(books,1):
        shutil.copy2(book,original/book.name)
        t=book.read_text(encoding="utf8")
        ordered.append((book.stem,t))
        book_pdf(out/("Chess_Codex_V_Book_"+str(i).zfill(2)+".pdf"),
            book.stem[3:].replace("_"," ").title(),
            [(book.stem,t)],source_txt,S)
    extras=[
        ("Chronological research register",(ROOT/"research"/"TIMELINE.md").read_text(encoding="utf8")),
        ("Source discrepancies and verified limits",(ROOT/"research"/"CLAIM_LEDGER.md").read_text(encoding="utf8")),
        ("Claim index",claim_txt),
        ("Sources and bibliography",source_txt),
        ("Method and attribution",(ROOT/"SOURCES_AND_METHOD.md").read_text(encoding="utf8")),
    ]
    book_pdf(out/(OUTPUT_STEM+".pdf"),"The Complete Ten-Book Historical Anthology",
             ordered+extras,None,S)
    all_md=[
        "# THE EVOLUTION OF CHESS THOUGHT",
        "## Chess Codex V · Ten-book intellectual history",
        "*Original research draft; not final peer-reviewed scholarly edition.*",
    ]
    for name,text in ordered:
        all_md.extend(["", "---", "", text])
    for name,text in extras:
        all_md.extend(["", "---", "", text])
    combined="\n".join(all_md).strip()+"\n"
    (out/(OUTPUT_STEM+".md")).write_text(combined,encoding="utf8")
    from pypdf import PdfReader
    pdf_files=sorted(out.glob("*.pdf"))
    pdf_stats=[]
    for file in pdf_files:
        reader=PdfReader(str(file))
        if len(reader.pages)<2:
            raise RuntimeError("PDF appears empty: "+file.name)
        selected={0,len(reader.pages)//2,len(reader.pages)-1}
        for page in selected:
            if not (reader.pages[page].extract_text() or "").strip():
                raise RuntimeError("PDF has blank selected pages: "+file.name)
        pdf_stats.append({"name":file.name,"pages":len(reader.pages),
                          "bytes":file.stat().st_size,"sha256":hash_file(file)})
    stats={
       "release_type":"source-critical historical research draft",
       "books":len(books),
       "source_records":len(source["sources"]),
       "claims":len(claims["claims"]),
       "claim_pinpoints_verified":sum(c["pinpoint_verified"] for c in claims["claims"]),
       "unresolved_conflicts":sum(c["verification_status"]=="CONFLICT_OPEN"
                                  for c in claims["claims"]),
       "book_word_counts":{
           p.name:len(re.findall(r"\b[\w'-]+\b",p.read_text(encoding="utf8")))
           for p in books},
       "complete_markdown_words":len(re.findall(r"\b[\w'-]+\b",combined)),
       "pdf_files":pdf_stats,
       "copyrighted_archival_images_reproduced":0,
       "verified_historical_game_scores":0,
       "scholarly_page_level_audit_complete":False,
       "publication_ready":False,
    }
    (out/"QA_MANIFEST.json").write_text(
        json.dumps(stats,indent=2,ensure_ascii=False,sort_keys=True)+"\n",
        encoding="utf8")
    checks=[]
    for file in sorted(out.rglob("*")):
        if file.is_file() and file.name!="SHA256SUMS":
            checks.append(hash_file(file)+"  "+str(file.relative_to(out)))
    (out/"SHA256SUMS").write_text("\n".join(checks)+"\n",encoding="utf8")
    print(json.dumps({"books":len(books),"sources":stats["source_records"],
        "claims":stats["claims"],"manuscript_words":stats["complete_markdown_words"],
        "pdfs":len(pdf_stats),"omnibus_pages":pdf_stats[-1]["pages"]
        if pdf_stats[-1]["name"]==OUTPUT_STEM+".pdf" else
        next(x["pages"] for x in pdf_stats if x["name"]==OUTPUT_STEM+".pdf"),
        "publication_ready":False},indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",default="games/chess/build/history-full")
    publish(p.parse_args().out)
