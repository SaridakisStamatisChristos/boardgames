"""Independent replay of normalized threshold DAGs and certified intervals."""
from collections import Counter
import json
import sys
from pathlib import Path
from audit_tablebase29 import LIVE_RULE, key, parse, moves, step, term, need
from audit_proof_number40 import integer, history, bounded, audit as audit_tree
from audit_reduction40 import audit as audit_dfs
from audit_reduction40 import context

def normalize(s,counts,d):
    ident,_,_=context(s,counts,d,True,True)
    k,depth,hist=json.loads(ident)
    return ident,parse(k),Counter({parse(k):n for k,n in hist}),depth

def audit(c):
    need(c['version']==1 and c['method']=='dual-threshold-dag-pns' and c['rule']==LIVE_RULE,'bad DAG header')
    depth=integer(c['depth'],0,12)
    budget=integer(c['budget'],1,200000)
    visited=integer(c['visited'],1,budget)
    need(c['order'] in ('natural','progress') and isinstance(c['certificates'],list),'bad options')
    s,counts=history(c)
    root=normalize(s,counts,depth)
    goals=set()
    lo,hi=-1,1
    nodes=edges=0
    def mid(m):
        return m['kind'],m['from'],m['to']
    for cert in c['certificates']:
        goal,truth=cert['goal'],cert['truth']
        need(goal in ('win','nonloss') and goal not in goals and type(truth) is bool,'bad root threshold')
        goals.add(goal)
        if goal=='win':
            if truth: lo=1
            else: hi=min(hi,0)
        elif truth: lo=max(lo,0)
        else: hi=-1
        entries=cert['entries']
        need(isinstance(entries,list) and len(entries)<=visited,'proof size')
        seen={}
        def visit(q,k,t,i):
            nonlocal edges
            ident,s,h,d=q
            integer(i,0,len(entries)-1)
            n=entries[i]
            children=n['children']
            need(n['context']==ident and n['goal']==k and n['truth'] is t and isinstance(children,list),'invalid DAG context')
            ctx=ident,k,t
            if i in seen:
                need(seen[i]==ctx,'aliased DAG context')
                return
            seen[i]=ctx
            v=term(s,h)
            if v is not None:
                exact=v=='win' if k=='win' else v!='loss'
                need(not children and exact is t,'terminal threshold')
                return
            need(d>0,'unproved frontier')
            legal=moves(s)
            if t:
                need(len(children)==1,'existential obligation')
            else:
                need(len(children)==len(legal) and {mid(x['move']) for x in children}=={mid(m) for m in legal},'universal obligation')
            for e in children:
                q2=step(s,e['move'])
                h2=h.copy()
                h2[q2]+=1
                edges+=1
                visit(normalize(q2,h2,d-1),'nonloss' if k=='win' else 'win',not t,e['id'])
        visit(root,goal,truth,cert['root'])
        need(len(seen)==len(entries),'unused DAG nodes')
        nodes+=len(seen)
    need(lo<=hi,'contradictory thresholds')
    result=('loss','draw','win')[lo+1] if lo==hi else 'unknown'
    need(c['bounds']==[lo,hi] and c['result']==result,'incorrect certified bounds')
    return dict(result=result,bounds=[lo,hi],proofNodes=nodes,proofEdges=edges,thresholds=len(goals))

def campaign(file):
    rows=json.loads(Path(file).read_text())
    groups={}
    thresholds=certified=checks=0
    for row in rows:
        c=row['proof']
        engine=row['engine']
        if engine=='dag-pns':
            verified=audit(c)
            thresholds+=verified['thresholds']
            interval=verified['bounds']
        elif engine=='tree-pns':
            verified=audit_tree(c)
            interval=None
        elif engine=='reduced-dfs':
            verified=audit_dfs(c)
            interval=None
        else:
            raise ValueError('unknown campaign engine')
        need(verified['result']==row['result'],'campaign mismatch')
        if interval is None:
            v=verified['result']
            interval=[-1,1] if v=='unknown' else [{'loss':-1,'draw':0,'win':1}[v]]*2
        certified+=verified['result']!='unknown'
        group=(row['id'],c['depth'],c['budget'])
        if group not in groups:
            groups[group]=([-1,1],set())
        old,seen=groups[group]
        identity=(engine,row['order'])
        need(identity not in seen,'duplicate campaign case')
        seen.add(identity)
        merged=[max(old[0],interval[0]),min(old[1],interval[1])]
        need(merged[0]<=merged[1],'cross-engine threshold contradiction')
        groups[group]=(merged,seen)
        if c['depth']<=2:
            s,h=history(c)
            w,n=bounded(s,h,c['depth'])
            exact={'win':w,'nonloss':n}
            expected='win' if w is True else 'loss' if n is False else 'draw' if w is False and n is True else 'unknown'
            need(c['result']==expected or (not row.get('completeBudget') and c['result']=='unknown'),'oracle result disagreement')
            if engine=='dag-pns':
                for cert in c['certificates']:
                    need(exact[cert['goal']] is cert['truth'],'oracle threshold disagreement')
                if row.get('completeBudget'):
                    for goal,t in exact.items():
                        if t is not None:
                            need(any(z['goal']==goal and z['truth'] is t for z in c['certificates']) or verified['result']!='unknown','missing complete threshold')
            checks+=1
    expected_set={('tree-pns',None),('reduced-dfs',None),('dag-pns','natural'),('dag-pns','progress')}
    need(all(seen==expected_set for _,seen in groups.values()),'missing comparative configuration')
    return dict(queries=len(rows),groups=len(groups),certificates=certified,
                thresholds=thresholds,oracleChecks=checks)

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='campaign':
        print(json.dumps(campaign(sys.argv[2])))
    else:
        print(json.dumps(audit(json.loads(Path(sys.argv[1]).read_text()))))
