"""Independent replay for exact defensive cut sets and cyclic safety policies.

Uses the existing Python game rules, not the JS symbolic pass graph.
Negative elimination is about the candidate region without repetition;
positive closure is a live nonloss guarantee (repetition ends in draw).
"""
import copy
import json
import sys
from pathlib import Path
from audit_tablebase29 import key, parse, moves, step, need
from audit_first_nonloss40 import mid, paired, region, winner, orbit, integer
from audit_bounded_scoring40 import mobility
from game_records import board, initial

RULE = 'straight black-turn carrier-barrier safety game; white goal or reversed rank mirror is safe; no history in graph'

def terminal(q):
    w=winner(q)
    if w is not None: return w==0
    if not region(q,'barrier'): return False
    if paired(q): return True
    return None

def safe(q):
    return {mid(m):step(q,m) for m in moves(q)
            if terminal(step(q,m)) is not False}

def adjacency(q):
    reached={q[1][1]}
    for _ in range(4):
        reached |= {b for b in q[0][1] for a in reached
                    if abs(a//7-b//7)+abs(a%7-b%7)==1}
    return any(x//7<4 for x in reached)

def cuts(path):
    data=json.loads(Path(path).read_text())
    legal=accepted=pre_true=pre_false=adj=0
    cache={}
    for row in data['classifications']:
        q=board(row['state'])
        need(q[2]==0 and q[3]=='straight','wrong cut context')
        actual=[mid(m) for m in row['replies']]
        expected=safe(q)
        need(len(actual)==len(set(actual)) and set(actual)==set(expected),'symbolic cut mismatch')
        cache[q]=set(expected)
        legal+=len(moves(q));accepted+=len(actual)
    for row in data['preimages']:
        q=board(row['state']);p=row['result']
        need(region(q,'barrier') and type(p['value']) is bool,'wrong preimage context')
        black={mid(m):step(q,m) for m in moves(q)}
        def answers(z):
            if z in cache: return cache[z]
            return set(safe(z))
        if p['value']:
            witnesses={}
            for a in p['responses']:
                b=mid(a['black']);need(b not in witnesses,'duplicate predecessor response')
                witnesses[b]=mid(a['white'])
            need(set(witnesses)==set(black),'missing black move')
            need(all(a in answers(black[b]) for b,a in witnesses.items()),'illegal safe predecessor reply')
            pre_true+=1
        else:
            b=mid(p['black']);need(b in black and not answers(black[b]),'false predecessor witness')
            pre_false+=1;adj+=adjacency(black[b])
    result=dict(classifications=len(data['classifications']),legal=legal,safe=accepted,
                preimages=len(data['preimages']),preTrue=pre_true,preFalse=pre_false,adj=adj)
    need(result==dict(classifications=16936,legal=295964,safe=246164,preimages=957,
                      preTrue=678,preFalse=279,adj=72),'campaign coverage regression')
    print(json.dumps(result,sort_keys=True),flush=True)

def verify_entries(root,value,entries):
    need(root[2]==1 and root[3]=='straight','wrong closure root')
    index={}
    ranks=set()
    for e in entries:
        q=parse(e['key'])
        need(key(q)==e['key'] and q not in index and terminal(q) is None,'invalid or duplicate context')
        need(q[2]==1 and q[3]=='straight','wrong entry context')
        if value:
            need(set(e)=={'key','answers'},'invalid policy entry')
        else:
            need(set(e)=={'key','rank','black'},'invalid elimination entry')
            rank=integer(e['rank'],0,3999)
            need(rank not in ranks,'duplicate elimination rank');ranks.add(rank)
        index[q]=e
    todo=[root];seen=set();edges=leaves=cycle_links=0
    while todo:
        q=todo.pop();l=terminal(q)
        if l is not None:
            need(l is value,'wrong terminal polarity');leaves+=1;continue
        if q in seen:
            cycle_links+=1;continue
        seen.add(q);need(q in index,'unclosed obligation')
        e=index[q]
        black={mid(m):step(q,m) for m in moves(q)}
        need(bool(black),'mobility')
        if value:
            replies={}
            for a in e['answers']:
                need(set(a)=={'black','white'},'invalid response record')
                b=mid(a['black']);need(b in black and b not in replies,'illegal or duplicate black move')
                replies[b]=mid(a['white'])
            need(set(replies)==set(black),'missing universal black move')
            for b,z in black.items():
                legal={mid(m):step(z,m) for m in moves(z)}
                a=replies[b];need(a in legal,'illegal white witness')
                y=legal[a];edges+=2;todo.append(y)
        else:
            b=mid(e['black']);need(b in black,'illegal black witness')
            z=black[b];edges+=1
            if winner(z)==1:
                leaves+=1;continue
            replies=moves(z);need(bool(replies),'mobility')
            for a in replies:
                y=step(z,a);edges+=1
                l=terminal(y)
                if l is None:
                    need(y in index and index[y]['rank']<e['rank'],'non-decreasing elimination rank')
                else: need(l is False,'safe reply in elimination')
                todo.append(y)
    need(seen==set(index),'unused policy contexts')
    return dict(branches=len(seen),edges=edges,leaves=leaves,revisited=cycle_links)

def audit(c):
    need(c['version']==1 and c['method']=='symbolic-barrier-closure' and c['rule']==RULE,'wrong contract')
    root=board(c['state']);need(root[2]==1 and root[3]=='straight','wrong root')
    budget=c['budget'];stats=c['stats']
    max_e=integer(budget['expansions'],0,4000);max_s=integer(budget['states'],1,50000)
    e=integer(stats['expanded'],0,max_e);n=integer(stats['registered'],e,max_s)
    dead=integer(stats['invalidated'],0,e)
    for k in ('selected','switches','skippedDead','symbolicGroups','knightTargets',
              'classifications','legalReplies','safeReplies'):
        integer(stats[k],0,1000000000)
    need(stats['safeReplies']<=stats['legalReplies'] and stats['knightTargets']<=stats['legalReplies'],'invalid metrics')
    value=c['value'];entries=c['entries'];reason=c['reason']
    need(value is None or type(value) is bool,'invalid value')
    need(isinstance(entries,list) and len(entries)<=e,'entry budget')
    if value is None:
        need(not entries,'unknown with proof')
        need((reason=='expansion-budget' and e==max_e) or (reason=='state-budget' and n==max_s),'invalid unknown')
        need(terminal(root) is None,'unknown implicit root')
        return dict(branches=0,edges=0,leaves=0,revisited=0)
    if reason=='implicit':
        need(not entries and e==n==0 and terminal(root) is value,'invalid implicit proof')
    elif value:
        need(reason=='closed-policy' and bool(entries),'invalid policy proof')
    else:
        need(reason=='elimination' and bool(entries) and len(entries)<=dead,'invalid elimination proof')
        need(all(type(x['rank']) is int and 0<=x['rank']<dead for x in entries),'invalid rank bounds')
    return verify_entries(root,value,entries)

def cycle_fixture():
    # A two-state loop deliberately takes a non-scoring reply on one
    # Black pass; every other Black action admits a White goal.
    q=board(dict(blocks=[[1,2,38,45,52],[50,51,53,54,55]],
                 balls=[45,55],turn=1,geometry='straight'))
    b1={'kind':'pass','from':55,'to':54}
    a1={'kind':'pass','from':45,'to':38}
    b2={'kind':'pass','from':54,'to':55}
    a2={'kind':'pass','from':38,'to':45}
    z=step(step(q,b1),a1)
    need(step(step(z,b2),a2)==q,'cycle construction')
    entries=[]
    for s,b,a in ((q,b1,a1),(z,b2,a2)):
        replies=[]
        for m in moves(s):
            t=step(s,m)
            if mid(m)==mid(b): reply=a
            else:
                reply=next((x for x in moves(t) if winner(step(t,x))==0),None)
                need(reply is not None,'missing fixture goal')
            replies.append(dict(black=m,white=reply))
        entries.append(dict(key=key(s),answers=replies))
    result=verify_entries(q,True,entries)
    need(result['branches']==2 and result['revisited']>0,'cycle not replayed')
    return q,entries,result

def tamper(positive,negative,unknown):
    bad=[]
    def change(c,fn):
        z=copy.deepcopy(c);fn(z);bad.append(z)
    change(positive,lambda c:c['entries'][0]['answers'].pop())
    change(positive,lambda c:c['entries'][0]['answers'].append(copy.deepcopy(c['entries'][0]['answers'][0])))
    change(positive,lambda c:c['entries'][0]['answers'][0].update(white={'kind':'block','from':0,'to':0}))
    change(positive,lambda c:c['entries'].clear())
    change(negative,lambda c:c['entries'].pop())
    change(negative,lambda c:c['entries'][0].update(rank=0))
    change(negative,lambda c:c['entries'][1].update(rank=c['entries'][0]['rank']))
    change(negative,lambda c:c['entries'][0].update(black={'kind':'block','from':0,'to':0}))
    change(negative,lambda c:c.update(value=True))
    change(unknown,lambda c:c.update(value=True,reason='closed-policy'))
    change(unknown,lambda c:c.update(entries=[positive['entries'][0]]))
    change(positive,lambda c:c.update(rule='unrestricted opening loss'))
    for c in bad:
        try: audit(c)
        except (ValueError,TypeError,KeyError): continue
        raise AssertionError('tampered closure accepted')
    q,entries,result=cycle_fixture()
    try: verify_entries(q,True,entries[:1])
    except ValueError: pass
    else: raise AssertionError('open cycle accepted')
    return len(bad)+1,result

def campaign(path):
    data=json.loads(Path(path).read_text());need(len(data)==16,'wrong closure campaign size')
    seen=set();reports=[];proofs={};opening=set()
    start=initial('straight',0);legal=moves(start);expected={orbit(m) for m in legal}
    need(len(expected)==9,'opening orbit count')
    fixtures={
      'nonadjacent-cut': ([[19,29,41,42,51],[10,24,27,33,38]],[29,33],False),
      'immediate-score-policy': ([[1,2,3,45,52],[50,51,53,54,55]],[45,55],True),
      'ranked-elimination': ([[16,19,25,34,37],[13,31,35,38,50]],[16,31],False),
      'outside-barrier': ([[1,2,3,4,5],[21,50,51,53,54]],[3,21],False)}
    for row in data:
        i=row['id'];c=row['proof'];q=board(c['state'])
        need(i not in seen,'duplicate query');seen.add(i);proofs[i]=c
        if i.startswith('opening-'):
            matching=[m for m in legal if q==step(start,m)]
            need(len(matching)==1,'wrong opening successor')
            m=matching[0];k=orbit(m)
            need(i=='opening-' + ':'.join(map(str,mid(m))) and k not in opening,'opening identity')
            opening.add(k)
            need(c['budget']==dict(expansions=4000 if mid(m)==('pass',3,1) else 1000,states=50000),'opening budget')
        elif i in fixtures:
            b,balls,v=fixtures[i]
            need(q==board(dict(blocks=b,balls=balls,turn=1,geometry='straight')) and c['value'] is v,'wrong fixture')
        elif i=='mirror-base':
            need(q==initial('straight',1) and c['value'] is True,'wrong mirror fixture')
        elif i in ('zero-expansions','one-state'):
            need(q==step(start,{'kind':'pass','from':3,'to':1}) and c['value'] is None,'wrong cutoff fixture')
            need(c['reason']==('expansion-budget' if i=='zero-expansions' else 'state-budget'),'wrong cutoff')
        else: raise ValueError('unknown query')
        report=dict(id=i,value=c['value'],reason=c['reason'],**audit(c))
        reports.append(report);print(json.dumps(report,sort_keys=True),flush=True)
    need(opening==expected and set(fixtures)|{'mirror-base','zero-expansions','one-state'}<=seen,'incomplete campaign')
    n=proofs['ranked-elimination'];need(len(n['entries'])>1,'rank propagation regression')
    rejected,cyclic=tamper(proofs['immediate-score-policy'],n,proofs['zero-expansions'])
    print(json.dumps(dict(queries=len(data),completed=sum(x['value'] is not None for x in reports),
                          unknown=sum(x['value'] is None for x in reports),tamperingRejected=rejected,
                          branches=sum(x['branches'] for x in reports),edges=sum(x['edges'] for x in reports),
                          cycleFixture=cyclic),sort_keys=True),flush=True)

if __name__=='__main__':
    need(len(sys.argv)==3,'Usage: audit_barrier_cut40.py CUTS CLOSURE')
    need(mobility()==367290,'mobility census')
    cuts(sys.argv[1]);campaign(sys.argv[2])
