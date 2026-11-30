"""Independent replay of compatible composition census and positive policies."""
import copy
import json
import subprocess
import sys
from pathlib import Path
from collections import Counter
from game_records import board, goal, step
from audit_tablebase29 import key, parse, moves, need
from audit_first_nonloss40 import mid, integer, winner, region
from audit_barrier_lemma40 import audit_import

RULE='straight compatible barrier until White goal; black then white; no repetition'
CASES=[
 ([1,14,24,28,31],28,3,2,[2209,2209,1202,0,0],[0,0,0,0,0]),
 ([28,29,30,31,32],30,3,4,[230300,2598,28,3,3],[0,3,0,0,0]),
 ([7,29,30,31,32],31,3,4,[230300,2535,43,18,16],[3,6,7,0,0])
]

def scoring(c):
    need(c['version']==1 and c['method']=='compatible-scoring-policy' and c['rule']==RULE,'scoring contract')
    root=board(c['state']);h=integer(c['rounds'],1,4);budget=integer(c['budget'],1,250000)
    need(root[2:]==(1,'straight') and winner(root) is None and region(root,'barrier'),'scoring root')
    visited=integer(c['visited'],1,budget)
    need(c['value'] is True and type(c['entries']) is list and len(c['entries'])<=visited,'positive scoring proof required')
    index={}
    for e in c['entries']:
        need(set(e)=={'key','remaining','answers'},'scoring fields')
        q=parse(e['key']);r=integer(e['remaining'],1,h)
        need(key(q)==e['key'] and q[2:]==(1,'straight') and winner(q) is None and region(q,'barrier'),'scoring context')
        need((q,r) not in index,'duplicate scoring context');index[q,r]=e
    todo=[(root,h)];seen=set();edges=0
    while todo:
        q,r=todo.pop()
        if winner(q) is not None:
            need(winner(q)==0,'nonwhite goal');continue
        need(r>0 and region(q,'barrier'),'non-scoring leaf')
        if (q,r) in seen:continue
        seen.add((q,r));need((q,r) in index,'missing scoring context')
        e=index[q,r];bs={mid(b):step(q,b) for b in moves(q)}
        need(bool(bs),'mobility')
        replies={}
        for a in e['answers']:
            need(set(a)=={'black','white'},'reply fields')
            b=mid(a['black']);need(b in bs and b not in replies,'illegal or duplicate Black move')
            replies[b]=mid(a['white'])
        need(set(replies)==set(bs),'universal Black replies missing')
        for b,z in bs.items():
            ws={mid(a):step(z,a) for a in moves(z)}
            need(replies[b] in ws,'illegal White reply')
            todo.append((ws[replies[b]],r-1));edges+=2
    need(seen==set(index),'unused scoring context')
    return dict(branches=len(seen),edges=edges)

