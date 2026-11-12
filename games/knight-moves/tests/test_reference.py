"""Separate reference path oracle and bounded minimax cross-checks."""
import random
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from knight_moves import Board, apply_move, legal_moves, solve, SIZE
from generate import random_layout
from generate_deep import generate_deep


def reference_clear(a, b, obstructed):
    """Independent lattice cross-product test, not the production gcd code."""
    ra, ca = divmod(a, SIZE)
    rb, cb = divmod(b, SIZE)
    return not any((min(ra, rb) < pr < max(ra, rb) or ra == rb == pr) and
                   (min(ca, cb) < pc < max(ca, cb) or ca == cb == pc) and
                   (pr-ra)*(cb-ca) == (pc-ca)*(rb-ra)
                   for pos in obstructed if pos not in (a,b)
                   for pr, pc in [divmod(pos, SIZE)])


def reference_endpoints(state, mode='all'):
    """Exhaustively enumerate simple sphere routes over the five owned blocks."""
    who = state.to_move
    owned = state.blocks[who]
    obstacles = state.occupied() if mode == 'all' else set(state.blocks[1-who])
    goal = SIZE-1 if who == 0 else 0
    origin = state.spheres[who]
    seen = set()
    stack = [(origin, frozenset((origin,)))]
    while stack:
        current, visited = stack.pop()
        for nxt in owned:
            if nxt in visited or not reference_clear(current, nxt, obstacles):
                continue
            seen.add(nxt)
            if nxt // SIZE != goal:
                stack.append((nxt, visited | frozenset((nxt,))))
    return seen


def brute_minimax(state, plies):
    winner = state.winner()
    if winner is not None:
        return 1 if winner == state.to_move else -1
    if plies == 0:
        return 0
    moves = legal_moves(state)
    if not moves:
        return 0
    return max(-brute_minimax(apply_move(state, move), plies - 1) for move in moves)


class ReferenceTests(unittest.TestCase):
    def test_sphere_reachability_versus_independent_oracle(self):
        for seed in range(40):
            b = random_layout(random.Random(seed * 13))
            for mode in ('all', 'enemy'):
                actual = {m.path[-1] for m in legal_moves(b, mode) if m.kind == 'sphere'}
                self.assertEqual(reference_endpoints(b, mode), actual, (seed, mode))

    def test_each_generated_path_is_simple_and_geometrically_clear(self):
        for seed in range(25):
            b = random_layout(random.Random(seed))
            for m in legal_moves(b):
                if m.kind != 'sphere':
                    continue
                self.assertEqual(len(m.path), len(set(m.path)))
                for a, c in zip(m.path, m.path[1:]):
                    self.assertTrue(reference_clear(a, c, b.occupied()))

    def test_bounded_minimax_agrees_with_reference_enumerator(self):
        for seed in range(10):
            b = random_layout(random.Random(seed+1000))
            for depth in (0, 1, 2):
                self.assertEqual(solve(b, depth).value, brute_minimax(b, depth))

    def test_three_ply_certificates_replay(self):
        puzzles, stats = generate_deep(175, 8, 3, 10268)
        self.assertEqual(len(puzzles), 8)
        self.assertEqual(stats['sampled'], 155)
        for p in puzzles:
            b = Board.from_dict(p['board'])
            self.assertEqual(solve(b,1).value, 0)
            self.assertEqual(solve(b,3).value, 1)
            opts = [m for m in legal_moves(b) if str(m) == p['unique_winning_first_move']]
            self.assertEqual(len(opts), 1)
            after_first = apply_move(b, opts[0])
            self.assertEqual(len(legal_moves(after_first)), p['opponent_reply_count'])
            self.assertEqual(len(p['reply_defence_certificates']), p['opponent_reply_count'])
            for response, refutation in p['reply_defence_certificates']:
                m = next(m for m in legal_moves(after_first) if str(m) == response)
                reply_state = apply_move(after_first, m)
                win = next(m for m in legal_moves(reply_state) if str(m) == refutation)
                self.assertEqual(apply_move(reply_state, win).winner(), b.to_move)


if __name__ == '__main__':
    unittest.main()
