import json, tempfile, unittest, hashlib
from pathlib import Path
import numpy as np
import train28 as t
from game_records import audit_game
ROOT=Path(__file__).resolve().parent
P=ROOT/'evidence/selfplay28/pilot'

class TrainerTests(unittest.TestCase):
    def test_feature_mirror_and_normalized_targets(self):
        p=P/'games/0.json';raw=p.read_bytes();g=json.loads(raw);audit_game(g)
        rows=list(t.rows([(p,t.digest(raw))],augment=True));expected=sum(s is not None for s in g['scores'][4:]);self.assertEqual(len(rows),2*expected)
        for x,y,z in rows:
            self.assertIn(x.sum(),(12,13));self.assertIn(y,(-1,0,1));np.testing.assert_allclose([z[:56].sum(),z[56:112].sum(),z[112:].sum()],[1,1,1],rtol=1e-6)
        for a,b in zip(rows[::2],rows[1::2]):
            x,y,z=a;xx,yy,zz=b;self.assertEqual(y,yy);self.assertEqual(x[224],xx[224]);np.testing.assert_array_equal(x[:224].reshape(4,8,7)[:,:,::-1],xx[:224].reshape(4,8,7))
    def test_bounded_batches_and_tamper(self):
        p=P/'games/0.json';h=t.digest(p.read_bytes());b=list(t.batches([(p,h)],batch=3));self.assertTrue(all(0<len(x)<=3 for x,_,_ in b));self.assertEqual(sum(len(x) for x,_,_ in b),sum(1 for _ in t.rows([(p,h)])))
        with self.assertRaises(ValueError):list(t.rows([(p,'bad')]))
    def test_invalid_model_and_shapes(self):
        m=t.read(P/'teacher.json');p=t.parameters(m);self.assertEqual(sum(x.size for x in p),16483);m['w'][0][0]=float('nan')
        with self.assertRaises(ValueError):t.parameters(m)
    def test_candidate_metrics_match_archived_report(self):
        d=ROOT/'evidence/selfplay28/training';report=t.read(d/'report.json');m=t.read(P/'manifest.json');entries=[(P/'games'/f'{i}.json',report['shardSHA256'][str(i)]) for i,o in enumerate(m['openings']) if o['split']=='test'];actual=t.metrics(t.parameters(t.read(d/'candidate.json')),entries)
        self.assertAlmostEqual(actual['mse'],report['test']['mse'],places=6);self.assertAlmostEqual(actual['policyCrossEntropy'],report['test']['policyCrossEntropy'],places=6)
    def test_invalid_training_budget(self):
        with self.assertRaises(ValueError):t.train(P,'unused','unused',0,1)

if __name__=='__main__':unittest.main()
