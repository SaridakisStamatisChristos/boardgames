#!/usr/bin/env python3
"""Publish the ten original Chess Codex VI books and the mathematical omnibus.

All source and benchmark claims are explicit. Uses original Markdown, code and
locally recorded CI measurements. No fabricated page pinpoints or chess solution.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,Frame,PageBreak,PageTemplate,Paragraph,Spacer
)
from reportlab.platypus.tableofcontents import TableOfContents
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
STEM="Chess_Codex_Volume_VI_Mathematics_and_Algorithms_Draft"
INK=HexColor("#25201c")
ACCENT=HexColor("#604533")
MUTED=HexColor("#72675c")

def checksum(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()

def get_books():
    books=sorted((ROOT/"books").glob("[0-9][0-9]_*.md"))
    if len(books)!=10 or [p.name[:2] for p in books]!=[
        str(i).zfill(2) for i in range(1,11)]:
        raise RuntimeError("Exactly ten ordinal mathematics books required")
    for book in books:
        text=book.read_text(encoding="utf8")
        # Books vary in whether they call the final problems 'exercises',
        # 'research agenda', or 'proof obligations'. Validate substance and
        # structure instead of imposing an arbitrary heading title.
        if len(text)<6000 or text.count("## ")<5:
            raise RuntimeError("Substantive mathematical book missing "+book.name)
    return books

def get_sources():
    src=json.loads((ROOT/"research"/"SOURCES.json").read_text(encoding="utf8"))
    items=src["sources"]
    if len(items)!=14 or len({x["id"] for x in items})!=14:
        raise RuntimeError("The fourteen-source register is incomplete")
    for s in items:
        if not s["url"].startswith("https://") or (
            s["original_page_verified"] is not False):
            raise RuntimeError("Unsupported source URL or invented source-page status")
    return src

def checked_source_refs(books,sources):
    valid={s["id"] for s in sources["sources"]}
    used={}
    for book in books:
        refs=set(re.findall(r"M\d{2}",book.read_text(encoding="utf8")))
        if not refs.issubset(valid):
            raise RuntimeError("Unknown source ID in "+book.name)
        used[book.name]=sorted(refs)
    return used

def source_index(sources):
    text=["# Verified bibliography and qualification index","",
       "These records point to original publishers, official rules and developer "
       "documentation. Checking online metadata is not the same as complete "
       "page-by-page scholarly inspection. All precise original-text page "
       "claims remain outside this initial verification pass.",""]
    for s in sources["sources"]:
        text.extend([
           "## "+s["id"]+" - "+s["title"],"",
           "**Author/institution:** "+s["author"]+".",
           "**Type:** "+s["class_name"]+".",
           "**URL:** "+s["url"]+".",
           "**Documented scope:** "+s["scope"]+".",
           "**Evidence inspected:** "+s["status"]+".",
           "**Complete text examined:** NO. **Exact original page checked:** NO.",""
        ])
    return "\n".join(text).strip()+"\n"

def register_fonts():
    for name,path in (
      ("CodexSerif","/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"),
      ("CodexSerifBold","/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"),
      ("CodexSans","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ):
        if not Path(path).exists():
            raise RuntimeError("Missing needed system font; no file is distributed")
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name,path))
    pdfmetrics.registerFontFamily("CodexSerif",
        normal="CodexSerif",bold="CodexSerifBold")

def styles():
    return {
      "cover":ParagraphStyle("math-cover",fontName="CodexSerifBold",
         fontSize=23,leading=32,alignment=TA_CENTER,textColor=INK),
      "subtitle":ParagraphStyle("math-subtitle",fontName="CodexSerif",
         fontSize=12,leading=19,alignment=TA_CENTER,textColor=ACCENT),
      "status":ParagraphStyle("math-status",fontName="CodexSans",
         fontSize=8.4,leading=13,alignment=TA_CENTER,textColor=MUTED),
      "part":ParagraphStyle("math-part",fontName="CodexSerifBold",
         fontSize=16.4,leading=23,spaceBefore=18,spaceAfter=11,
         keepWithNext=True,textColor=ACCENT),
      "chapter":ParagraphStyle("math-chapter",fontName="CodexSerifBold",
         fontSize=12,leading=18,spaceBefore=15,spaceAfter=8,
         keepWithNext=True,textColor=INK),
      "section":ParagraphStyle("math-section",fontName="CodexSerifBold",
         fontSize=10.2,leading=15,spaceBefore=11,spaceAfter=6,
         keepWithNext=True,textColor=INK),
      "body":ParagraphStyle("math-body",fontName="CodexSerif",
         fontSize=9.2,leading=15,spaceAfter=9.4,textColor=INK,
         allowWidows=0,allowOrphans=0),
      "small":ParagraphStyle("math-small",fontName="CodexSans",
         fontSize=7.8,leading=11.4,spaceAfter=5,textColor=MUTED),
      "bullet":ParagraphStyle("math-bullet",fontName="CodexSerif",
         fontSize=8.9,leading=13.6,leftIndent=16,firstLineIndent=-9,
         spaceAfter=6,textColor=INK),
    }

def inlines(value):
    text=escape(value)
    text=re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",text)
    text=re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)",r"<i>\1</i>",text)
    return text

def parse_md(markdown,S,with_toc=False):
    out=[]
    words=[]
    def flush():
        if words:
            text=" ".join(words).strip()
            words.clear()
            if text:out.append(Paragraph(inlines(text),S["body"]))
    for line in markdown.splitlines():
        s=line.strip()
        if not s or s=="---":
            flush()
            continue
        if s.startswith("#"):
            flush()
            n=len(s)-len(s.lstrip("#"))
            heading=s[n:].strip()
            style=S["part"] if n==1 else S["chapter"] if n==2 else S["section"]
            para=Paragraph(inlines(heading),style)
            if with_toc and n in (1,2):
                para.toc_level=0 if n==1 else 1
            out.append(para)
        elif re.match(r"^(\d+\.\s|-\s)",s):
            flush()
            item=re.sub(r"^(\d+\.\s|-\s)","",s)
            out.append(Paragraph("•  "+inlines(item),S["bullet"]))
        elif s.startswith("|"):
            flush()
            cells=[c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r"[-: ]+",x or "-") for x in cells):continue
            out.append(Paragraph(inlines(" · ".join(cells)),S["small"]))
        else:words.append(s)
    flush()
    return out

class Book(BaseDocTemplate):
    def __init__(self,path,title):
        super().__init__(str(path),pagesize=A4,
            leftMargin=19*mm,rightMargin=19*mm,
            topMargin=18*mm,bottomMargin=17*mm,
            title="Chess Codex VI - "+title,
            author="Chess Codex",allowSplitting=1,invariant=1)
        fr=Frame(self.leftMargin,self.bottomMargin,self.width,self.height,
                 leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
        self.addPageTemplates(PageTemplate(id="main",frames=[fr],onPage=self.footer))
    def footer(self,canvas,doc):
        canvas.saveState()
        if doc.page>1:
            canvas.setStrokeColor(HexColor("#d0c9c1"))
            canvas.line(19*mm,14.6*mm,A4[0]-19*mm,14.6*mm)
            canvas.setFont("CodexSans",7.5)
            canvas.setFillColor(MUTED)
            canvas.drawString(19*mm,10.9*mm,"CHESS CODEX / VI / MATHEMATICS AND ALGORITHMS")
            canvas.drawRightString(A4[0]-19*mm,10.9*mm,str(doc.page))
        canvas.restoreState()
    def afterFlowable(self,flowable):
        if isinstance(flowable,Paragraph) and hasattr(flowable,"toc_level"):
            # Stable four-tuple-less TOC avoids cross-pass bookmark identity drift.
            self.notify("TOCEntry",(
                flowable.toc_level,flowable.getPlainText(),self.page))

def typeset(path,title,parts,S,edition_note):
    story=[
        Spacer(1,41*mm),
        Paragraph("THE MATHEMATICS<br/>AND ALGORITHMS<br/>OF CHESS",S["cover"]),
        Spacer(1,16),
        Paragraph("Chess Codex — Volume VI",S["subtitle"]),
        Spacer(1,16),
        Paragraph(inlines(title),S["subtitle"]),
        Spacer(1,22*mm),
        Paragraph("Original computational and mathematical textbook · 2026",S["status"]),
        Spacer(1,10),
        Paragraph(inlines(edition_note),S["status"]),
        PageBreak(),
        Paragraph("Contents",S["part"]),
    ]
    toc=TableOfContents()
    toc.levelStyles=[
       ParagraphStyle("math-toc1",fontName="CodexSerif",
           fontSize=9.6,leading=16,leftIndent=2,textColor=INK),
       ParagraphStyle("math-toc2",fontName="CodexSans",
           fontSize=7.7,leading=12,leftIndent=15,textColor=MUTED),
    ]
    story.extend([toc,PageBreak()])
    for i,(section,contents) in enumerate(parts):
        if i:story.append(PageBreak())
        story.extend(parse_md(contents,S,with_toc=True))
    Book(path,title).multiBuild(story,maxPasses=8)

def publish(out,evidence=None):
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    books=get_books()
    sources=get_sources()
    cited=checked_source_refs(books,sources)
    register_fonts()
    S=styles()
    code=out/"source_code"
    code.mkdir(exist_ok=True)
    for sub in ("algorithms","tests","benchmarks"):
        for path in sorted((ROOT/sub).glob("*.py")):
            target=code/sub
            target.mkdir(exist_ok=True)
            shutil.copy2(path,target/path.name)
    original=out/"original_manuscripts"
    original.mkdir(exist_ok=True)
    parts=[]
    for i,path in enumerate(books,1):
        shutil.copy2(path,original/path.name)
        text=path.read_text(encoding="utf8")
        parts.append((path.stem,text))
        typeset(out/("Chess_Codex_VI_Book_"+str(i).zfill(2)+".pdf"),
            path.stem[3:].replace("_"," ").title(),
            [(path.name,text)],S,
            "A bounded and testable research draft, not formal proof of the "
            "game-theoretic value of standard chess.")
    source_text=source_index(sources)
    (out/"BIBLIOGRAPHY.md").write_text(source_text,encoding="utf8")
    shutil.copy2(ROOT/"research"/"SOURCES.json",out/"SOURCE_REGISTRY.json")
    methods=(ROOT/"SOURCES_AND_METHOD.md").read_text(encoding="utf8")
    proof=(ROOT/"research"/"PROOFS_AND_LIMITS.md").read_text(encoding="utf8")
    (out/"SOURCES_AND_METHOD.md").write_text(methods,encoding="utf8")
    (out/"PROOFS_AND_LIMITS.md").write_text(proof,encoding="utf8")
    extras=[
      ("Proof and refutation ledger",proof),
      ("Research sources and mathematical model",methods),
      ("Fourteen annotated technical references",source_text),
    ]
    bench_stats=None
    if evidence:
        evidence=Path(evidence)
        if not (evidence/"BENCHMARK_RESULTS.json").is_file():
            raise RuntimeError("No actual CI benchmark results; refuse to fabricate timings")
        bench=json.loads((evidence/"BENCHMARK_RESULTS.json").read_text())
        for name in ("BENCHMARK_RESULTS.json","BENCHMARK_RESULTS.md",
                     "BENCHMARK_SHA256.txt","TEST_LOG.txt"):
            if (evidence/name).is_file():
                target=out/"reproducibility"
                target.mkdir(exist_ok=True)
                shutil.copy2(evidence/name,target/name)
        bench_md=(evidence/"BENCHMARK_RESULTS.md").read_text(encoding="utf8")
        extras.append(("Observed benchmarks and benchmark limits",bench_md))
        bench_stats={
            "python":bench["python"],
            "python_chess":bench["python_chess_version"],
            "cpu_model":bench["cpu_model"],
            "repetitions":bench["repetitions"],
            "warmups":bench["warmups"],
            "benchmark_samples":len(bench["results"]),
            "benchmark_git_sha":bench["github_sha"],
        }
    source_listing=["# Reproducible implementation directory","",
        "These are the exact audited source modules and test harnesses "
        "distributed in this archive. They implement a finite-depth chess "
        "reference, a finite DAG solver, a retrograde attractor and toy UCT. "
        "They are not a production-strength chess engine.",""]
    for path in sorted(code.rglob("*.py")):
        source_listing.append("- "+str(path.relative_to(out))+
                              " (SHA256 "+checksum(path)+")")
    listing="\n".join(source_listing)+"\n"
    (out/"SOFTWARE_INDEX.md").write_text(listing,encoding="utf8")
    extras.append(("Reproducible source-code inventory",listing))
    complete=[
      "# The Mathematics and Algorithms of Chess",
      "## Chess Codex VI — original ten-book research textbook",
      "",
      "Computationally tested draft, not a solution of chess, "
      "not formally machine-verified and not peer-reviewed.",
    ]
    for section,text in parts:
        complete.extend(["","---","",text])
    for section,text in extras:
        complete.extend(["","---","",text])
    combined="\n".join(complete).strip()+"\n"
    full=out/(STEM+".md")
    full.write_text(combined,encoding="utf8")
    typeset(out/(STEM+".pdf"),"Complete Ten-Book Mathematical Textbook",
            parts+extras,S,
            "Proofs and counterexamples are distinguished from sampled "
            "tests and observed performance; complete peer review pending.")
    pdf_files=sorted(out.glob("*.pdf"))
    pdfs=[]
    for path in pdf_files:
        document=PdfReader(str(path))
        if len(document.pages)<3:
            raise RuntimeError("Empty or incomplete PDF "+path.name)
        for idx in (0,len(document.pages)//2,len(document.pages)-1):
            if not (document.pages[idx].extract_text() or "").strip():
                raise RuntimeError("Blank extractable PDF page "+path.name)
        pdfs.append({"name":path.name,"pages":len(document.pages),
                     "bytes":path.stat().st_size,"sha256":checksum(path)})
    qa={
       "date":"2026-11-05",
       "status":"executed mathematical textbook draft, not an independently peer-reviewed edition",
       "books":len(books),
       "source_registry_count":len(sources["sources"]),
       "manuscript_word_counts":{
           p.name:len(re.findall(r"\b[\w'-]+\b",p.read_text(encoding="utf8")))
           for p in books},
       "complete_markdown_word_count":len(re.findall(r"\b[\w'-]+\b",combined)),
       "book_source_ids":cited,
       "tested_code_files":len(list(code.rglob("*.py"))),
       "pdfs":pdfs,
       "benchmarks":bench_stats,
       "benchmark_observed":bench_stats is not None,
       "human_specialist_reviewed":False,
       "machine_formal_proof_certified":False,
       "chess_solved":False,
       "publication_ready":False,
    }
    (out/"QA_MANIFEST.json").write_text(
        json.dumps(qa,indent=2,sort_keys=True,ensure_ascii=False)+"\n",
        encoding="utf8")
    checks=[]
    for path in sorted(out.rglob("*")):
        if path.is_file() and path.name!="SHA256SUMS":
            checks.append(checksum(path)+"  "+str(path.relative_to(out)))
    (out/"SHA256SUMS").write_text("\n".join(checks)+"\n",encoding="utf8")
    report={
       "status":"BUILT",
       "books":len(books),
       "pdf_count":len(pdfs),
       "omnibus_pages":next(x["pages"] for x in pdfs if x["name"]==STEM+".pdf"),
       "manuscript_words":qa["complete_markdown_word_count"],
       "benchmark_evidence_included":qa["benchmark_observed"],
       "publication_ready":False,
    }
    print(json.dumps(report,sort_keys=True,indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",default="games/chess/build/mathematics-full")
    p.add_argument("--evidence",default=None)
    a=p.parse_args()
    publish(a.out,a.evidence)
