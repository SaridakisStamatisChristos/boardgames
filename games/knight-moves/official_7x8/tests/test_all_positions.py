"""Independent assertions for exact ALL-position counts (no search required)."""
from __future__ import annotations
from math import comb
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from count_all_positions import (
    nominal_positions, nonterminal_positions,
    left_right_fixed_nonterminal_positions,
    unique_nonterminal_symmetry_classes, report
)
from engine import Board, square, transform


class AllPositionCountTests(unittest.TestCase):
    def test_nominal_by_two_independent_selection_orders(self):
        blocks_first = 2 * 25 * comb(56, 5) * comb(51, 5)
        spheres_first = 2 * 56 * 55 * comb(54, 4) * comb(50, 4)
        self.assertEqual(blocks_first, spheres_first)
        self.assertEqual(nominal_positions(), blocks_first)
        self.assertEqual(blocks_first, 448_648_848_648_000)

    def test_nonterminal_via_disjoint_spheres(self):
        spheres = 49 * 49 - 42
        self.assertEqual(spheres, 2359)
        expected = 2 * spheres * comb(54, 4) * comb(50, 4)
        self.assertEqual(nonterminal_positions(), expected)
        self.assertEqual(expected, 343_624_231_805_400)

    def test_center_file_mirror_burnside(self):
        # Sphere positions: 43 disjoint ordered positions on d1..d7
        # and d2..d8. Remaining singles and pairs are disjoint.
        cases = []
        for cwhite in (0, 2, 4):
            for cblack in (0, 2, 4):
                if cwhite + cblack > 6:
                    continue
                pwhite, pblack = (4-cwhite)//2, (4-cblack)//2
                ways = (
                    comb(6,cwhite) * comb(6-cwhite,cblack) *
                    comb(24,pwhite) * comb(24-pwhite,pblack)
                )
                cases.append(ways)
        self.assertEqual(sum(cases), 304596)
        fixed = 2 * 43 * sum(cases)
        self.assertEqual(left_right_fixed_nonterminal_positions(), fixed)
        self.assertEqual(fixed, 26_195_256)

    def test_goal_preserving_group_and_turn(self):
        state = Board(
            (tuple(sorted(map(square, ['d1','d3','b4','f4','d5']))),
             tuple(sorted(map(square, ['d8','d6','c2','e2','d7'])))),
            (square('d1'),square('d8')),0
        )
        self.assertIsNone(state.winner())
        self.assertEqual(transform(state,'mirror_lr'),state)
        self.assertNotEqual(transform(state,'flip_ud_swap').to_move,state.to_move)
        self.assertNotEqual(transform(state,'rotate180_swap').to_move,state.to_move)
        group = ['identity','mirror_lr','flip_ud_swap','rotate180_swap']
        orbit = set(transform(state,name) for name in group)
        self.assertEqual(len(orbit),2)

    def test_burnside_and_claim_boundary(self):
        self.assertEqual(unique_nonterminal_symmetry_classes(),
                         (nonterminal_positions() +
                          left_right_fixed_nonterminal_positions())//4)
        result = report()
        self.assertEqual(result['nonterminal_symmetry_classes_with_turn'],
                         85_906_064_500_164)
        self.assertIsNone(result['exact_count_of_solvable_puzzles'])
        self.assertIsNone(result['exact_count_of_reachable_positions'])


if __name__ == '__main__':
    unittest.main()
