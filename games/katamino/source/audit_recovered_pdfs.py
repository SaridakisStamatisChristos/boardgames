#!/usr/bin/env python3
"""Audit the four original Katamino PDF files without altering them.

Requires: pip install pymupdf
Usage: python audit_recovered_pdfs.py /path/to/pdf-directory

This audits PDF contents and pairwise puzzle IDs. It does NOT prove
that an independent solver enumerated the exact-cover puzzles.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError as exc:
    raise SystemExit("Install dependency: python -m pip install pymupdf") from exc

EXPECTED = {
    "Katamino_Starter_500_Challenges.pdf": (
        50, 258504, "5950ba06a96e814c8318e6bb6f1e70bda6bce28b45a46e77fc797b327b7fcb34", 500
    ),
    "Katamino_Starter_500_Solutions.pdf": (
        50, 428854, "712004cf2502d516e0ffc2125b6353f9346ebc35322df4179bedfd034ae26954", 500
    ),
    "Katamino_All_3000_Challenges.pdf": (
        257, 1448985, "df482cde585e73bb9b4f922f975695ab9664edf5ab4fd47790189c3be3ee6ced", 3000
    ),
    "Katamino_All_3000_Solutions.pdf": (
        257, 2217710, "23af6dd277111290434a0cadfa667776e1c9ee87be3208abc72a2be3177dc972", 3000
    ),
}
ID_PATTERN = re.compile(r"(?m)^([AB]\d{2}-\d{3}(?:-[A-Z])?)$")


def inspect(path: Path) -> list[str]:
    expected_pages, expected_bytes, expected_hash, expected_ids = EXPECTED[path.name]
    raw = path.read_bytes()
    assert len(raw) == expected_bytes, f"{path.name}: unexpected byte length"
    assert hashlib.sha256(raw).hexdigest() == expected_hash, f"{path.name}: checksum mismatch"
    with fitz.open(path) as pdf:
        assert len(pdf) == expected_pages, f"{path.name}: page count mismatch"
        ids = []
        for page in pdf:
            ids.extend(ID_PATTERN.findall(page.get_text()))
    assert len(ids) == expected_ids, (path.name, "IDs", len(ids))
    assert len(set(ids)) == len(ids), (path.name, "duplicate IDs")
    return ids


def main() -> None:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    all_ids = {}
    for name in EXPECTED:
        path = root / name
        assert path.is_file(), f"Missing: {path}"
        ids = inspect(path)
        all_ids[name] = ids
        print("OK", name, len(ids), "distinct challenge IDs")
    assert all_ids["Katamino_Starter_500_Challenges.pdf"] == all_ids["Katamino_Starter_500_Solutions.pdf"]
    assert all_ids["Katamino_All_3000_Challenges.pdf"] == all_ids["Katamino_All_3000_Solutions.pdf"]
    full_ids = all_ids["Katamino_All_3000_Challenges.pdf"]
    assert sum(x.startswith("A") for x in full_ids) == 2254
    assert sum(x.startswith("B") for x in full_ids) == 746
    assert set(all_ids["Katamino_Starter_500_Challenges.pdf"]).issubset(full_ids)
    print("PASS: all four binary checksums, PDF page counts, challenge IDs and edition relationships")


if __name__ == "__main__":
    main()
