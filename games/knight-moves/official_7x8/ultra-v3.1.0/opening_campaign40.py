"""KM4-08: certified opening decomposition and conservative minimax bounds."""
import argparse
import json
from pathlib import Path
from audit_tablebase29 import key, moves, step, need
from audit_reduction40 import transform, transform_move
from game_records import initial
from certified_campaign40 import (HERE, SOURCES, digest, identity, atomic,
                                  execute_case, verify_case, canonical_json)

VALUE={'loss':-1,'draw':0,'win':1}
NAME={v:k for k,v in VALUE.items()}

def state(s):
    b,balls,t,g=s
    return dict(blocks=[list(x) for x in b],balls=list(balls),turn=t,geometry=g)

def move_id(m):
    return m['kind'],m['from'],m['to']

def decomposition(geometry):
    root=initial(geometry,0)
    legal=sorted(moves(root),key=move_id)
    need(transform(root,1)==root,'opening reflection not invariant')
    need(transform(root,2)==initial(geometry,1),'starting-player equivalence failed')
    groups={}
    for m in legal:
        child=step(root,m)
        mirror=step(root,transform_move(m,1))
        need(mirror==transform(child,1),'reflection transition mismatch')
        group=min(key(child),key(mirror))
        groups.setdefault(group,[]).append(m)
    result=[]
    for i,(_,members) in enumerate(sorted(groups.items())):
        rep=members[0]
        child=step(root,rep)
        mapped=[]
        for m in members:
            q=step(root,m)
            g=0 if q==child else 1
            need(q==transform(child,g),'invalid opening orbit')
            mapped.append(dict(move=m,transform=g))
        result.append(dict(id=f'branch-{i:02d}',move=rep,members=mapped,
                           input=dict(state=state(child),history=[key(root),key(child)])))
    need(sum(len(x['members']) for x in result)==len(legal),'opening coverage')
    # Independently check all Black-first moves correspond bijectively.
    black=initial(geometry,1)
    need({move_id(transform_move(m,2)) for m in legal}=={move_id(m) for m in moves(black)},'black-first coverage')
    return dict(geometry=geometry,opening=dict(state=state(root),history=[key(root)]),
                legalMoves=len(legal),branches=result,blackFirstTransform=2)

def plan(geometry,preset):
    d=decomposition(geometry)
    ladder={'smoke':[(2,3000)],'ci':[(8,20000),(12,60000)],
            'extended':[(8,20000),(12,60000),(12,200000)]}[preset]
    jobs=[]
    queries=[('opening',d['opening'],0)]+[(b['id'],b['input'],1) for b in d['branches']]
    for depth,nodes in ladder:
        for query,inp,offset in queries:
            for engine in ('pns','reduced'):
                jobs.append(dict(id=f'{geometry}-{query}-{engine}-{depth-offset}-{nodes}',
                                 kind='live',geometry=geometry,engine=engine,depth=depth-offset,
                                 nodes=nodes,input=inp,query=query))
    return dict(version=1,preset=preset,geometry=geometry,decomposition=d,
                sources={f:digest(HERE/f) for f in (*SOURCES,'opening_campaign40.py')},jobs=jobs)

def bounds(values):
    """Values are child-to-move outcomes. Unknown contributes [-1,+1]."""
    need(bool(values),'empty opening frontier')
    low=max(-VALUE[v] if v!='unknown' else -1 for v in values)
    high=max(-VALUE[v] if v!='unknown' else 1 for v in values)
    return [low,high]

