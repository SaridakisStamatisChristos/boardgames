"""Independent fresh state, feature, transition and bounded minimax contracts."""
import collections, functools, itertools, json, random
from pathlib import Path
from game_records import board, goal, line, receivers, knight, step, outcome
ROOT=Path(__file__).resolve().parent
rng=random.Random(20261127020)
def obj(s):
 b,bs,t,g=s;return dict(blocks=[list(x) for x in b],balls=list(bs),turn=t,geometry=g)
def key(s):
 b,bs,t,g=s;return ':'.join([g,str(t),','.join(map(str,bs)),*(','.join(map(str,x)) for x in b)])
@functools.lru_cache(maxsize=60000)
def legal(s):
 b,bs,p,g=s
 if any(goal(i,bs[i]) for i in (0,1)):return ()
 occ=set(b[0]+b[1]);return tuple([('pass',bs[p],x) for x in sorted(receivers(s))]+[('block',a,x) for a in b[p] if a!=bs[p] for x in range(56) if x not in occ and knight(a,x)])
def asmove(m):return dict(zip(('kind','from','to'),m))
def features(s):
 b,bs,t,g=s
 def side(p):
  q=b,bs,p,g;adv=lambda x:x//7 if p==0 else 7-x//7
  rs=receivers(q);best=max([adv(bs[p])]+[adv(x) for x in rs]);occ=set(b[0]+b[1]);edges=[(x,y) for x,y in itertools.combinations(b[p],2) if line(q,x,y)];joined={x for e in edges for x in e}
  return [adv(bs[p]),best,max(map(adv,b[p])),sum(map(adv,b[p])),sum(knight(a,x) for a in b[p] if a!=bs[p] for x in range(56) if x not in occ),len(edges),3-abs(3-bs[p]%7),len(rs),int(best==7),5-len(joined),sum(goal(p,x) for x in b[p]),sum(adv(x)<adv(bs[p]) for x in rs)]
 return [a-b for a,b in zip(side(t),side(1-t))]
def ev(s):return sum(a*b for a,b in zip(features(s),[40,36,9,5,2,3,2,3,420,0,0,0]))
@functools.lru_cache(maxsize=60000)
def minimax(s,d,ply=0):
 b,bs,t,g=s
 for p in (0,1):
  if goal(p,bs[p]):return (100000-ply)*(1 if p==t else -1)
 ms=legal(s)
 if not ms:return -100000+ply
 if any(k=='pass' and goal(t,x) for k,a,x in ms):return 100000-ply-1
 if d==0:return ev(s)
 return max(-minimax(step(s,asmove(m)),d-1,ply+1) for m in ms)
rows=[]
for i in range(120):
 while True:
  a=rng.sample(range(56),10)
  try:s=board(dict(blocks=[a[:5],a[5:]],balls=[a[0],a[5]],turn=(i//2)%2,geometry=['queen','straight'][i%2]));break
  except ValueError:pass
 w,reason=outcome(s,collections.Counter({s:1}));ms=legal(s);r=dict(s=obj(s),key=key(s),moves=[dict(move=asmove(m),after=obj(step(s,asmove(m)))) for m in ms],outcome=None if w is None else dict(winner=w,reason=reason),features=features(s),eval=ev(s),passEdges=[[int(line((s[0],s[1],p,s[3]),a,b)) for a in s[0][p] for b in s[0][p]] for p in (0,1)]);
 if ms and i%7==0:
  d=2 if i%14==0 else 1
  r['search']={'depth':d,'score':minimax(s,d),'moveValues':{':'.join(map(str,m)):-minimax(step(s,asmove(m)),d-1,1) for m in ms},'firstScore':minimax(s,1)}
 rows.append(r)
out=ROOT/'evidence/campaign20/fresh-oracle.json';out.write_text(json.dumps(rows,separators=(',',':')));print('positions',len(rows),'transitions',sum(len(r['moves']) for r in rows),'search positions',sum('search' in r for r in rows))
