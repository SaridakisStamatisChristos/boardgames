#!/usr/bin/env python3
"""Exhaustive four-piece mirror-reduced census for 4x4 Solitaire Chess.

Generates a compressed CSV with one winning line for each solvable position
under the king-preserving convention; proves completeness by full enumeration.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import argparse
import csv
import gzip
import json
from verify_archive import valid_capture

TYPES = "KQRBNP"
LIMITS = [1, 1, 2, 2, 2, 2]

def mirror(board):
    return tuple(board[4 * row + 3 - col] for row in range(4) for col in range(4))

def allocations(size):
    return (counts for counts in product(*[range(i + 1) for i in LIMITS]) if sum(counts) == size)

def multiset_orders(counts):
    rem = list(counts)
    partial = []
    n = sum(rem)
    def gen():
        if len(partial) == n:
            yield tuple(partial)
            return
        for i in range(len(rem)):
            if rem[i]:
                rem[i] -= 1
                partial.append(TYPES[i])
                yield from gen()
                partial.pop()
                rem[i] += 1
    yield from gen()

@lru_cache(maxsize=300000)
def is_winning(board):
    occ = [i for i, value in enumerate(board) if value != "."]
    if len(occ) == 1:
        return True
    for a in occ:
        for b in occ:
            if board[b] == "K" or not valid_capture(board[a], a, b, board):
                continue
            nxt = list(board)
            nxt[b], nxt[a] = nxt[a], "."
            if is_winning(tuple(nxt)):
                return True
    return False

def sq(index):
    return "abcd"[index % 4] + str(index // 4 + 1)

def board_fen(board):
    return "/".join("".join(board[4*r:4*r+4]) for r in (3, 2, 1, 0))

def winning_path(board):
    current = board
    moves = []
    while sum(item != "." for item in current) > 1:
        occ = [i for i, value in enumerate(current) if value != "."]
        for a in occ:
            for b in occ:
                if current[b] == "K" or not valid_capture(current[a], a, b, current):
                    continue
                nxt = list(current)
                nxt[b], nxt[a] = nxt[a], "."
                nxt = tuple(nxt)
                if is_winning(nxt):
                    moves.append(current[a] + " " + sq(a) + "x" + sq(b))
                    current = nxt
                    break
            else:
                continue
            break
        else:
            raise AssertionError("Could not construct path for winning board")
    if len(moves) != 3 or ("K" in board and "K" not in current):
        raise AssertionError("Incorrect terminal state")
    return " ; ".join(moves)

def build(dest):
    seen = 0
    winning = 0
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(dest, "wt", compresslevel=5, encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["id", "fen4", "inventory", "solution", "final_piece"])
        for counts in allocations(4):
            orders = list(multiset_orders(counts))
            for squares in combinations(range(16), 4):
                for pieces in orders:
                    board = ["."] * 16
                    for pos, piece in zip(squares, pieces):
                        board[pos] = piece
                    board = tuple(board)
                    if board > mirror(board):
                        continue
                    seen += 1
                    if not is_winning(board):
                        continue
                    winning += 1
                    writer.writerow([
                        f"4-{winning:06d}", board_fen(board),
                        "".join(piece for piece in board if piece != "."),
                        winning_path(board), "K" if "K" in board else "variable"
                    ])
            is_winning.cache_clear()
    if (seen, winning) != (797328, 380390):
        raise AssertionError(f"Unexpected census results {(seen, winning)}")
    print(json.dumps({
        "archive": str(dest),
        "mirror_distinct_examined": seen,
        "mirror_distinct_solvable": winning,
        "verified": True,
        "convention": "king survives when present"
    }, indent=2))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=Path("dist/all_380390_solvable_four_piece_positions.csv.gz"))
    args = ap.parse_args()
    build(args.output)
