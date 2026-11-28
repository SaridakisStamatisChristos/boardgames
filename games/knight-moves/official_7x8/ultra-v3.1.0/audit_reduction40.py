"""Independent semantic replay of history-reduced certificate DAGs."""
from collections import Counter
import json
import sys
from pathlib import Path
from audit_tablebase29 import LIVE_RULE, board, key, parse, moves, step, term, need
from audit_proof_number40 import integer, history, oracle

def transform(s,g):
    blocks,balls,turn,geometry=s
    def square(x):
        col,row=x%7,x//7
        return (7-row if g&2 else row)*7+(6-col if g&1 else col)
    sides=tuple(tuple(sorted(square(x) for x in a)) for a in blocks)
    spheres=tuple(square(x) for x in balls)
    if g&2:
        sides=sides[::-1]
        spheres=spheres[::-1]
        turn=1-turn
    return sides,spheres,turn,geometry

def transform_move(m,g):
    def square(x):
        return (7-x//7 if g&2 else x//7)*7+(6-x%7 if g&1 else x%7)
    out=dict(kind=m['kind'],**{'from':square(m['from']),'to':square(m['to'])})
    if 'path' in m:
        out['path']=[square(x) for x in m['path']]
    return out

def first_return(a,b):
    if a[3]!=b[3]:
        return float('inf')
    if a==b:
        return 4
    # Independent alternating-turn lower bound from required edits.
    edits=[len(set(b[0][p])-set(a[0][p]))+int(a[1][p]!=b[1][p]) for p in (0,1)]
    p=a[2]
    k=0
    while k//2<edits[1-p] or (k+1)//2<edits[p] or (p+k)%2!=b[2]:
        k+=1
    return k

def context(s,counts,d,reduce,symmetry):
    retained=[]
    for b,n in counts.items():
        if n>0 and (not reduce or (b==s and n>=3) or first_return(s,b)+4*max(0,2-n)<=d):
            retained.append((b,n))
    candidates=[]
    gs=(2,3) if s[2] else (0,1)
    if not symmetry:
        gs=(0,)
    for g in gs:
        q=key(transform(s,g))
        hist=sorted((key(transform(b,g)),n) for b,n in retained)
        ident=json.dumps([q,d,hist],separators=(',',':'))
        candidates.append((ident,g,q))
    return min(candidates)

def audit(c):
    need(c['version']==1 and c['method']=='reduced-history-dag' and c['rule']==LIVE_RULE,'bad proof header')
    depth=integer(c['depth'],0,12)
    budget=integer(c['budget'],1,200000)
    visited=integer(c['visited'],1,budget)
    need(type(c['reduce']) is bool and type(c['symmetry']) is bool,'bad options')
    entries=c['entries']
    need(isinstance(entries,list) and len(entries)<=visited and c['result'] in ('win','loss','draw','unknown'),'bad proof format')
    s,counts=history(c)
    if c['result']=='unknown':
        need(c['root'] is None and not entries,'unknown is not proof')
        return dict(result='unknown',proofNodes=0,proofEdges=0)
    seen={}
    edges=0
    def mid(m):
        return m['kind'],m['from'],m['to']
    def visit(q,d,i):
        nonlocal edges
        integer(i,0,len(entries)-1)
        ident,g,k=context(q,counts,d,c['reduce'],c['symmetry'])
        n=entries[i]
        v=n['value']
        need(n['context']==ident and n['key']==k and v in ('win','loss','draw') and isinstance(n['children'],list),'invalid reduced context')
        if i in seen:
            need(seen[i]==ident,'incorrect shared context')
            return v
        seen[i]=ident
        t=term(q,counts)
        if t is not None:
            need(t==v and not n['children'],'wrong terminal')
            return v
        need(d>0,'unproved frontier')
        children=[(transform_move(e['move'],g),e['id']) for e in n['children']]
        legal=moves(q)
        if v=='win':
            need(len(children)==1,'missing existential witness')
        else:
            need(len(children)==len(legal) and {mid(m) for m,_ in children}=={mid(m) for m in legal},'missing universal obligations')
        values=[]
        for m,j in children:
            child=step(q,m)
            counts[child]+=1
            edges+=1
            try:
                values.append(visit(child,d-1,j))
            finally:
                counts[child]-=1
                if not counts[child]:
                    del counts[child]
        expected='win' if 'loss' in values else 'draw' if 'draw' in values else 'loss'
        need(expected==v,'wrong minimax')
        return v
    need(visit(s,depth,c['root'])==c['result'] and len(seen)==len(entries),'invalid root or unused proof nodes')
    return dict(result=c['result'],proofNodes=len(seen),proofEdges=edges)

def campaign(file):
    rows=json.loads(Path(file).read_text())
    for row in rows:
        c=row['proof']
        need(audit(c)['result']==row['result'],'campaign mismatch')
        if c['depth']<=2:
            need(oracle(c)==c['result'],'independent bounded oracle disagreement')
    return dict(queries=len(rows),certificates=sum(r['result']!='unknown' for r in rows),oracleChecks=sum(r['proof']['depth']<=2 for r in rows))

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='campaign':
        print(json.dumps(campaign(sys.argv[2])))
    else:
        print(json.dumps(audit(json.loads(Path(sys.argv[1]).read_text()))))
