"""Independent Python rules replay and bounded dual-threshold oracle for KM4-05."""
from collections import Counter
import json
import sys
from pathlib import Path
from audit_tablebase29 import LIVE_RULE, board, key, parse, moves, step, term, need

def integer(x,a,b):
    need(type(x) is int and a<=x<=b,'invalid integer bound')
    return x

def history(c):
    s=board(c['state'])
    hist=c['history']
    need(isinstance(hist,list) and 1<=len(hist)<=10001 and hist[-1]==key(s),'invalid history')
    counts=Counter()
    prev=None
    for k in hist:
        q=parse(k)
        if prev is not None:
            need(term(prev,counts) is None and any(step(prev,m)==q for m in moves(prev)),'illegal history transition')
        counts[q]+=1
        prev=q
    return s,counts

def audit(c):
    need(c['version']==1 and c['rule']==LIVE_RULE and c['method']=='dual-threshold-pns','invalid proof header')
    depth=integer(c['depth'],0,12)
    budget=integer(c['budget'],1,200000)
    visited=integer(c['visited'],1,budget)
    integer(c['expanded'],0,visited-1)
    integer(c['budgetBlocked'],0,visited)
    s,counts=history(c)
    results={'win':[('win',True)],'loss':[('nonloss',False)],'draw':[('win',False),('nonloss',True)],'unknown':[]}
    need(c['result'] in results,'invalid result')
    goals=results[c['result']]
    need(isinstance(c['certificates'],list) and len(c['certificates'])==len(goals),'missing threshold certificate')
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
    return dict(result=c['result'],proofNodes=total,proofEdges=edges,verified=bool(goals))

def negate(v):
    return None if v is None else not v

def disjunction(values):
    return True if True in values else None if None in values else False

def bounded(s,counts,depth):
    """Exhaustive independent oracle: truth/false/unknown for both thresholds."""
    v=term(s,counts)
    if v is not None:
        return v=='win',v!='loss'
    if depth==0:
        return None,None
    children=[]
    for m in moves(s):
        q=step(s,m)
        counts[q]+=1
        try:
            children.append(bounded(q,counts,depth-1))
        finally:
            counts[q]-=1
            if not counts[q]:
                del counts[q]
    return disjunction([negate(n) for w,n in children]),disjunction([negate(w) for w,n in children])

def oracle(c):
    s,counts=history(c)
    w,n=bounded(s,counts,c['depth'])
    return 'win' if w is True else 'loss' if n is False else 'draw' if w is False and n is True else 'unknown'

def campaign(file):
    rows=json.loads(Path(file).read_text())
    for row in rows:
        c=row['proof']
        v=audit(c)
        need(v['result']==row['result'],'campaign result mismatch')
        if c['depth']<=2:
            exact=oracle(c)
            need(c['result']=='unknown' or c['result']==exact,'oracle disagreement')
            if row.get('completeBudget'):
                need(c['result']==exact,'unexpected incomplete search')
    return dict(queries=len(rows),certificates=sum(r['result']!='unknown' for r in rows),
                oracleChecks=sum(r['proof']['depth']<=2 for r in rows))

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='campaign':
        print(json.dumps(campaign(sys.argv[2])))
    elif len(sys.argv)==3 and sys.argv[1]=='oracle':
        print(json.dumps(oracle(json.loads(Path(sys.argv[2]).read_text()))))
    else:
        print(json.dumps(audit(json.loads(Path(sys.argv[1]).read_text()))))
