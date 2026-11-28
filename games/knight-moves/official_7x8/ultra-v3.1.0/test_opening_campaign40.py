"""Opening coverage, minimax bounds, independent replay and restart tests."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from opening_campaign40 import decomposition,plan,bounds,summarize,run,verify,move_id
from certified_campaign40 import HERE,atomic

class Opening(unittest.TestCase):
    def test_exact_opening_moves_match_js_engine(self):
        for g in ('queen','straight'):
            d=decomposition(g)
            for first in (0,1):
                code="const E=require('./engine');console.log(JSON.stringify(E.legal(E.initial(process.argv[1],+process.argv[2]))));"
                js=json.loads(subprocess.check_output(['node','-e',code,g,str(first)],cwd=HERE,text=True))
                from audit_reduction40 import transform_move
                actual=[move_id(transform_move(x['move'],first*2)) for b in d['branches'] for x in b['members']]
                self.assertEqual(sorted(actual),sorted(map(move_id,js)))
                self.assertEqual(len(actual),len(set(actual)))
            self.assertLess(len(d['branches']),d['legalMoves'])
    def test_conservative_minimax_intervals(self):
        for values,want in [
            (['unknown','unknown'],[-1,1]),(['loss','unknown'],[1,1]),
            (['win','unknown'],[-1,1]),(['draw','unknown'],[0,1]),
            (['win','draw'],[0,0]),(['win','win'],[-1,-1]),
            (['loss','win'],[1,1])]:
            self.assertEqual(bounds(values),want)
        with self.assertRaises(ValueError):
            bounds([])
    def test_aggregation_conflicts_and_missing_branches(self):
        cfg=plan('queen','smoke')
        jobs=cfg['jobs']
        def rec(j,v):
            return dict(job=j,verified=dict(result=v,visited=1))
        first=next(j for j in jobs if j['query']!='opening')
        s=summarize(cfg,[rec(first,'draw')])
        self.assertEqual(s['openingBounds'],[0,1])
        self.assertEqual(s['result'],'unknown')
        self.assertEqual(s['branchCounts']['draw'],len(cfg['decomposition']['branches'][0]['members']))
        s=summarize(cfg,[rec(first,'loss')])
        self.assertEqual(s['result'],'win')
        direct=next(j for j in jobs if j['query']=='opening')
        with self.assertRaisesRegex(ValueError,'contradicts'):
            summarize(cfg,[rec(first,'loss'),rec(direct,'loss')])
        second=next(j for j in jobs if j['query']==first['query'] and j!=first)
        with self.assertRaisesRegex(ValueError,'conflicting'):
            summarize(cfg,[rec(first,'loss'),rec(second,'win')])
        with self.assertRaisesRegex(ValueError,'duplicate'):
            summarize(cfg,[rec(first,'loss'),rec(first,'loss')])
    def test_real_partial_campaign_replay_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'opening'
            a=run(root,'straight','smoke',max_cases=1)
            self.assertEqual(a['completed'],1)
            self.assertEqual(a['result'],'unknown')
            self.assertEqual(verify(root),a)
            b=run(root,'straight','smoke',max_cases=2)
            self.assertEqual(b['completed'],3)
            self.assertEqual(verify(root),b)
            with self.assertRaisesRegex(ValueError,'manifest mismatch'):
                run(root,'queen','smoke',max_cases=0)
            s=json.loads((root/'summary.json').read_text())
            s['result']='draw'
            atomic(root/'summary.json',s)
            with self.assertRaisesRegex(ValueError,'summary mismatch'):
                verify(root)

if __name__=='__main__':
    unittest.main()
