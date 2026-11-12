#!/usr/bin/env python3
"""Publish forty standalone PDF reading books from immutable Chess Codex source ZIPs.

Each output PDF has one clearly marked new cover followed by *both* archived
PDF sections: 1,000 problems and the corresponding complete solutions.
No exercise, diagram, or original archived solution page is regenerated.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import sys
import zipfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "individual-books"
ED = ROOT / "editions"
VOLUMES = [
    (1, "Tactics", "The Encyclopedia of Chess Tactics"),
    (2, "Endgames", "The Encyclopedia of Chess Endgames"),
    (3, "Openings", "The Encyclopedia of Chess Openings"),
    (4, "Strategy", "The Encyclopedia of Chess Strategy"),
]
ROMAN = ("I", "II", "III", "IV")

def sha_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()

def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()

def source_archive(volume: int):
    folder = ED / ("volume-%02d" % volume)
    archives = list(folder.glob("*.zip"))
    if len(archives) != 1:
        raise RuntimeError("Expected one source ZIP for volume %s, found %s" % (volume, archives))
    archive = archives[0]
    outer = folder / ("Chess_Codex_Volume_I_10000_Legal_Draft.zip.sha256" if volume == 1 else "ARCHIVE_SHA256SUMS.txt")
    if not outer.exists():
        raise RuntimeError("Missing original archive checksum: %s" % outer)
    expected_sha = outer.read_text(encoding="utf-8").split()[0]
    actual_sha = sha_file(archive)
    if expected_sha != actual_sha:
        raise RuntimeError("Original source archive SHA256 mismatch: %s" % archive)
    return archive, actual_sha, folder

def verify_zip_entries(z: zipfile.ZipFile, folder: Path):
    manifest = folder / "CONTENT_SHA256SUMS.txt"
    if not manifest.is_file():
        raise RuntimeError("Missing original archive content manifest: %s" % manifest)
    checked = 0
    all_names = set(z.namelist())
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, sep, name = line.partition("  ")
        if not sep or len(digest) != 64 or name not in all_names:
            raise RuntimeError("Malformed or missing member: %s" % line)
        if sha_bytes(z.read(name)) != digest:
            raise RuntimeError("Source archive member checksum mismatch: %s" % name)
        checked += 1
    failed = z.testzip()
    if failed is not None:
        raise RuntimeError("ZIP CRC check failed: %s" % failed)
    return checked

def make_cover(volume: int, category: str, series: str, number: int, title: str):
    buff = io.BytesIO()
    c = canvas.Canvas(buff, pagesize=A4)
    width, height = A4
    c.setTitle("Chess Codex Volume %s Book %02d - %s" % (ROMAN[volume - 1], number, title))
    c.setFont("Helvetica-Bold", 13)
    c.drawString(58, height - 94, "CHESS CODEX")
    c.setFont("Helvetica", 11)
    c.drawString(58, height - 119, "Volume %s  |  %s" % (ROMAN[volume - 1], category))
    c.drawString(58, height - 137, "Book %02d of 10" % number)
    c.setFont("Helvetica-Bold", 19)
    words = title.split()
    lines, line = [], ""
    for word in words:
        next_line = (line + " " + word).strip()
        if len(next_line) > 43 and line:
            lines.append(line)
            line = word
        else:
            line = next_line
    if line:
        lines.append(line)
    for i, row in enumerate(lines):
        c.drawString(58, height - 205 - i * 26, row)
    c.setFont("Helvetica", 11)
    c.drawString(58, height - 345, "1,000 studies with the corresponding complete solutions.")
    c.drawString(58, height - 370, "Original archived problem pages followed by original solution pages.")
    c.drawString(58, height - 395, "No source puzzle or solution page has been regenerated.")
    c.setFont("Helvetica-Bold", 10)
    c.drawString(58, 130, "RESEARCH / COMPUTATIONAL DRAFT")
    c.setFont("Helvetica", 9)
    c.drawString(58, 111, "Subject to independent expert editorial review and final print preflight.")
    c.drawString(58, 92, "For original source provenance and all companion datasets, see the")
    c.drawString(58, 77, "Chess Codex archive under games/chess/editions/.")
    c.showPage()
    c.save()
    buff.seek(0)
    return PdfReader(buff)

def title_from_folder(folder_name: str) -> str:
    return folder_name.split("-", 2)[2].replace("-", " ").title()

def run():
    OUT.mkdir(parents=True, exist_ok=True)
    entries = []
    source_info = []
    for volume, category, series in VOLUMES:
        archive, zip_sha, src_folder = source_archive(volume)
        out_dir = OUT / ("volume-%02d-%s" % (volume, category.lower()))
        out_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(archive) as z:
            checked_count = verify_zip_entries(z, src_folder)
            folders = sorted(
                x[:-len("/problems.pdf")]
                for x in z.namelist()
                if re.fullmatch(r"book-\d{2}-[^/]+/problems\.pdf", x)
            )
            if len(folders) != 10:
                raise RuntimeError("Expected 10 problem PDFs in %s; got %s" % (archive, len(folders)))
            data = json.loads((src_folder / "qa_manifest.json").read_text(encoding="utf-8"))
            if data.get("publication_ready") is not False:
                raise RuntimeError("Unexpected original publication-ready assertion")
            volume_lines = [
                "# Volume %s — %s" % (ROMAN[volume - 1], series),
                "",
                "Ten **standalone PDFs**, one per book. Each contains the original 1,000-study problem section **and its complete solution section**. A new one-page cover identifies the book; the archived puzzle and solution pages are preserved. All are computational/research drafts, not final expert-reviewed editions.",
                "",
                "| Book | Topic | Pages | PDF |",
                "|---|---|---:|---|",
            ]
            for number, folder_name in enumerate(folders, 1):
                if not folder_name.startswith("book-%02d-" % number):
                    raise RuntimeError("Unexpected book ordering: %s" % folder_name)
                problem_key, solution_key = folder_name + "/problems.pdf", folder_name + "/solutions.pdf"
                if solution_key not in z.namelist():
                    raise RuntimeError("Missing solutions for %s" % folder_name)
                source_jsonl = [s for s in z.namelist() if s.startswith(folder_name + "/") and s.endswith(".jsonl")]
                if not source_jsonl:
                    raise RuntimeError("No original study-record file for %s" % folder_name)
                count_matches = [
                    p for p in source_jsonl
                    if sum(bool(line.strip()) for line in z.read(p).splitlines()) == 1000
                ]
                if not count_matches:
                    raise RuntimeError("No 1,000-record source for %s" % folder_name)
                topic = title_from_folder(folder_name)
                cover = make_cover(volume, category, series, number, topic)
                problems_data = z.read(problem_key)
                solutions_data = z.read(solution_key)
                problem_pdf = PdfReader(io.BytesIO(problems_data))
                solution_pdf = PdfReader(io.BytesIO(solutions_data))
                problem_pages, solution_pages = len(problem_pdf.pages), len(solution_pdf.pages)
                if not problem_pages or not solution_pages:
                    raise RuntimeError("Empty PDF component in %s" % folder_name)
                writer = PdfWriter()
                writer.append(cover)
                writer.append(problem_pdf)
                writer.append(solution_pdf)
                writer.add_outline_item("Problems - 1,000 studies", 1)
                writer.add_outline_item("Solutions - 1,000 answer records", 1 + problem_pages)
                writer.add_metadata({
                    "/Title": "Chess Codex Volume %s Book %02d - %s" % (ROMAN[volume - 1], number, topic),
                    "/Subject": "Original source-backed 1,000 studies plus complete solutions; draft edition",
                })
                filename = "Book_%02d_%s.pdf" % (number, re.sub(r"[^A-Za-z0-9_]+", "_", topic.replace(" ", "_")))
                path = out_dir / filename
                with path.open("wb") as fp:
                    writer.write(fp)
                check = PdfReader(str(path))
                expected_pages = 1 + problem_pages + solution_pages
                if len(check.pages) != expected_pages:
                    raise RuntimeError("Page conservation failed for %s" % path)
                for index in (0, 1, problem_pages, 1 + problem_pages, expected_pages - 1):
                    if not (check.pages[index].extract_text() or "").strip():
                        raise RuntimeError("Blank or unreadable sampled page %s in %s" % (index, path))
                entry = {
                    "volume": volume, "category": category, "book": number,
                    "title": topic, "pdf": path.relative_to(OUT).as_posix(),
                    "sha256": sha_file(path), "bytes": path.stat().st_size,
                    "pages": expected_pages, "problem_pages": problem_pages,
                    "solution_pages": solution_pages, "study_records": 1000,
                    "source_zip": archive.relative_to(ROOT).as_posix(),
                    "source_zip_sha256": zip_sha,
                    "source_problem_member": problem_key,
                    "source_problem_sha256": sha_bytes(problems_data),
                    "source_solution_member": solution_key,
                    "source_solution_sha256": sha_bytes(solutions_data),
                    "source_data_member": count_matches[0],
                    "status": "computational / research draft, not publication-ready",
                }
                entries.append(entry)
                volume_lines.append(
                    "| %02d | %s | %s | [Open PDF](%s) |"
                    % (number, topic, expected_pages, filename)
                )
                print("PASS %s volume %s book %02d: %d pages, %d bytes" %
                      (category, volume, number, expected_pages, entry["bytes"]), flush=True)
            (out_dir / "README.md").write_text("\n".join(volume_lines) + "\n", encoding="utf-8")
            source_info.append({
                "volume": volume, "source_archive": archive.relative_to(ROOT).as_posix(),
                "source_sha256": zip_sha, "source_manifest_members_sha256_checked": checked_count,
                "zip_crc_passed": True,
            })
    if len(entries) != 40 or sum(e["study_records"] for e in entries) != 40000:
        raise RuntimeError("The 40-book collection is incomplete")
    if len({e["pdf"] for e in entries}) != 40:
        raise RuntimeError("Duplicate standalone book path")
    index = [
        "# Chess Codex — Forty Individually Accessible Books",
        "",
        "**All 40 books individually browsable on GitHub.** There are four volumes of ten books each, with 1,000 source-backed studies and the **corresponding complete answer section** in every standalone PDF (40,000 study records total). Original archived PDF pages and problem data were not rewritten; each individual PDF adds only a clearly marked title page. These are research/computational **drafts**, not fully expert-reviewed or print-approved publications.",
        "",
        "The original four ZIP archives, six combined one-volume books, and all original data remain in their existing locations unchanged. Standalone source files can have original per-book numbering; for continuous 00001-10000 numbering across an entire volume use [the collected editions](../collected-editions/).",
        "",
    ]
    for volume, category, series in VOLUMES:
        index += [
            "## Volume %s — %s" % (ROMAN[volume - 1], series),
            "",
            "[Open volume folder](volume-%02d-%s/) · 10 individual PDF books" % (volume, category.lower()),
            "",
            "| Book | Subject | Pages | PDF |",
            "|---|---|---:|---|",
        ]
        for e in entries:
            if e["volume"] == volume:
                index.append("| %02d | %s | %d | [Open PDF](%s) |" %
                             (e["book"], e["title"], e["pages"], e["pdf"]))
        index.append("")
    index += ["## Verification", "",
              "- SHA-256 of each of the four original source ZIPs checked against archived external manifests.",
              "- Every digest-listed member of all four ZIPs checked, then all ZIP members CRC-tested.",
              "- Every standalone PDF preserves both original problem and solution PDFs, without page loss.",
              "- All 40 output PDFs re-opened; first, boundary and last pages sampled for text.",
              "- All 40 books retain 1,000 source-record samples each; 40,000 study records total.",
              "- Per-book SHA-256, original member hashes, page counts and provenance are recorded in [MANIFEST.json](MANIFEST.json) and [SHA256SUMS.txt](SHA256SUMS.txt).",
              "",
              "Verification of data and layout does not establish solution uniqueness, best defense, nor expert publication approval.",
              ""]
    (OUT / "README.md").write_text("\n".join(index), encoding="utf-8")
    (OUT / "MANIFEST.json").write_text(json.dumps({
        "edition": "Chess Codex — 40 standalone exercise-and-answer books",
        "publication_ready": False,
        "total_books": len(entries),
        "total_study_records": sum(e["study_records"] for e in entries),
        "sources": source_info,
        "books": entries
    }, indent=2) + "\n", encoding="utf-8")
    (OUT / "SHA256SUMS.txt").write_text(
        "".join("%s  %s\n" % (e["sha256"], e["pdf"]) for e in entries),
        encoding="utf-8"
    )
    print("PASS: all 40 standalone PDFs, 40,000 study records, source checksum provenance and 40-file SHA256SUMS")
    return 0

if __name__ == "__main__":
    sys.exit(run())
