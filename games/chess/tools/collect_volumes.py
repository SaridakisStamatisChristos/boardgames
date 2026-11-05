#!/usr/bin/env python3
"""Six-volume Chess Codex: one complete navigable PDF and Markdown per volume.

Volume I-IV: combine TEN original problems PDFs, TEN exact companion
solution PDFs, and source-specific original theory into ONE full reading book.
Do not silently add the printable cards or replace any source question.
Volume V-VI: keep their already compiled originals, renaming consistently.

All source archive hashes, per-study counts, PDF page conservation, and
volume-level claims are checked and preserved in machine-readable manifests.
"""
from __future__ import annotations
import argparse
import hashlib
import html
import io
import json
import re
import shutil
import zipfile
from collections import Counter
from pathlib import Path

from pypdf import PdfReader,PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak
from reportlab.pdfgen import canvas

ROOT=Path(__file__).resolve().parents[1]
ED=ROOT/"editions"
NAME={
    1:"The Encyclopedia of Chess Tactics",
    2:"The Encyclopedia of Chess Endgames",
    3:"The Encyclopedia of Chess Openings",
    4:"The Encyclopedia of Chess Strategy",
    5:"The Evolution of Chess Thought",
    6:"The Mathematics and Algorithms of Chess",
}
ROMAN={1:"I",2:"II",3:"III",4:"IV",5:"V",6:"VI"}
ARCHIVE={
    1:"Chess_Codex_Volume_I_10000_Legal_Draft.zip",
    2:"Chess_Codex_Volume_II_Endgames_Tablebase_Draft.zip",
    3:"Chess_Codex_Volume_III_10000_Named_Routes_Draft.zip",
    4:"Chess_Codex_Volume_IV_10000_Strategy_Draft.zip",
}
OMNIBUS={
    5:"Chess_Codex_Volume_V_The_Evolution_of_Chess_Thought_Draft",
    6:"Chess_Codex_Volume_VI_Mathematics_and_Algorithms_Draft",
}
THEORY={
    1:["editorial/THEORY_OF_TACTICS.md",
       "volume-01/SOURCES_AND_RIGHTS.md","volume-01/README.md"],
    2:["volume-02/editorial/THEORY_OF_ENDGAMES.md",
       "volume-02/BOOK_EDITORIAL_NOTES.md",
       "volume-02/SOURCES.md"],
}
THEORY_PDF={
    3:"Chess_Codex_Volume_III_Theory_and_Editorial_Guide_Draft.pdf",
    4:"Chess_Codex_Volume_IV_Theory_and_Editorial_Guide_Draft.pdf",
}
THEORY_MD={
    3:"Chess_Codex_Volume_III_Theory_and_Editorial_Guide_Draft.md",
    4:"Chess_Codex_Volume_IV_Theory_and_Editorial_Guide_Draft.md",
}
STATUS={
    1:"Lichess CC0 source-backed tactical puzzle corpus; 10,000 legal study records. Selected finite engine checks, not human expert approval.",
    2:"10,000 exact Syzygy-sourced endgame study records, WDL and DTZ subject to documented rule conventions. No human editorial approval.",
    3:"10,000 opening route-context records from a pinned CC0 source; historical route moves are not certified engine-best moves.",
    4:"10,000 distinct real-game geometric-strategy observations; structural witnesses do not establish an objectively best plan.",
    5:"Source-conscious original intellectual history, not 10,000 artificial historical puzzle claims; exact edition-page citations remain open.",
    6:"Original bounded mathematical textbook and tested toy/reference programs; no full game proof, SOTA chess engine, or formal machine certification.",
}

