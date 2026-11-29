"""Independent Python replay of dynamic guard samples and structural witnesses."""
import json
import sys
from itertools import combinations
from pathlib import Path
from game_records import board, goal, knight, receivers, step
from audit_tablebase29 import moves, need

CASES=[
 ([50,51,52,53,54],52,1,230300,230300),
 ([1,14,24,28,31],28,3,2209,2209),
 ([10,24,27,33,38],33,29,230300,93415),
 ([13,31,35,38,50],31,16,230300,230300),
 ([21,28,40,41,50],28,3,0,0),
 ([28,29,30,31,32],30,3,230300,47),
 ([14,21,30,38,52],52,1,230300,186130),
 ([7,21,28,40,52],52,1,230300,217650)
]

def barrier(q):
    b,balls,t,g=q
    return balls[1]>=28 and all(x>=28 for x in receivers((b,balls,1,g)))

def preserve(q):
    if not barrier(q): return False
    for b in moves(q):
        z=step(q,b)
        if not any(barrier(step(z,a)) for a in moves(z)):
            return False
    return True

def structural_witness():
    B=[28,29,30,31,32];c=30;w=3
    # If one required target is empty, the indicated Black knight
    # move produces a carrier-connected path of adjacent pieces.
    # No intervening square can be occupied by White.
    for source,target in ((31,22),(28,23),(29,24)):
        need(source in B and source!=c and target not in B and target!=w and knight(source,target),'bad threat')
        after=set(B)-{source}|{target}
        seen={c};todo=[c]
        for x in todo:
            for y in after-seen:
                if abs(x//7-y//7)+abs(x%7-y%7)==1:
                    seen.add(y);todo.append(y)
        need(target in seen and target<28,'adjacent crossing not forced')
    free=set(range(56))-set(B)-{w,22,23,24}
    need(len(free)==47,'wrong formula cardinality')
    for x in sorted(free):
        q=board(dict(blocks=[[w,22,23,24,x],B],balls=[w,c],turn=1,geometry='straight'))
        need(preserve(q),'three-guard formula false')
    return len(free)

def audit(path):
    data=json.loads(Path(path).read_text())
    need(len(data['reports'])==len(data['native'])==8 and len(data['samples'])==2048,'incomplete campaign')
    seed=2929;checks=accepted=0
    def rand(n):
        nonlocal seed
        seed=(1664525*seed+1013904223)&0xffffffff
        return seed*n//4294967296
    for i,(B,c,w,sc,rc) in enumerate(CASES):
        report=data['reports'][i]
        need((report['B'],report['c'],report['w'])==(B,c,w),'wrong slice')
        need(report['value'] is True and report['staticCount']==sc and report['robustCount']==rc and report['total']==230300,'symbolic count mismatch')
        need(data['native'][i]==dict(total=230300,staticCount=sc,robustCount=rc),'independent exhaustive count mismatch')
        yes=0
        for j in range(256):
            pool=[x for x in range(56) if x!=w and x not in B]
            W=[w]+[pool.pop(rand(len(pool))) for _ in range(4)]
            q=board(dict(blocks=[W,B],balls=[w,c],turn=1,geometry='straight'))
            sample=data['samples'][i*256+j]
            need(board(sample['state'])==q,'sample identity mismatch')
            st=barrier(q);v=preserve(q)
            need(sample['static'] is st and sample['value'] is v,'independent rule mismatch')
            checks+=1;yes+=v
        need(report['checked']==256 and report['accepted']==yes,'sample metrics')
        accepted+=yes
    n=structural_witness()
    expected=dict(slices=8,total=1842400,staticCount=1384009,robustCount=960051,
                  checks=2048,yes=1074,formulaChecks=230300,formulaAccepted=47)
    need(data['summary']==expected and accepted==1074,'aggregate mismatch')
    print(json.dumps(dict(**expected,pythonReplay=checks,threeGuardWitnesses=n,
                          necessaryAdjacentThreats=3),sort_keys=True))

if __name__=='__main__':
    need(len(sys.argv)==2,'Usage: audit_dynamic_guard40.py REPORT')
    audit(sys.argv[1])
