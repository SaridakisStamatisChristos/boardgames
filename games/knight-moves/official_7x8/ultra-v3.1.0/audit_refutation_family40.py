"""Independent rule replay of compatible symbolic refutation family reports."""
import copy
import json
import sys
from pathlib import Path
from game_records import board, knight, step
from audit_tablebase29 import moves, need
from audit_first_nonloss40 import mid, integer
from audit_barrier_cut40 import terminal

CASES=[
 ([50,51,52,53,54],52,1,230300,230300,True),
 ([1,14,24,28,31],28,3,2209,2209,None),
 ([10,24,27,33,38],33,29,230300,109663,True),
 ([13,31,35,38,50],31,16,230300,230300,True),
 ([21,28,40,41,50],28,3,0,0,True),
 ([28,29,30,31,32],30,3,230300,2601,None),
 ([14,21,30,38,52],52,1,230300,187702,True),
 ([7,21,28,40,52],52,1,230300,217954,True),
 ([7,29,30,31,32],31,3,230300,3012,None),
 ([17,29,35,37,47],29,39,230300,38290,True)
]

def possible(B,c,w):
    return [('pass',c,t) for t in B if t!=c and t>=28]+[
        ('block',x,y) for x in B if x!=c
        for y in range(56) if y not in B and y!=w and knight(x,y)]

def audit_slice(row,native,case):
    B,c,w,sc,pc,complete=case
    need((row['B'],row['c'],row['w'])==(B,c,w),'slice identity')
    need(row['value'] is complete and row['staticCount']==sc and row['prefixCount']==pc,'slice count')
    need(row['total']==230300 and row['robustCount']==(pc if complete else None),'completion contract')
    need(row['refutedCount']==sc-pc,'refutation mass')
    n=integer(row['nodes'],0,300000);ops=integer(row['operations'],0,5000000)
    if complete is None:need(n==300000 or ops==5000000,'unknown without cutoff')
    fs=row['families'];integer(row['obligations'],0,36)
    need(type(fs) is list and len(fs)==row['obligations'],'obligation coverage')
    actions=possible(B,c,w);indices=[];counts=[]
    for f in fs:
        need(set(f)=={'move','refuted'},'family fields')
        m=mid(f['move']);need(m in actions,'illegal symbolic action')
        indices.append(actions.index(m));counts.append(integer(f['refuted'],0,sc))
    need(indices==sorted(set(indices)) and sum(counts)==sc-pc,'family partition')
    # Native counts use explicit boards and moves, without any symbolic cut.
    need(set(native)=={'total','staticCount','prefixCount','fullCount','counts'},'oracle fields')
    need((native['total'],native['staticCount'],native['prefixCount'])==(230300,sc,pc),'native coverage')
    need(native['counts']==counts,'native family count disagreement')
    full=integer(native['fullCount'],0,pc)
    if complete:need(full==pc,'native full count disagreement')
    return full

def classify_reference(q,families,complete):
    t=terminal(q)
    if t is False:return False,None,False
    legal={mid(b):step(q,b) for b in moves(q)}
    failed=set()
    for b,z in legal.items():
        if not any(terminal(step(z,a)) is not False for a in moves(z)):
            failed.add(b)
    # Mirror safe base must not be refuted by any one-round obligation.
    if t is True:need(not failed,'safe mirror base refuted')
    first=next((f['move'] for f in families if mid(f['move']) in failed),None)
    result=False if first else True if complete else None
    return result,first,not failed

def campaign(path):
    data=json.loads(Path(path).read_text());reports=data['reports'];native=data['native'];samples=data['samples']
    need(len(reports)==len(native)==10 and len(samples)==1280,'campaign coverage')
    seed=2917;yes=no=unknown=witnesses=0;full_count=0
    def rand(n):
        nonlocal seed
        seed=(1664525*seed+1013904223)&0xffffffff
        return seed*n//4294967296
    for i,case in enumerate(CASES):
        row=reports[i];full_count+=audit_slice(row,native[i],case)
        B,c,w,sc,pc,complete=case;y=n=u=k=0
        for j in range(128):
            pool=[x for x in range(56) if x!=w and x not in B]
            W=[w]+[pool.pop(rand(len(pool))) for _ in range(4)]
            q=board(dict(blocks=[W,B],balls=[w,c],turn=1,geometry='straight'))
            a=samples[128*i+j];need(board(a['state'])==q,'sample identity')
            v,black,full=classify_reference(q,row['families'],complete)
            need(a['value'] is v and a['black']==black and a['full'] is full,'sample classification or witness')
            if v is not None:need(v is full,'symbolic negative or positive inconsistent')
            y+=v is True;n+=v is False;u+=v is None;k+=black is not None
        need((y,n,u,k)==(row['yes'],row['no'],row['unknown'],row['witnesses']),'sample counters')
        yes+=y;no+=n;unknown+=u;witnesses+=k
        print(json.dumps(dict(slice=i,complete=complete,static=sc,prefix=pc,fullCount=native[i]['fullCount'],
                              nonemptyFamilies=sum(f['refuted']>0 for f in row['families'])),sort_keys=True),flush=True)
    # Concrete scoring exit from PR54 must survive compatible P1.
    q=board(dict(blocks=[[24,25,39,44,52],[17,29,35,37,47]],balls=[39,29],turn=1,geometry='straight'))
    need(classify_reference(q,reports[9]['families'],True)==(True,None,True),'scoring escape regression')
    # Audit adversarial mutations of the family report, not a claim that
    # aggregate counts are self-contained proof certificates.
    orig=reports[2];oracle=native[2];bad=[]
    def change(fn):
        x=copy.deepcopy(orig);fn(x);bad.append(x)
    change(lambda x:x.update(prefixCount=x['prefixCount']+1))
    change(lambda x:x.update(refutedCount=0))
    change(lambda x:x['families'].pop())
    change(lambda x:x['families'].append(copy.deepcopy(x['families'][0])))
    change(lambda x:x['families'][0].update(move={'kind':'block','from':0,'to':0}))
    change(lambda x:x['families'][0].update(refuted=1))
    change(lambda x:x.update(robustCount=None))
    change(lambda x:x.update(value=None))
    for x in bad:
        try:audit_slice(x,oracle,CASES[2])
        except (ValueError,TypeError,KeyError):continue
        raise AssertionError('tampered report accepted')
    summary=dict(slices=10,total=2303000,completed=7,staticSafe=1844609,
                 symbolicRefuted=822578,nonemptyFamilies=24,exactNativeSafe=full_count,
                 samples=1280,yes=yes,no=no,unknown=unknown,witnesses=witnesses)
    need((yes,no,unknown,witnesses)==(559,716,5,461) and summary==data['summary'],'summary')
    print(json.dumps(dict(**summary,independentRuleReplay=1280,corruptionsRejected=len(bad),
                          exactNativeRefuted=1844609-full_count),sort_keys=True),flush=True)

if __name__=='__main__':
    need(len(sys.argv)==2,'Usage: audit_refutation_family40.py REPORT')
    campaign(sys.argv[1])