def sha_file(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()

def sha_bytes(content):
    return hashlib.sha256(content).hexdigest()

def read_book_status(n):
    path=ED/("volume-%02d"%n)/"qa_manifest.json"
    if not path.exists():raise RuntimeError("Missing source-volume QA manifest "+str(path))
    value=json.loads(path.read_text(encoding="utf8"))
    if value.get("publication_ready") is not False:
        raise RuntimeError("Unexpected source publication gate: "+str(path))
    return value

def check_original_hashes(n,archive_path,z):
    original_manifest=ED/("volume-%02d"%n)/"CONTENT_SHA256SUMS.txt"
    if not original_manifest.exists():
        raise RuntimeError("Source SHA-256 manifest missing")
    expected={}
    for line in original_manifest.read_text(encoding="utf8").splitlines():
        if not line.strip():continue
        digest,separator,key=line.partition("  ")
        if not separator or len(digest)!=64 or key in expected:
            raise RuntimeError("Malformed original manifest line: "+line)
        expected[key]=digest
    files={info.filename for info in z.infolist() if not info.is_dir()}
    if not set(expected).issubset(files):
        raise RuntimeError("Source archive missing digest-listed entries: "+
            repr(sorted(set(expected)-files)[:7]))
    for key,digest in expected.items():
        if sha_bytes(z.read(key))!=digest:
            raise RuntimeError("Original source member checksum mismatch: "+key)
    if z.testzip() is not None:
        raise RuntimeError("Corrupted ZIP member in original archive")
    # The archived ZIP itself has an external preservation checksum.
    checksums=(
        ["Chess_Codex_Volume_I_10000_Legal_Draft.zip.sha256"]
        if n==1 else ["ARCHIVE_SHA256SUMS.txt"]
    )
    for fn in checksums:
        text=(ED/("volume-%02d"%n)/fn).read_text()
        published=text.split()[0]
        actual=sha_file(archive_path)
        if published!=actual:
            raise RuntimeError("Original ZIP is not the source committed release")
    return len(expected)

def int_records(archive,name):
    with archive.open(name) as f:
        return sum(bool(line.strip()) for line in f)

def get_study_directories(z):
    pdfnames=[x for x in z.namelist()
              if re.fullmatch(r"book-[0-9]{2}-[^/]+/problems\.pdf",x)]
    folders=sorted(x.rsplit("/",1)[0] for x in pdfnames)
    if len(folders)!=10:
        raise RuntimeError("Expected ten problem books, got "+str(len(folders)))
    expected=["%02d"%i for i in range(1,11)]
    numbers=[f[len("book-"):len("book-")+2] for f in folders]
    if numbers!=expected:
        raise RuntimeError("Problem book ordinals unexpected")
    for folder in folders:
        for suffix in ("/problems.pdf","/solutions.pdf",
                       "/problems.md","/solutions.md"):
            if folder+suffix not in z.namelist():
                raise RuntimeError("Missing original book component "+folder+suffix)
    return folders

def format_title(folder):
    label=folder.split("-",2)[2].replace("-"," ")
    return label.title()

def load_fonts():
    fonts={
        "CodexSerif":"/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "CodexBold":"/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "CodexSans":"/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    }
    for name,path in fonts.items():
        if not Path(path).is_file():
            raise RuntimeError("Fonts needed for reproducible editable edition")
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name,path))

def md_to_pdf(text,book_title):
    load_fonts()
    buffer=io.BytesIO()
    body=ParagraphStyle("Body",fontName="CodexSerif",fontSize=9.6,
                        leading=15.4,spaceAfter=9,allowWidows=0,allowOrphans=0)
    top=ParagraphStyle("Part",fontName="CodexBold",fontSize=15.4,
                       leading=23,spaceBefore=16,spaceAfter=10,keepWithNext=True)
    sub=ParagraphStyle("Section",fontName="CodexBold",fontSize=11,
                       leading=17,spaceBefore=12,spaceAfter=7,keepWithNext=True)
    small=ParagraphStyle("Note",fontName="CodexSans",fontSize=8.5,
                         leading=13.5,spaceAfter=7)
    story=[]
    para=[]
    def flush():
        if para:
            s=" ".join(para).strip()
            para.clear()
            if s:story.append(Paragraph(html.escape(s),body))
    for line in text.splitlines():
        item=line.strip()
        if not item or item=="---":
            flush()
            continue
        if item.startswith("#"):
            flush()
            n=len(item)-len(item.lstrip("#"))
            style=top if n<=2 else sub
            story.append(Paragraph(html.escape(item[n:].strip()),style))
        elif item.startswith("|"):
            flush()
            story.append(Paragraph(html.escape(item.replace("|","  ·  ")),small))
        elif item.startswith("- ") or re.match(r"^\d+\.\s",item):
            flush()
            story.append(Paragraph("•  "+html.escape(
                re.sub(r"^(-\s|\d+\.\s)","",item)),body))
        else:
            para.append(item)
    flush()
    doc=SimpleDocTemplate(buffer,pagesize=A4,
                          leftMargin=20*mm,rightMargin=20*mm,
                          topMargin=19*mm,bottomMargin=17*mm,
                          title=book_title,author="Chess Codex",
                          pageCompression=1,invariant=1)
    doc.build(story)
    return buffer.getvalue()

