#!/usr/bin/env python3
"""Typeset the ten authentic Chess Codex IV strategic instructional sections.

Proofs only that authored text, chess diagrams and bounded engine evidence
were reproduced. Does not certify 10,000 archived strategy practice answers.
"""
from pathlib import Path
import hashlib
import json
import re
import subprocess
from weasyprint import HTML,CSS
import fitz

VOLUME=Path(__file__).resolve().parents[1]
SOURCE=VOLUME/"editorial"
OUTPUT=VOLUME/"build"/"authored-books"
MARKDOWN=SOURCE/"INSTRUCTIONAL_MANUSCRIPT.md"
STYLESHEET=r'''
@page {size:A4;margin:18mm 17.5mm 16.5mm 17.5mm;
    @bottom-center{content:"CHESS CODEX / STRATEGIC DECISIONS   " counter(page);
    font:7.5pt "DejaVu Sans";color:#687b75;}}
body{font-family:"DejaVu Serif",Georgia,serif;font-size:9.1pt;line-height:1.5;color:#24302c;}
p{text-align:justify;orphans:3;widows:3;margin:.25em 0 .8em;}
h1{font-family:"DejaVu Sans",sans-serif;color:#174438;font-size:17pt;
    line-height:1.3;break-before:page;break-after:avoid;margin-top:9mm;margin-bottom:5mm;}
h2{font-family:"DejaVu Sans",sans-serif;color:#32624f;font-size:12.5pt;
    break-after:avoid;margin:6.5mm 0 3mm;}
h3{font-family:"DejaVu Sans",sans-serif;color:#34443e;font-size:10.5pt;
    break-after:avoid;margin:6mm 0 3mm;}
strong{color:#1e3934;}
code{font-family:"DejaVu Sans Mono",monospace;font-size:7.2pt;overflow-wrap:anywhere;}
table{font-size:8.0pt;width:100%;border-collapse:collapse;table-layout:fixed;}
td,th{border-bottom:.3pt solid #bdc9c1;padding:4pt 5pt;vertical-align:top;overflow-wrap:anywhere;}
th{font-family:"DejaVu Sans";background:#e4ece7;}
figure{break-inside:avoid;text-align:center;margin:4mm auto 6mm;}
figure img{height:60mm;width:60mm;object-fit:contain;}
figcaption{font-family:"DejaVu Sans";color:#536d62;font-size:7pt;}
nav{font-family:"DejaVu Sans";font-size:8.6pt;}nav li{margin-bottom:3mm;}
nav a,a{color:#23584b;}
hr{border:0;border-top:.25mm solid #c2d1c5;margin:7mm 0;}
.cover{height:250mm;box-sizing:border-box;border-left:5mm solid #2c5446;
  padding:39mm 14mm 0 16mm;break-after:page;background:#f6f9f6;}
.cover .eyebrow{font-family:"DejaVu Sans";font-weight:bold;font-size:10pt;
   letter-spacing:2pt;color:#608373;}
.cover .huge{font-family:"DejaVu Serif";font-size:31pt;line-height:1.2;
   color:#193e33;margin-top:22mm;margin-bottom:13mm;}
.cover .subtitle{font-family:"DejaVu Sans";font-size:13pt;color:#3d6557;}
.cover .note{font-family:"DejaVu Sans";font-size:8.5pt;color:#567567;
   margin-top:20mm;line-height:1.5;}
.cover .bottom{font-family:"DejaVu Sans";font-size:9pt;color:#587369;margin-top:36mm;}
#TOC{break-after:page;padding:8mm 0 4mm;}
#TOC:before{content:"Contents";font-family:"DejaVu Sans";font-size:19pt;
    font-weight:bold;color:#194739;display:block;margin-bottom:8mm;}
@page:first{@bottom-center{content:"";}}
'''

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def compile_pdf(source,dest,title,cover_title,toc):
    tmp=OUTPUT/"_working.html"
    command=["pandoc","-f","markdown+raw_html+fenced_divs+bracketed_spans",
             "-t","html5","--standalone","--metadata","title="+title]
    if toc:command+=["--toc","--toc-depth=1"]
    subprocess.run(command+["-o",str(tmp),str(source)],check=True)
    markup=tmp.read_text(encoding="utf8")
    cover=('<section class="cover">'
      '<div class="eyebrow">CHESS CODEX / VOLUME IV</div>'
      '<div class="huge">'+cover_title+'</div>'
      '<div class="subtitle">Structure · Plans · Resistance</div>'
      '<p class="note">Original authored instruction and sourced positions.<br>'
      'Thirty independent bounded Stockfish studies in the full instructional set.<br>'
      'NOT a 10,000-position expert-answer certification.</p>'
      '<div class="bottom">THE ENCYCLOPEDIA OF CHESS STRATEGY</div>'
      '</section>')
    markup=markup.replace("<body>","<body>"+cover,1)
    HTML(string=markup,base_url=str(SOURCE)).write_pdf(str(dest),
                         stylesheets=[CSS(string=STYLESHEET)])
    tmp.unlink()
    with fitz.open(str(dest)) as pdf:
        if not (pdf[0].get_text() or "").strip():raise ValueError("Cover text missing")
        if not (pdf[-1].get_text() or "").strip():raise ValueError("Endmatter missing")
        return len(pdf)

