"""Independent replay of compatible closure lemmas and imported proof forests."""
import copy
import json
import sys
from pathlib import Path
from game_records import board, goal, step, initial
from audit_tablebase29 import key, parse, moves, need
from audit_first_nonloss40 import mid, integer, winner, orbit
from audit_barrier_cut40 import audit, terminal
from audit_exact_exit40 import proof as restricted_proof
from audit_anticipatory40 import barrier

FIRST=([[3,16,22,23,24],[28,29,30,31,32]],[3,30])
SECOND=([[3,22,23,24,25],[7,29,30,31,32]],[3,31])
ESCAPE=([[24,25,39,44,52],[17,29,35,37,47]],[39,29])
def fixture(x):
    return board(dict(blocks=x[0],balls=x[1],turn=1,geometry='straight'))

def forest(entries):
    need(type(entries) is list and len(entries)<=4000,'forest budget')
    index={};ranks=set();edges=0
    for e in entries:
        need(set(e)=={'key','rank','black'},'forest fields')
        q=parse(e['key']);r=integer(e['rank'],0,3999)
        need(key(q)==e['key'] and q[2:]==(1,'straight') and terminal(q) is None,'invalid forest context')
        need(q not in index and r not in ranks,'duplicate forest key or rank')
        index[q]=e;ranks.add(r)
    for q,e in index.items():
        legal={mid(b):step(q,b) for b in moves(q)}
        b=mid(e['black']);need(b in legal,'illegal lemma Black witness')
        z=legal[b];edges+=1
        if winner(z)==1: continue
        ws=moves(z);need(bool(ws),'mobility')
        for a in ws:
            y=step(z,a);edges+=1;t=terminal(y)
            need(t is not True,'safe scoring or mirror escape')
            if t is None:
                need(y in index and index[y]['rank']<e['rank'],'missing or cyclic lemma dependency')
    return dict(branches=len(index),edges=edges)

def audit_import(c):
    result=audit(c)
    if 'lemma' not in c:
        return dict(**result,imported=0,lemmaBranches=0,lemmaEdges=0)
    l=c['lemma'];s=c['stats']
    need(set(l)=={'rounds','budget','pressureOrder','visits','probes','hits','proved','cutoffs',
                  'imported','skippedImports','entries'},'lemma schema')
    integer(l['rounds'],1,4);b=integer(l['budget'],1,250000)
    need(type(l['pressureOrder']) is bool,'lemma order')
    integer(l['visits'],0,b);integer(l['proved'],0,4000)
    integer(l['probes'],0,s['expanded']);integer(l['imported'],0,s['invalidated'])
    integer(l['skippedImports'],0,l['probes'])
    for k in ('hits','cutoffs'):integer(l[k],0,1000000000)
    f=forest(l['entries'])
    need(l['imported']<=f['branches']<=l['proved'] and f['branches']<=s['expanded'],'import counts')
    if not l['imported']:need(not l['entries'],'unused forest')
    if c['value'] is False and l['imported']==s['expanded']:
        need({x['key'] for x in c['entries']}=={x['key'] for x in l['entries']},'direct lemma coverage')
    return dict(**result,imported=l['imported'],lemmaBranches=f['branches'],lemmaEdges=f['edges'])

