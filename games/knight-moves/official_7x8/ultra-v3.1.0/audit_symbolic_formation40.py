"""Third-method checks: direct subset enumeration with independent pass rules."""
import json
import sys
from itertools import combinations
from math import comb
from pathlib import Path
from game_records import line
from audit_tablebase29 import need

EXPECTED = dict(formations=3819816,homeCarriers=9549540,impossible=201350,
                universalImpossible=172536,minGuards=[6159552,3057933,130705,0,0,0],
                safeCarrierLayouts=[6159552,324801946,8370755596,140569526475,1730175616598,16645880875386],
                safeAllHomeLayouts=[1727712,93324392,2458488200,42122728284,528118045840,5168180457440])

def reachable(b,w,c):
    # Synthetic 0..5-blocker pass-graph query; not a legal game state.
    s=(tuple(w),tuple(b)),(None,c),1,'straight'
    seen={c};todo=[c]
    for a in todo:
        if a<28: return False
        for z in b:
            if z not in seen and line(s,a,z):
                seen.add(z);todo.append(z)
    return True

def relevant(b):
    out=set()
    for a,z in combinations(b,2):
        if a//7==z//7: stride=1
        elif a%7==z%7: stride=7
        else: continue
        out.update(range(a+stride,z,stride))
    return sorted(out-set(b))

def direct(b):
    # Enumerate only relevant occupied subsets; irrelevant placements
    # are counted by binomial coefficients. No edge-mask DP or inversion.
    rr=relevant(b);irrelevant=51-len(rr)
    counts=[[0]*6 for _ in b];all_home=[0]*6;subsets=0
    home=[i for i,x in enumerate(b) if x>=28]
    for j in range(min(5,len(rr))+1):
        for w in combinations(rr,j):
            good=[i for i in home if reachable(b,w,b[i])]
            subsets+=1
            for k in range(j,6):
                ways=comb(irrelevant,k-j)
                for i in good: counts[i][k]+=ways
                if good==home: all_home[k]+=ways
    return counts,all_home,subsets

def universal_formula(b):
    # Each mixed column must have one White blocker in the gap between
    # its two closest Black endpoints on opposite sides. Distinct gaps
    # are disjoint, and the crossing condition is necessary/sufficient.
    gaps=[]
    for c in range(7):
        lo=[x for x in b if x%7==c and x<28]
        hi=[x for x in b if x%7==c and x>=28]
        if lo and hi: gaps.append((min(hi)-max(lo))//7-1)
    need(len(gaps)<=2,'mixed-column bound')
    return [sum((-1)**len(s)*comb(51-sum(s),k)
                for j in range(len(gaps)+1) for s in combinations(gaps,j))
            for k in range(6)]

def audit(native,reference,sample):
    a=json.loads(Path(native).read_text());b=json.loads(Path(reference).read_text())
    need(a.pop('maxConsecutiveEdges')==5,'consecutive edge maximum')
    need(a==b==EXPECTED,'full independent census mismatch')
    need(sum(a['minGuards'])+a['impossible']==a['homeCarriers']==28*comb(55,4),'carrier mass')
    need(a['formations']==comb(56,5),'formation mass')
    total=a['homeCarriers']*comb(51,5)
    need(total==22432442432400,'occupancy denominator')
    rows=json.loads(Path(sample).read_text())['formations']
    need(len(rows)==2048,'sample size')
    for row in rows:
        B=row['blocks']
        need(B==sorted(set(B)) and len(B)==5 and all(type(x) is int and 0<=x<56 for x in B),'bad sample')
        need(row['allHome']==universal_formula(B),'universal gap formula disagreement')
    # Deterministic broad sample plus the most constrained geometry.
    chosen=rows[::64]+[max(rows,key=lambda x:len(relevant(x['blocks'])))]
    subsets=0
    for row in chosen:
        counts,u,n=direct(row['blocks']);subsets+=n
        need(counts==[c['safe'] for c in row['carrier']] and u==row['allHome'],'direct subset count disagreement')
    # A two-guard instance with exactly two 2-blocker placements.
    c,_,n=direct([1,14,24,28,31]);subsets+=n
    need(c[3]==[0,0,2,97,2304,35720],'two-guard necessity fixture')
    print(json.dumps(dict(**a,representedCarrierLayouts=total,
                          unsafeCarrierLayouts=total-a['safeCarrierLayouts'][5],
                          independentFullCensuses=2,universalFormulaChecks=len(rows),
                          directFormations=len(chosen)+1,directRelevantSubsets=subsets),sort_keys=True))

if __name__=='__main__':
    need(len(sys.argv)==4,'Usage: audit_symbolic_formation40.py NATIVE REFERENCE SAMPLE')
    audit(*sys.argv[1:])
