"""Inspect, solve or enumerate from the command line."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from engine import Board, legal_moves, render, solve, winning_first_moves, official_opening


def main() -> None:
    p = argparse.ArgumentParser(description='Knight Moves bounded solver')
    p.add_argument('position', type=Path, nargs='?', default=Path('data/official_opening.json'), help='position JSON; defaults to manufacturer Figure 1')
    p.add_argument('--depth', type=int, default=3, help='search depth in plies')
    p.add_argument('--mode', choices=['enemy', 'all'], default='enemy')
    p.add_argument('--list-moves', action='store_true')
    args = p.parse_args()
    board = Board.from_dict(json.loads(args.position.read_text(encoding='utf-8')))
    print(render(board))
    if args.list_moves:
        print('LEGAL_MOVES:', ', '.join(map(str, legal_moves(board, args.mode))))
    result = solve(board, args.depth, args.mode)
    print(json.dumps(result.to_dict(), indent=2))
    if result.value == 1 and args.depth > 0:
        print('WINNING_FIRST_MOVES:', ', '.join(
            map(str, winning_first_moves(board, args.depth, args.mode))))


if __name__ == '__main__':
    main()
