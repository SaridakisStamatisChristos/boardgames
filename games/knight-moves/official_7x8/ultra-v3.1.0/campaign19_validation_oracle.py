"""Deterministic malformed-state and move corpus, using the independent Python rules."""
import collections, copy, json, random
from pathlib import Path
from game_records import board, step, outcome
ROOT=Path(__file__).resolve().parent
rows=json.loads((ROOT/'evidence/campaign19/fresh-oracle.json').read_text());rng=random.Random(1930752)
def obj(s):
 b,bs,t,g=s;return dict(blocks=[list(x) for x in b],balls=list(bs),turn=t,geometry=g)
base=rows[0]['s'];positions=[];moves=[]
def state(q):
 try:r=obj(board(q))
 except (ValueError,TypeError,KeyError,IndexError):r=None
 positions.append({'input':q,'expected':r})
for q in [None,{},[],False,{'blocks':[],'balls':[],'turn':0,'geometry':'queen'}]:state(q)
for r in rows[:8]:
 s=r['s'];state(s)
 for field in ('blocks','balls','turn','geometry'):
  for v in [None,False,True,'0',-1,2,1.5,[],{},'queen','straight','bogus']:
   q=copy.deepcopy(s);q[field]=v;state(q)
 for p in (0,1):
  for v in [-1,56,1.5,'1',None,True,s['blocks'][1-p][0]]:
   q=copy.deepcopy(s);q['blocks'][p][0]=v;state(q);q=copy.deepcopy(s);q['balls'][p]=v;state(q)
  for n in (0,1,4,6):
   q=copy.deepcopy(s);q['blocks'][p]=([0]*n);state(q)
  q=copy.deepcopy(s);q['blocks'][p][0]=q['blocks'][p][1];state(q)
for i,r in enumerate(rows[:24]):
 s=board(r['s']);terminal=outcome(s,collections.Counter({s:1}))[0] is not None
 originals=[x['move'] for x in r['moves']];base_moves=originals or [{'kind':'pass','from':s[1][s[2]],'to':s[0][s[2]][0]}]
 def test(m):
  try:
   if terminal:raise ValueError('terminal')
   v=obj(step(s,m))
  except (ValueError,TypeError,KeyError,IndexError):v=None
  moves.append({'position':i,'input':m,'expected':v})
 for m in [None,{},[],False,*originals]:test(m)
 for j in range(90):
  m=copy.deepcopy(rng.choice(base_moves));f=rng.choice(['kind','from','to','path']);v=rng.choice([None,True,False,-1,56,1.5,'3',[],{},'bad',rng.randrange(56)])
  if f=='path':v=rng.choice([v,[m['from'],m['to']],[m['from'],m['from'],m['to']],[m['from'],rng.randrange(56),m['to']],[m['from']],[m['from'],m['to'],m['from']],[m['from']]+list(range(5))+[m['to']]])
  m[f]=v;test(m)
# Remove duplicate fixtures while preserving order. Every case is still independently derived.
def unique(xs):return list({json.dumps(x,sort_keys=True,separators=(',',':')):x for x in xs}.values())
positions=unique(positions);moves=unique(moves);out={'boards':[r['s'] for r in rows[:24]],'positions':positions,'moves':moves};(ROOT/'evidence/campaign19/validation-oracle.json').write_text(json.dumps(out,separators=(',',':')));print('board cases',len(positions),'move cases',len(moves),'valid states',sum(x['expected'] is not None for x in positions),'valid moves',sum(x['expected'] is not None for x in moves))