def main():
    OUTPUT.mkdir(parents=True,exist_ok=True)
    text=MARKDOWN.read_text(encoding="utf8")
    markers=list(re.finditer(r"(?m)^# BOOK (\d\d) — (.+)$",text))
    if len(markers)!=10 or text.count("**Independent computational note")!=30:
        raise RuntimeError("Ten authored books/30 bounded studies missing")
    images=list(re.finditer(r"!\[Source-verified strategy diagram (\d\d)\]\(diagrams/(\d\d)\.svg\)",text))
    if len(images)!=30:raise RuntimeError("Missing 30 diagram references")
    for m in images:
        path=SOURCE/"diagrams"/(m.group(1)+".svg")
        if not path.is_file() or "<svg" not in path.read_text():
            raise RuntimeError("Diagram source missing: "+str(path))
    results=[]
    full=OUTPUT/"Chess_Codex_IV_Ten_Book_Instructional_Manuscript.pdf"
    all_pages=compile_pdf(MARKDOWN,full,"Chess Codex IV: Strategy",
              "THE ENCYCLOPEDIA<br>OF CHESS STRATEGY",True)
    ending=re.search(r"(?m)^# Final synthesis",text)
    if ending is None:raise RuntimeError("Synthesis missing")
    for ix,m in enumerate(markers):
        end=markers[ix+1].start() if ix+1<len(markers) else ending.start()
        section=text[m.start():end]
        path=OUTPUT/("Book_"+m.group(1)+".md")
        path.write_text(section,encoding="utf8")
        pdf=OUTPUT/("Book_"+m.group(1)+".pdf")
        pages=compile_pdf(path,pdf,"Chess Codex IV: "+m.group(2),
                          "BOOK "+m.group(1)+"<br>"+m.group(2),False)
        if pages<5:raise RuntimeError("Unexpectedly short chapter")
        if section.count("**Independent computational note")!=3:
            raise RuntimeError("Model study count incorrect")
        results.append({"book":m.group(1),"name":m.group(2),
                        "pages":pages,"md_sha256":sha(path),"pdf_sha256":sha(pdf)})
        print("Book",m.group(1),"pages",pages,flush=True)
    if all_pages<50:raise RuntimeError("Omnibus lacks substantive manuscript pages")
    manifest={"books":10,"engine_studies":30,"diagrams":30,
       "omnibus_pdf_pages":all_pages,"omnibus_pdf_sha256":sha(full),
       "source_md_sha256":sha(MARKDOWN),"books_detail":results,
       "NOT_VERIFIED":"full chess strategic correctness of all original 10000 source studies; human editor signoff"}
    (OUTPUT/"QA_MANIFEST.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print("PASS",all_pages,"page omnibus, 10 self-contained books",flush=True)

if __name__=="__main__":
    main()
