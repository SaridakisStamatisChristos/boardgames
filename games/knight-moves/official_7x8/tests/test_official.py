"""Official 7x8 rules regression and bounded completeness checks.

Manufacturer Figure 1: b1-f1/d1, b8-f8/d8.
Manual note 3: only an OPPONENT block obstructs a sphere pass.
"""
from __future__ import annotations
import hashlib
import json
from math import comb
from pathlib import Path
import random
import sys
import tempfile
import unittest

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE))
from engine import (Board, Move, SIZE, HEIGHT, BOARD_CELLS, apply_move,
                    canonical_key, legal_moves, line_clear, model_specification,
                    notation, official_opening, render, solve, square, transform,
                    winning_first_moves)
from reachability import explore, state_key
from coverage import (TOTAL_NOMINAL_STATES,TOTAL_LAYOUTS,
                      unrank_layout,rank_layout,scan_shard)
from audit_coverage import audit


def made(p0,p1,s0,s1,turn=0):
    return Board((tuple(sorted(map(square,p0))),tuple(sorted(map(square,p1)))),
                 (square(s0),square(s1)),turn)


class OfficialBoardTests(unittest.TestCase):
    def test_dimensions_and_home_ranks(self):
        self.assertEqual((SIZE,HEIGHT,BOARD_CELLS),(7,8,56))
        self.assertEqual(square('g8'),55)
        self.assertEqual(square('a8'),49)
        self.assertEqual(notation(55),'g8')
        for bad in ['a0','g9','h8','a10']:
            with self.assertRaises(ValueError):
                square(bad)

    def test_official_figure_one_start(self):
        opening=official_opening()
        fixture=Board.from_dict(json.loads((BASE/'data/official_opening.json').read_text()))
        self.assertEqual(fixture,opening)
        self.assertEqual(opening.to_dict()['blocks'],[['b1','c1','d1','e1','f1'],
                                                     ['b8','c8','d8','e8','f8']])
        self.assertEqual(opening.to_dict()['spheres'],['d1','d8'])
        self.assertEqual(opening.winner(),None)
        self.assertEqual(len(render(opening).splitlines()),10)

    def test_source_pass_over_own_block(self):
        b=official_opening()
        # Friendly c1 between d1 and b1 is NOT an obstacle.
        self.assertTrue(line_clear(square('d1'),square('b1'),b.occupied(),
                                   enemy=frozenset(b.blocks[1])))
        self.assertFalse(line_clear(square('d1'),square('b1'),b.occupied(),
                                    mode='all'))
        self.assertIn(Move('sphere',(square('d1'),square('b1'))),legal_moves(b))
        self.assertNotIn(Move('sphere',(square('d1'),square('b1'))),legal_moves(b,'all'))

    def test_source_enemy_block_stops_sphere(self):
        b=made(('a1','c3','e5','g7','f2'),
               ('b2','b8','c8','e8','f8'),'a1','c8')
        self.assertFalse(line_clear(square('a1'),square('c3'),b.occupied(),
                                    enemy=frozenset(b.blocks[1])))
        # A knight jump can ignore occupied squares it passes over.
        self.assertIn(Move('block',(square('c3'),square('b5'))),legal_moves(b))

    def test_arbitrary_direct_line(self):
        b=made(('a1','c4','f5','d6','g7'),('b2','b8','c8','e8','f8'),
               'a1','c8')
        self.assertTrue(line_clear(square('a1'),square('c4'),b.occupied(),
                                   enemy=frozenset(b.blocks[1])))
        self.assertIn(Move('sphere',(square('a1'),square('c4'))),legal_moves(b))

    def test_white_and_black_win_on_opposite_eighth_rank(self):
        b=made(('a1','c3','g7','e5','f2'),('b8','c8','d8','e8','f8'),
               'g7','d8')
        self.assertIsNone(b.winner())  # 7th rank isn't final goal
        white=made(('a1','c3','g8','e5','f2'),('b7','c8','d8','e8','f8'),
                   'g8','d8',1)
        self.assertEqual(white.winner(),0)
        self.assertEqual(legal_moves(white),())
        black=made(('a1','c3','g7','e5','f2'),('a2','c1','d8','e8','f8'),
                   'a1','c1',0)
        self.assertEqual(black.winner(),1)
        self.assertEqual(legal_moves(black),())

    def test_frozen_sphere_block_and_knight_moves(self):
        start=official_opening()
        self.assertIn(Move('block',(square('b1'),square('c3'))),legal_moves(start))
        self.assertNotIn(Move('block',(square('d1'),square('c3'))),legal_moves(start))
        with self.assertRaises(ValueError):
            apply_move(start,Move('block',(square('d1'),square('c3'))))
        after=apply_move(start,Move('block',(square('b1'),square('c3'))))
        self.assertEqual(after.to_move,1)
        self.assertIn(square('c3'),after.blocks[0])

    def test_model_spec_and_repetition_flag(self):
        model=model_specification()
        self.assertEqual(model['sphere_pass_blockers'],'opponent_blocks_only')
        self.assertEqual(model['columns'],7)
        self.assertEqual(model['ranks'],8)
        self.assertIn('repetition',model['unresolved_conventions'])

    def test_symmetries_dont_change_game_value(self):
        state=official_opening()
        for label in ('identity','mirror_lr','flip_ud_swap','rotate180_swap'):
            t=transform(state,label)
            self.assertEqual(canonical_key(state),canonical_key(t))
            self.assertEqual(len(legal_moves(state)),len(legal_moves(t)))
            self.assertEqual(solve(state,1).value,solve(t,1).value)

    def test_search_depth_0_is_not_draw(self):
        self.assertEqual(solve(official_opening(),0).to_dict()['status'],'UNRESOLVED')


