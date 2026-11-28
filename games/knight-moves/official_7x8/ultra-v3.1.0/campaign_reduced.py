# Independent reduced arena: 3x4, two blocks per side, one ball; same movement semantics.
# Full finite graph; infinite play is draw. Not a proof for 7x8.
from itertools import combinations
from collections import deque,Counter
import json
W,H=3,4;N=W*H

def goal(p,x): return x//W==(H-1 if p==0 else 0)
def moves(s,g):
 a,b,x,y,p=s;bs=(a,b);balls=(x,y)
 if goal(0,x) or goal(1,y):return []
 own=bs[p];opp=bs[1-p];ball=balls[p];target=next(q for q in own if q!=ball);dx=target%W-ball%W;dy=target//W-ball//W;out=[]
 if dx==0 or dy==0 or g=='queen' and abs(dx)==abs(dy):
  length=max(abs(dx),abs(dy));sx=(dx>0)-(dx<0);sy=(dy>0)-(dy<0)
  if all(ball+i*(sx+sy*W) not in opp for i in range(1,length)):
   out.append((a,b,target,y,1) if p==0 else (a,b,x,target,0))
 for z in range(N):
  if z not in a+b and sorted((abs(z%W-target%W),abs(z//W-target//W)))==[1,2]:
   new=tuple(sorted((ball,z)));out.append((new,b,x,y,1) if p==0 else (a,new,x,y,0))
 return out
out={}
for g in ['straight','queen']:
 states=[(a,b,x,y,p) for a in combinations(range(N),2) for b in combinations([q for q in range(N) if q not in a],2) for x in a for y in b if not(goal(0,x) and goal(1,y)) for p in (0,1)]
 idx={s:i for i,s in enumerate(states)};edges=[[idx[q] for q in moves(s,g)] for s in states];rev=[[] for s in states];remaining=list(map(len,edges));val=[0]*len(states);queue=deque()
 for i,s in enumerate(states):
  for j in edges[i]:rev[j].append(i)
  if not edges[i]:
   win=0 if goal(0,s[2]) else 1 if goal(1,s[3]) else 1-s[4];val[i]=1 if win==s[4] else -1;queue.append(i)
 initial=val[:]
 while queue:
  j=queue.popleft()
  for i in rev[j]:
   if val[i]:continue
   if val[j]==-1:val[i]=1;queue.append(i)
   else:
    remaining[i]-=1
    if remaining[i]==0:val[i]=-1;queue.append(i)
 # Independent synchronous least fixed point, never assigning cycles optimistically.
 v=initial;rounds=0
 while True:
  new=v[:]
  for i,es in enumerate(edges):
   if v[i] or not es:continue
   if any(v[j]==-1 for j in es):new[i]=1
   elif all(v[j]==1 for j in es):new[i]=-1
  if new==v:break
  v=new;rounds+=1
 assert v==val
 for i,es in enumerate(edges):
  if not es:continue
  assert val[i]==(1 if any(val[j]==-1 for j in es) else -1 if all(val[j]==1 for j in es) else 0)
 out[g]={'states':len(states),'edges':sum(map(len,edges)),'wdl':dict(Counter(val)),'rounds':rounds}
print(out);open('evidence/campaign13/reduced.json','w').write(json.dumps(out,indent=2))
