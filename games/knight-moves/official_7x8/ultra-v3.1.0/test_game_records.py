"""Independent rule and dataset-boundary regression fixtures."""
import copy,json,unittest
from pathlib import Path
from collections import Counter
from game_records import board,initial,goal,line,receivers,step,outcome,audit_game,audit_games
P=Path(__file__).resolve().parent
class Records(unittest.TestCase):
 def test_shipped_records(self):
  for name in ('combined-games','ultra-games','mcts-games','policy-holdout','games'):
   data=json.loads((P/'evidence'/f'{name}.json').read_text());data=data['games'] if isinstance(data,dict) else data
   self.assertEqual(len(audit_games(data)),len(data))
 def test_geometry_and_route(self):
  raw=dict(blocks=[[0,8,14,16,30],[1,2,3,7,55]],balls=[0,55],turn=0,geometry='straight')
  q=board(raw);self.assertFalse(line(q,0,14));self.assertFalse(line(q,0,8));self.assertFalse(line(q,0,0));self.assertFalse(line(q,0,2));self.assertNotIn(14,receivers(q));
  for m in [dict(kind='pass',**{'from':0,'to':14}),dict(kind='pass',**{'from':0,'to':14},path=[0,14]),dict(kind='pass',**{'from':0,'to':14},path='bad'),dict(kind='pass',**{'from':0,'to':14},path=[0,8,14]),dict(kind='pass',**{'from':0,'to':14},path=[0,0,14]),dict(kind='block',**{'from':0,'to':9}),dict(kind='block',**{'from':8,'to':9}),dict(kind='pass',**{'from':False,'to':8}),dict(kind='bad',**{'from':0,'to':14})]:
   with self.assertRaises(ValueError):step(q,m)
  raw['geometry']='queen';q=board(raw);self.assertTrue(line(q,0,8));self.assertEqual(step(q,dict(kind='pass',**{'from':0,'to':8}))[1][0],8)
  self.assertEqual(step(q,dict(kind='pass',**{'from':0,'to':8},path=[0,8]))[1][0],8)
 def test_boards_and_result(self):
  base=dict(blocks=[[1,2,3,4,5],[50,51,52,53,54]],balls=[3,52],turn=0,geometry='queen')
  for changes in [dict(turn=True),dict(turn=3),dict(geometry='any'),dict(blocks=[[1,2,3,4,5]]),dict(balls=[3]),dict(blocks=[[1,2,3,4,56],[50,51,52,53,54]]),dict(blocks=[[1,2,3,4,50],[50,51,52,53,54]]),dict(balls=[True,52]),dict(balls=[9,52]),dict(blocks=[[1,2,3,4,55],[0,51,52,53,54]],balls=[55,0])]:
   with self.assertRaises(ValueError):board(dict(base,**changes))
  q=initial('queen',0);self.assertEqual(outcome(q,Counter({q:3})),(None,'threefold repetition'))
  terminal=board(dict(blocks=[[1,2,3,4,55],[50,51,52,53,54]],balls=[55,52],turn=1,geometry='queen'));self.assertEqual(outcome(terminal,Counter({terminal:3})),(0,'goal'))
 def test_records(self):
  games=json.loads((P/'evidence/ultra-games.json').read_text());g=games[0];self.assertEqual(len(audit_games([g,copy.deepcopy(g)])),1)
  def invalid(mutate):
   x=copy.deepcopy(g);mutate(x)
   with self.assertRaises((ValueError,TypeError,KeyError)):audit_game(x)
  invalid(lambda x:x.update(moves={}));invalid(lambda x:x.update(positions=[]));invalid(lambda x:x.update(winner=True));invalid(lambda x:x.update(reason='bogus'));invalid(lambda x:x.update(scores=[1]));invalid(lambda x:x.update(scores=[True]*len(x['moves'])));invalid(lambda x:x.update(scores=[1e20]*len(x['moves'])));invalid(lambda x:x.update(scores=[float('nan')]*len(x['moves'])));invalid(lambda x:x['positions'][1].update(turn=x['positions'][0]['turn']));invalid(lambda x:x['positions'][-1].update(turn=1-x['positions'][-1]['turn']));invalid(lambda x:x.update(winner=0 if x['winner']!=0 else 1));
  invalid(lambda x:x.update(policies=[{}]+[None]*(len(x['moves'])-1)))
  invalid(lambda x:x.update(policies=[[dict(move=x['moves'][0],n=50001)]]+[None]*(len(x['moves'])-1)))
  invalid(lambda x:x.update(policies=[[dict(move=x['moves'][0],n=1)]*2]+[None]*(len(x['moves'])-1)))
  invalid(lambda x:x.update(policies=[[dict(move=dict(kind='pass',**{'from':3,'to':55}),n=1)]]+[None]*(len(x['moves'])-1)))
  invalid(lambda x:(x['moves'].append(x['moves'][0]),x['positions'].append(x['positions'][-1])))
  for bad in [None,{},[]]:
   with self.assertRaises(ValueError):audit_games(bad)
 def test_symmetry_equivalent_records(self):
  g=json.loads((P/'evidence/ultra-games.json').read_text())[0]
  def transform(g, f, swap):
   x=copy.deepcopy(g);x['first']^=swap
   if x['winner'] is not None:x['winner']^=swap
   for q in x['positions']:
    q['blocks']=[[f(v) for v in side] for side in q['blocks']];q['balls']=[f(v) for v in q['balls']];q['turn']^=swap
    if swap:q['blocks'].reverse();q['balls'].reverse()
   for m in x['moves']:
    for key in ('from','to'):m[key]=f(m[key])
    if 'path' in m:m['path']=[f(v) for v in m['path']]
   return x
  a=transform(g,lambda v:v-v%7+6-v%7,0);b=transform(g,lambda v:55-v,1)
  self.assertEqual(audit_game(g),audit_game(a));self.assertEqual(audit_game(g),audit_game(b));self.assertEqual(len(audit_games([g,a,b])),1)
if __name__=='__main__':unittest.main()
