"""Sandbox tests: source rules, adversarial certificates, independent geometry."""
import json
import math
import random
import sys
import unittest
from collections import deque
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from sandbox_solver import (WIDTH,HEIGHT,N,Move,State,Solver,WIN,LOSS,UNKNOWN,
                            opening,sq,name,moves,play,win_now,clear_enemy,
                            reference_sphere_destinations)


def make(blocks0, blocks1, sphere0, sphere1, turn=0):
    return State(tuple(tuple(sorted(map(sq,side))) for side in (blocks0,blocks1)),
                 tuple(map(sq,(sphere0,sphere1))),turn)


def simple_reference_outcome(state,depth):
    if state.winner() is not None:
        return WIN if state.winner()==state.turn else LOSS
    if depth==0:return UNKNOWN
    allmoves=moves(state)
    if not allmoves:return UNKNOWN
    r=[-simple_reference_outcome(play(state,m),depth-1) for m in allmoves]
    return max(r)


class TestKnightMoves(unittest.TestCase):
    def test_official_figure1_opening(self):
        state=opening()
        expected=State.from_json(json.loads((Path(__file__).resolve().parents[1] / 'data/official_opening.json').read_text()))
        self.assertEqual(state,expected)
        self.assertEqual((WIDTH,HEIGHT,N),(7,8,56))
        self.assertEqual(len(moves(state)),18)
        self.assertEqual(len(win_now(state)),0)

    def test_notation_full_board(self):
        self.assertEqual([sq(name(i)) for i in range(N)],list(range(N)))
        for s in ['h1','a9','a0','a10','A1','']:
            with self.assertRaises(ValueError):sq(s)

    def test_own_block_can_be_crossed_by_sphere(self):
        state=opening()
        self.assertIn(Move('sphere',(sq('d1'),sq('b1'))),moves(state))
        self.assertTrue(clear_enemy(sq('d1'),sq('b1'),state.blocks[1]))

    def test_enemy_block_stops_direct_pass(self):
        state=make(['a1','c3','e5','f6','g7'],['b2','b8','c8','d8','e8'],'a1','d8')
        self.assertFalse(clear_enemy(sq('a1'),sq('c3'),state.blocks[1]))
        self.assertNotIn(sq('c3'),reference_sphere_destinations(state))

    def test_knight_jumps_moving_sphere_block_forbidden(self):
        state=opening()
        self.assertIn(Move('block',(sq('b1'),sq('c3'))),moves(state))
        self.assertNotIn(Move('block',(sq('d1'),sq('c3'))),moves(state))
        with self.assertRaises(ValueError):play(state,Move('block',(sq('d1'),sq('c3'))))

    def test_goals_white_and_black(self):
        w=make(['g8','a1','c3','d5','f6'],['a8','b8','c8','d8','e8'],'g8','d8',1)
        self.assertEqual(w.winner(),0)
        self.assertEqual(moves(w),())
        b=make(['a1','c3','d5','e6','f7'],['c1','b8','c8','d8','e8'],'a1','c1',0)
        self.assertEqual(b.winner(),1)
        self.assertEqual(moves(b),())

    def test_single_ply_win_and_winning_first(self):
        state=make(['a1','b3','d4','g8','e5'],['a8','b8','c8','d8','e8'],'a1','d8')
        self.assertEqual(len(win_now(state)),1)
        sol=Solver(10000)
        out=sol.solve(state,1)
        self.assertEqual(out.value,WIN)
        self.assertEqual([str(m) for m in sol.winning_first_moves(state,1)],['sphere:a1-g8'])
        self.assertEqual(play(state,win_now(state)[0]).winner(),0)

    def test_three_ply_forced_win_certificate(self):
        state=make(['a1','b3','d4','f6','e5'],['a8','b8','c8','d8','e8'],'a1','d8')
        self.assertEqual(len(win_now(state)),0)
        sol=Solver(50000)
        res=sol.solve(state,3)
        self.assertEqual(res.value,WIN)
        w=sol.winning_first_moves(state,3)
        self.assertGreater(len(w),0)
        for first in w:
            after=play(state,first)
            replies=moves(after)
            self.assertTrue(replies)
            for reply in replies:
                after_reply=play(after,reply)
                self.assertTrue(win_now(after_reply), (str(first),str(reply)))

    def test_no_horizon_no_dubious_draw(self):
        self.assertEqual(Solver(500).solve(opening(),0).value,UNKNOWN)
        self.assertEqual(Solver(100).solve(opening(),1).value,UNKNOWN)

    def test_search_unknown_if_node_limit_hit(self):
        result=Solver(1).solve(opening(),5)
        self.assertEqual(result.value,UNKNOWN)
        self.assertTrue(result.budget_exhausted)

    def test_exact_opening_bfs_3_ply(self):
        current={opening()}
        counts=[1]
        for d in range(1,4):
            nextlayer={play(s,m) for s in current for m in moves(s)}
            counts.append(len(nextlayer))
            current=nextlayer
        # No transpositions crossing layers in the first 3 plies.
        self.assertEqual(counts,[1,18,324,3492])

    def test_geometry_dfs_oracle_differential_on_legal_reachable_play(self):
        rng=random.Random(20261112)
        state=opening()
        for i in range(80):
            if state.winner() is not None:state=opening()
            fast={m.path[-1] for m in moves(state) if m.kind=='sphere'}
            slow=reference_sphere_destinations(state)
            self.assertEqual(fast,slow,f'mismatch in random reachable position {i}')
            choices=moves(state)
            state=play(state,rng.choice(choices)) if choices else opening()

    def test_geometry_dfs_oracle_differential_arbitrary_layouts(self):
        rng=random.Random(771)
        for n in range(120):
            chosen=rng.sample(range(N),10)
            a=tuple(sorted(chosen[:5]));b=tuple(sorted(chosen[5:]))
            candidates0=[x for x in a if x//WIDTH<7]
            candidates1=[x for x in b if x//WIDTH>0]
            if not candidates0 or not candidates1:continue
            state=State((a,b),(rng.choice(candidates0),rng.choice(candidates1)),rng.randrange(2))
            fast={m.path[-1] for m in moves(state) if m.kind=='sphere'}
            self.assertEqual(fast,reference_sphere_destinations(state),state.to_json())

    def test_minimax_differential(self):
        rng=random.Random(70)
        for i in range(30):
            spots=rng.sample(range(N),10)
            a=tuple(sorted(spots[:5]));b=tuple(sorted(spots[5:]))
            x0=[x for x in a if x//WIDTH<7]
            x1=[x for x in b if x//WIDTH>0]
            if not x0 or not x1:continue
            state=State((a,b),(rng.choice(x0),rng.choice(x1)),rng.randrange(2))
            depth=3
            expected=simple_reference_outcome(state,depth)
            actual=Solver(150000).solve(state,depth)
            self.assertFalse(actual.budget_exhausted)
            self.assertEqual(actual.value,expected,state.to_json())

    def test_end_to_end_first_turn_paths(self):
        start=opening()
        self.assertEqual(Solver(100000).solve(start,3).value,UNKNOWN)
        for m in moves(start):
            s=play(start,m)
            self.assertEqual(s.turn,1)
            self.assertIsNone(s.winner())


if __name__=='__main__':unittest.main()
