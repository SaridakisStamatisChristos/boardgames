"""Independent checks of completeness denominators and legal-play witnesses."""
import hashlib
import itertools
import json
import random
import sys
import tempfile
import unittest
from math import comb
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from coverage import (unrank_combination,rank_combination,unrank_layout,rank_layout,
                      iter_shard,scan_shard,TOTAL_LAYOUTS,TOTAL_NOMINAL_STATES,
                      NOMINAL_STATES_PER_LAYOUT,SIDE1_LAYOUTS)
from knight_moves import Board,apply_move,legal_moves,solve
from reachability import explore,state_key


class CoverageTests(unittest.TestCase):
    def test_combination_bijection_small_spaces(self):
        for n in range(1,10):
            for k in range(n+1):
                for rank,combo in enumerate(itertools.combinations(range(n),k)):
                    self.assertEqual(unrank_combination(n,k,rank),combo)
                    self.assertEqual(rank_combination(n,k,combo),rank)

    def test_global_denominator_and_random_layout_inverse(self):
        self.assertEqual(TOTAL_LAYOUTS,comb(49,5)*comb(44,5))
        self.assertEqual(TOTAL_NOMINAL_STATES,103544563953600)
        ranks=[0,1,SIDE1_LAYOUTS-1,SIDE1_LAYOUTS,SIDE1_LAYOUTS+1,
               TOTAL_LAYOUTS-1,TOTAL_LAYOUTS-2]+[
               random.Random(i).randrange(TOTAL_LAYOUTS) for i in range(100)]
        for rank in ranks:
            blocks=unrank_layout(rank)
            self.assertEqual(rank_layout(blocks),rank)
            self.assertEqual(len(set(blocks[0]+blocks[1])),10)

    def test_full_shard_all_50_sphere_and_turn_assignments(self):
        events=list(iter_shard(500000000000,2))
        self.assertEqual(len(events),2*NOMINAL_STATES_PER_LAYOUT)
        self.assertEqual(len({(rank,a,b,who) for rank,a,b,who,_ in events}),len(events))
        self.assertEqual([e[0] for e in events[:50]],[500000000000]*50)

    def test_scan_counts_and_replay_certificate(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'census.jsonl'
            result=scan_shard(500000000000,2,out)
            self.assertEqual(result['classifications']['nominal_examined'],100)
            self.assertTrue(result['full_coverage_of_declared_interval'])
            self.assertFalse(result['global_game_census_complete'])
            data=out.read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(),result['sha256_jsonl'])
            self.assertEqual(len(data.splitlines()),100)
            for row in map(json.loads,data.splitlines()):
                if row['classification']=='EXCLUDED_SIMULTANEOUS_GOALS':
                    continue
                b=Board.from_dict({k:row[k] for k in ('blocks','spheres','to_move')})
                if row['classification']=='ALREADY_TERMINAL':
                    self.assertIsNotNone(b.winner())
                    continue
                actual=solve(b,1).value
                self.assertEqual(actual==1,row['classification']=='WIN_IN_ONE_PLY')
                if actual==1:
                    options=[str(m) for m in legal_moves(b)
                             if apply_move(b,m).winner()==b.to_move]
                    self.assertEqual(options,row['winning_moves'])

    def test_reachability_bfs_witness_replay(self):
        example=json.loads((Path(__file__).resolve().parents[1]/
                            'data/example.json').read_text())
        start=Board.from_dict(example)
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'reachable.jsonl'
            manifest=explore(start,2,10000,out)
            self.assertTrue(manifest['requested_depth_completely_explored'])
            rows={x['state_id']:x for x in map(json.loads,out.read_text().splitlines())}
            self.assertEqual(len(rows),manifest['distinct_states_seen'])
            self.assertEqual(rows[state_key(start)]['depth'],0)
            for sid,row in rows.items():
                b=Board.from_dict(row['board'])
                self.assertEqual(state_key(b),sid)
                if row['depth']==0:
                    self.assertIsNone(row['parent_id'])
                    continue
                parent=Board.from_dict(rows[row['parent_id']]['board'])
                move=next(m for m in legal_moves(parent) if str(m)==row['parent_move'])
                self.assertEqual(apply_move(parent,move),b)
                self.assertEqual(row['depth'],rows[row['parent_id']]['depth']+1)

    def test_budget_cuts_mark_incomplete_not_full(self):
        example=json.loads((Path(__file__).resolve().parents[1]/
                            'data/example.json').read_text())
        with tempfile.TemporaryDirectory() as tmp:
            m=explore(Board.from_dict(example),3,5,Path(tmp)/'partial.jsonl')
            self.assertFalse(m['requested_depth_completely_explored'])
            self.assertLess(m['complete_through_depth'],3)
            self.assertEqual(m['distinct_states_seen'],5)


if __name__=='__main__':
    unittest.main()
