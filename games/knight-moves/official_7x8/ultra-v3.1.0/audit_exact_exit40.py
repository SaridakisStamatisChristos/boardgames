"""Independent rule replay of exact-exit formulas, restricted proofs and cohort."""
import copy
import json
import subprocess
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
from game_records import board, goal, step
from audit_tablebase29 import key, parse, moves, need
from audit_anticipatory40 import targets, adjacent_cross, barrier, eligible, upper, exact2

RULE='restricted straight barrier; goal must preserve barrier; black then white; no repetition'
CASES=[
 ([50,51,52,53,54],52,1,230300,230300,230300,230300),
 ([1,14,24,28,31],28,3,2209,2209,1201,1194),
 ([10,24,27,33,38],33,29,230300,230300,10889,6850),
 ([13,31,35,38,50],31,16,230300,230300,79696,40997),
 ([21,28,40,41,50],28,3,0,0,0,0),
 ([28,29,30,31,32],30,3,230300,47,8,1),
 ([14,21,30,38,52],52,1,230300,230300,186130,186130),
 ([7,21,28,40,52],52,1,230300,230300,217650,217650),
 ([7,29,30,31,32],31,3,230300,1,1,1)
]
def mid(m):
    need(type(m) is dict and set(m)=={'kind','from','to'},'invalid move')
    need(m['kind'] in ('pass','block') and all(type(m[x]) is int and 0<=m[x]<56 for x in ('from','to')),'invalid move')
    return m['kind'],m['from'],m['to']

@lru_cache(maxsize=50000)
def required(B,c):
    return frozenset(targets(B,c))

def member(q):
    return barrier(q) and required(q[0][1],q[1][1])<=set(q[0][0])

def exit_reference(q):
    if not member(q): return False
    for b in moves(q):
        z=step(q,b)
        if not any(barrier(y) and (goal(0,y[1][0]) or member(y))
                   for a in moves(z) for y in [step(z,a)]): return False
    return True

def leaf(q,h):
    if not barrier(q): return False
    if goal(0,q[1][0]) or h==0: return True
    if not member(q): return False
    return None

def proof(c):
    need(c['version']==1 and c['method']=='exact-restricted-barrier' and c['rule']==RULE,'proof contract')
    root=board(c['state']);h=c['rounds'];value=c['value']
    need(root[2:]==(1,'straight') and root[1][0]<49 and root[1][1]>=28,'proof root')
    need(type(h) is int and 0<=h<=5 and type(c['budget']) is int and 1<=c['budget']<=250000,'proof limits')
    need(type(c['visited']) is int and 1<=c['visited']<=c['budget'],'visit budget')
    need(isinstance(c['entries'],list) and len(c['entries'])<=c['visited'],'entry budget')
    if value is None:
        need(not c['entries'] and c['visited']==c['budget'],'bad unknown')
        return dict(branches=0,edges=0)
    need(type(value) is bool,'proof value')
    index={}
    for e in c['entries']:
        q=parse(e['key']);r=e['remaining']
        need(type(r) is int and 1<=r<=h and e['value'] is value and (q,r) not in index,'entry identity')
        need(q[2:]==(1,'straight'),'entry turn')
        index[q,r]=e
    todo=[(root,h)];seen=set();edges=0
    while todo:
        q,r=todo.pop();l=leaf(q,r)
        if l is not None:
            need(l is value,'wrong leaf');continue
        if (q,r) in seen: continue
        seen.add((q,r));need((q,r) in index,'missing context');e=index[q,r]
        bs={mid(b):step(q,b) for b in moves(q)}
        need(bool(bs),'no legal Black move')
        if value:
            need(set(e)=={'key','remaining','value','answers'},'positive entry')
            replies={}
            for a in e['answers']:
                need(set(a)=={'black','white'},'reply fields')
                b=mid(a['black']);need(b not in replies and b in bs,'duplicate or illegal Black move')
                replies[b]=mid(a['white'])
            need(set(replies)==set(bs),'universal Black replies incomplete')
            for b,z in bs.items():
                legal={mid(a):step(z,a) for a in moves(z)}
                need(replies[b] in legal,'illegal White reply')
                todo.append((legal[replies[b]],r-1));edges+=2
        else:
            need(set(e)=={'key','remaining','value','black'},'negative entry')
            b=mid(e['black']);need(b in bs,'illegal Black witness');z=bs[b]
            ws=moves(z);need(bool(ws),'no legal White reply')
            edges+=1
            for a in ws:
                todo.append((step(z,a),r-1));edges+=1
    need(seen==set(index),'unused context')
    return dict(branches=len(seen),edges=edges)