def theme_styles(c):
    c.setFillColor(HexColor("#241f1d"))
    c.setStrokeColor(HexColor("#c2b8aa"))

def make_front(n,segments,original_archive_sha,expected_total):
    load_fonts()
    buff=io.BytesIO()
    c=canvas.Canvas(buff,pagesize=A4,pageCompression=1,invariant=1)
    c.setTitle("Chess Codex "+ROMAN[n]+" — Collected one-book edition")
    width,height=A4
    theme_styles(c)
    c.setFont("CodexSans",10)
    c.drawCentredString(width/2,height-45*mm,"THE CHESS CODEX")
    c.setFont("CodexBold",29)
    c.drawCentredString(width/2,height-68*mm,"VOLUME "+ROMAN[n])
    text=c.beginText()
    text.setTextOrigin(28*mm,height-88*mm)
    text.setLeading(21)
    text.setFont("CodexSerif",15.5)
    long=NAME[n]
    if len(long)>38:
        words=long.split()
        middle=max(1,len(words)//2)
        a=" ".join(words[:middle])
        b=" ".join(words[middle:])
        text.textLine(a);text.textLine(b)
    else:text.textLine(long)
    c.drawText(text)
    c.setFont("CodexSerif",11.2)
    c.drawCentredString(width/2,height-130*mm,
        "Ten internal books bound into one searchable reading edition")
    c.setFont("CodexSans",9)
    c.drawCentredString(width/2,height-142*mm,
        "Original material preserved verbatim at the PDF-page level")
    c.setStrokeColor(HexColor("#977d65"))
    c.line(30*mm,height-154*mm,width-30*mm,height-154*mm)
    c.setFont("CodexSans",8.3)
    for i,line in enumerate([
        "Historical and computational draft edition · November 2026",
        "Not independently expert-edited, scholarly peer-reviewed or print approved",
        "Source cards and alternative production formats remain in the original archive",
        "Digital page references and PDF outline provide section navigation",
    ]):
        c.drawCentredString(width/2,height-(171+i*7)*mm,line)
    c.showPage()
    theme_styles(c)
    c.setFont("CodexBold",17)
    c.drawString(22*mm,height-25*mm,"Contents")
    c.setFont("CodexSans",8)
    c.drawRightString(width-22*mm,height-25*mm,"PDF page number (1-based)")
    c.line(22*mm,height-29*mm,width-22*mm,height-29*mm)
    y=height-38*mm
    for i,s in enumerate(segments):
        if y<38*mm:
            raise RuntimeError("Two-page front matter insufficient for table of contents")
        if s["category"] in ("theory","appendix"):
            c.setFont("CodexBold",9.5)
        else:
            c.setFont("CodexSans",8.5)
        label=s["title"]
        if len(label)>62:label=label[:59]+"..."
        c.drawString(23*mm,y,label)
        c.drawRightString(width-23*mm,y,str(s["start_page"]))
        y-=7.8*mm
        if i in (0,10):y-=4*mm
    y-=7*mm
    c.setFont("CodexBold",10)
    c.drawString(22*mm,y,"Evidence status")
    y-=9*mm
    c.setFont("CodexSans",7.6)
    # Wrapped bounded statement
    statement=STATUS[n]
    words=statement.split()
    line=""
    for word in words:
        trial=(line+" "+word).strip()
        if pdfmetrics.stringWidth(trial,"CodexSans",7.6)>width-44*mm:
            c.drawString(23*mm,y,line);y-=5.2*mm;line=word
        else:line=trial
    if line:c.drawString(23*mm,y,line);y-=5.2*mm
    c.drawString(23*mm,y-3*mm,
        "Exercises "+str(expected_total)+" · SHA256 original archive "+original_archive_sha[:20]+"…")
    c.showPage()
    c.save()
    return buff.getvalue()

def entry_pdf(data,name):
    reader=PdfReader(io.BytesIO(data),strict=False)
    if reader.is_encrypted:
        raise RuntimeError("Encrypted source PDF: "+name)
    if len(reader.pages)<1:
        raise RuntimeError("Empty PDF "+name)
    first=(reader.pages[0].extract_text() or "").strip()
    if len(first)<5:
        raise RuntimeError("Image-only/blank first source page "+name)
    return reader

def get_theory(n):
    edition=ED/("volume-%02d"%n)
    if n in THEORY:
        pieces=[]
        for rel in THEORY[n]:
            path=ROOT/rel
            if not path.is_file():
                raise RuntimeError("Original theory missing from repository: "+rel)
            pieces.append(path.read_text(encoding="utf8"))
        txt="\n\n---\n\n".join(pieces)
        return txt,md_to_pdf(txt,"Volume "+ROMAN[n]+" original theory")
    filename=THEORY_MD[n]
    mdpath=edition/filename
    pdfpath=edition/THEORY_PDF[n]
    if not mdpath.is_file() or not pdfpath.is_file():
        raise RuntimeError("Original separate editorial monograph not preserved")
    return mdpath.read_text(encoding="utf8"),pdfpath.read_bytes()

def build_exercise_book(n,out):
    source=ED/("volume-%02d"%n)
    archive_path=source/ARCHIVE[n]
    if not archive_path.is_file():
        raise RuntimeError("Missing preserved full original volume archive")
    archive_sha=sha_file(archive_path)
    sourceqa=read_book_status(n)
    with zipfile.ZipFile(archive_path) as z:
        verified_members=check_original_hashes(n,archive_path,z)
        folders=get_study_directories(z)
        theory_md,theory_pdf=get_theory(n)
        chunks=[]
        datasets=[]
        body_markdown=[
          "# Chess Codex — Volume "+ROMAN[n]+" — "+NAME[n],
          "",
          "**Collected ten-book reading edition; original source integrity preserved.**",
          "",
          "10,000 source-backed study RECORDS; non-final editorial status.",
          STATUS[n],
          "",
          "## Original instructional theory and source notes",
          "",
          theory_md,
          "",
        ]
        theory_reader=entry_pdf(theory_pdf,"theory")
        chunks.append({"title":"Original theory and source notes",
                       "category":"theory","pdf":theory_reader,
                       "source":"Editorial source for volume "+str(n)})
        source_pdf_records=[]
        for kind in ("problems","solutions"):
            body_markdown.extend(["","---","",
                "# "+("Exercises" if kind=="problems" else "Solutions"),
                ""])
            for number,folder in enumerate(folders,1):
                label=format_title(folder)
                name=folder+"/"+kind+".pdf"
                original=z.read(name)
                reader=entry_pdf(original,name)
                title=kind.title()+" · Book %02d — "%number+label
                chunks.append({"title":title,"category":kind,
                               "pdf":reader,"source":name})
                source_pdf_records.append({
                    "source_pdf":name,"source_pdf_sha256":sha_bytes(original),
                    "pages":len(reader.pages),
                    "first_page_has_text":True,
                })
                mdname=folder+"/"+kind+".md"
                md=z.read(mdname).decode("utf8")
                body_markdown.extend([
                    "## "+kind.title()+" · Book %02d — "%number+label,
                    "",
                    md,"",
                ])
        body_markdown+=["","---","",
            "## Evidence and licence qualification","",
            STATUS[n],"",
            "All detailed study files, legal position and source records are "
            "preserved unchanged in the original release archives. Printable "
            "cut cards are deliberately not inserted into the reading book. "
            "All text/PDF sections were compiled rather than selectively excerpted.",
            "The original source QA manifest reports publication_ready=false. "
            "One-volume collation does NOT promote human or scholarly approval.",
        ]
        # Source count from all 10 original JSONL books, not inferred from PDF size.
        counts=[]
        for folder in folders:
            ds=[p for p in z.namelist() if p.startswith(folder+"/")
                 and p.endswith(".jsonl")]
            if len(ds)!=1:
                raise RuntimeError("Expected exactly one certified dataset per source book: "+folder)
            num=int_records(z,ds[0])
            if num!=1000:
                raise RuntimeError("Target source count mismatch: "+folder+" "+str(num))
            datasets.append({"source":ds[0],"count":num})
            counts.append(num)
        if sum(counts)!=10000:
            raise RuntimeError("Total study record count lost during collation")
        # Compute exact front-page TOC offsets BEFORE rendering, so source PDF
        # content and pages are copied without editing, OCR or alteration.
        current=3
        segments=[]
        for chunk in chunks:
            segment={"title":chunk["title"],"category":chunk["category"],
                     "start_page":current,"page_count":len(chunk["pdf"].pages)}
            segments.append(segment)
            current+=segment["page_count"]
        front=make_front(n,segments,archive_sha,sum(counts))
        front_reader=entry_pdf(front,"consolidation front matter")
        if len(front_reader.pages)!=2:
            raise RuntimeError("Collected front matter not exactly two pages")
        writer=PdfWriter()
        writer.append(front_reader)
        for chunk in chunks:
            writer.append(chunk["pdf"],outline_item=chunk["title"],
                          import_outline=False)
        writer.add_metadata({
            "/Title":"Chess Codex Volume "+ROMAN[n]+": "+NAME[n],
            "/Author":"Chess Codex",
            "/Subject":"Collected ten-book computational draft including all "+
                "10,000 studies and full solutions",
        })
        final_pdf=out/("Chess_Codex_Volume_"+ROMAN[n]+"_Collected_Draft.pdf")
        with final_pdf.open("wb") as stream:
            writer.write(stream)
        final_md=out/("Chess_Codex_Volume_"+ROMAN[n]+"_Collected_Draft.md")
        final_md.write_text("\n".join(body_markdown),encoding="utf8")
        del writer
    final_reader=PdfReader(str(final_pdf))
    pages=len(final_reader.pages)
    expected=2+sum(s["page_count"] for s in segments)
    if pages!=expected:
        raise RuntimeError("PDF page-conservation violation "+
                           str((pages,expected)))
    for index in (0,1,pages//2,pages-1):
        if not (final_reader.pages[index].extract_text() or "").strip():
            raise RuntimeError("Consolidated PDF blank/unsearchable at page "+str(index))
    return {
        "volume":n,"title":NAME[n],
        "book_type":"ten source-book exercises and answers plus original theory",
        "publication_ready":False,
        "study_record_count":sum(counts),
        "original_source_archive":ARCHIVE[n],
        "original_source_archive_sha256":archive_sha,
        "original_source_manifest_members_checked":verified_members,
        "source_records_per_book":datasets,
        "parts":segments,
        "original_pdf_files_included":len(source_pdf_records)+1,
        "original_problem_pdfs":10,"original_solution_pdfs":10,
        "cards_pdfs_intentionally_excluded":10,
        "total_pages":pages,"expected_pages":expected,
        "collected_pdf_sha256":sha_file(final_pdf),
        "collected_md_sha256":sha_file(final_md),
        "qa_original_publication_ready":sourceqa["publication_ready"],
    }

def build_existing_book(n,out):
    source=ED/("volume-%02d"%n)
    stem=OMNIBUS[n]
    pdf=source/(stem+".pdf")
    md=source/(stem+".md")
    if not pdf.is_file() or not md.is_file():
        raise RuntimeError("Existing fully combined Volume "+str(n)+" missing")
    checks=(source/"MONOGRAPH_SHA256SUMS.txt").read_text()
    original_pdf_sha=sha_file(pdf)
    if checks.split()[0]!=original_pdf_sha:
        raise RuntimeError("Existing omnibus PDF has changed since source audit")
    reader=PdfReader(str(pdf))
    if len(reader.pages)<15:
        raise RuntimeError("Source omnibus appears partial")
    for index in (0,len(reader.pages)//2,len(reader.pages)-1):
        if not (reader.pages[index].extract_text() or "").strip():
            raise RuntimeError("Original omnibus is unsearchable")
    dest_pdf=out/("Chess_Codex_Volume_"+ROMAN[n]+"_Collected_Draft.pdf")
    dest_md=out/("Chess_Codex_Volume_"+ROMAN[n]+"_Collected_Draft.md")
    shutil.copy2(pdf,dest_pdf)
    shutil.copy2(md,dest_md)
    qa_path=source/"QA_MANIFEST.json"
    qa=json.loads(qa_path.read_text())
    if qa.get("publication_ready") is not False or qa.get("books")!=10:
        raise RuntimeError("Existing Volume "+str(n)+" has inconsistent QA status")
    return {
        "volume":n,"title":NAME[n],
        "book_type":"already compiled original ten-book intellectual monograph",
        "publication_ready":False,
        "study_record_count":0,
        "original_source_omnibus":pdf.name,
        "original_source_omnibus_sha256":original_pdf_sha,
        "original_source_markdown_sha256":sha_file(md),
        "original_source_ten_books":qa.get("books"),
        "collected_pdf_sha256":sha_file(dest_pdf),
        "collected_md_sha256":sha_file(dest_md),
        "total_pages":len(reader.pages),
        "cards_pdfs_intentionally_excluded":0,
        "verbatim_existing_omnibus_reused":True,
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",default=str(ROOT/"build"/"collected-editions"))
    p.add_argument("--volumes",nargs="+",type=int,default=[1,2,3,4,5,6])
    args=p.parse_args()
    nums=args.volumes
    if len(nums)!=len(set(nums)) or any(n not in NAME for n in nums):
        p.error("distinct volume numbers must be from 1 to 6")
    dest=Path(args.out)
    dest.mkdir(parents=True,exist_ok=True)
    results=[]
    for number in nums:
        print("BUILD COLLECTED VOLUME",number,flush=True)
        row=(build_exercise_book(number,dest) if number<=4 else
             build_existing_book(number,dest))
        results.append(row)
        (dest/("Volume_"+ROMAN[number]+"_QA.json")).write_text(
            json.dumps(row,ensure_ascii=False,indent=2,sort_keys=True)+"\n",
            encoding="utf8")
        print("DONE",ROMAN[number],row["total_pages"],"pages",flush=True)
    manifest={
        "edition":"Chess Codex six complete collected draft volumes",
        "status":"one PDF book and one source-inclusive Markdown manuscript per volume",
        "original_source_material_modified":False,
        "all_books_academically_publication_ready":False,
        "volumes":results,
    }
    (dest/"COLLECTED_EDITION_MANIFEST.json").write_text(
        json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True)+"\n",
        encoding="utf8")
    readme=[
        "# Chess Codex — Six Single-Book Collected Editions","",
        "Each original ten-book draft has been assembled into **one PDF and "
        "one editable Markdown book per volume**. The original source ZIP "
        "archives remain available unmodified under editions/volume-XX.","",
        "For I–IV, each collected volume contains original theory, every one "
        "of 10,000 documented problem records, and all 10 corresponding "
        "solution books in a separate answer-key portion. Printable cards "
        "are not repeated in the reading edition.","",
        "V–VI were already unified books: their original full manuscripts and "
        "PDFs are retained bit-for-bit with consistent collected filenames.","",
    ]
    for row in results:
        roman=ROMAN[row["volume"]]
        pdf="Chess_Codex_Volume_"+roman+"_Collected_Draft.pdf"
        readme.append("## Volume "+roman+" — "+NAME[row["volume"]])
        readme.extend([
            "",
            "[Complete one-book PDF]("+pdf+") · [Complete editable Markdown]("+
                "Chess_Codex_Volume_"+roman+"_Collected_Draft.md)",
            "",
            "Pages: "+str(row["total_pages"])+
                "; source-backed study record count: "+
                str(row["study_record_count"])+
                "; editorial category: **non-final research/computational draft**.",
            "",
        ])
    readme.extend([
        "## Evidence contract","",
        "For I–IV: the original archived ZIP's hash, every listed member "
        "SHA-256, each of the ten 1,000-record datasets, each of the twenty "
        "source problem/solution PDFs, source page conservation, and the "
        "collected-page output were checked. Every input page was appended "
        "without excerpting or remaking the chess diagrams.","",
        "V–VI: pre-existing ten-book omnibuses were copied unchanged after "
        "checking the original published SHA-256 and original ten-book QA.",
        "",
        "The original publication_ready=false states are unchanged. "
        "Single-book collation does not make the analytical content "
        "human expert-reviewed or academically final.",
        "",
    ])
    (dest/"README.md").write_text("\n".join(readme),encoding="utf8")
    hashes=[]
    for f in sorted(dest.iterdir()):
        if f.is_file() and f.name!="SHA256SUMS":
            hashes.append(sha_file(f)+"  "+f.name)
    (dest/"SHA256SUMS").write_text("\n".join(hashes)+"\n",encoding="utf8")
    print(json.dumps({
        "volumes":len(results),
        "pages":{ROMAN[x["volume"]]:x["total_pages"] for x in results},
        "study_records":sum(x["study_record_count"] for x in results),
        "files_hashed":len(hashes),
        "publication_ready":False,
    },indent=2),flush=True)

if __name__=="__main__":
    main()
