"""Reproducible count of *reached* tactical Knight Moves puzzles (7x8).

Every candidate state has an actual legal-play witness from the source-verified
opening. Counts cover ONLY the finite deterministic playout sample; they are
never described as all reachable puzzles in the game.
"""
from __future__ import annotations
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import random

from engine import (Board, Move, HEIGHT, SIZE, KNIGHT_DELTAS,
                    apply_move, canonical_key, legal_moves,
                    model_specification, official_opening, puzzle_id)

SCHEMA = "KNIGHT-MOVES-TACTICAL-COUNT-v1"


@lru_cache(maxsize=200000)
def immediate_wins(board: Board) -> tuple[Move, ...]:
    """Winning first moves (one per resulting position) in precisely one ply."""
    who = board.to_move
    goal = HEIGHT - 1 if who == 0 else 0
    return tuple(m for m in legal_moves(board) if
                 m.kind == 'sphere' and m.path[-1] // SIZE == goal)


def goal_block_reachable_with_one_knight(board: Board) -> bool:
    """Necessary and easily checked gate for a win within 3 plies.

    Opponent never moves your blocks. To win by your next turn, you must
    already own a goal block or be able to put one on the goal rank NOW.
    """
    who = board.to_move
    goal = HEIGHT - 1 if who == 0 else 0
    if any(p // SIZE == goal for p in board.blocks[who]):
        return True
    if board.winner() is not None:
        return False
    for m in legal_moves(board):
        if m.kind == 'block' and m.path[-1] // SIZE == goal:
            return True
    return False


def forced_three_ply_first_moves(board: Board) -> tuple[tuple[Move, tuple[tuple[Move, Move], ...]], ...]:
    """Direct adversarial proof of win within 3 plies with reply certificates.

    Deliberately reject branches without legal replies: no-move adjudication
    is unspecified in the manufacturer's rules. This is a sound subset of
    provable 3-ply wins, not a claim that missing cases are proven draws.
    """
    if immediate_wins(board) or not goal_block_reachable_with_one_knight(board):
        return ()
    winners = []
    for first in legal_moves(board):
        after_first = apply_move(board, first)
        replies = legal_moves(after_first)
        if not replies:
            continue
        certificate = []
        for reply in replies:
            after_reply = apply_move(after_first, reply)
            answers = immediate_wins(after_reply)
            if not answers:
                break
            certificate.append((reply, answers[0]))
        else:
            winners.append((first, tuple(certificate)))
    return tuple(winners)


def _goal_progress(who: int, index: int) -> int:
    rank = index // SIZE
    return rank if who == 0 else HEIGHT - 1 - rank


def choose_move(board: Board, rng: random.Random) -> Move | None:
    """Deterministic, explicitly biased *legal* playout policy (not uniform).

    Prefer forward block moves to reach interesting situations faster while
    retaining random exploration. This sampling bias is disclosed.
    """
    moves = legal_moves(board)
    if not moves:
        return None
    who = board.to_move
    weights = []
    for move in moves:
        if move.kind == 'block':
            gain = _goal_progress(who, move.path[-1]) - _goal_progress(who, move.path[0])
            score = max(1, 2 + 6 * gain)
        else:
            gain = _goal_progress(who, move.path[-1]) - _goal_progress(who, move.path[0])
            score = max(1, 2 + 3 * gain)
            if move.path[-1] // SIZE == (HEIGHT-1 if who == 0 else 0):
                score += 20
        weights.append(score)
    return rng.choices(moves, weights=weights, k=1)[0]


def sample_positions(rollouts: int, max_plies: int, seed: int) -> tuple[dict[Board, tuple[str, ...]], dict]:
    if rollouts < 1 or max_plies < 0:
        raise ValueError("rollouts >= 1, max_plies >= 0 required")
    rng = random.Random(seed)
    seen: dict[Board, tuple[str, ...]] = {}
    endings = Counter()
    total_visits = 0
    for _ in range(rollouts):
        board = official_opening()
        path: tuple[str, ...] = ()
        for depth in range(max_plies + 1):
            total_visits += 1
            if board not in seen or len(path) < len(seen[board]):
                seen[board] = path
            if board.winner() is not None:
                endings['terminal'] += 1
                break
            if depth == max_plies:
                endings['ply_limit'] += 1
                break
            move = choose_move(board, rng)
            if move is None:
                endings['no_legal_move'] += 1
                break
            board = apply_move(board, move)
            path = path + (str(move),)
    return seen, {"visits": total_visits, "distinct_visited_states": len(seen),
                  "rollout_endings": dict(sorted(endings.items()))}


def count_puzzles(rollouts: int, max_plies: int, seed: int, output: Path) -> dict:
    visited, stats = sample_positions(rollouts, max_plies, seed)
    records = []
    raw_candidates = Counter()
    deduped_candidates = Counter()
    considered = 0
    win1_states = set()
    win3_states = set()
    win1_unique = set()
    win3_unique = set()
    all_distinct_symmetry_keys = set()
    depth_profile = Counter()

    # Iteration by first-reached depth, then canonical state, ensures stable records.
    items = sorted(visited.items(), key=lambda it: (len(it[1]), canonical_key(it[0])))
    for board, witness in items:
        if board.winner() is not None:
            continue
        considered += 1
        depth_profile[len(witness)] += 1
        canon = canonical_key(board)
        all_distinct_symmetry_keys.add(canon)
        wins1 = immediate_wins(board)
        firstkind = None
        chosen_solutions = []
        if wins1:
            raw_candidates['win_in_one'] += 1
            win1_states.add(canon)
            if len(wins1) == 1:
                win1_unique.add(canon)
                firstkind = 'win_in_one_unique_first'
                chosen_solutions = [{"first": str(wins1[0]), "reply_certificates": []}]
            else:
                firstkind = 'win_in_one_multiple_firsts'
                chosen_solutions = [{"first": str(m), "reply_certificates": []} for m in wins1]
        elif goal_block_reachable_with_one_knight(board):
            possible = forced_three_ply_first_moves(board)
            if possible:
                raw_candidates['win_in_three_no_immediate_win'] += 1
                win3_states.add(canon)
                if len(possible) == 1:
                    win3_unique.add(canon)
                    firstkind = 'win_in_three_unique_first'
                    entry = possible[0]
                    chosen_solutions = [{"first": str(entry[0]),
                                         "reply_certificates": [[str(reply), str(answer)]
                                                                for reply, answer in entry[1]]}]
                else:
                    firstkind = 'win_in_three_multiple_firsts'
                    chosen_solutions = [
                        {"first": str(m), "reply_certificates": [[str(reply), str(answer)]
                                                                for reply, answer in cert]}
                        for m, cert in possible
                    ]
        if firstkind is not None and (firstkind,canon) not in deduped_candidates:
            # Only one output record per (category, symmetry orbit).
            deduped_candidates[(firstkind,canon)] = 1
            records.append({
                "puzzle_id": puzzle_id(board),
                "category": firstkind,
                "board": board.to_dict(),
                "witness_from_official_opening": list(witness),
                "witness_plies": len(witness),
                "solutions": chosen_solutions,
                "model": model_specification()['model_id']
            })

    output.parent.mkdir(parents=True, exist_ok=True)
    contents = "".join(json.dumps(r, sort_keys=True, separators=(',', ':')) + '\n'
                       for r in records)
    output.write_text(contents, encoding='utf-8', newline='\n')
    manifest = {
        "schema": SCHEMA,
        "model": model_specification()['model_id'],
        "source_opening": official_opening().to_dict(),
        "rollouts": rollouts,
        "max_plies": max_plies,
        "seed": seed,
        "sampling_policy": "weighted seeded legal playout, forward knight-block moves favored; not uniform",
        "sample_full_global_coverage": False,
        "sample_complete_analysis": True,
        "finite_horizon_semantics": "1-ply win or 3-ply forced win (no earlier win); no-move stays unresolved",
        **stats,
        "nonterminal_visited_states": considered,
        "nonterminal_symmetry_orbits_visited": len(all_distinct_symmetry_keys),
        "visited_depth_profile": {str(k): v for k,v in sorted(depth_profile.items())},
        "counted_raw_winning_state_cases": dict(sorted(raw_candidates.items())),
        "distinct_symmetry_orbits_with_one_ply_win": len(win1_states),
        "distinct_symmetry_orbits_with_three_ply_win_no_immediate_win": len(win3_states),
        "distinct_symmetry_orbits_with_unique_first_win_in_one": len(win1_unique),
        "distinct_symmetry_orbits_with_unique_first_win_in_three": len(win3_unique),
        "exported_puzzle_records": len(records),
        "sha256_jsonl": sha256(contents.encode('utf-8')).hexdigest(),
        "output_filename": output.name,
        "claim_limit": "These are exact counts AMONG THE STATED SAMPLED REACHABLE POSITIONS, not total game puzzles."
    }
    output.with_suffix('.manifest.json').write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    return manifest


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--rollouts', type=int, default=128)
    ap.add_argument('--max-plies', type=int, default=20)
    ap.add_argument('--seed', type=int, default=20261112)
    ap.add_argument('--output', type=Path, default=Path('data/count_sample.jsonl'))
    args = ap.parse_args()
    print(json.dumps(count_puzzles(args.rollouts,args.max_plies,args.seed,args.output),
                     sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