def native(binary,mode,queries):
    raw=subprocess.run([binary,mode],input=''.join(' '.join(map(str,q[0][0]+q[0][1]+q[1]+(h,)))+'\n' for q,h in queries),
                       text=True,capture_output=True,check=True,timeout=600)
    rows=[json.loads(s) for s in raw.stdout.splitlines()]
    need(len(rows)==len(queries),'native query count')
    return rows

def audit_exit(path,binary):
    data=json.loads(Path(path).read_text());need(len(data['reports'])==len(data['native'])==9 and len(data['samples'])==1152,'campaign size')
    seed=2917;accepted=0
    def rand(n):
        nonlocal seed
        seed=(1664525*seed+1013904223)&0xffffffff
        return seed*n//4294967296
    for i,(B,c,w,sc,nc,uc,ec) in enumerate(CASES):
        row=data['reports'][i]
        need((row['B'],row['c'],row['w'])==(B,c,w),'slice identity')
        need(row['value'] is True and (row['total'],row['staticCount'],row['necessaryCount'],row['upperCount'],row['exitCount'])==(230300,sc,nc,uc,ec),'slice count')
        need(data['native'][i]==dict(total=230300,staticCount=sc,necessaryCount=nc,exitCount=ec,twoCount=row['twoCount']),'native slice count')
        yes=0
        for j in range(128):
            pool=[x for x in range(56) if x!=w and x not in B]
            W=[w]+[pool.pop(rand(len(pool))) for _ in range(4)]
            q=board(dict(blocks=[W,B],balls=[w,c],turn=1,geometry='straight'))
            sample=data['samples'][i*128+j];need(board(sample['state'])==q,'sample identity')
            v=exit_reference(q);u=upper(q)
            need(sample['exit'] is v and sample['upper'] is u and (not v or u),'exact scoring differential')
            yes+=v
        need(row['checked']==128 and row['accepted']==yes,'sample metrics');accepted+=yes
    expected=[i for i,x in enumerate(CASES) if x[-1]<=10000]
    need([s['slice'] for s in data['refinements']]==expected,'refined slices')
    candidates=[];labels=[];counts=[]
    for s in data['refinements']:
        i=s['slice'];B,c,w,*_=CASES[i];seen=set();yes=0
        for row in s['rows']:
            q=board(row['state'])
            need(q[0][1]==tuple(B) and q[1]==(w,c) and q[2:]==(1,'straight') and q not in seen,'candidate identity')
            need(type(row['two']) is bool and type(row['visits']) is int and 1<=row['visits']<=250000,'candidate result')
            seen.add(q);candidates.append((q,2));labels.append(row['two']);yes+=row['two']
        need(len(seen)==CASES[i][-1] and yes==data['reports'][i]['twoCount'],'incomplete exact refinement')
        counts.append([i,yes])
    # All listed candidates are independently confirmed members of the
    # exact-exit preimage. Count equality with the full native slice proves
    # coverage, not just agreement on a sample.
    oracle=native(binary,'--candidate',candidates)
    need(all(row==dict(value=int(v),exit=1) for row,v in zip(oracle,labels)),'independent exact-two differential')
    for i,q0 in enumerate(data['regressions']):
        q=board(q0)
        need(q[0][0]==(3,22,23,24,49+i) and q[0][1]==(28,29,30,31,32) and q[1]==(3,30),'regression identity')
        need(upper(q) and not exit_reference(q) and not exact2(q),'old false positive survived')
    need(len(data['regressions'])==7,'regression coverage')
    expected_proofs=[([28,29,30,31,32],30,[3,16,22,23,24],3,2,True),
                     ([28,29,30,31,32],30,[3,16,22,23,24],3,3,False),
                     ([7,29,30,31,32],31,[3,22,23,24,25],3,3,True),
                     ([7,29,30,31,32],31,[3,22,23,24,25],3,4,False)]
    need(len(data['proofs'])==4,'proof count')
    reports=[]
    for c,(B,b,W,w,h,v) in zip(data['proofs'],expected_proofs):
        need(board(c['state'])==board(dict(blocks=[W,B],balls=[w,b],turn=1,geometry='straight')) and c['rounds']==h and c['value'] is v,'wrong proof root')
        reports.append(proof(c))
    p,n=data['proofs'][0],data['proofs'][3]
    bad=[]
    def change(c,f):
        z=copy.deepcopy(c);f(z);bad.append(z)
    change(n,lambda c:c['entries'].pop(0))
    change(n,lambda c:c['entries'].append(copy.deepcopy(c['entries'][0])))
    change(n,lambda c:c['entries'][0].update(black={'kind':'block','from':0,'to':0}))
    change(n,lambda c:c.update(value=True))
    change(p,lambda c:c['entries'][0]['answers'].pop())
    change(p,lambda c:c['entries'][0]['answers'].append(copy.deepcopy(c['entries'][0]['answers'][0])))
    change(p,lambda c:c['entries'][0]['answers'][0].update(white={'kind':'block','from':0,'to':0}))
    change(n,lambda c:c['entries'][0].update(remaining=0))
    change(n,lambda c:c.update(rule='unrestricted opening result'))
    change(n,lambda c:c.update(value=None))
    for c in bad:
        try: proof(c)
        except (ValueError,TypeError,KeyError): continue
        raise AssertionError('tampered proof accepted')
    expected_summary=dict(slices=9,total=2072700,upperCount=725875,exitCount=683123,checks=1152,yes=380,
                          exactSlices=5,exactCandidates=8046,exactTwo=sum(labels),regressions=7,proofs=4)
    need(data['summary']==expected_summary and accepted==380 and len(candidates)==8046,'summary mismatch')
    print(json.dumps(dict(**expected_summary,exactTwoBySlice=counts,proofReports=reports,tamperingRejected=len(bad)),sort_keys=True),flush=True)

