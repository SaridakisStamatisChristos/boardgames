#!/usr/bin/env python3
"""Build a self-contained offline HTML edition from the canonical archive."""
import csv
import json
import gzip
import hashlib
import io
import subprocess
import sys
import os
import tempfile
from pathlib import Path
import argparse
ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "data" / "capture-atlas-28000"
ATLAS_SHA = "3ec49f8e53dbefd60bb3d8090546c42c05f06ee30f7715f83bbd165bcd585a85"
CENSUS_SHA = "64ff7b9f3988f84b80acdb9c3a5eb550c5dd22b90a6a918b8e57cdb95f3480d8"
FIELDS = ["card_id","piece_count","board_fen4","inventory","first_legal_captures","winning_solution","winner_piece","winner_square","edition"]

def publish(output, files):
    # Stage all generated outputs before replacing existing files. Each rename
    # is atomic; the playable HTML is the final publication marker.
    with tempfile.TemporaryDirectory(prefix=".capture-build-", dir=output) as temp:
        staging = Path(temp)
        for name, value in files.items():
            (staging / name).write_text(value, encoding="utf-8")
        for name in files:
            os.replace(staging / name, output / name)

def read_census(census_path):
    boards = []
    seen = set()
    with gzip.open(census_path, "rt", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["id", "fen4", "inventory", "solution", "final_piece"]:
            raise ValueError("Invalid census header")
        for i, row in enumerate(reader, 1):
            if i > 380390:
                raise ValueError("Census exceeds expected record count")
            if row["id"] != f"4-{i:06d}":
                raise ValueError(f"Incorrect census ID at {i}")
            ranks = row["fen4"].split("/")
            if len(ranks) != 4 or any(len(rank) != 4 for rank in ranks):
                raise ValueError(f"Invalid census layout at {i}")
            board = "".join(reversed(ranks))
            mirror = "".join(board[j:j+4][::-1] for j in range(0, 16, 4))
            if board > mirror or board in seen or any(c not in ".KQRBNP" for c in board) or sum(c != "." for c in board) != 4:
                raise ValueError(f"Invalid or duplicate census board {i}")
            seen.add(board)
            boards.append(board)
    if len(boards) != 380390:
        raise ValueError(f"Incorrect census count: {len(boards)}")
    census = "".join(boards)
    if hashlib.sha256(census.encode("ascii")).hexdigest() != CENSUS_SHA:
        raise ValueError("Canonical census digest mismatch: content or ordering changed")
    return census

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument('--census', type=Path, help='Existing canonical four-piece CSV.gz; otherwise regenerate locally')
    parser.add_argument('--atlas-only', action='store_true', help='Skip census for a fast small build')
    backend = parser.add_mutually_exclusive_group()
    backend.add_argument('--bitboard', action='store_true', help='Use packed bitboard search backend (default)')
    backend.add_argument('--reference', action='store_true', help='Use the original string search backend for fallback and comparison')
    args = parser.parse_args()
    if args.atlas_only and args.census is not None:
        parser.error("--atlas-only and --census cannot be combined")
    cards = []
    canonical = io.StringIO(newline='')
    writer = csv.DictWriter(canonical, fieldnames=FIELDS)
    writer.writeheader()
    for part in range(1, 8):
        with (DATA / f"catalog-part-{part:02}.csv").open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != FIELDS:
                raise ValueError(f'Incorrect atlas header: {part}')
            row_count = 0
            for row in reader:
                row_count += 1
                if row_count > 4000:
                    raise ValueError(f"Incorrect shard length: {part}")
                writer.writerow(row)
                number = len(cards) + 1
                if row["card_id"] not in (f"CA-{number:04d}", f"CA-{number:05d}"):
                    raise ValueError(f"Invalid ID at {number}")
                cards.append(dict(id=row["card_id"], n=int(row["piece_count"]), fen=row["board_fen4"],
                                  first=int(row["first_legal_captures"]), solution=row["winning_solution"],
                                  winner=row["winner_piece"], square=row["winner_square"]))
            if row_count != 4000:
                raise ValueError(f"Incorrect shard length: {part}")
    if len(cards) != 28000 or hashlib.sha256(canonical.getvalue().encode('utf-8')).hexdigest() != ATLAS_SHA:
        raise ValueError('Canonical Atlas digest mismatch')
    args.output.mkdir(parents=True, exist_ok=True)
    census = ""
    if not args.atlas_only:
        census_path = args.census or args.output / "all_380390_solvable_four_piece_positions.csv.gz"
        if args.census is None and not census_path.exists():
            # A killed/failed enumeration must never leave a partial cache at
            # the final path, otherwise all later builds reuse the broken file.
            with tempfile.TemporaryDirectory(prefix=".capture-census-", dir=args.output) as tmp:
                candidate = Path(tmp) / census_path.name
                subprocess.run([sys.executable, str(ROOT.parent / "source" / "exhaustive_four_piece.py"), "--output", str(candidate)], check=True)
                census = read_census(candidate)
                os.replace(candidate, census_path)
        else:
            census = read_census(census_path)
    payload = json.dumps(cards, separators=(",", ":"), ensure_ascii=True)
    template = (ROOT / "index.template.html").read_text(encoding="utf-8")
    engine = (ROOT / "engine.js").read_text(encoding="utf-8")
    if not args.reference:
        engine += "\n" + (ROOT / "experimental" / "bitboard.cjs").read_text(encoding="utf-8")
        template = template.replace("offline edition", "offline edition · bitboard")
    else:
        template = template.replace("offline edition", "offline edition · reference engine")
    for marker, value in (("/*ENGINE*/", engine),
                          ("/*UI*/", (ROOT / "ui.js").read_text(encoding="utf-8")),
                          ("/*PROGRESS*/", (ROOT / "progress.js").read_text(encoding="utf-8")),
                          ("/*WORKER*/", (ROOT / "worker.js").read_text(encoding="utf-8")),
                          ("/*CATALOG*/", payload.replace("<", r"\u003c")),
                          ("/*CENSUS*/", census)):
        if template.count(marker) != 1:
            raise ValueError(f"Missing or duplicated marker {marker}")
        template = template.replace(marker, value)
    args.output.mkdir(parents=True, exist_ok=True)
    publish(args.output, {"census.txt": census, "catalog.json": payload, "capture-atlas.html": template})
    print(f"Built {len(cards):,} cards and {len(census)//16:,} census boards: {args.output / 'capture-atlas.html'}")

if __name__ == "__main__":
    main()
