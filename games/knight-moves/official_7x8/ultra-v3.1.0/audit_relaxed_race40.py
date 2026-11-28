"""Independent relaxed reachability replay; a reachable relaxation is not a game proof."""
import json
import sys
from functools import lru_cache
from pathlib import Path
from audit_tablebase29 import need, term
from audit_proof_number40 import history, integer
from audit_reduction40 import first_return
from audit_targeted_pns40 import audit as audit_strategy
from game_records import knight

def goal(x):
    return x//7==7

def position(s,p):
    blocks,balls,_,g=s
    def flip(x): return x if p==0 else (7-x//7)*7+x%7
    return dict(blocks=sorted(map(flip,blocks[p])),ball=flip(balls[p]),geometry=g)

def actions(b,ball,g):
    if goal(ball): return []
    seen={ball}
    pending=[ball]
    for a in pending:
        if goal(a): continue
        for z in b:
            dx,dy=abs(a%7-z%7),abs(a//7-z//7)
            if z not in seen and (not dx or not dy or g=='queen' and dx==dy):
                seen.add(z)
                pending.append(z)
    return [('pass',ball,z) for z in sorted(seen-{ball})]+[
        ('block',a,z) for a in b if a!=ball for z in range(56) if z not in b and knight(a,z)]

def step(b,ball,m):
    kind,a,z=m
    return (b,z) if kind=='pass' else (tuple(sorted((set(b)-{a})|{z})),ball)

def row_lower(b,ball):
    return 0 if goal(ball) else 1+min((8-x//7)//2 for x in b)

def audit_race(c):
    s,h=history(c)
    depth=integer(c['depth'],0,12)
    budget=integer(c['nodes'],1,200000)
    terminal=term(s,h) is not None
    rep=0 if h[s]>=3 else min([9]+[first_return(s,q)+4*max(0,2-n) for q,n in h.items() if n])
    need(c['terminal'] is terminal and c['repetitionLower']==rep,'terminal or repetition mismatch')
    need(len(c['sides'])==2,'missing sides')
    checked=0
    for p,z in enumerate(c['sides']):
        q=position(s,p)
        b,ball,g=tuple(q['blocks']),q['ball'],q['geometry']
        d=(depth+int(s[2]==p))//2
        need(z['version']==1 and z['player']==p and z['position']==q and z['turns']==d and z['budget']==budget,'wrong relaxed query')
        integer(z['visited'],1,budget)
        need(z['rowLower']==row_lower(b,ball),'row lower mismatch')
        need(z['status'] in ('reachable','unreachable','unknown'),'bad relaxed status')
        if z['status']=='reachable':
            witness=z['witness']
            need(isinstance(witness,list) and len(witness)<=d,'bad witness')
            for m in witness:
                a=(m['kind'],m['from'],m['to'])
                need(a in actions(b,ball,g),'illegal relaxed witness')
                b,ball=step(b,ball,a)
            need(goal(ball),'witness does not score')
            checked+=1
        else:
            need(z['witness'] is None,'unproved witness')
            if z['status']=='unreachable':
                # Exhaust every admissible relaxed branch independently.
                # A completed JS failure visits every unique context, so
                # its budget is also an upper bound on unique audit states.
                calls=0
                @lru_cache(None)
                def reach(bb,sphere,remaining):
                    nonlocal calls
                    calls+=1
                    need(calls<=budget,'independent exhaustion budget exceeded')
                    if goal(sphere): return True
                    if row_lower(bb,sphere)>remaining: return False
                    return any(reach(*step(bb,sphere,m),remaining-1) for m in actions(bb,sphere,g))
                need(not reach(b,ball,d),'false relaxed impossibility')
                checked+=1
    free=not terminal and rep>depth and all(z['status']=='unreachable' for z in c['sides'])
    need(c['terminalFree'] is free,'incorrect root gate')
    return checked,free

def campaign(file):
    rows=json.loads(Path(file).read_text())
    seen=set()
    counts=dict(queries=len(rows),sidesChecked=0,terminalFree=0,extraBounds=0,unknown=0,certified=0)
    for row in rows:
        c=row['race']
        k=(row['id'],c['depth'])
        need(k not in seen,'duplicate query')
        seen.add(k)
        n,free=audit_race(c)
        baseline=row['baseline']
        need(baseline['state']==c['state'] and baseline['history']==c['history'] and baseline['depth']==c['depth'],'baseline query drift')
        b=audit_strategy(baseline)
        need(b['result']==row['result'] and b['bounds']==row['bounds'],'gate baseline disagreement')
        counts['sidesChecked']+=n
        counts['terminalFree']+=int(free)
        counts['unknown']+=sum(z['status']=='unknown' for z in c['sides'])
        counts['extraBounds']+=sum(z['status']=='unreachable' and z['rowLower']<=z['turns'] for z in c['sides'])
        need(row['skipped'] is free,'wrong gate decision')
        if free:
            need(row['proof'] is None and row['result']=='unknown' and row['bounds']==[-1,1],'gate asserted outcome')
        else:
            proof=row['proof']
            need(proof['state']==c['state'] and proof['history']==c['history'] and proof['depth']==c['depth'],'fallback query drift')
            a=audit_strategy(proof)
            need(a['result']==row['result'] and a['bounds']==row['bounds'],'wrong fallback')
            counts['certified']+=int(a['result']!='unknown')
    need(len(rows)==62,'campaign cardinality')
    return counts

if __name__=='__main__':
    print(json.dumps(campaign(sys.argv[1]),sort_keys=True))
