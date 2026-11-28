import json,sys,collections,functools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from game_records import board, goal, line, receivers, knight, step, outcome, audit_game
D=Path(__file__).parent
@functools.lru_cache(maxsize=200000)
def legal(s):
 b,balls,p,g=s
 if any(goal(i,balls[i]) for i in (0,1)):return ()
 occ=set(b[0]+b[1]);return tuple([('pass',balls[p],x) for x in receivers(s)]+[('block',a,x) for a in b[p] if a!=balls[p] for x in range(56) if x not in occ and knight(a,x)])
def asmove(m):return dict(zip(('kind','from','to'),m))
def mid(m):return (m['kind'],m['from'],m['to'])
def ev(s):
 b,balls,t,g=s
 def side(p):
  q=b,balls,p,g;adv=lambda x:x//7 if p==0 else 7-x//7
  rs=receivers(q);best=max([adv(balls[p])]+[adv(x) for x in rs]);occ=set(b[0]+b[1]);mob=sum(knight(a,x) for a in b[p] if a!=balls[p] for x in range(56) if x not in occ);links=sum(line(q,a,x) for i,a in enumerate(b[p]) for x in b[p][i+1:]);return 40*adv(balls[p])+36*best+9*max(map(adv,b[p]))+5*sum(map(adv,b[p]))+2*mob+3*links+2*(3-abs(3-balls[p]%7))+3*len(rs)+420*(best==7)
 return side(t)-side(1-t)
def minimax(s,d,ply=0):
 b,bs,t,g=s
 for p in (0,1):
  if goal(p,bs[p]):return (100000-ply)*(1 if p==t else -1)
 ms=legal(s)
 if not ms:return -100000+ply
 if any(k=='pass' and goal(t,x) for k,a,x in ms):return 100000-ply-1
 if d==0:return ev(s)
 return max(-minimax(step(s,asmove(m)),d-1,ply+1) for m in ms)
rows=json.loads((D/'corpus.json').read_text());count=0;bad=[];sr=0
for i,r in enumerate(rows):
 s=board(r['s']);truth=set(legal(s));actual=outcome(s,collections.Counter({s:1}));reported=(r['outcome']['winner'],r['outcome']['reason']) if r['outcome'] is not None else (None,'ply cap');
 if actual!=reported:bad.append((i,'outcome',actual,reported))
 for name in ('js','forge','native'):
  got={mid(m) for m in r[name]}
  if got!=truth or len(got)!=len(r[name]):bad.append((i,name,sorted(truth-got),sorted(got-truth)))
  for m in r[name]:step(s,m)
 # Terminal eval isn't an API contract; test nonterminal.
 if r['outcome'] is None:
  v=ev(s)
  if v!=r['eval'] or v!=r['nativeEval']:bad.append((i,'eval',v,r['eval'],r['nativeEval']))
 if 'searches' in r:
  for profile,q in r['searches'].items():
   if not q['move'] or q['depth']<1 or (q['depth']!=r['requestedDepth'] and abs(q['score'])<99000):
    bad.append((i,profile,'incomplete search'));continue
   v=minimax(s,q['depth']);mv=-minimax(step(s,q['move']),q['depth']-1,1)
   if v!=q['score'] or mv!=v:bad.append((i,profile,'search',v,q['score'],mv))
   sr+=1
 count+=1
out={'positions':count,'searches':sr,'mismatches':bad};(D/'oracle-result.json').write_text(json.dumps(out,indent=2));print(out);assert not bad