def audit_cohort(path,binary):
    data=[json.loads(s) for s in Path(path).read_text().splitlines()]
    summary=data[-1];groups={};states={}
    for row in data[:-1]:
        if 'state' in row:
            a=row['state'];q=board(dict(blocks=[a['W'],a['B']],balls=[a['w'],a['c']],turn=1,geometry='straight'))
            h,v=row['lastTrue'],row['next']
            need(q not in states and type(h) is int and 0<=h<=5 and type(v) is int and v in (-1,0,1) and (v==1)==(h==5),'cohort rank')
            states[q]=(h,v)
        else:
            B=tuple(row['B']);c=row['carrier'];k=B,c
            need(B==tuple(sorted(set(B))) and len(B)==5 and c in B and c>=28 and not adjacent_cross(B,c),'invalid cohort formation')
            need(k not in groups and len(required(B,c))==4 and set(row['mandatory'])==required(B,c),'cohort mandatory')
            groups[k]=row
    need(len(groups)==44,'complete four-threat formation cardinality')
    # Previous exhaustive census establishes exactly 44 eligible carrier
    # assignments; independently check membership and reconstruct all layouts.
    expected=set();gyes=[0]*6;gno=[0]*6;gunknown=[0]*6;layouts=0
    for (B,c),row in groups.items():
        T=required(B,c);ys=[0]*6;ns=[0]*6;us=[0]*6;n=0;l=0
        for x in sorted(set(range(56))-set(B)-T):
            W=tuple(sorted(T|{x}));l+=1
            for w in W:
                if w>=49:continue
                q=board(dict(blocks=[list(W),list(B)],balls=[w,c],turn=1,geometry='straight'))
                need(member(q) and q in states,'missing legal cohort context')
                expected.add(q);h,v=states[q];n+=1
                for j in range(h+1):ys[j]+=1
                if v==0:ns[h+1]+=1
                if v==-1:us[h+1]+=1
        need(l==47 and row['layouts']==row['staticLayouts']==l and row['contexts']==n,'cohort layout mass')
        need(row['yes']==ys and row['no']==ns and row['unknown']==us,'cohort group counts')
        for j in range(6):gyes[j]+=ys[j];gno[j]+=ns[j];gunknown[j]+=us[j]
        layouts+=l
    need(set(states)==expected and len(states)==10032 and layouts==2068,'cohort coverage')
    need(gyes[:3]==[10032,10032,8432] and gno[2]==1600 and gunknown[:3]==[0,0,0],'complete two-round census')
    need(summary['formations']==3819816 and summary['homeCarriers']==9549540 and summary['groups']==44 and summary['layouts']==summary['staticLayouts']==2068 and summary['contexts']==10032,'cohort summary')
    need(summary['yes']==gyes and summary['firstFalse']==gno and summary['firstUnknown']==gunknown,'cohort aggregate')
    queries=[];labels=[]
    for q,(h,v) in states.items():
        for j in (1,2):queries.append((q,j));labels.append(int(h>=j))
    oracle=native(binary,'--state',queries)
    need(all(x==dict(value=v) for x,v in zip(oracle,labels)),'independent cohort P1/P2 mismatch')
    print(json.dumps(dict(**summary,independentCohortQueries=len(queries),deeperRanks='native bounded diagnostic; not independently certified for entire cohort'),sort_keys=True),flush=True)

if __name__=='__main__':
    need(len(sys.argv)==4,'Usage: audit_exact_exit40.py EXIT COHORT ORACLE')
    audit_exit(sys.argv[1],sys.argv[3])
    audit_cohort(sys.argv[2],sys.argv[3])
