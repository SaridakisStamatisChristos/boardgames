"""Independent replay of finite defensive-region preservation certificates.

This is a different predicate from the live-game outcome. No proof of a
closed unbounded region is inferred from finite preservation.
"""
import json
import sys
import copy
from collections import Counter
from functools import lru_cache
from pathlib import Path
from audit_tablebase29 import key, parse, moves, step, need
from audit_bounded_scoring40 import mobility
from game_records import board, goal, initial, receivers

RULE = 'finite white defensive-region preservation; no repetition; one round is black then white'
NAMES = ('rank1','dual1','barrier','shadow1','shadow2','shadow3','shadow4')
LIMIT = 250000

def integer(x,a,b):
    need(type(x) is int and a<=x<=b,'invalid integer')
    return x

def rank(x): return (7-x//7)*7+x%7
def rotate(x): return 55-x
def horizontal(x): return x//7*7+6-x%7

def mid(m):
    need(type(m) is dict and set(m)=={'kind','from','to'},'invalid move record')
    need(m['kind'] in ('block','pass'),'invalid move kind')
    return m['kind'],integer(m['from'],0,55),integer(m['to'],0,55)

def winner(q):
    for p in (0,1):
        if goal(p,q[1][p]): return p
    return None

def paired(q):
    b,balls,t,g=q
    return (t==1 and g=='straight' and winner(q) is None and balls[0]//7<4
            and rank(balls[1])==balls[0] and set(map(rank,b[1]))==set(b[0]))

def virtual(q,f):
    b,balls,t,g=q
    try:
        s=board(dict(blocks=[list(map(f,b[1])),list(b[1])],
                     balls=[f(balls[1]),balls[1]],turn=0,geometry='straight'))
    except ValueError:
        return False
    # Explicitly reconstruct the virtual position. Compare exact state
    # after either zero moves, a single pass or a single knight move.
    missing=set(s[0][0])-set(b[0]);extra=set(b[0])-set(s[0][0])
    if not missing:
        return balls[0]==s[1][0] or balls[0] in receivers(s)
    if len(missing)!=1 or len(extra)!=1 or balls[0]!=s[1][0]: return False
    try:
        return step(s,{'kind':'block','from':next(iter(missing)),'to':next(iter(extra))})==q
    except ValueError:
        return False

@lru_cache(maxsize=100000)
def region(q,name):
    b,balls,t,g=q
    if t!=1 or g!='straight' or winner(q) is not None or balls[1]//7<4:
        return False
    if name in ('rank1','dual1'):
        return ((virtual(q,rank) or name=='dual1' and virtual(q,rotate))
                and not any(goal(1,x) for x in receivers(q)))
    if name.startswith('shadow'):
        k=int(name[-1])
        if not all(7-x//7<k or rank(x) in b[0] for x in b[1]): return False
    return all(x//7>=4 for x in receivers(q))

def leaf(q,h,name):
    w=winner(q)
    if w is not None: return w==0
    if not region(q,name): return False
    if paired(q) or h==0: return True
    return None

def audit(c):
    need(c['version']==1 and c['method']=='defensive-region-lab' and c['rule']==RULE,'wrong proof contract')
    name=c['name'];need(name in NAMES,'invalid region')
    root=board(c['state']);need(root[2]==1 and root[3]=='straight','wrong root')
    rounds=integer(c['rounds'],0,5);budget=integer(c['budget'],1,LIMIT)
    visited=integer(c['visited'],1,budget);integer(c['hits'],0,visited)
    cutoffs=integer(c['cutoffs'],0,visited)
    value=c['value'];need(value is None or type(value) is bool,'invalid value')
    entries=c['entries'];need(isinstance(entries,list) and len(entries)<=visited,'invalid entries')
    if value is None:
        need(not entries and visited==budget and cutoffs>0,'malformed unknown')
        return dict(value=None,branches=0,edges=0,leaves=0,liveDrawBeforeExit=None,liveExitPaths=None)
    index={}
    for e in entries:
        q=parse(e['key']);h=integer(e['remaining'],1,rounds)
        need(e['value'] is value and (q,h) not in index,'duplicate or wrong polarity')
        index[q,h]=e
    seen=set();edges=leaves=0
    def visit(q,h):
        nonlocal edges,leaves
        l=leaf(q,h,name)
        if l is not None:
            need(l is value,'incorrect implicit leaf');leaves+=1;return
        k=q,h
        if k in seen: return
        need(k in index,'missing obligation');seen.add(k);e=index[k]
        bs={mid(b):step(q,b) for b in moves(q)}
        need(bool(bs),'mobility violated')
        if value:
            need(set(e)=={'key','remaining','value','answers'} and isinstance(e['answers'],list),'invalid universal black branch')
            replies={}
            for a in e['answers']:
                need(set(a)=={'black','white'},'invalid reply pair')
                b=mid(a['black']);need(b not in replies and b in bs,'duplicate or illegal black response')
                replies[b]=a['white']
            need(set(replies)==set(bs),'omitted black move')
            for b,z in bs.items():
                need(winner(z) is None,'unhandled terminal black move')
                ws={mid(a):step(z,a) for a in moves(z)}
                a=mid(replies[b]);need(a in ws,'illegal white witness')
                edges+=2;visit(ws[a],h-1)
        else:
            need(set(e)=={'key','remaining','value','black'},'invalid existential black branch')
            b=mid(e['black']);need(b in bs,'illegal black witness');z=bs[b];edges+=1
            if winner(z)==1: leaves+=1;return
            ws=moves(z);need(bool(ws),'mobility violated')
            for a in ws:
                edges+=1;visit(step(z,a),h-1)
    visit(root,rounds);need(seen==set(index),'unused obligation')
    # For negative proofs rooted at the official first move, separately
    # unroll the strategy with exact history and count early live draws.
    # This never conflates exiting a candidate region with losing a game.
    live_draws=live_exits=None
    start=initial('straight',0)
    if value is False and root in {step(start,m) for m in moves(start)}:
        live_draws=live_exits=0
        def live(q,h,history):
            nonlocal live_draws,live_exits
            w=winner(q)
            if w==1: live_exits+=1;return
            need(w is None,'unexpected white win')
            if history[q]>=3: live_draws+=1;return
            if leaf(q,h,name) is False: live_exits+=1;return
            need((q,h) in index,'missing live obligation')
            z=step(q,index[q,h]['black'])
            if winner(z)==1: live_exits+=1;return
            counts=history.copy();counts[z]+=1
            if counts[z]>=3: live_draws+=1;return
            for a in moves(z):
                y=step(z,a);n=counts.copy();n[y]+=1;live(y,h-1,n)
        live(root,rounds,Counter({start:1,root:1}))
    return dict(value=value,branches=len(seen),edges=edges,leaves=leaves,
                liveDrawBeforeExit=live_draws,liveExitPaths=live_exits)

def orbit(m):
    k,a,b=mid(m)
    return min((k,a,b),(k,horizontal(a),horizontal(b)))

def mutate(negative,positive,unknown):
    bad=[]
    def change(c,fn):
        z=copy.deepcopy(c);fn(z);bad.append(z)
    change(negative,lambda c:c['entries'].pop(0))
    change(negative,lambda c:c['entries'].append(copy.deepcopy(c['entries'][0])))
    change(negative,lambda c:c['entries'][0].update(black={'kind':'block','from':0,'to':0}))
    change(negative,lambda c:c.update(value=True))
    change(positive,lambda c:c['entries'][0]['answers'].pop())
    change(positive,lambda c:c['entries'][0]['answers'].append(copy.deepcopy(c['entries'][0]['answers'][0])))
    change(positive,lambda c:c['entries'][0]['answers'][0].update(white={'kind':'block','from':0,'to':0}))
    change(positive,lambda c:c['entries'][0].update(remaining=0))
    change(unknown,lambda c:c.update(value=False))
    change(unknown,lambda c:c.update(visited=0))
    change(negative,lambda c:c.update(rule='live game outcome'))
    for c in bad:
        try: audit(c)
        except (ValueError,TypeError,KeyError): continue
        raise AssertionError('tampered certificate accepted')
    return len(bad)

def campaign(path):
    rows=json.loads(Path(path).read_text());need(len(rows)==24,'wrong campaign cardinality')
    start=initial('straight',0);expected={orbit(m) for m in moves(start)}
    need(len(expected)==9,'wrong opening orbit count')
    seen=set();reports=[]
    for row in rows:
        c=row['proof'];m=row['move'];q=board(c['state'])
        need(q==step(start,m),'wrong opening successor')
        name,h=c['name'],c['rounds']
        k=name,h,orbit(m);need(k not in seen,'duplicate query');seen.add(k)
        if name in ('rank1','dual1'):
            need(h==4 and orbit(m) in expected and c['value'] is False,'near-symmetry regression')
        else:
            need(mid(m)==('pass',3,1),'wrong shadow or barrier opening')
            if name.startswith('shadow'):
                need(h==(3 if name=='shadow4' else 2) and c['value'] is False,'shadow regression')
            elif h==4: need(c['value'] is True,'barrier regression')
            else: need(h==5,'wrong barrier query')
        result=audit(c);reports.append(dict(name=name,rounds=h,move=m,visited=c['visited'],**result))
        print(json.dumps(reports[-1],sort_keys=True),flush=True)
    desired={(n,4,o) for n in ('rank1','dual1') for o in expected}
    desired|={(f'shadow{k}',3 if k==4 else 2,('pass',3,1)) for k in range(1,5)}
    desired|={('barrier',h,('pass',3,1)) for h in (4,5)}
    need(seen==desired,'incomplete campaign')
    n=next(r['proof'] for r in rows if r['proof']['name']=='rank1')
    p=next(r['proof'] for r in rows if r['proof']['name']=='barrier' and r['proof']['rounds']==4)
    u=next(r['proof'] for r in rows if r['proof']['value'] is None) if any(r['proof']['value'] is None for r in rows) else dict(p,value=None,visited=p['budget'],cutoffs=1,entries=[])
    print(json.dumps(dict(queries=len(rows),completed=sum(r['value'] is not None for r in reports),
                          falseRegions=sum(r['value'] is False for r in reports),
                          survivingFiniteRegions=sum(r['value'] is True for r in reports),
                          unknown=sum(r['value'] is None for r in reports),
                          branches=sum(r['branches'] for r in reports),edges=sum(r['edges'] for r in reports),
                          liveDrawBeforeExit=sum(r['liveDrawBeforeExit'] or 0 for r in reports),
                          liveExitPaths=sum(r['liveExitPaths'] or 0 for r in reports),
                          tamperingRejected=mutate(n,p,u)),sort_keys=True),flush=True)

if __name__=='__main__':
    print(json.dumps(dict(mobilityPlacements=mobility())),flush=True)
    campaign(sys.argv[1])
