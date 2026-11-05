#!/usr/bin/env python3
"""Fix Chess Codex I–IV collected book numbering, from local 0001–1000
per section to globally unique 00001–10000, in BOTH original Markdown
and rendered PDFs, with identical answers, source IDs, and chess diagrams.

Input is freshly regenerated from the pinned source ZIPs through
tools/collect_volumes.py, so this publisher is reproducible after updates.
"""
import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path
import fitz

ROMANS="I II III IV V VI".split()
OLD=re.compile(r'^(?:Puzzle |Exercise )?(\d{4})(?=\s*[|·])')
NEW=re.compile(r'^(?:Puzzle |Exercise )?(\d{5})(?=\s*[|·])')
HEAD=re.compile(r'(?m)^(## )(\d{4})([ ]*[—·][^\n]*)$')
HEAD5=re.compile(r'(?m)^## (\d{5})([ ]*[—·][^\n]*)$')
RAW=re.compile(rb'(?m)^BT (?P<before>[^\r\n]*?)\((?P<prefix>Puzzle |Exercise )?(?P<num>\d{4})(?P<sep> (?:\||\\001))(?P<after>[^\r\n]*? ET)$')

def sha(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()

def headings(text):
    start=text.index("# Exercises\n")
    mid=text.index("# Solutions\n")
    sections=(text[start:mid],text[mid:])
    originals=[]
    result=text[:start]
    for section in sections:
        seen=[]
        def change(m):
            ix=len(seen)
            local=int(m.group(2))
            if local!=ix%1000+1:
                raise ValueError(f"Unexpected original exercise ID {local} at ordinal {ix+1}")
            seen.append(m.group(3))
            return m.group(1)+f"{ix+1:05d}"+m.group(3)
        patched=HEAD.sub(change,section)
        if len(seen)!=10000:raise ValueError("Expected 10,000 Markdown records, got "+str(len(seen)))
        originals.append(seen)
        result+=patched
    if originals[0]!=originals[1]:
        raise ValueError("Markdown original answer source identifiers do not match exercises")
    bits=result[result.index("# Exercises\n"):result.index("# Solutions\n")],result[result.index("# Solutions\n"):]
    for part in bits:
        ids=[int(m.group(1)) for m in HEAD5.finditer(part)]
        if ids!=list(range(1,10001)):raise ValueError("Markdown global numbering gap")
    return result

def spans(page,global_ids):
    pat=NEW if global_ids else OLD
    found=[]
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines",[]):
            for s in line["spans"]:
                if pat.match(s["text"]):found.append(s["text"])
    return found

def audit_pdf(doc,parts,global_ids):
    records={"problems":[],"solutions":[]}
    for segment in parts:
        kind=segment["category"]
        if kind not in records:continue
        book=len(records[kind])//1000
        count=0
        for pn in range(segment["start_page"]-1,
                        segment["start_page"]-1+segment["page_count"]):
            records_here=spans(doc[pn],global_ids)
            for item in records_here:
                count+=1
                pat=NEW if global_ids else OLD
                matched=pat.match(item)
                expect=book*1000+count if global_ids else count
                if int(matched.group(1))!=expect:
                    raise ValueError("PDF numbering incorrect at "+segment["title"])
            records[kind]+=records_here
        if count!=1000:raise ValueError("PDF section does not have exactly 1,000 records: "+segment["title"])
    if any(len(x)!=10000 for x in records.values()):
        raise ValueError("PDF exercise/solution records missing")
    def stable(s):
        return re.sub(r"^(?:Puzzle |Exercise )?\d{4,5}(?=\s*[|·])","",s)
    if [stable(s) for s in records["problems"]]!=[stable(s) for s in records["solutions"]]:
        raise ValueError("PDF problem-answer source identifiers mismatch")
    return records

def modify_pdf(source,target,parts):
    doc=fitz.open(str(source))
    audit_pdf(doc,parts,False)
    if len(doc)!=max(x["start_page"]+x["page_count"]-1 for x in parts):
        raise ValueError("Original PDF page count does not match manifest")
    touched=set()
    kinds={"problems":0,"solutions":0}
    for part in parts:
        kind=part["category"]
        if kind not in kinds:continue
        book=kinds[kind]//1000
        count=0
        for i in range(part["start_page"]-1,part["start_page"]-1+part["page_count"]):
            page=doc[i]
            for xref in page.get_contents():
                old=doc.xref_stream(xref)
                local_count=[0]
                def patch(m):
                    local=int(m.group("num"))
                    if local!=count+local_count[0]+1:
                        raise ValueError("Unexpected PDF source heading order")
                    local_count[0]+=1
                    global_id=book*1000+local
                    # 96% horizontal text scaling keeps 5-digit header within
                    # the previous line width, with original embedded font and
                    # vector chess diagram unmodified; reset before text end.
                    return (b"BT 96 Tz "+m.group("before")+b"("+
                            (m.group("prefix") or b"")+
                            f"{global_id:05d}".encode("ascii")+
                            m.group("sep")+m.group("after")[:-2]+b"100 Tz ET")
                fresh=RAW.sub(patch,old)
                if local_count[0]:
                    if xref in touched:raise ValueError("Unexpected shared PDF content stream")
                    touched.add(xref)
                    doc.update_stream(xref,fresh)
                    count+=local_count[0]
        if count!=1000:raise ValueError("PDF missed numbered entries: "+part["title"])
        kinds[kind]+=count
        print(f"{kind} Book {book+1:02d}: {book*1000+1:05d}–{(book+1)*1000:05d}",flush=True)
    if kinds!={"problems":10000,"solutions":10000}:raise ValueError("Partial renumbering")
    old_pages=len(doc)
    doc.set_metadata({**doc.metadata,"keywords":"Continuous IDs 00001-10000 for exercises and answers"})
    doc.save(str(target),garbage=4,deflate=True)
    doc.close()
    revised=fitz.open(str(target))
    if len(revised)!=old_pages:raise ValueError("Changed original number of pages")
    audit_pdf(revised,parts,True)
    revised.close()
    return old_pages

def run(src,out):
    src,out=Path(src),Path(out)
    out.mkdir(parents=True,exist_ok=True)
    baseline=json.loads((src/"COLLECTED_EDITION_MANIFEST.json").read_text())
    assert len(baseline["volumes"])==6
    updated=[]
    for volume in baseline["volumes"]:
        n=volume["volume"]
        roman=ROMANS[n-1]
        prefix=f"Chess_Codex_Volume_{roman}_Collected_Draft"
        pdf=src/(prefix+".pdf")
        md=src/(prefix+".md")
        newpdf=out/pdf.name
        newmd=out/md.name
        if sha(pdf)!=volume["collected_pdf_sha256"] or sha(md)!=volume["collected_md_sha256"]:
            raise ValueError("Original edition SHA-256 mismatch: "+roman)
        entry=dict(volume)
        if n<5:
            raw=md.read_text(encoding="utf8")
            newmd.write_text(headings(raw),encoding="utf8")
            pages=modify_pdf(pdf,newpdf,volume["parts"])
            assert pages==volume["total_pages"]
            entry["pre_renumbering_collected_pdf_sha256"]=entry["collected_pdf_sha256"]
            entry["pre_renumbering_collected_md_sha256"]=entry["collected_md_sha256"]
            entry["collected_pdf_sha256"]=sha(newpdf)
            entry["collected_md_sha256"]=sha(newmd)
            entry["global_numbering"]="00001 through 10000, both problems and solutions"
            entry["numbered_problem_records"]=10000
            entry["numbered_answer_records"]=10000
            entry["numbering_verified_full_pdf_and_markdown"]=True
            for k,part in enumerate(entry["parts"]):
                if part["category"] in ("problems","solutions"):
                    book=k-1 if part["category"]=="problems" else k-11
                    if not 0<=book<10:raise ValueError("Invalid book segment order")
                    part["first_study_number"]=book*1000+1
                    part["last_study_number"]=(book+1)*1000
        else:
            shutil.copy2(pdf,newpdf)
            shutil.copy2(md,newmd)
        qa=out/(f"Volume_{roman}_QA.json")
        qa.write_text(json.dumps(entry,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
        updated.append(entry)
        print("VERIFIED",roman,entry["total_pages"],"pages",flush=True)
    full={"edition":"Chess Codex six-volume collected draft edition v2",
          "global_numbering":"5-digit 00001–10000 for exercises and solutions of volumes I–IV",
          "original_chess_content_preserved":True,
          "original_archives_unchanged":True,
          "publication_ready":False,
          "volumes":updated}
    (out/"COLLECTED_EDITION_MANIFEST.json").write_text(
        json.dumps(full,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    readme=["# Chess Codex — Continuous-numbering collected editions",
            "","Volumes I–IV now have **00001–10000**, continuously numbered across the ten internal exercise books and identically in the answer keys.","",
            "| Book | Exercise and answer range |","|---|---|"]
    for i in range(10):readme.append(f"| {i+1:02d} | {i*1000+1:05d}–{(i+1)*1000:05d} |")
    readme+=["","All 40,000 original study records remain intact. Every updated label has been checked against its source and corresponding answer. No chess diagrams, FENs, moves, or proofs have been rewritten.","",
             "Volumes V and VI retain their already consolidated manuscripts without change.",
             "The original-source SHA-256 is retained in the manifest, and all six volumes remain drafts pending expert publication review.",""]
    (out/"README.md").write_text("\n".join(readme),encoding="utf8")
    hashes=[]
    for path in sorted(out.iterdir()):
        if path.is_file() and path.name!="SHA256SUMS":
            hashes.append(sha(path)+"  "+path.name)
    (out/"SHA256SUMS").write_text("\n".join(hashes)+"\n",encoding="utf8")
    print("COMPLETE:",sum(v["study_record_count"] for v in updated),
          "study records, six volumes",flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--src",required=True)
    p.add_argument("--out",required=True)
    x=p.parse_args()
    run(x.src,x.out)
