import json
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from knight_moves import (Board, Move, apply_move, canonical_key, legal_moves,
                          line_clear, notation, puzzle_id, render, solve,
                          square, transform, winning_first_moves)
from generate import generate, random_layout


def board(p0, p1, s0, s1, who=0):
    return Board((tuple(sorted(map(square, p0))), tuple(sorted(map(square, p1)))),
                 (square(s0), square(s1)), who)


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.b = board(('a1', 'b2', 'd3', 'f4', 'g5'),
                       ('a7', 'b6', 'd5', 'f6', 'g7'), 'a1', 'a7')

    def test_notation_roundtrip(self):
        for i in range(49):
            self.assertEqual(square(notation(i)), i)
        for bad in ('a0', 'h1', 'a8', 'a10', '', 'A1'):
            with self.assertRaises(ValueError):
                square(bad)

    def test_validation_and_roundtrip(self):
        self.assertEqual(Board.from_dict(self.b.to_dict()), self.b)
        with self.assertRaises(ValueError):
            board(('a1', 'b2', 'd3', 'f4', 'g5'),
                  ('a1', 'b6', 'd5', 'f6', 'g7'), 'a1', 'a1')
        self.assertEqual(json.loads(json.dumps(self.b.to_dict())), self.b.to_dict())

    def test_knight_jumps_and_frozen_sphere(self):
        moves = legal_moves(self.b)
        self.assertFalse(any(m.kind == 'block' and m.path[0] == square('a1') for m in moves))
        self.assertIn(Move('block', (square('b2'), square('c4'))), moves)
        with self.assertRaises(ValueError):
            apply_move(self.b, Move('block', (square('a1'), square('b3'))))
        child = apply_move(self.b, Move('block', (square('b2'), square('c4'))))
        self.assertEqual(child.to_move, 1)
        self.assertIn(square('c4'), child.blocks[0])

    def test_straight_segments_and_blocker_modes(self):
        s, d = square('a1'), square('a4')
        self.assertFalse(line_clear(s, d, frozenset({square('a2')})))
        self.assertTrue(line_clear(s, d, frozenset({square('a2')}), 'enemy', frozenset()))
        self.assertFalse(line_clear(s, d, frozenset({square('a2')}), 'enemy',
                                    frozenset({square('a2')})))
        self.assertTrue(line_clear(square('a1'), square('c4'), frozenset()))
        self.assertFalse(line_clear(s, s, frozenset()))
        with self.assertRaises(ValueError):
            line_clear(s, d, frozenset(), 'unrecognized')

    def test_multi_hop_and_goal_stops(self):
        b = board(('a1', 'a3', 'c5', 'e7', 'f4'),
                  ('b3', 'c4', 'g1', 'g3', 'g6'), 'a1', 'g6')
        moves = legal_moves(b)
        winning = [m for m in moves if m.kind == 'sphere' and m.path[-1] == square('e7')]
        self.assertTrue(winning)
        self.assertTrue(any(len(m.path) >= 3 for m in winning))
        for m in winning:
            reached = apply_move(b, m)
            self.assertEqual(reached.winner(), 0)
            self.assertEqual(legal_moves(reached), ())

    def test_forced_win_one_ply(self):
        b = board(('a1', 'b3', 'c5', 'e7', 'f4'),
                  ('a7', 'g7', 'f6', 'b6', 'e5'), 'a1', 'a7')
        result = solve(b, 1)
        self.assertEqual(result.value, 1)
        self.assertEqual(len(result.line), 1)
        self.assertTrue(winning_first_moves(b, 1))
        self.assertEqual(solve(b, 0).value, 0)

    def test_unresolved_not_declared_loss(self):
        self.assertEqual(solve(self.b, 0).to_dict()['status'], 'UNRESOLVED')

    def test_symmetries_preserve_legality_and_wins(self):
        for seed in range(7):
            b = random_layout(random.Random(seed))
            if b.winner() is not None:
                continue
            for kind in ('identity', 'mirror_lr', 'flip_ud_swap', 'rotate180_swap'):
                t = transform(b, kind)
                self.assertEqual(b.winner() is not None, t.winner() is not None)
                self.assertEqual(len(legal_moves(b)), len(legal_moves(t)))
                self.assertEqual(canonical_key(b), canonical_key(t))
                self.assertEqual(puzzle_id(b), puzzle_id(t))
                self.assertEqual(solve(b, 1).value, solve(t, 1).value)

    def test_generator_determinism_and_verification(self):
        a, stats = generate(100, 5, 1, 123)
        b, copy = generate(100, 5, 1, 123)
        self.assertEqual(a, b)
        self.assertEqual(stats, copy)
        self.assertEqual(len({p['id'] for p in a}), len(a))
        for p in a:
            pos = Board.from_dict(p['board'])
            self.assertEqual(solve(pos, 1).value, 1)
            self.assertEqual(len(winning_first_moves(pos, 1)), 1)


if __name__ == '__main__':
    unittest.main()
