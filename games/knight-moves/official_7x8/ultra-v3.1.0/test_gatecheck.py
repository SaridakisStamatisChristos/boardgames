import copy,json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
from gatecheck import verify_gate,prefix,ordered_moves
from game_records import board
ROOT=Path(__file__).resolve().parent
class GateTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.gate=json.loads((ROOT/'evidence/repair6/gate-smoke.json').read_text())
 def verify(self,g,replay=None):return verify_gate(g,replay or [],ROOT/'policy-model.json',ROOT/'policy-model.json',1,1,123456)
 def test_terminal_and_goal_route_ordering(self):
  # The A7 receiver may score at A8, but it may not relay via A8 to G8.
  for geometry in ('straight','queen'):
   data=dict(blocks=[[1,3,42,49,55],[8,9,10,11,12]],balls=[42,10],turn=0,geometry=geometry)
   moves=ordered_moves(board(data));self.assertIn(('pass',42,49),moves);self.assertNotIn(('pass',42,55),moves)
   data['balls']=[49,10];data['turn']=1;self.assertEqual(ordered_moves(board(data)),[])
 def test_valid(self):
  self.assertTrue(self.verify(self.gate)['verifiedRecords']);self.assertFalse(self.verify(self.gate)['accepted'])
 def test_corruption(self):
  for mutate in [lambda g:g['modelDigests'].update(candidate='0'*64),lambda g:g.update(simulations=2),lambda g:g['openingPlan'][0].update(seed=123457),lambda g:g['results'][0].pop('game'),lambda g:g['results'][0]['game']['moves'][0].update(to=55),lambda g:g['results'][0]['game']['positions'][1].update(turn=0),lambda g:g['results'][0].update(plies=999),lambda g:g.update(wins=2),lambda g:g['promotion'].update(accepted=True),lambda g:g['promotion'].update(oneSidedPairedSignP=.01)]:
   x=copy.deepcopy(self.gate);mutate(x)
   with self.assertRaises((ValueError,KeyError,TypeError)):self.verify(x)
 def test_deterministic_gate_metadata(self):
  g=copy.deepcopy(self.gate);control=dict(depth=2,ms=30000,nodes=None,simulations=1)
  g.update(timeControls=dict(candidate=control.copy(),baseline=control.copy()),requestedMs=30000,equalTimeBudget=True)
  self.assertTrue(self.verify(g)['verifiedRecords'])
  for mutate in [lambda x:x.update(timed=True),lambda x:x.update(depth=32),lambda x:x.update(ms=1),lambda x:x.update(pairs=True),lambda x:x.update(simulations=True),lambda x:x['timeControls']['candidate'].update(ms=1),lambda x:x['timeControls']['baseline'].update(simulations=2),lambda x:x.update(equalTimeBudget=False),lambda x:x.update(requestedMs=1),lambda x:x.pop('timeControls')]:
   z=copy.deepcopy(g);mutate(z)
   with self.assertRaises(ValueError):self.verify(z)
 def test_opening_leak(self):
  with self.assertRaises(ValueError):self.verify(self.gate,[self.gate['results'][0]['game']])
 def test_nontrivial_gate(self):
  x=json.loads((ROOT/'evidence/repair6/positive-gate-test.json').read_text());v=verify_gate(x,[],ROOT/'policy-model.json',ROOT/'evidence/repair6/uniform-test-model.json',16,1,19000235);self.assertEqual(v['oneSidedPairedSignP'],.03125);self.assertFalse(v['accepted'])
 def test_positive_statistics_fixture(self):
  # Actual legal trajectories, but synthetic promotion metadata for statistical
  # acceptance only. This is NOT a model provenance or strength experiment.
  g=json.loads((ROOT/'evidence/campaign17/positive-statistics-fixture.json').read_text())
  self.assertTrue(g['fixtureOnly']);v=verify_gate(g,[],ROOT/'policy-model.json',ROOT/'policy-model.json',16,1,912345)
  self.assertTrue(v['accepted']);self.assertAlmostEqual(v['oneSidedPairedSignP'],2**-14);self.assertEqual(v['games'],32)
 def test_invalid_seed_and_prior_gate(self):
  for seed in [0,-1,True,2**32]:
   with self.assertRaises(ValueError):prefix(seed,'queen',0)
  with self.assertRaises(ValueError):verify_gate(self.gate,[],ROOT/'policy-model.json',ROOT/'policy-model.json',1,1,123456,[self.gate['openingPlan'][0]['opening']])
 def test_cross_language_opening_prefix(self):
  script="const R=require('./research');console.log(JSON.stringify(Array.from({length:500},(_,i)=>{let seed=1+i*65537,geometry=i%2?'queen':'straight',first=(i>>1)%2,q=R.openingMoves(seed,geometry,first);return {seed,geometry,first,opening:R.openingKey(seed,geometry,first),moves:q.moves.map(m=>[m.kind,m.from,m.to])}})))"
  data=json.loads(subprocess.check_output(['node','-e',script],cwd=ROOT))
  for r in data:
   moves,key=prefix(r['seed'],r['geometry'],r['first']);self.assertEqual(moves,[tuple(m) for m in r['moves']]);self.assertEqual(key,r['opening'])
 def test_later_training_positions_are_excluded_independently(self):
  games=json.loads((ROOT/'evidence/combined-games.json').read_text());g=next(g for g in games if g['seed']==387 and len(g['moves'])==39 and g['reason']=='goal')
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);data=d/'training.json';data.write_text(json.dumps([g]));raw=d/'raw.json';filtered=d/'filtered.json';model=ROOT/'policy-model.json'
   args=['node','league.js','compare',str(model),str(model),'1','1','110']
   subprocess.run(args+[str(raw)],cwd=ROOT,check=True,capture_output=True)
   old=json.loads(raw.read_text());self.assertEqual(old['openingPlan'][0]['seed'],110)
   with self.assertRaisesRegex(ValueError,'Invalid reserved opening'):verify_gate(old,[g],model,model,1,1,110)
   subprocess.run(args+[str(filtered),str(data)],cwd=ROOT,check=True,capture_output=True)
   new=json.loads(filtered.read_text());self.assertGreater(new['openingPlan'][0]['seed'],110)
   self.assertTrue(verify_gate(new,[g],model,model,1,1,110)['verifiedRecords'])
 def test_hardlink_input_alias(self):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);inp=d/'input.json';inp.write_text('[]');out=d/'out.json';os.link(inp,out);old=inp.read_bytes();p=subprocess.run([sys.executable,str(ROOT/'train_policy.py'),str(inp),'1','--output',str(out),'--report',str(d/'report.json')],capture_output=True,text=True);self.assertNotEqual(p.returncode,0);self.assertIn('paths must be distinct',p.stderr);self.assertEqual(inp.read_bytes(),old)
if __name__=='__main__':unittest.main()