def audit(native,policy,oracle):
    rows=[json.loads(s) for s in Path(native).read_text().splitlines()]
    data=json.loads(Path(policy).read_text())
    need(len(data['reports'])==3 and len(data['policies'])==19,'report coverage')
    start=0;states={};queries=[];expected=[];survivors={};samples=[]
    total_families=0
    for i,(B,c,w,depth,survive,score) in enumerate(CASES):
        end=next(j for j in range(start,len(rows)) if rows[j].get('summary') is True)
        group=rows[start:end];summary=rows[end];start=end+1
        need(data['reports'][i]==dict(slice=i,**summary),'summary mismatch')
        need(summary['total']==230300 and summary['depth']==depth and summary['survive']==survive and summary['score']==score,'census totals')
        integer(summary['calls'],1,50000000);integer(summary['scoreCalls'],0,50000000)
        integer(summary['hits'],0,summary['calls']);integer(summary['resets'],0,summary['calls'])
        counts=[survive[0],0,0,0,0];ranks=[0]*5;families=Counter();seen=set()
        for j,row in enumerate(group):
            need(set(row)=={'W','last','scoreRank','black'},'row fields')
            W=row['W'];need(W==sorted(set(W)) and len(W)==5,'White occupancy')
            q=board(dict(blocks=[W,B],balls=[w,c],turn=1,geometry='straight'))
            need(q not in seen and q not in states and region(q,'barrier'),'duplicate or invalid candidate')
            seen.add(q);states[q]=i
            h=integer(row['last'],1,depth);rank=integer(row['scoreRank'],0,4)
            for k in range(1,h+1):counts[k]+=1
            if depth==4 and h==4:
                ranks[rank]+=1;survivors[q]=(i,rank)
            else:need(rank==0,'unexpected scoring rank')
            if h==1:
                b=row['black'];need(type(b) is list and len(b)==3,'missing common witness')
                kind=integer(b[0],0,1);a=integer(b[1],0,55);z=integer(b[2],0,55)
                families[kind,a,z]+=1
            else:
                need(row['black'] is None,'unneeded witness');kind,a,z=-1,0,0
            queries.append(' '.join(map(str,W+B+[w,c,depth,kind,a,z])))
            expected.append(dict(base=True,last=h,scoreRank=rank,witness=True))
            if j%97==0:samples.append(q)
        need(len(seen)==survive[1] and counts==survive and ranks==score,'complete candidate coverage')
        need(summary['families']==[list(k)+[v] for k,v in sorted(families.items())],'family counts')
        total_families+=len(families)
    need(start==len(rows) and len(states)==7342 and len(survivors)==19,'incomplete domain')
    # Previous independent exhaustive P1 census fixed the exact domain
    # cardinalities. Every listed candidate is distinct and independently
    # checked for P1, so equality of those counts proves complete coverage.
    proc=subprocess.run([oracle],input='\n'.join(queries)+'\n',text=True,capture_output=True,check=True,timeout=600)
    actual=[json.loads(s) for s in proc.stdout.splitlines()]
    need(actual==expected,'independent P1/P2/P3/P4 or witness mismatch')
    need([board(s) for s in data['samples']]==samples,'sample identity')
    for q in samples:
        need(all(any(winner(y)==0 or region(y,'barrier') for a in moves(z) for y in [step(z,a)])
                 for b in moves(q) for z in [step(q,b)]),'sample P1 mismatch')
    checked=set();branches=edges=scoring_count=closure_count=0;score_example=None
    for row in data['policies']:
        c=row['proof'];q=board(c['state'])
        need(q in survivors and q not in checked,'policy identity')
        checked.add(q);i,rank=survivors[q];need(row['slice']==i,'policy slice')
        if rank:
            need(row['kind']=='scoring' and c['rounds']==rank,'score rank')
            result=scoring(c);scoring_count+=1
            if rank==2:score_example=c
        else:
            need(row['kind']=='closure' and c['value'] is True and c['reason']=='closed-policy','closure proof')
            result=audit_import(c);closure_count+=1
        branches+=result['branches'];edges+=result['edges']
    need(checked==set(survivors) and (scoring_count,closure_count,branches,edges)==(16,3,44,2162),'policy coverage')
    bad=[]
    def change(fn):
        c=copy.deepcopy(score_example);fn(c);bad.append(c)
    change(lambda c:c['entries'].pop())
    change(lambda c:c['entries'].append(copy.deepcopy(c['entries'][0])))
    change(lambda c:c['entries'][0]['answers'].pop())
    change(lambda c:c['entries'][0]['answers'].append(copy.deepcopy(c['entries'][0]['answers'][0])))
    change(lambda c:c['entries'][0]['answers'][0].update(white={'kind':'block','from':0,'to':0}))
    change(lambda c:c['entries'][0].update(remaining=0))
    change(lambda c:c.update(rule='unrestricted opening result'))
    change(lambda c:c.update(value=None))
    for c in bad:
        try:scoring(c)
        except (ValueError,TypeError,KeyError):continue
        raise AssertionError('tampered scoring proof accepted')
    print(json.dumps(dict(slices=3,p1=7342,p2=1273,p2Refuted=6069,p2Families=total_families,
                          p3HighPressure=21,p4HighPressure=19,scoring=16,closure=3,
                          independentCandidateQueries=len(actual),pythonP1Samples=len(samples),
                          proofContexts=branches,proofEdges=edges,corruptionsRejected=len(bad)),sort_keys=True))

if __name__=='__main__':
    need(len(sys.argv)==4,'Usage: audit_compatible_composition40.py NATIVE POLICY ORACLE')
    audit(*sys.argv[1:])
