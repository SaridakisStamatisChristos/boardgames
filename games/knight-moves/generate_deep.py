"""Find nontrivial 3-ply forced-win puzzles with explicit reply certificates.

Sampled layouts are not shown reachable from the official opening.
"""
from __future__ import annotations
import argparse
import json
import random
from pathlib import Path

from knight_moves import (Board, apply_move, canonical_key, legal_moves,
                          puzzle_id, solve, winning_first_moves)
from generate import random_layout


def generate_deep(samples: int, target: int, depth: int, seed: int,
                  mode: str = 'all') -> tuple[list[dict], dict]:
    if depth != 3:
        raise ValueError('current defence-certificate format requires depth=3')
    rng = random.Random(seed)
    puzzles: list[dict] = []
    seen: set[str] = set()
    stats = {'samples_requested': samples, 'sampled': 0,
             'nonterminal_unique': 0, 'without_immediate_win': 0,
             'three_ply_proven_wins': 0, 'accepted': 0,
             'mode': mode, 'seed': seed, 'depth_plies': depth,
             'reachability_verified': False,
             'provenance': 'random nonterminal layout-valid positions; opening reachability unknown'}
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
        if solve(board, 1, mode).value == 1:
            continue
        stats['without_immediate_win'] += 1
        result = solve(board, 3, mode)
        if result.value != 1:
            continue
        stats['three_ply_proven_wins'] += 1
        winning = winning_first_moves(board, 3, mode)
        if len(winning) != 1:
            continue
        first = winning[0]
        after_first = apply_move(board, first, mode)
        replies = legal_moves(after_first, mode)
        if not replies:
            continue
        certificates = []
        for reply in replies:
            after_reply = apply_move(after_first, reply, mode)
            immediate = winning_first_moves(after_reply, 1, mode)
            if not immediate:
                raise AssertionError('minimax result contradicted by reply check')
            certificates.append([str(reply), str(immediate[0])])
        puzzles.append({'id': puzzle_id(board), 'board': board.to_dict(),
                        'depth_plies': 3, 'no_immediate_win': True,
                        'status': 'PROVEN_WIN_WITHIN_HORIZON',
                        'unique_winning_first_move': str(first),
                        'principal_variation': [str(m) for m in result.line],
                        'opponent_reply_count': len(replies),
                        'reply_defence_certificates': certificates,
                        'symmetry_canonical': key,
                        'reachable_from_official_opening': 'NOT_ESTABLISHED'})
        if len(puzzles) >= target:
            break
    stats['accepted'] = len(puzzles)
    return puzzles, stats


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('--samples', type=int, default=300)
    p.add_argument('--target', type=int, default=8)
    p.add_argument('--depth', type=int, default=3)
    p.add_argument('--seed', type=int, default=10268)
    p.add_argument('--mode', choices=['all', 'enemy'], default='all')
    p.add_argument('--output', type=Path, default=Path('data/three_ply.jsonl'))
    args = p.parse_args()
    puzzles, manifest = generate_deep(args.samples, args.target,
                                      args.depth, args.seed, args.mode)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(''.join(json.dumps(x, sort_keys=True) + '\n' for x in puzzles),
                           encoding='utf-8')
    args.output.with_suffix('.manifest.json').write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
