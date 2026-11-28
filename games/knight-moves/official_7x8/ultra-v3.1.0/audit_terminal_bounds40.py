"""Independent exhaustive mobility census and terminal-bound checks."""
from collections import Counter
from itertools import combinations
import json
import subprocess
from pathlib import Path
from audit_tablebase29 import key, moves, step, term, need
from audit_proof_number40 import history, audit, oracle
from game_records import knight, goal, initial
from audit_reduction40 import first_return

HERE=Path(__file__).resolve().parent

def census():
    neighbors=[set(j for j in range(56) if knight(i,j)) for i in range(56)]
    hist=Counter()
    witness=None
    minimum=56
    for q in combinations(range(56),4):
        n=len(set.union(*(neighbors[i] for i in q))-set(q))
        hist[n]+=1
        if n<minimum:
            minimum=n
            witness=list(q)
    return dict(placements=sum(hist.values()),minimum=minimum,witness=witness,
                histogram={str(k):v for k,v in hist.items()})

def lower(s,counts):
    if term(s,counts) is not None:
        return 0
    # A weaker but independent row-distance bound: at most two rows per knight move.
    b,_,p,_=s
    turns=[1+min((abs(x//7-(7 if t==0 else 0))+1)//2 for x in b[t]) for t in (0,1)]
    goal_bound=min(2*turns[p]-1,2*turns[1-p])
    rep=min([9]+[first_return(s,q)+4*max(0,2-n) for q,n in counts.items() if n])
    return min(goal_bound,rep)

def earliest(s,counts,d):
    if term(s,counts) is not None:
        return 0
    if not d:
        return None
    best=None
    for m in moves(s):
        q=step(s,m)
        counts[q]+=1
        try:
            v=earliest(q,counts,d-1)
        finally:
            counts[q]-=1
            if not counts[q]:
                del counts[q]
        if v is not None:
            best=1+v if best is None else min(best,1+v)
            if best==1:
                break
    return best

def check_census():
    result=census()
    actual=json.loads(subprocess.check_output(['node','terminal_bounds40.js'],cwd=HERE,text=True))
    need(actual==result and result['placements']==367290 and result['minimum']==7,'mobility census mismatch')
    return result

def campaign(file):
    rows=json.loads(Path(file).read_text())
    checked=0
    groups={}
    for row in rows:
        c=row['proof']
        verified=audit(c)
        need(verified['result']==row['result'],'proof result mismatch')
        group=(row['id'],c['depth'],c['budget'])
        values=groups.setdefault(group,{})
        need(row['bounded'] not in values,'duplicate ablation')
        values[row['bounded']]=c['result']
        if c['depth']<=2:
            exact=oracle(c)
            need(c['result']==exact,'complete bounded oracle disagreement')
            s,counts=history(c)
            actual=earliest(s,counts,c['depth'])
            bound=lower(s,counts)
            need(actual is None or bound<=actual,'independent terminal bound violation')
            need(not row['bounded'] or not (row['rootLower']>c['depth'] and actual is not None),'pruned reachable terminal')
            checked+=1
        if row['bounded'] and c['visited']==1 and c['pruned']==1:
            s,counts=history(c)
            need(lower(s,counts)>c['depth'],'root pruning not independently supported')
    for values in groups.values():
        need(set(values)=={False,True},'missing ablation')
        need(len(set(values.values())-{'unknown'})<=1,'contradictory proofs')
    return dict(queries=len(rows),oracleChecks=checked,certificates=sum(r['result']!='unknown' for r in rows))

if __name__=='__main__':
    import sys
    if len(sys.argv)==2 and sys.argv[1]=='census':
        print(json.dumps(check_census(),sort_keys=True))
    elif len(sys.argv)==3 and sys.argv[1]=='campaign':
        print(json.dumps(campaign(sys.argv[2]),sort_keys=True))
    else:
        raise SystemExit('Usage: audit_terminal_bounds40.py census | campaign PROOFS')
