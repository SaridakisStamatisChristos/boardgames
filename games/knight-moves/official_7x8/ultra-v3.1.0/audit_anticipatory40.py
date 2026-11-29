"""Independent rule replay and direct-subset audit of the anticipatory census."""
import json
import random
import subprocess
import sys
from itertools import combinations
from math import comb
from pathlib import Path
from game_records import board, goal, knight, line, receivers, step
from audit_tablebase29 import moves, need

CASES=[
 ([50,51,52,53,54],52,1,230300,230300,230300,230300),
 ([1,14,24,28,31],28,3,2209,2209,2209,1201),
 ([10,24,27,33,38],33,29,230300,230300,93415,10889),
 ([13,31,35,38,50],31,16,230300,230300,230300,79696),
 ([21,28,40,41,50],28,3,0,0,0,0),
 ([28,29,30,31,32],30,3,230300,47,47,8),
 ([14,21,30,38,52],52,1,230300,230300,186130,186130),
 ([7,21,28,40,52],52,1,230300,230300,217650,217650),
 ([7,29,30,31,32],31,3,230300,1,1,1)
]
HIST=[8238250,1031804,74307,4506,902,2009,3423,6247,10689,15429,20211,24708,26473,25761,21374,17154,11698,7208,3990,1784,898,300,182,100,85,24,22,2]
GUARDABLE=[8238187,1031774,74119,4066,44]
EXPECTED=dict(formations=3819816,homeCarriers=9549540,staticSafe=16645880875386,
              necessarySafe=14939653638446,staticImpossible=201350,newImpossible=0,
              maxGuardableThreats=4,maxExample=[7,29,30,31,32],maxCarrier=31,
              histogram=HIST+[0]*(57-len(HIST)),guardableHistogram=GUARDABLE+[0]*52)

