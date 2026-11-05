#!/usr/bin/env python3
"""Verify and assemble the 28,000-card 4×4 Capture Atlas archive.

No proprietary source is needed. The seven checked-in CSV parts are canonical
for the published puzzle records; binaries can be regenerated from this data.
"""
import argparse
import csv
from collections import Counter
from pathlib import Path

MAX_PIECES = {"K": 1, "Q": 1, "R": 2, "B": 2, "N": 2, "P": 2}
EXPECTED_FIELDS = [
    "card_id", "piece_count", "board_fen4", "inventory",
    "first_legal_captures", "winning_solution", "winner_piece",
    "winner_square", "edition"
]

def read_cards(directory):
    paths = sorted(Path(directory).glob("catalog-part-*.csv"))
    if len(paths) != 7:
        raise ValueError(f"Expected exactly 7 shards, found {len(paths)}")
    for part, path in enumerate(paths, 1):
        with path.open(newline="", encoding="utf-8") as fp:
            reader = csv.DictReader(fp)
            if reader.fieldnames != EXPECTED_FIELDS:
                raise ValueError(f"Invalid column order in {path}")
            rows = list(reader)
            if len(rows) != 4000:
                raise ValueError(f"{path} has {len(rows)} records, expected 4000")
            yield from rows

def parse_board(fen):
    rows = fen.split("/")
    if len(rows) != 4 or any(len(r) != 4 for r in rows):
        raise ValueError(f"Invalid 4x4 FEN: {fen}")
    board = list("".join(reversed(rows)))
    if any(c not in ".KQRBNP" for c in board):
        raise ValueError(f"Unknown chess piece in {fen}")
    return board

def coordinate(s):
    if len(s) != 2 or s[0] not in "abcd" or s[1] not in "1234":
        raise ValueError(f"Invalid square: {s}")
    return (int(s[1])-1)*4 + "abcd".index(s[0])

def valid_capture(piece, a, b, board):
    if a == b or board[b] == ".": return False
    x1, y1 = a % 4, a // 4
    x2, y2 = b % 4, b // 4
    dx, dy = x2-x1, y2-y1
    ax, ay = abs(dx), abs(dy)
    if piece == "N": return (ax, ay) in ((1, 2), (2, 1))
    if piece == "P": return dy == 1 and ax == 1
    if piece == "K": return max(ax, ay) == 1
    if piece == "Q": allowed = (ax == ay and ax != 0) or (dx == 0 and dy != 0) or (dy == 0 and dx != 0)
    elif piece == "R": allowed = (dx == 0 and dy != 0) or (dy == 0 and dx != 0)
    elif piece == "B": allowed = ax == ay and ax != 0
    else: raise ValueError(piece)
    if not allowed: return False
    sx, sy = (dx > 0)-(dx < 0), (dy > 0)-(dy < 0)
    x, y = x1+sx, y1+sy
    while (x, y) != (x2, y2):
        if board[y*4+x] != ".": return False
        x, y = x+sx, y+sy
    return True

def canonical(board):
    horizontal = tuple(board[4*r+3-c] for r in range(4) for c in range(4))
    return min(tuple(board), horizontal)

def check_card(card, number):
    if card["card_id"] not in (f"CA-{number:04d}", f"CA-{number:05d}"):
        raise ValueError(f"ID mismatch at {number}: {card['card_id']}")
    board = parse_board(card["board_fen4"])
    counts = Counter(board)
    if any(counts[p] > maximum for p, maximum in MAX_PIECES.items()):
        raise ValueError(f"Piece inventory exceeded in {card['card_id']}")
    n = sum(p != "." for p in board)
    if n != int(card["piece_count"]) or not 4 <= n <= 10:
        raise ValueError(f"Piece count mismatch in {card['card_id']}")
    available = [i for i, p in enumerate(board) if p != "."]
    first_count = sum(valid_capture(board[a], a, b, board) for a in available for b in available)
    if first_count != int(card["first_legal_captures"]):
        raise ValueError(f"Initial capture count mismatch in {card['card_id']}")
    current = board.copy()
    steps = [s.strip() for s in card["winning_solution"].split(";")]
    if len(steps) != n - 1:
        raise ValueError(f"Wrong path length in {card['card_id']}")
    for step in steps:
        piece, arc = step.split()
        fr, to = arc.split("x")
        a, b = coordinate(fr), coordinate(to)
        if current[a] != piece or current[b] == "." or not valid_capture(piece, a, b, current):
            raise ValueError(f"Illegal capture {step} in {card['card_id']}")
        current[b], current[a] = current[a], "."
    survivors = [(i, p) for i, p in enumerate(current) if p != "."]
    if len(survivors) != 1:
        raise ValueError(f"Not a winning line: {card['card_id']}")
    end, survivor = survivors[0]
    if "K" in board and survivor != "K":
        raise ValueError(f"King not preserved in {card['card_id']}")
    if survivor != card["winner_piece"] or end != coordinate(card["winner_square"]):
        raise ValueError(f"Winner mismatch in {card['card_id']}")
    return canonical(board), n

def verify_and_assemble(directory, output=None):
    unique = set()
    histogram = Counter()
    cards = read_cards(directory)
    fp = None
    try:
        if output:
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            fp = open(output, "w", newline="", encoding="utf-8")
            writer = csv.DictWriter(fp, fieldnames=EXPECTED_FIELDS)
            writer.writeheader()
        for i, card in enumerate(cards, 1):
            key, n = check_card(card, i)
            if key in unique:
                raise ValueError(f"Repeated or horizontally mirrored layout: {card['card_id']}")
            unique.add(key)
            histogram[n] += 1
            if fp: writer.writerow(card)
        if len(unique) != 28000 or histogram != Counter({n: 4000 for n in range(4, 11)}):
            raise ValueError(f"Unexpected totals: {len(unique)}, {histogram}")
        print(f"PASS: {len(unique):,} distinct, inventory-valid, replay-verified challenges")
        print("Pieces per tier:", dict(sorted(histogram.items())))
    finally:
        if fp: fp.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path(__file__).resolve().parents[1] / "data" / "capture-atlas-28000")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    verify_and_assemble(args.data, args.output)