def campaign(path):
    data=json.loads(Path(path).read_text());records=data['records'];probes=data['probes']
    need(len(records)==18 and len(probes)==3,'campaign cardinality')
    seen=set();results={};opening=set();proofs={}
    start=initial('straight',0);legal=moves(start);orbits={orbit(m) for m in legal}
    q1=step(start,{'kind':'pass','from':3,'to':1})
    specs={
        'compatible-first':(fixture(FIRST),4000,50000,3,250000,False,False),
        'fail-first-order':(fixture(FIRST),4000,50000,3,250000,True,False),
        'expansion-import-cap':(fixture(FIRST),1,50000,3,250000,False,None),
        'state-import-cap':(fixture(FIRST),4000,1,3,250000,False,None),
        'probe-visit-cap':(fixture(FIRST),3,50000,3,1,False,None),
        'mirror-base':(initial('straight',1),4000,50000,2,250000,False,True),
        **{f'comparison-{h}':(q1,400,50000,h,250000,False,None) for h in range(3)}
    }
    for row in records:
        i=row['id'];c=row['proof'];q=board(c['state'])
        need(i not in seen,'duplicate query');seen.add(i);proofs[i]=c
        if i.startswith('opening-'):
            matches=[m for m in legal if step(start,m)==q]
            need(len(matches)==1,'wrong opening successor');m=matches[0];o=orbit(m)
            need(i=='opening-'+':'.join(map(str,mid(m))) and o not in opening,'opening identity')
            opening.add(o)
            spec=(q,4000 if q==q1 else 1000,50000,2,250000,False,None)
        else:
            need(i in specs,'unknown query');spec=specs[i]
        want,e,s,h,v,p,value=spec
        need(q==want and c['budget']==dict(expansions=e,states=s) and c['value'] is value,'query contract')
        if h:
            l=c['lemma']
            need((l['rounds'],l['budget'],l['pressureOrder'])==(h,v,p),'lemma budget identity')
        else:need('lemma' not in c,'baseline changed')
        result=audit_import(c);results[i]=result
        print(json.dumps(dict(id=i,value=c['value'],**result),sort_keys=True),flush=True)
    need(opening==orbits and set(specs)<=seen,'opening coverage')
    need(results['compatible-first']['branches']==495 and results['fail-first-order']['branches']==47,'compatible proof sizes')
    for i in ('expansion-import-cap','state-import-cap','probe-visit-cap'):
        need(results[i]['imported']==0,'partial lemma imported')
    need(proofs['expansion-import-cap']['lemma']['skippedImports']==1 and proofs['state-import-cap']['lemma']['skippedImports']==1,'import gate')
    need(proofs['probe-visit-cap']['lemma']['visits']==1,'visit gate')
    need([proofs[f'comparison-{h}']['stats']['invalidated'] for h in range(3)]==[168,168,320],'comparison regression')
    probe_specs=[('second-round-three',fixture(SECOND),3,True),('second-round-four',fixture(SECOND),4,None),
                 ('scoring-escape',fixture(ESCAPE),1,True)]
    for p,(i,q,h,value) in zip(probes,probe_specs):
        need(p['id']==i and board(p['state'])==q and p['options']==dict(rounds=h) and p['value'] is value and not p['entries'],'probe scope')
        if value is None:need(p['stats']['proved']==4000 and p['stats']['cutoffs']>0,'lemma cutoff')
    x=data['escape'];q=board(x['state'])
    need(q==fixture(ESCAPE) and board(x['restricted']['state'])==q and x['restricted']['rounds']==1 and x['restricted']['value'] is False,'restricted control')
    restricted_proof(x['restricted'])
    z=step(q,x['black']);y=step(z,x['white'])
    need(goal(0,y[1][0]) and not barrier(y) and terminal(y) is True,'scoring escape')
    need(all(not barrier(step(z,a)) for a in moves(z)),'restricted escape witness')
    need(all(any(terminal(step(step(q,b),a)) is not False for a in moves(step(q,b))) for b in moves(q)),'one-round compatible escape')
    # Corrupt the independently verified imported forest and ranked proof.
    orig=proofs['fail-first-order'];bad=[]
    def change(f):
        c=copy.deepcopy(orig);f(c);bad.append(c)
    change(lambda c:c['lemma']['entries'].pop(0))
    change(lambda c:c['lemma']['entries'].append(copy.deepcopy(c['lemma']['entries'][0])))
    change(lambda c:c['lemma']['entries'][0].update(black={'kind':'block','from':0,'to':0}))
    change(lambda c:c['lemma']['entries'][1].update(rank=c['lemma']['entries'][0]['rank']))
    change(lambda c:c['lemma']['entries'][-1].update(rank=3999+1))
    change(lambda c:c['lemma'].update(imported=4001))
    change(lambda c:c['entries'].pop(0))
    change(lambda c:c.update(value=True))
    for c in bad:
        try:audit_import(c)
        except (ValueError,TypeError,KeyError):continue
        raise AssertionError('tampered lemma proof accepted')
    selected=[proofs[i] for i in proofs if i.startswith('opening-')]
    summary=dict(openingQueries=len(selected),expansions=sum(c['stats']['expanded'] for c in selected),
                 invalidated=sum(c['stats']['invalidated'] for c in selected),imported=sum(c['lemma']['imported'] for c in selected),
                 registered=sum(c['stats']['registered'] for c in selected),unknown=sum(c['value'] is None for c in selected))
    need(data['summary']==summary==dict(openingQueries=9,expansions=12000,invalidated=4544,imported=3336,registered=71988,unknown=9),'summary regression')
    print(json.dumps(dict(**summary,verifiedLemmaContexts=sum(r['lemmaBranches'] for r in results.values()),
                          verifiedLemmaEdges=sum(r['lemmaEdges'] for r in results.values()),
                          tamperingRejected=len(bad),scoringEscapeVerified=True),sort_keys=True),flush=True)

if __name__=='__main__':
    need(len(sys.argv)==2,'Usage: audit_barrier_lemma40.py REPORT')
    campaign(sys.argv[1])
