#!/usr/bin/env python3
"""Build a self-contained offline HTML edition from the canonical archive."""
import csv
import json
from pathlib import Path
import argparse
ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "data" / "capture-atlas-28000"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    cards = []
    for part in range(1, 8):
        with (DATA / f"catalog-part-{part:02}.csv").open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
            if len(rows) != 4000:
                raise ValueError(f"Incorrect shard length: {part}")
            for row in rows:
                number = len(cards) + 1
                if row["card_id"] not in (f"CA-{number:04d}", f"CA-{number:05d}"):
                    raise ValueError(f"Invalid ID at {number}")
                cards.append(dict(id=row["card_id"], n=int(row["piece_count"]), fen=row["board_fen4"],
                                  first=int(row["first_legal_captures"]), solution=row["winning_solution"],
                                  winner=row["winner_piece"], square=row["winner_square"]))
    assert len(cards) == 28000
    payload = json.dumps(cards, separators=(",", ":"), ensure_ascii=True)
    template = (ROOT / "index.template.html").read_text(encoding="utf-8")
    for marker, value in (("/*ENGINE*/", (ROOT / "engine.js").read_text(encoding="utf-8")),
                          ("/*UI*/", (ROOT / "ui.js").read_text(encoding="utf-8")),
                          ("/*CATALOG*/", payload.replace("<", r"\u003c"))):
        if template.count(marker) != 1:
            raise ValueError(f"Missing or duplicated marker {marker}")
        template = template.replace(marker, value)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "capture-atlas.html").write_text(template, encoding="utf-8")
    (args.output / "catalog.json").write_text(payload, encoding="utf-8")
    print(f"Built {len(cards):,} cards: {args.output / 'capture-atlas.html'}")

if __name__ == "__main__":
    main()