def summarize(cfg,records):
    d=cfg['decomposition']
    by_query={x['id']:[] for x in d['branches']}
    by_query['opening']=[]
    allowed={x['id']:x for x in cfg['jobs']}
    seen=set()
    for rec in records:
        j=rec['job']
        need(allowed.get(j['id'])==j and j['id'] not in seen,'unexpected or duplicate case')
        seen.add(j['id'])
        v=rec['verified']['result']
        need(v in (*VALUE,'unknown'),'invalid outcome')
        by_query[j['query']].append((j['id'],v))
    def resolve(query):
        rows=by_query[query]
        exact={v for _,v in rows if v!='unknown'}
        need(len(exact)<=1,'conflicting certified results')
        value=next(iter(exact),'unknown')
        return value,[i for i,v in rows if v==value and v!='unknown']
    branch_rows=[]
    for b in d['branches']:
        value,evidence=resolve(b['id'])
        branch_rows.append(dict(id=b['id'],representative=b['move'],members=b['members'],
                                childValue=value,openingValue=NAME[-VALUE[value]] if value!='unknown' else 'unknown',
                                evidence=evidence))
    lo,hi=bounds([x['childValue'] for x in branch_rows])
    direct,direct_evidence=resolve('opening')
    if direct!='unknown':
        x=VALUE[direct]
        need(lo<=x<=hi,'direct proof contradicts opening decomposition')
        lo=hi=x
    result=NAME[lo] if lo==hi else 'unknown'
    counts={v:sum(len(x['members']) for x in branch_rows if x['openingValue']==v) for v in (*VALUE,'unknown')}
    need(sum(counts.values())==d['legalMoves'],'incomplete opening coverage')
    return dict(manifestDigest=identity(cfg),geometry=cfg['geometry'],preset=cfg['preset'],
                planned=len(cfg['jobs']),completed=len(records),legalMoves=d['legalMoves'],
                symmetryOrbits=len(branch_rows),branchCounts=counts,branches=branch_rows,
                openingBounds=[lo,hi],result=result,directResult=direct,directEvidence=direct_evidence,
                blackFirstResult=result,blackFirstTransform=d['blackFirstTransform'],
                certifiedCases=sum(rec['verified']['result']!='unknown' for rec in records),
                visited=sum(rec['verified']['visited'] for rec in records))

def run(root,geometry,preset,max_cases=None):
    root=Path(root).resolve()
    root.mkdir(parents=True,exist_ok=True)
    cfg=plan(geometry,preset)
    mf=root/'manifest.json'
    if mf.exists():
        need(json.loads(mf.read_text())==cfg,'opening manifest mismatch')
    else:
        need(not list(root.iterdir()),'unrecognized opening directory')
        atomic(mf,cfg)
    records=[]
    new=0
    for j in cfg['jobs']:
        folder=root/j['id']
        if not (folder/'result.json').exists():
            if max_cases is not None and new>=max_cases:
                continue
            new+=1
        rec=execute_case(j,folder)
        records.append(rec)
        atomic(root/'summary.json',summarize(cfg,records))
        print(canonical_json(dict(id=j['id'],**rec['verified'])),flush=True)
    s=summarize(cfg,records)
    atomic(root/'summary.json',s)
    return s

def verify(root):
    root=Path(root)
    cfg=json.loads((root/'manifest.json').read_text())
    need(cfg==plan(cfg['geometry'],cfg['preset']),'opening plan or source mismatch')
    records=[]
    for j in cfg['jobs']:
        folder=root/j['id']
        if (folder/'result.json').exists():
            rec=json.loads((folder/'result.json').read_text())
            verify_case(j,folder,rec)
            records.append(rec)
    s=summarize(cfg,records)
    need(s==json.loads((root/'summary.json').read_text()),'opening summary mismatch')
    return s

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('root')
    parser.add_argument('--geometry',choices=['queen','straight'],default='queen')
    parser.add_argument('--preset',choices=['smoke','ci','extended'],default='ci')
    parser.add_argument('--max-cases',type=int)
    parser.add_argument('--verify',action='store_true')
    a=parser.parse_args()
    need(a.max_cases is None or a.max_cases>=0,'invalid case budget')
    result=verify(a.root) if a.verify else run(a.root,a.geometry,a.preset,a.max_cases)
    print(canonical_json(result))
