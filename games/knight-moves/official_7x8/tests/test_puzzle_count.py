"""Audits sampled tactical counts without a giant global puzzle claim."""
from __future__ import annotations
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from engine import Board, Move, apply_move, official_opening, square, legal_moves
from puzzle_count import (choose_move, count_puzzles, forced_three_ply_first_moves,
                          goal_block_reachable_with_one_knight, immediate_wins,
                          sample_positions)
import random


def make(p0,p1,s0,s1,turn=0):
    return Board((tuple(sorted(map(square,p0))), tuple(sorted(map(square,p1)))),
                 (square(s0),square(s1)),turn)


class PuzzleCountTests(unittest.TestCase):
    def test_one_ply_win_and_no_false_3ply(self):
        b=make(('a1','b3','d4','g8','e5'),('a8','b8','c8','d8','e8'),
               'a1','d8')
        one=immediate_wins(b)
        self.assertEqual(len(one),1)
        self.assertEqual(str(one[0]),'sphere:a1-g8')
        self.assertEqual(forced_three_ply_first_moves(b),())

    def test_three_ply_win_requires_preparation_and_all_replies(self):
        b=make(('a1','b3','d4','f6','e5'),('a8','b8','c8','d8','e8'),
               'a1','d8')
        self.assertFalse(immediate_wins(b))
        self.assertTrue(goal_block_reachable_with_one_knight(b))
        opts=forced_three_ply_first_moves(b)
        self.assertTrue(opts)
        for first,cert in opts:
            after=apply_move(b,first)
            self.assertEqual(len(cert),len(legal_moves(after)))
            for reply,answer in cert:
                defended=apply_move(after,reply)
                self.assertIn(answer,legal_moves(defended))
                self.assertEqual(apply_move(defended,answer).winner(),0)

    def test_necessary_gate_for_3ply_never_false_negative_at_shallow(self):
        opening=official_opening()
        self.assertFalse(goal_block_reachable_with_one_knight(opening))
        self.assertFalse(immediate_wins(opening))
        self.assertEqual(forced_three_ply_first_moves(opening),())

    def test_reachability_witnesses_replay(self):
        samples,stats=sample_positions(8,12,1717)
        self.assertGreater(stats['distinct_visited_states'],1)
        for board,seq in samples.items():
            cur=official_opening()
            for text in seq:
                option=next(m for m in legal_moves(cur) if str(m)==text)
                cur=apply_move(cur,option)
            self.assertEqual(cur,board)

    def test_deterministic_count_manifest_and_certificate(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/'a.jsonl'
            manifest=count_puzzles(12,12,177,target)
            other=count_puzzles(12,12,177,Path(tmp)/'b.jsonl')
            self.assertEqual(target.read_bytes(),(Path(tmp)/'b.jsonl').read_bytes())
            for k,v in manifest.items():
                if k!='output_filename':
                    self.assertEqual(v,other[k],k)
            self.assertEqual(hashlib.sha256(target.read_bytes()).hexdigest(),
                             manifest['sha256_jsonl'])
            self.assertFalse(manifest['sample_full_global_coverage'])
            records=list(map(json.loads,target.read_text().splitlines()))
            self.assertEqual(manifest['exported_puzzle_records'],len(records))
            for puzzle in records:
                state=official_opening()
                for step in puzzle['witness_from_official_opening']:
                    m=next(m for m in legal_moves(state) if str(m)==step)
                    state=apply_move(state,m)
                self.assertEqual(state.to_dict(),puzzle['board'])
                if puzzle['category']=='win_in_three_unique_first':
                    first=puzzle['solutions'][0]['first']
                    move=next(m for m in legal_moves(state) if str(m)==first)
                    next_state=apply_move(state,move)
                    responses=puzzle['solutions'][0]['reply_certificates']
                    self.assertEqual(len(responses),len(legal_moves(next_state)))
                    for response,answer in responses:
                        reply=next(m for m in legal_moves(next_state) if str(m)==response)
                        last=apply_move(next_state,reply)
                        m=next(m for m in legal_moves(last) if str(m)==answer)
                        self.assertEqual(apply_move(last,m).winner(),state.to_move)


if __name__=='__main__':
    unittest.main()