def adjacent_cross(B,c):
    seen={c};todo=[c]
    for x in todo:
        if x<28: return True
        for y in B:
            if y not in seen and abs(x//7-y//7)+abs(x%7-y%7)==1:
                seen.add(y);todo.append(y)
    return False

def targets(B,c):
    result=set()
    for x in B:
        if x==c: continue
        for y in range(56):
            if y not in B and knight(x,y) and adjacent_cross((set(B)-{x})|{y},c):
                result.add(y)
    return result

def barrier(q):
    b,balls,t,g=q
    return balls[1]>=28 and all(x>=28 for x in receivers((b,balls,1,g)))

def eligible(q):
    return barrier(q) and targets(q[0][1],q[1][1])<=set(q[0][0])

def one(q):
    return barrier(q) and all(any(barrier(step(step(q,b),a)) for a in moves(step(q,b))) for b in moves(q))

def upper(q):
    if not eligible(q): return False
    for b in moves(q):
        z=step(q,b)
        found=False
        for a in moves(z):
            y=step(z,a)
            if barrier(y) and (eligible(y) or a['kind']=='pass' and any(goal(0,x) for x in y[0][0])):
                found=True;break
        if not found: return False
    return True

def exact2(q):
    if not barrier(q): return False
    for b in moves(q):
        z=step(q,b)
        if not any(barrier(y) and (goal(0,y[1][0]) or one(y))
                   for a in moves(z) for y in [step(z,a)]): return False
    return True

def geometric_barrier(B,W,c):
    if c<28: return False
    # Synthetic geometric guard sets need not contain five blocks or a White carrier.
    s=(tuple(W),tuple(B)),(None,c),1,'straight'
    seen={c};todo=[c]
    for x in todo:
        if x<28: return False
        for y in B:
            if y not in seen and line(s,x,y):
                seen.add(y);todo.append(y)
    return True

def direct_count(B,c,forced):
    if c<28 or adjacent_cross(B,c) or len(forced)>5: return 0,0
    relevant=set()
    for x,y in combinations(B,2):
        if x//7==y//7: stride=1
        elif x%7==y%7: stride=7
        else: continue
        relevant.update(range(x+stride,y,stride))
    relevant=sorted(relevant-set(B)-forced)
    left=5-len(forced);irrelevant=51-len(forced)-len(relevant)
    total=0;subsets=0
    for k in range(min(left,len(relevant))+1):
        for more in combinations(relevant,k):
            subsets+=1
            if geometric_barrier(B,forced|set(more),c):
                total+=comb(irrelevant,left-k)
    return total,subsets

def census_audit(path,binary):
    census=json.loads(Path(path).read_text());need(census==EXPECTED,'full census regression')
    need(sum(census['histogram'])==28*comb(55,4)==census['homeCarriers'],'carrier mass')
    need(sum(census['guardableHistogram'])+census['staticImpossible']==census['homeCarriers'],'guardable mass')
    need(census['formations']==comb(56,5),'formation mass')
    rng=random.Random(391)
    formations=[sorted(rng.sample(range(56),5)) for _ in range(128)]
    formations.extend(B for B,*_ in CASES)
    raw=subprocess.run([binary,'--query'],input=''.join(' '.join(map(str,B))+'\n' for B in formations),
                       text=True,capture_output=True,check=True,timeout=60)
    rows=[json.loads(s) for s in raw.stdout.splitlines()]
    need(len(rows)==len(formations),'native query count')
    carriers=subsets=0
    for B,row in zip(formations,rows):
        need(set(row)=={'mandatory','staticCount','necessaryCount'},'query fields')
        need(all(len(v)==5 for v in row.values()),'query size')
        for i,c in enumerate(B):
            if c<28:
                need(all(v[i]==0 for v in row.values()),'lower carrier entry')
                continue
            T=targets(B,c);need(row['mandatory'][i]==sum(1<<x for x in T),'mandatory mask mismatch')
            st,n=direct_count(B,c,set());ne,m=direct_count(B,c,T)
            need(row['staticCount'][i]==st and row['necessaryCount'][i]==ne,'independent subset count mismatch')
            carriers+=1;subsets+=n+m
    return dict(censusFormations=len(formations),censusCarriers=carriers,directRelevantSubsets=subsets)

def audit(report,census,binary):
    data=json.loads(Path(report).read_text())
    need(len(data['reports'])==len(data['native'])==9 and len(data['samples'])==2304,'campaign size')
    seed=2929;checks=accepted=0
    def rand(n):
        nonlocal seed
        seed=(1664525*seed+1013904223)&0xffffffff
        return seed*n//4294967296
    for i,(B,c,w,sc,nc,oc,uc) in enumerate(CASES):
        row=data['reports'][i]
        need((row['B'],row['c'],row['w'])==(B,c,w),'slice identity')
        need(row['value'] is True and (row['total'],row['staticCount'],row['necessaryCount'],row['oneRoundCount'],row['upperCount'])==(230300,sc,nc,oc,uc),'slice count')
        need(data['native'][i]==dict(total=230300,staticCount=sc,necessaryCount=nc,upperCount=uc),'native slice count')
        T=targets(B,c)
        need({m['to'] for m in row['targets']}==T and len(row['targets'])==len(T),'threat coverage')
        for m in row['targets']:
            x,y=m['from'],m['to']
            need(m['kind']=='block' and x in B and x!=c and y not in B and knight(x,y) and adjacent_cross((set(B)-{x})|{y},c),'invalid threat witness')
        yes=0
        for j in range(256):
            pool=[x for x in range(56) if x!=w and x not in B]
            W=[w]+[pool.pop(rand(len(pool))) for _ in range(4)]
            q=board(dict(blocks=[W,B],balls=[w,c],turn=1,geometry='straight'))
            sample=data['samples'][i*256+j]
            need(board(sample['state'])==q,'sample identity')
            v=upper(q);o=one(q);g=eligible(q)
            need(sample['upper'] is v and sample['one'] is o and sample['eligible'] is g and (not v or o),'independent rule mismatch')
            checks+=1;yes+=v
        need(row['checked']==256 and row['accepted']==yes,'sample metrics')
        accepted+=yes
    exact_candidates=0;survivors=0;false_positives=0
    need([x['slice'] for x in data['exact']]==[5,8],'exact slice identity')
    for section in data['exact']:
        i=section['slice'];B,c,w,*_=CASES[i]
        fixed={w}|targets(B,c);free=sorted(set(range(56))-set(B)-fixed)
        want={tuple(sorted(fixed|set(x))) for x in combinations(free,5-len(fixed))}
        seen=set();good=[]
        for row in section['rows']:
            q=board(row['state']);W=q[0][0]
            need(q[0][1]==tuple(B) and q[1]==(w,c) and q[2:]==(1,'straight') and W in want and W not in seen,'exact candidate identity')
            seen.add(W);v=exact2(q);u=upper(q)
            need(row['two'] is v and row['upper'] is u and (not v or u),'exact two-round mismatch')
            if v: good.append(list(W))
            exact_candidates+=1;survivors+=v;false_positives+=u and not v
        need(seen==want and good==section['surviving'],'incomplete exact candidate set')
        need(good==([[3,16,22,23,24]] if i==5 else [[3,22,23,24,25]]),'unique survivor regression')
    expected=dict(slices=9,total=2072700,staticCount=1614309,necessaryCount=1153757,
                  oneRoundCount=960052,upperCount=725875,checks=2304,yes=812,exactCandidates=48,exactSurvivors=2)
    need(data['summary']==expected and accepted==812 and exact_candidates==48 and survivors==2 and false_positives==7,'aggregate mismatch')
    print(json.dumps(dict(**expected,pythonReplay=checks,relaxationFalsePositives=false_positives,
                          **census_audit(census,binary)),sort_keys=True))

if __name__=='__main__':
    need(len(sys.argv)==4,'Usage: audit_anticipatory40.py REPORT CENSUS BINARY')
    audit(*sys.argv[1:])
