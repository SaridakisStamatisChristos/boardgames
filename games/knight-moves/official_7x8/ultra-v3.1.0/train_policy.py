"""Sparse-input clipped-ReLU board policy/value network. Split by entire game, validation selects checkpoint; independent test once."""
import argparse, json, os, numpy as np
from pathlib import Path
from game_records import audit_games
from atomic_write import atomic_text
ap=argparse.ArgumentParser();ap.add_argument('input',nargs='?',default='evidence/games.json');ap.add_argument('epochs',nargs='?',type=int,default=20);ap.add_argument('--test');ap.add_argument('--output',default='policy-model.json');ap.add_argument('--report',default='evidence/policy-training.json');ap.add_argument('--seed',type=int,default=20261127);a=ap.parse_args()
if not 1<=a.epochs<=500:raise ValueError('epochs outside 1..500')
rng=np.random.default_rng(a.seed)
def load(p):
 with open(p) as f: g=json.load(f)
 g=g['games'] if isinstance(g,dict) else g
 if not isinstance(g,list) or not g:raise ValueError('Expected nonempty games array')
 return g
paths=[Path(x).resolve() for x in [a.input,a.output,a.report]+([a.test] if a.test else [])]
if len(set(paths))!=len(paths) or any(x.exists() and y.exists() and os.path.samefile(x,y) for i,x in enumerate(paths) for y in paths[i+1:]):raise ValueError('Input, holdout and output paths must be distinct')
unique=audit_games(load(a.input));games=list(unique.values())
held=None
if a.test:
 held=audit_games(load(a.test))
 if unique.keys() & held.keys():raise ValueError('Training and holdout contain symmetry-equivalent game trajectories')

def rows(gs,augment=False,teacher=False):
 X=[]; y=[]; targets=[]
 for g in gs:
  if g['reason']=='ply cap':continue
  for i,(s,move) in enumerate(zip(g['positions'],g['moves'])):
   t=s['turn']
   coord=lambda x:55-x if t else x
   outcome=0 if g['winner'] is None else 1 if g['winner']==t else -1
   sc=(g.get('scores') or [None]*len(g['moves']))[i];
   yval=.7*outcome+.3*np.tanh(sc/800) if teacher and sc is not None else outcome
   visits=(g.get('policies') or [None]*len(g['moves']))[i] if teacher else None
   if visits and not any(z['n'] for z in visits):visits=None
   for flip in range(2 if augment else 1):
    f=lambda x: (x//7)*7+6-x%7 if flip else x
    x=np.zeros(225,np.float32); idx=[f(coord(q)) for q in s['blocks'][t]]+[56+f(coord(q)) for q in s['blocks'][1-t]]+[112+f(coord(s['balls'][t])),168+f(coord(s['balls'][1-t]))];x[idx]=1;x[224]=s['geometry']=='queen';X.append(x); y.append(yval)
    target=np.zeros(114,np.float32)
    for z in visits or [{'move':move,'n':1}]:
     m=z['move'];n=z['n']
     target[f(coord(m['from']))]+=n;target[56+f(coord(m['to']))]+=n;target[112+int(m['kind']=='pass')]+=n
    for lo,hi in [(0,56),(56,112),(112,114)]:
     total=target[lo:hi].sum()
     if total:target[lo:hi]/=total
     else:raise ValueError('Invalid policy visit targets')
    targets.append(target)
 if not X:raise ValueError('Training, validation and test partitions each require completed positions')
 return np.array(X),np.array(y,np.float32)[:,None],np.array(targets)
perm=rng.permutation(len(games));cut=int(.85*len(perm)) if a.test else int(.7*len(perm));end=len(perm) if a.test else int(.85*len(perm));train=[games[i] for i in perm[:cut]];val=[games[i] for i in perm[cut:end]];test=list(held.values()) if a.test else [games[i] for i in perm[end:]]
X,Y,T=rows(train,True,True); A,B,C=rows(val);D,F,G=rows(test);width=48
P=[rng.normal(0,.075,(225,width)).astype('f'),np.full((width,),.1,'f'),rng.normal(0,.075,(width,1)).astype('f'),np.zeros(1,'f'),rng.normal(0,.075,(width,114)).astype('f'),np.zeros(114,'f')];M=[np.zeros_like(x) for x in P];V=[np.zeros_like(x) for x in P];step=0

def forward(x):
 w,b,v,vb,p,pb=P;pre=x@w+b;h=np.clip(pre,0,1);value=np.tanh(h@v+vb);return pre,h,value,h@p+pb

def report(x,y,t):
 _,_,v,l=forward(x);cross=0
 for lo,hi in [(0,56),(56,112),(112,114)]:
  z=l[:,lo:hi];z=z-z.max(1,keepdims=True);cross+=float(np.mean(np.log(np.exp(z).sum(1))-(z*t[:,lo:hi]).sum(1)))
 decisive=y!=0
 return dict(samples=len(x),mse=float(np.mean((v-y)**2)),accuracy=float(np.mean(np.sign(v[decisive])==np.sign(y[decisive]))) if decisive.any() else None,fromAccuracy=float(np.mean(l[:,:56].argmax(1)==t[:,:56].argmax(1))),toAccuracy=float(np.mean(l[:,56:112].argmax(1)==t[:,56:112].argmax(1))),kindAccuracy=float(np.mean(l[:,112:].argmax(1)==t[:,112:].argmax(1))),policyCrossEntropy=cross)
initial=report(A,B,C);best=float('inf');bestP=None;bestEpoch=0
for epoch in range(a.epochs):
 for ids in np.array_split(rng.permutation(len(X)),max(1,len(X)//256)):
  x,y,t=X[ids],Y[ids],T[ids];pre,h,v,l=forward(x);dv=2*(v-y)*(1-v*v)/len(ids);dl=np.zeros_like(l)
  for lo,hi in [(0,56),(56,112),(112,114)]:
   z=l[:,lo:hi];z=np.exp(z-z.max(1,keepdims=True));z/=z.sum(1,keepdims=True);dl[:,lo:hi]=.3*(z-t[:,lo:hi])/len(ids)
  dh=(dv@P[2].T+dl@P[4].T)*((pre>0)&(pre<1));gr=[x.T@dh,dh.sum(0),h.T@dv,dv.sum(0),h.T@dl,dl.sum(0)];step+=1
  for j,g in enumerate(gr):
   M[j]=.9*M[j]+.1*g;V[j]=.999*V[j]+.001*g*g;P[j]-=.002*(M[j]/(1-.9**step))/(np.sqrt(V[j]/(1-.999**step))+1e-8)
 v=report(A,B,C);objective=v['mse']+.1*v['policyCrossEntropy']
 if objective<best:best=objective;bestP=[x.copy() for x in P];bestEpoch=epoch+1
 if epoch==0 or (epoch+1)%5==0:print(epoch+1,v,flush=True)
if bestP is None or any(not np.isfinite(x).all() for x in bestP):raise ValueError('No finite model checkpoint')
P=bestP;w,b,v,vb,p,pb=P
model=dict(version=1,width=width,w=w.tolist(),b=b.tolist(),v=v[:,0].tolist(),vb=float(vb[0]),p=p.tolist(),pb=pb.tolist())
atomic_text(a.output,json.dumps(model,separators=(',',':')))
atomic_text(a.report,json.dumps(dict(seed=a.seed,trainGames=len(train),validationGames=len(val),testGames=len(test),trainRows=len(X),epochs=a.epochs,selectedEpoch=bestEpoch,initialValidation=initial,validation=report(A,B,C),test=report(D,F,G),parameters=sum(x.size for x in P),source=a.input,testSource=a.test),indent=2))
