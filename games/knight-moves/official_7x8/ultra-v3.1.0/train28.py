"""Bounded-batch, warm-start policy/value training with frozen game splits.
No random-opening/exploration policy labels; no capped games. CPU NumPy only.
"""
import argparse, hashlib, json, math, os, subprocess
from collections import Counter
from pathlib import Path
import numpy as np
from game_records import audit_game, board
from atomic_write import atomic_text
ROOT=Path(__file__).resolve().parent

def read(p): return json.loads(Path(p).read_text())
def digest(b): return hashlib.sha256(b).hexdigest()
def canonical(s):
    blocks, balls, turn, geom=board(s)
    mirror=lambda x:x-x%7+6-x%7
    return min((geom,turn^swap,tuple(tuple(sorted(f(x) for x in blocks[p^swap])) for p in (0,1)),tuple(f(balls[p^swap]) for p in (0,1))) for swap,f in [(0,lambda x:x),(0,mirror),(1,lambda x:55-x),(1,lambda x:mirror(55-x))])

def inventory(directory, config_path):
    d=Path(directory).resolve(); m=read(d/'manifest.json')
    result=subprocess.run(['node',str(ROOT/'selfplay28.js'),str(d),str(Path(config_path).resolve()),str(d/'teacher.json'),'0'],capture_output=True,text=True,check=True)
    if json.loads(result.stdout)['completed']!=len(m['openings']): raise ValueError('Campaign incomplete')
    if (d/'.lock').exists(): raise ValueError('Campaign locked')
    seen=set(); openings=set(); groups={k:[] for k in ('train','validation','test')}; summary=Counter(); hashes={}
    for i,o in enumerate(m['openings']):
        p=d/'games'/f'{i}.json'; raw=p.read_bytes(); g=json.loads(raw); key=audit_game(g); op=canonical(g['positions'][4]);
        if key in seen or op in openings: raise ValueError('Duplicate game/opening across frozen splits')
        seen.add(key); openings.add(op); hashes[str(i)]=digest(raw); summary[g['reason']]+=1
        if g['reason']!='ply cap': groups[o['split']].append((p,hashes[str(i)]))
    if any(not x for x in groups.values()): raise ValueError('Empty resolved split')
    return m, groups, hashes, dict(summary)

def rows(entries, augment=False, blend=False):
    for p,h in entries:
        raw=p.read_bytes()
        if digest(raw)!=h: raise ValueError('Game shard changed during training')
        g=json.loads(raw)
        for i,(s,move,score,visits) in enumerate(zip(g['positions'],g['moves'],g['scores'],g['policies'])):
            if i<4 or score is None: continue
            t=s['turn']; outcome=0 if g['winner'] is None else 1 if g['winner']==t else -1
            for flip in range(2 if augment else 1):
                def f(q):
                    q=55-q if t else q
                    return q-q%7+6-q%7 if flip else q
                x=np.zeros(225,np.float32); idx=[f(q) for q in s['blocks'][t]]+[56+f(q) for q in s['blocks'][1-t]]+[112+f(s['balls'][t]),168+f(s['balls'][1-t])]; x[idx]=1;x[224]=s['geometry']=='queen'
                y=.7*outcome+.3*math.tanh(score/800) if blend else outcome
                z=np.zeros(114,np.float32); labels=visits if visits and any(v['n'] for v in visits) else [{'move':move,'n':1}]
                for v in labels:
                    a=v['move']; n=v['n']; z[f(a['from'])]+=n;z[56+f(a['to'])]+=n;z[112+int(a['kind']=='pass')]+=n
                for lo,hi in ((0,56),(56,112),(112,114)): z[lo:hi]/=z[lo:hi].sum()
                yield x,y,z

def batches(entries, batch=256, augment=False, blend=False):
    buf=[]
    for row in rows(entries,augment,blend):
        buf.append(row)
        if len(buf)==batch:
            yield pack(buf);buf=[]
    if buf: yield pack(buf)

def pack(buf):
    x,y,z=zip(*buf);return np.array(x),np.array(y,np.float32)[:,None],np.array(z)

def parameters(m):
    w=m['width']; p=[np.array(m[k],np.float32) for k in ('w','b','v','vb','p','pb')];p[2]=p[2].reshape(w,1);p[3]=p[3].reshape(1)
    if m['version']!=1 or not 1<=w<=128 or [a.shape for a in p]!=[(225,w),(w,),(w,1),(1,),(w,114),(114,)] or any(not np.isfinite(a).all() or np.max(np.abs(a))>=100 for a in p):raise ValueError('Invalid model')
    return p

