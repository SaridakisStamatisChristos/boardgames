import json,sys,functools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from game_records import board, goal, step, receivers, knight
D=Path(__file__).parent
@functools.lru_cache(maxsize=200000)
def legal(s):
 b,balls,p,g=s
 if any(goal(i,balls[i]) for i in (0,1)):return ()
 occ=set(b[0]+b[1]);return tuple([('pass',balls[p],x) for x in receivers(s)]+[('block',a,x) for a in b[p] if a!=balls[p] for x in range(56) if x not in occ and knight(a,x)])
def asmove(m):return dict(zip(('kind','from','to'),m))
def mid(m):return (m['kind'],m['from'],m['to'])
def terminal(s):
 _,balls,p,_=s
 for i in (0,1):
  if goal(i,balls[i]):return i
 return 1-p if not legal(s) else None
def key(s,d):
 b,bs,t,g=s;return f'{g}:{t}:'+','.join(map(str,bs))+':'+':'.join(','.join(map(str,v)) for v in b)+f'@{d}'
def check(c):
 assert c['rule']=='no repetition adjudication' and c['result'] in ('win','loss')
 seen=set();entries=c['entries']
 def walk(s,d,v):
  k=key(s,d);a=entries[k];assert a['value']==v
  if k in seen:return
  win=terminal(s)
  if win is not None:assert a['terminal'] is True and v==('win' if win==s[2] else 'loss')
  else:
   assert d>0 and not a.get('terminal')
   moves=a['moves']; ids=[mid(m) for m in moves];ls=set(legal(s));assert len(set(ids))==len(ids) and set(ids)<=ls
   assert (len(ids)==1 if v=='win' else set(ids)==ls)
   for m in moves:walk(step(s,m),d-1,'loss' if v=='win' else 'win')
  seen.add(k)
 walk(board(c['state']),c['depth'],c['result']);assert seen==set(entries);return len(seen)
# Prove or disprove bounded forced win (not eventual outcome): at depth zero a nonterminal cannot have won.
@functools.lru_cache(maxsize=300000)
def force(s,d,p):
 w=terminal(s)
 if w is not None:return w==p
 if d==0:return False
 if s[2]==p:return any(force(step(s,asmove(m)),d-1,p) for m in legal(s))
 return all(force(step(s,asmove(m)),d-1,p) for m in legal(s))
old=json.loads((D.parent/'evidence/ultra-puzzle-proofs.json').read_text());print('shipped certs',len(old),'nodes',sum(check(c) for c in old))
rows=json.loads((D/'tactical-certificates.json').read_text());n=0;counts={};entries=0
for x in rows:
 c=x['cert'];s=board(c['state']);d=x['distance'];entries+=check(c);assert c['depth']==d and c['result']=='win';assert not force(s,d-1,s[2]);counts[str(d)]=counts.get(str(d),0)+1;n+=1
out={'new_certificates':n,'certificate_nodes':entries,'shortest_forced_win_distances':counts,'shipped_certificates':len(old)};(D/'certificate-result.json').write_text(json.dumps(out,indent=2));print(out)
