"""Seeded, symmetry-deduplicated sample generator; NOT a global census."""
from __future__ import annotations
import argparse
import json
import random
from pathlib import Path
from knight_moves import (BLOCKS_PER_SIDE, SIZE, Board, canonical_key,
                          puzzle_id, solve, winning_first_moves)


def random_layout(rng: random.Random) -> Board:
    slots = rng.sample(range(SIZE * SIZE), 2 * BLOCKS_PER_SIDE)
    p0 = tuple(sorted(slots[:BLOCKS_PER_SIDE]))
    p1 = tuple(sorted(slots[BLOCKS_PER_SIDE:]))
    # Choose spheres away from their respective goal edges: sampled positions
    # are nonterminal. This is NOT uniform over all nominal board layouts.
    eligible0 = [p for p in p0 if p // SIZE != SIZE - 1]
    eligible1 = [p for p in p1 if p // SIZE != 0]
    if not eligible0 or not eligible1:
        return random_layout(rng)
    return Board((p0, p1), (rng.choice(eligible0), rng.choice(eligible1)), rng.randrange(2))


def generate(samples: int, target: int, depth_plies: int, seed: int,
             mode: str = 'all', unique_first: bool = True) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    accepted: list[dict] = []
    seen: set[str] = set()
    stats = {'seed': seed, 'samples_requested': samples, 'sampled': 0,
             'nonterminal_unique': 0, 'proven_wins': 0, 'accepted': 0,
             'depth_plies': depth_plies, 'mode': mode,
             'unique_first_move_required': unique_first,
             'provenance': 'random nonterminal layout-valid positions (conditional sphere sampling); reachability not checked'}
    for _ in range(samples):
        board = random_layout(rng)
        stats['sampled'] += 1
        if board.winner() is not None:
            continue
        key = canonical_key(board)
        if key in seen:
            continue
        seen.add(key)
        stats['nonterminal_unique'] += 1
        outcome = solve(board, depth_plies, mode)
        if outcome.value != 1:
            continue
        stats['proven_wins'] += 1
        first = winning_first_moves(board, depth_plies, mode)
        if unique_first and len(first) != 1:
            continue
        accepted.append({'id': puzzle_id(board), 'board': board.to_dict(),
                         'status': 'PROVEN_WIN_WITHIN_HORIZON',
                         'depth_plies': depth_plies,
                         'winning_first_moves': [str(move) for move in first],
                         'solution_line': [str(move) for move in outcome.line],
                         'symmetry_canonical': key,
                         'reachable_from_official_opening': 'NOT_ESTABLISHED'})
        if len(accepted) >= target:
            break
    stats['accepted'] = len(accepted)
    return accepted, stats


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('--samples', type=int, default=250)
    p.add_argument('--target', type=int, default=10)
    p.add_argument('--depth', type=int, default=1, help='half-turns (plies)')
    p.add_argument('--seed', type=int, default=20261112)
    p.add_argument('--mode', choices=['all', 'enemy'], default='all')
    p.add_argument('--output', type=Path, default=Path('data/puzzles.jsonl'))
    args = p.parse_args()
    if args.samples < 0 or args.target < 1 or args.depth < 1:
        p.error('samples >= 0; target, depth >= 1')
    puzzles, stats = generate(args.samples, args.target, args.depth,
                              args.seed, args.mode)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(''.join(json.dumps(x, sort_keys=True) + '\n' for x in puzzles),
                           encoding='utf-8')
    args.output.with_suffix('.manifest.json').write_text(
        json.dumps(stats, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps(stats, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
