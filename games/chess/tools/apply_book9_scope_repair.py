#!/usr/bin/env python3
"""Scope-repair the individual reader PDF for Chess Codex IV, Book 9.

Uses the *existing* independent editorial casebook (249 FEN-grounded verdicts)
to produce a corrective insert before the original 1,000 source exercises.
The 243 unsupported pawn-vs-pawn examples are explicitly reclassified as
pawn-on-piece tactical transformations; six mixed cases retain legal
pawn-on-pawn contact. Original source pages and original ZIP remain untouched.

Does not certify engine-best moves, full strategic analysis or human signoff.
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

import chess
from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import LongTable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, TableStyle

ROOT = Path(__file__).resolve().parents[1]
ED = ROOT / "editions" / "volume-04"
REVIEW = ROOT / "audit" / "reviews" / "STRATEGY_249_VERDICTS.json"
DEST = ROOT / "individual-books"
BOOK = DEST / "volume-04-strategy" / "Book_09_Central_Tension.pdf"
MANIFEST = DEST / "MANIFEST.json"
ORIGINAL_ZIP = ED / "Chess_Codex_Volume_IV_10000_Strategy_Draft.zip"
MEMBER = "book-09-central-tension/positions.jsonl"
BOOK_START = 8000

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def file_sha(path: Path) -> str:
    return sha256(path.read_bytes())

def genuine_contact(board: chess.Board) -> bool:
    """Independent legal-move oracle for actual opposing-pawn contact."""
    for move in board.legal_moves:
        pawn = board.piece_at(move.from_square)
        if pawn is None or pawn.piece_type != chess.PAWN:
            continue
        if chess.square_file(move.from_square) not in (2, 3, 4, 5):
            continue
        if chess.square_file(move.to_square) not in (2, 3, 4, 5):
            continue
        target = board.piece_at(move.to_square)
        if board.is_en_passant(move) or (
            target is not None and target.piece_type == chess.PAWN
            and target.color != pawn.color
        ):
            return True
    return False

def load_and_verify():
    expected_zip = (ED / "ARCHIVE_SHA256SUMS.txt").read_text().split()[0]
    if file_sha(ORIGINAL_ZIP) != expected_zip:
        raise RuntimeError("The original Volume IV archive is not checksum-identical")
    verdict_data = json.loads(REVIEW.read_text(encoding="utf-8"))
    verdicts = verdict_data["cases"]
    types = Counter(v["classification"] for v in verdicts)
    if len(verdicts) != 249 or types != {
        "OUTSIDE_NARROW_THEME_REVIEW": 243, "MIXED_VALID_RETAIN": 6
    }:
        raise RuntimeError("Editorial evidence changed unexpectedly")
    if len({v["id"] for v in verdicts}) != 249:
        raise RuntimeError("Duplicate source identifiers in original review")
    with zipfile.ZipFile(ORIGINAL_ZIP) as z:
        if z.testzip() is not None:
            raise RuntimeError("Original ZIP CRC failed")
        sources = [json.loads(line) for line in z.read(MEMBER).splitlines() if line.strip()]
    if len(sources) != 1000 or len({r["id"] for r in sources}) != 1000:
        raise RuntimeError("Missing or duplicate original book 9 source records")
    lookup = {r["id"]: (idx, r) for idx, r in enumerate(sources, 1)}
    actual_contact_count = 0
    for index, rec in enumerate(sources, 1):
        board = chess.Board(rec["fen"])
        if not board.is_valid():
            raise RuntimeError("Invalid original source board at local %s" % index)
        actual_contact_count += int(genuine_contact(board))
    if actual_contact_count != 757:
        raise RuntimeError("Independent complete 1,000-record contact check: expected 757, got %s" %
                           actual_contact_count)
    normalized = []
    for v in verdicts:
        source = lookup.get(v["id"])
        if source is None:
            raise RuntimeError("Reviewed source ID not present: " + v["id"])
        local, rec = source
        if rec["fen"] != v["fen"] or int(v["global_number"]) != BOOK_START + local:
            raise RuntimeError("Revision-to-source crosswalk mismatch at %s" % v["id"])
        contact = genuine_contact(chess.Board(rec["fen"]))
        if (v["classification"] == "MIXED_VALID_RETAIN") != contact:
            raise RuntimeError("Independent legal pawn-contact verdict mismatch at %s" % v["id"])
        if v["classification"] == "MIXED_VALID_RETAIN" and not v["board_contact"]:
            raise RuntimeError("Missing verified pawn-contact note for " + v["id"])
        normalized.append({
            "global_id": v["global_number"],
            "local_number": local,
            "immutable_source_id": v["id"],
            "fen": v["fen"],
            "decision": ("RETAIN_WITH_PAWN_CONTACT_NOTE"
                         if contact else "RECLASSIFY_PAWN_ON_PIECE_CAPTURE"),
            "verified_contact_note": v["board_contact"],
            "source_is_original": True,
            "original_page_content_preserved": True,
            "position_alternative_defenses_reviewed": False,
        })
    normalized.sort(key=lambda v: v["local_number"])
    return normalized, sources, expected_zip

def make_insert(rows):
    buffer = io.BytesIO()
    styles = getSampleStyleSheet()
    title = ParagraphStyle("CoverTitle", parent=styles["Heading1"],
                           fontName="Helvetica-Bold", fontSize=17, leading=22,
                           spaceAfter=13)
    heading = ParagraphStyle("SectionHeading", parent=styles["Heading2"],
                             fontSize=12, leading=16, spaceBefore=13, spaceAfter=9)
    body = ParagraphStyle("body", parent=styles["BodyText"],
                          fontSize=9.2, leading=13.5, spaceAfter=9)
    small = ParagraphStyle("small", parent=styles["BodyText"],
                           fontSize=7.3, leading=10)
    header = ParagraphStyle("header", parent=small, fontName="Helvetica-Bold")
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=43, rightMargin=43,
                            topMargin=48, bottomMargin=48,
                            title="Chess Codex IV Book 9 - Corrected Theme Scope Insert")
    story = [
        Paragraph("EDITORIAL SCOPE CORRECTION", title),
        Paragraph("Chess Codex | Volume IV | Book 09 | Central Pawn Tension", body),
        Paragraph("<b>Existing substantive independent audit retained.</b> An independent "
                  "review of all 1,000 original source FENs found 757 positions with at "
                  "least one legal immediate central pawn-on-pawn capture, including "
                  "en passant as applicable. It found 243 positions whose archived witness "
                  "instead concerns a pawn capture of an enemy <i>piece</i>, with no legal "
                  "central pawn-on-pawn contact. A pawn capturing a piece is a legitimate "
                  "move, but by itself cannot illustrate the chapter's narrower lesson.", body),
        Paragraph("<b>Reader correction:</b> retain the 757 genuine contact positions "
                  "as the narrow pawn-tension set. Read the 243 positions listed below "
                  "as <b>central pawn-on-piece capture / tactical transformation "
                  "examples</b>, not as pawn-against-pawn structural evidence. "
                  "For six mixed cases a second, genuine pawn-on-pawn witness exists; "
                  "keep those six in the narrow section and foreground that witness.", body),
        Paragraph("<b>No deletion or invented replacement:</b> all 1,000 archived positions "
                  "and their original solution pages follow this insert, in source order. "
                  "Identifiers, chess diagrams, game provenance and solution text remain "
                  "unchanged. The former narrow theme label still appears on original "
                  "pages; this correction supersedes it for the 243 listed IDs.", body),
        Paragraph("<b>Editorial boundary:</b> these FEN-grounded corrections are "
                  "verified category decisions, not evidence that each played game move "
                  "is optimal, that every alternative defense was analyzed, or that "
                  "the original 10,000-record strategy corpus is balanced by side "
                  "to move. Specialist approval remains open.", body),
        Paragraph("How to use the index", heading),
        Paragraph("Global numbers 08001-09000 identify Volume IV Book 9 in the "
                  "continuously numbered collected edition. Local numbers 001-1000 "
                  "identify each exercise in this separate book. Find the listed local "
                  "exercise in the original problem section and its matching answer in "
                  "the original solution section. The source IDs are immutable.", body),
        Paragraph("Six retained cases with genuine pawn contact", heading)
    ]
    mixed = [r for r in rows if r["decision"] == "RETAIN_WITH_PAWN_CONTACT_NOTE"]
    flagged = [r for r in rows if r["decision"] == "RECLASSIFY_PAWN_ON_PIECE_CAPTURE"]
    mixed_table = [
        [Paragraph(x,header) for x in ["Global", "Local", "Immutable source ID", "Valid pawn contact"]]
    ]
    for r in mixed:
        witness = ", ".join(w.replace("→", " to ") for w in r["verified_contact_note"])
        mixed_table.append([Paragraph(str(r["global_id"]),small),
                            Paragraph("%04d" % r["local_number"],small),
                            Paragraph(r["immutable_source_id"],small),
                            Paragraph(witness,small)])
    col_widths = [55, 52, 186, 212]
    def style_table(data):
        t = LongTable(data, colWidths=col_widths, repeatRows=1, hAlign="LEFT")
        t.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#e6e9ed")),
            ("GRID", (0,0), (-1,-1), 0.2, colors.HexColor("#b5bec5")),
            ("VALIGN", (0,0), (-1,-1), "TOP"),
            ("LEFTPADDING", (0,0), (-1,-1), 4),
            ("RIGHTPADDING", (0,0), (-1,-1), 4),
            ("TOPPADDING", (0,0), (-1,-1), 4),
            ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ]))
        return t
    story.extend([style_table(mixed_table),
                  Paragraph("Reclassified positions: 243 pawn-on-piece cases", heading),
                  Paragraph("Every row below is outside the original <i>pawn-on-pawn</i> "
                            "theme, though the original legal source record and its "
                            "winning-or-played-game context are retained. The entire "
                            "FEN and original independent verdict are archived in "
                            "STRATEGY_249_VERDICTS.json and STRATEGY_249_CASEBOOK.md.", body)])
    flagged_table = [
        [Paragraph(x,header) for x in ["Global", "Local", "Immutable source ID", "Corrected teaching category"]]
    ]
    for r in flagged:
        flagged_table.append([
            Paragraph(r["global_id"],small),
            Paragraph("%04d" % r["local_number"],small),
            Paragraph(r["immutable_source_id"],small),
            Paragraph("Pawn-on-piece capture; not immediate pawn-vs-pawn tension",small)
        ])
    story.append(style_table(flagged_table))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Scope note: the 243 do not become newly peer-reviewed "
                           "strategic lessons merely through recategorization. "
                           "Consult the independent editorial evidence and secure "
                           "separate expert annotations before final publication.", body))
    doc.build(story)
    buffer.seek(0)
    return PdfReader(buffer)

def main():
    cases, source_rows, original_zip_sha = load_and_verify()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    record = next(x for x in manifest["books"] if x["volume"] == 4 and x["book"] == 9)
    if record["source_zip_sha256"] != original_zip_sha or record["study_records"] != 1000:
        raise RuntimeError("Individual-book manifest does not refer to original source")
    if record["editorial_insert_pages"] if "editorial_insert_pages" in record else False:
        raise RuntimeError("The base standalone book was not regenerated; refusing double insert")
    if not BOOK.exists() or file_sha(BOOK) != record["sha256"]:
        raise RuntimeError("Base Book 9 checksum mismatch")
    baseline_sha = record["sha256"]
    original_bytes = BOOK.read_bytes()
    base = PdfReader(io.BytesIO(original_bytes))
    if len(base.pages) != 1 + record["problem_pages"] + record["solution_pages"]:
        raise RuntimeError("Source chapter page count mismatch")
    extra = make_insert(cases)
    insert_count = len(extra.pages)
    if insert_count < 5:
        raise RuntimeError("Corrective index not properly paginated")
    writer = PdfWriter()
    writer.append(base, pages=[0], import_outline=False)
    writer.append(extra, import_outline=False)
    writer.append(base, pages=(1, len(base.pages)), import_outline=False)
    writer.add_outline_item("Correction - 243 reclassified / six retained", 1)
    writer.add_outline_item("Original 1,000 exercise problems", 1 + insert_count)
    writer.add_outline_item("Original 1,000 exercise solutions",
                            1 + insert_count + record["problem_pages"])
    writer.add_metadata({
        "/Title": "Chess Codex IV Book 09 - Central Pawn Tension (scope-revised reader)",
        "/Subject": "757 pawn-contact exercises, 243 reclassified pawn-on-piece cases; "
                    "1,000 original positions and answers preserved; editorial draft",
    })
    result_bytes = io.BytesIO()
    writer.write(result_bytes)
    result_bytes.seek(0)
    revised = PdfReader(result_bytes)
    if len(revised.pages) != len(base.pages) + insert_count:
        raise RuntimeError("Final page count mismatch")
    # Prove every original drawing/content stream survives the inserted guide
    # (pypdf can reserialize objects, but it must not rewrite their page content).
    for i in range(len(base.pages)):
        new_i = i if i == 0 else i + insert_count
        def stream(page):
            value = page.get_contents()
            return b"" if value is None else value.get_data()
        if sha256(stream(base.pages[i])) != sha256(stream(revised.pages[new_i])):
            raise RuntimeError("Original PDF page content changed at original index %s" % i)
        if tuple(base.pages[i].mediabox) != tuple(revised.pages[new_i].mediabox):
            raise RuntimeError("Original page size changed at original index %s" % i)
    BOOK.write_bytes(result_bytes.getvalue())
    repair_sha = file_sha(BOOK)
    record.update({
        "sha256": repair_sha,
        "bytes": BOOK.stat().st_size,
        "pages": len(revised.pages),
        "editorial_insert_pages": insert_count,
        "original_standalone_pdf_sha256_before_repair": baseline_sha,
        "editorial_scope_status": "243 reclassified, six retained, all original pages preserved; not expert-approved",
        "scope_review_data_sha256": file_sha(REVIEW),
    })
    MANIFEST.write_text(json.dumps(manifest,indent=2) + "\n",encoding="utf-8")
    (DEST/"SHA256SUMS.txt").write_text(
        "".join("%s  %s\n" % (e["sha256"],e["pdf"]) for e in manifest["books"]),
        encoding="utf-8",
    )
    corrected = {
        "label": "Book 9 narrow-theme reader correction, NOT final professional chess approval",
        "source_review": REVIEW.relative_to(ROOT).as_posix(),
        "source_review_sha256": file_sha(REVIEW),
        "original_volume_archive_sha256": original_zip_sha,
        "pre_repair_pdf_sha256": baseline_sha,
        "revised_pdf_sha256": repair_sha,
        "original_book_pages_preserved": len(base.pages),
        "corrective_insert_pages": insert_count,
        "total_studies": 1000,
        "pawn_on_pawn_theme_qualifying": 757,
        "reclassified_without_pawn_contact": 243,
        "mixed_verified_contact_retained": 6,
        "cases": cases
    }
    folder=BOOK.parent
    (folder/"BOOK09_SCOPE_CORRECTIONS.json").write_text(json.dumps(corrected,indent=2)+"\n",encoding="utf-8")
    readme=folder/"README.md"
    text=readme.read_text(encoding="utf-8")
    old="| 09 | Central Tension | 448 | [Open PDF](Book_09_Central_Tension.pdf) |"
    new="| 09 | Central Tension (scope-revised) | %s | [Open revised PDF](Book_09_Central_Tension.pdf) |" % len(revised.pages)
    if old not in text:
        raise RuntimeError("Book 9 volume README changed, cannot safely relink")
    text=text.replace(old,new)
    text += ("\n### Volume IV Book 9 corrective insert\n\n"
             "The [revised Book 9 PDF](Book_09_Central_Tension.pdf) now begins with "
             "a source-grounded corrective guide, then reproduces the same 1,000 "
             "archived problem positions and all original answer pages unchanged. "
             "The guide reclassifies 243 examples as pawn-on-piece tactical "
             "transformations and highlights six mixed cases with actual pawn "
             "contacts; 757 positions meet the chapter's narrow pawn-contact "
             "definition. Source IDs, FENs, per-item dispositions and checksum "
             "provenance: [BOOK09_SCOPE_CORRECTIONS.json](BOOK09_SCOPE_CORRECTIONS.json). "
             "This is thematic correction, not independent best-move or expert "
             "annotation clearance.\n")
    readme.write_text(text,encoding="utf-8")
    parent_index=DEST/"README.md"
    p=parent_index.read_text(encoding="utf-8")
    marker="## Volume IV"
    notice=("[**Volume IV, Book 9 scope-corrected**](volume-04-strategy/"
            "Book_09_Central_Tension.pdf): 243 pawn-on-piece cases relabeled "
            "in the reader guide; six mixed cases clarified. Source problems "
            "and solutions preserved; [crosswalk](volume-04-strategy/"
            "BOOK09_SCOPE_CORRECTIONS.json). This is not final independent "
            "strategic approval.\n\n")
    if marker not in p:
        raise RuntimeError("Main index volume IV anchor missing")
    parent_index.write_text(p.replace(marker,notice+marker,1),encoding="utf-8")
    print("PASS: 249 reviewed case IDs match original FEN and source position")
    print("PASS: independently verified 757 pawn contacts, 243 reclassified, six retained")
    print("PASS: all %s original Book9 reader pages unchanged; %s new guide pages" %
          (len(base.pages),insert_count))
    print("PASS: revised reader SHA256", repair_sha, "new pages",len(revised.pages))
    return 0

if __name__ == "__main__":
    sys.exit(main())