class OfficialCoverageTests(unittest.TestCase):
    def test_denominator_correct_7x8(self):
        self.assertEqual(TOTAL_LAYOUTS,comb(56,5)*comb(51,5))
        self.assertEqual(TOTAL_NOMINAL_STATES,448648848648000)

    def test_layout_rank_inversion(self):
        choices=[0,1,17,TOTAL_LAYOUTS-1]+[
            random.Random(i).randrange(TOTAL_LAYOUTS) for i in range(30)]
        for rank in choices:
            b=unrank_layout(rank)
            self.assertEqual(rank_layout(b),rank)
            self.assertEqual(len(set(b[0]+b[1])),10)
            self.assertLess(max(b[0]+b[1]),56)

    def test_small_exact_nominal_shard_and_audit(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            a=scan_shard(3000,1,root/'a.jsonl')
            b=scan_shard(3001,1,root/'b.jsonl')
            self.assertEqual(a['classifications']['nominal_examined'],50)
            self.assertEqual(b['classifications']['nominal_examined'],50)
            self.assertTrue(a['official_rules_and_opening_confirmed'])
            result=audit([root/'a.manifest.json',root/'b.manifest.json'],3000,2)
            self.assertTrue(result['verified_complete_for_target_scope'])
            self.assertFalse(result['entire_nominal_state_space_covered'])
            self.assertFalse(result['official_game_coverage_claimed'])
            (root/'b.jsonl').unlink()
            self.assertFalse(audit([root/'a.manifest.json',root/'b.manifest.json'],
                                   3000,2)['verified_complete_for_target_scope'])

    def test_bfs_replays_from_manufacturer_opening(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'positions.jsonl'
            report=explore(official_opening(),2,20000,out)
            self.assertTrue(report['requested_depth_completely_explored'])
            self.assertTrue(report['opening_confirmed_official'])
            rows={p['state_id']:p for p in map(json.loads,out.read_text().splitlines())}
            self.assertEqual(len(rows),report['distinct_states_seen'])
            self.assertEqual(rows[state_key(official_opening())]['depth'],0)
            self.assertEqual(hashlib.sha256(out.read_bytes()).hexdigest(),
                             report['sha256_jsonl'])
            for sid,item in rows.items():
                state=Board.from_dict(item['board'])
                self.assertEqual(state_key(state),sid)
                if item['depth']>0:
                    parent=Board.from_dict(rows[item['parent_id']]['board'])
                    move=next(m for m in legal_moves(parent)
                              if str(m)==item['parent_move'])
                    self.assertEqual(apply_move(parent,move),state)

    def test_bfs_budget_cannot_claim_complete(self):
        with tempfile.TemporaryDirectory() as d:
            report=explore(official_opening(),3,5,Path(d)/'short.jsonl')
            self.assertFalse(report['requested_depth_completely_explored'])
            self.assertLessEqual(report['complete_through_depth'],2)


if __name__=='__main__':
    unittest.main()
