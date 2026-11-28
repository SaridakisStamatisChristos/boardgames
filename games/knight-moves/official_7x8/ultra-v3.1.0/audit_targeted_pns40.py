"""Independent replay of one-sided strategy trees; no producer search code."""
import json
import sys
from pathlib import Path
from audit_tablebase29 import LIVE_RULE, key, moves, step, term, need
from audit_proof_number40 import integer, history, bounded, audit as audit_pns

def audit(c):
    need(c['version']==1 and c['rule']==LIVE_RULE and c['method']=='targeted-threshold-tree','invalid proof header')
    depth=integer(c['depth'],0,12)
    budget=integer(c['budget'],1,200000)
    visited=integer(c['visited'],1,budget)
    s,counts=history(c)
    need(isinstance(c['certificates'],list) and len(c['certificates'])<=2,'invalid threshold list')
    goals=[]
    lo,hi=-1,1
    for z in c['certificates']:
        g,t=z['goal'],z['truth']
        need(g in ('win','nonloss') and type(t) is bool and all(g!=a for a,_ in goals),'invalid threshold')
        goals.append((g,t))
        if g=='win':
            if t: lo=1
            else: hi=min(hi,0)
        elif t: lo=max(lo,0)
        else: hi=-1
    need(lo<=hi,'contradictory thresholds')
    result=('loss','draw','win')[lo+1] if lo==hi else 'unknown'
    need(c['bounds']==[lo,hi] and c['result']==result,'incorrect certified bounds')
    total=edges=0
    def mid(m):
        return m['kind'],m['from'],m['to']
    for cert,(g,t) in zip(c['certificates'],goals):
        entries=cert['entries']
        need(cert['goal']==g and cert['truth'] is t and isinstance(entries,list) and len(entries)<=visited,'invalid threshold root')
        seen=set()
        def visit(q,d,i,k,truth):
            nonlocal edges
            integer(i,0,len(entries)-1)
            need(i not in seen,'duplicate or cyclic proof node')
            seen.add(i)
            n=entries[i]
            children=n['children']
            need(n['key']==key(q) and n['goal']==k and n['truth'] is truth and isinstance(children,list),'invalid threshold node')
            v=term(q,counts)
            if v is not None:
                exact=(v=='win') if k=='win' else (v!='loss')
                need(not children and exact is truth,'invalid terminal threshold')
                return
            need(d>0,'unproved frontier')
            legal=moves(q)
            if truth:
                need(len(children)==1,'existential obligation')
            else:
                need(len(children)==len(legal) and {mid(x['move']) for x in children}=={mid(m) for m in legal},'universal obligation')
            for e in children:
                child=step(q,e['move'])
                counts[child]+=1
                edges+=1
                try:
                    visit(child,d-1,e['id'],'nonloss' if k=='win' else 'win',not truth)
                finally:
                    counts[child]-=1
                    if not counts[child]:
                        del counts[child]
        visit(s,depth,cert['root'],g,t)
        need(len(seen)==len(entries),'unused certificate nodes')
        total+=len(seen)
    return dict(result=c['result'],proofNodes=total,proofEdges=edges,verified=bool(goals),bounds=[lo,hi],thresholds=len(goals))


def campaign(file):
    rows=json.loads(Path(file).read_text())
    groups={}
    checks=thresholds=certificates=0
    for row in rows:
        c=row['proof']
        v=audit_pns(c) if row['mode']=='baseline' else audit(c)
        need(v['result']==row['result'],'result mismatch')
        interval=v.get('bounds',[-1,1] if v['result']=='unknown' else [{'loss':-1,'draw':0,'win':1}[v['result']]]*2)
        g=(row['id'],c['depth'],c['budget'])
        old,seen=groups.get(g,([-1,1],set()))
        need(row['mode'] not in seen,'duplicate mode')
        seen.add(row['mode'])
        merged=[max(old[0],interval[0]),min(old[1],interval[1])]
        need(merged[0]<=merged[1],'contradictory bounds')
        groups[g]=merged,seen
        thresholds+=len(c['certificates'])
        certificates+=c['result']!='unknown'
        if c['depth']<=2:
            s,h=history(c)
            w,n=bounded(s,h,c['depth'])
            exact={'win':w,'nonloss':n}
            outcome='win' if w is True else 'loss' if n is False else 'draw' if w is False and n is True else 'unknown'
            for cert in c['certificates']:
                need(exact[cert['goal']] is cert['truth'],'oracle threshold disagreement')
            need(c['result']==outcome or (not row['completeBudget'] and c['result']=='unknown'),'oracle result mismatch')
            checks+=1
    need(all(seen=={'baseline','guided','balanced'} for _,seen in groups.values()),'missing ablation')
    return dict(queries=len(rows),groups=len(groups),certificates=certificates,thresholds=thresholds,oracleChecks=checks)

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='campaign':
        print(json.dumps(campaign(sys.argv[2])))
    else:
        print(json.dumps(audit(json.loads(Path(sys.argv[1]).read_text()))))