def forward(p,x):
    w,b,v,vb,a,ab=p; pre=x@w+b;h=np.clip(pre,0,1);return pre,h,np.tanh(h@v+vb),h@a+ab

def metrics(p,entries):
    n=dec=correct=0; mse=ce=0.; hits=np.zeros(3,dtype=np.int64)
    for x,y,z in batches(entries):
        _,_,v,l=forward(p,x);n+=len(x);mse+=float(((v-y)**2).sum());mask=y!=0;dec+=int(mask.sum());correct+=int((np.sign(v[mask])==np.sign(y[mask])).sum())
        for j,(lo,hi) in enumerate(((0,56),(56,112),(112,114))):
            a=l[:,lo:hi];a=a-a.max(1,keepdims=True);ce+=float((np.log(np.exp(a).sum(1))-(a*z[:,lo:hi]).sum(1)).sum());hits[j]+=int((a.argmax(1)==z[:,lo:hi].argmax(1)).sum())
    if not n: raise ValueError('No supervised rows')
    return dict(rows=n,mse=mse/n,policyCrossEntropy=ce/n,decisiveAccuracy=correct/dec if dec else None,headAccuracy=(hits/n).tolist())

def train(directory,config_path,out,epochs,seed):
    if not 1<=epochs<=500 or not 1<=seed<=2**32-1:raise ValueError('Invalid training budget')
    m,groups,hashes,counts=inventory(directory,config_path); base=read(Path(directory)/'teacher.json');p=parameters(base);old=[a.copy() for a in p];rng=np.random.default_rng(seed);M=[np.zeros_like(a) for a in p];V=[np.zeros_like(a) for a in p];step=0
    initial=metrics(p,groups['validation']); best=initial['mse']+.1*initial['policyCrossEntropy'];bestp=[a.copy() for a in p];best_epoch=0;trace=[]
    for epoch in range(1,epochs+1):
        entries=[groups['train'][i] for i in rng.permutation(len(groups['train']))]
        for x,y,z in batches(entries,augment=True,blend=True):
            pre,h,v,l=forward(p,x);dv=2*(v-y)*(1-v*v)/len(x);dl=np.zeros_like(l)
            for lo,hi in ((0,56),(56,112),(112,114)):
                a=l[:,lo:hi];a=np.exp(a-a.max(1,keepdims=True));a/=a.sum(1,keepdims=True);dl[:,lo:hi]=.3*(a-z[:,lo:hi])/len(x)
            dh=(dv@p[2].T+dl@p[4].T)*((pre>0)&(pre<1));gr=[x.T@dh,dh.sum(0),h.T@dv,dv.sum(0),h.T@dl,dl.sum(0)];step+=1
            for j,g in enumerate(gr):
                M[j]=.9*M[j]+.1*g;V[j]=.999*V[j]+.001*g*g;p[j]-=.001*(M[j]/(1-.9**step))/(np.sqrt(V[j]/(1-.999**step))+1e-8)
        val=metrics(p,groups['validation']);objective=val['mse']+.1*val['policyCrossEntropy'];trace.append(dict(epoch=epoch,**val))
        if objective<best:best=objective;bestp=[a.copy() for a in p];best_epoch=epoch
    w,b,v,vb,a,ab=bestp;model=dict(version=1,width=len(b),w=w.tolist(),b=b.tolist(),v=v[:,0].tolist(),vb=float(vb[0]),p=a.tolist(),pb=ab.tolist());parameters(model)
    report=dict(schema=1,seed=seed,epochs=epochs,selectedEpoch=best_epoch,manifestSHA256=digest((Path(directory)/'manifest.json').read_bytes()),shardSHA256=hashes,results=counts,splitGames={k:len(v) for k,v in groups.items()},baselineValidation=initial,validation=metrics(bestp,groups['validation']),baselineTest=metrics(old,groups['test']),test=metrics(bestp,groups['test']),trace=trace,steps=step,parameters=sum(a.size for a in p),numpy=np.__version__,trainerSHA256=digest(Path(__file__).read_bytes()))
    out=Path(out);out.mkdir();atomic_text(out/'candidate.json',json.dumps(model,separators=(',',':'),allow_nan=False));report['candidateSHA256']=digest((out/'candidate.json').read_bytes());atomic_text(out/'report.json',json.dumps(report,indent=2,allow_nan=False));return report

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('directory');ap.add_argument('config');ap.add_argument('output');ap.add_argument('--epochs',type=int,default=10);ap.add_argument('--seed',type=int,default=28028);a=ap.parse_args();r=train(a.directory,a.config,a.output,a.epochs,a.seed);print(json.dumps({k:v for k,v in r.items() if k not in ('shardSHA256','trace')},indent=2))
