"""Independent release-gate replay; no JavaScript engine or summary is trusted here.

This validates record consistency and model-file identity, not proof that a particular
engine actually chose every move. It is intentionally not an external attestation.
"""
from collections import Counter
from hashlib import sha256
from math import comb, isclose
from pathlib import Path
from game_records import audit_game, board, initial, line, goal, step


def rank(xs):
    return sum(comb(x, i) for i, x in enumerate(xs, 1))


def raw_index(s):
    blocks, balls, turn, geom = s
    a, b = blocks
    rest = [x for x in range(56) if x not in a]
    return ((((rank(a)*comb(51, 5)+rank([rest.index(x) for x in b]))*25
             + 5*a.index(balls[0])+b.index(balls[1]))*2+turn)*2
            + (geom == 'queen'))


def canonical_index(s):
    blocks, balls, turn, geom = s
    mirror = lambda x: x-x%7+6-x%7
    vals = []
    for swap, f in ((0, lambda x:x), (0, mirror), (1, lambda x:55-x), (1, lambda x:mirror(55-x))):
        bs = tuple(tuple(sorted(f(x) for x in blocks[p^swap])) for p in (0,1))
        bb = tuple(f(balls[p^swap]) for p in (0,1))
        vals.append(raw_index((bs,bb,turn^swap,geom)))
    return str(min(vals))


def ordered_moves(s):
    blocks, balls, p, _ = s
    if any(goal(i, balls[i]) for i in (0,1)):
        return []
    seen={balls[p]}; queue=[balls[p]]; result=[]
    for a in queue:
        if goal(p,a): continue
        for b in blocks[p]:
            if b not in seen and line(s,a,b):
                seen.add(b);queue.append(b);result.append(('pass',balls[p],b))
    occ=set(blocks[0]+blocks[1])
    for a in blocks[p]:
        if a==balls[p]: continue
        for dx,dy in ((1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)):
            x,y=a%7+dx,a//7+dy
            if 0<=x<7 and 0<=y<8 and x+7*y not in occ: result.append(('block',a,x+7*y))
    return result


def prefix(seed, geom, first):
    if type(seed) is not int or not 1<=seed<=0xffffffff:raise ValueError('Invalid seed')
    s=initial(geom,first);x=seed;out=[]
    for _ in range(4):
        ms=ordered_moves(s)
        if not ms:break
        x^=(x<<13)&0xffffffff;x^=x>>17;x^=(x<<5)&0xffffffff
        m=ms[(x*len(ms))>>32];out.append(m)
        s=step(s,{'kind':m[0],'from':m[1],'to':m[2]})
    return out,canonical_index(s)


def verify_gate(gate,replay,candidate,baseline,pairs,simulations,seed,used_openings=()):
    def require(ok,message):
        if not ok: raise ValueError(message)
    require(gate.get('modelDigests')=={k:sha256(Path(p).read_bytes()).hexdigest() for k,p in [('candidate',candidate),('baseline',baseline)]},'Model digest mismatch')
    require(gate.get('pairs')==pairs and gate.get('seed')==seed and gate.get('simulations')==simulations,'Gate configuration mismatch')
    require(type(pairs) is int and 1<=pairs<=20000 and type(simulations) is int and 1<=simulations<=50000 and type(seed) is int and 1<=seed<=0xffffffff,'Invalid gate budgets')
    require(type(gate.get('pairs')) is int and type(gate.get('seed')) is int and type(gate.get('simulations')) is int and type(gate.get('depth')) is int and gate['depth']==2 and gate.get('ms')==30000 and gate.get('timed') is False,'Invalid deterministic gate configuration')
    # Old archived gates predate per-engine control metadata. If present, every control must match.
    if any(k in gate for k in ('timeControls','requestedMs','equalTimeBudget')):
        control=dict(depth=2,ms=30000,nodes=None,simulations=simulations)
        require(gate.get('timeControls')==dict(candidate=control,baseline=control) and gate.get('requestedMs')==30000 and gate.get('equalTimeBudget') is True,'Gate time controls mismatch')
    plan,rows=gate['openingPlan'],gate['results']
    require(len(plan)==pairs and len(rows)==2*pairs,'Incorrect gate size')
    # All replay positions, not just the fourth ply, must be excluded from a gate opening.
    seen=set(used_openings)
    visited=set()
    for game in replay:
        audit_game(game)
        visited.update(board(s) for s in game['positions'])
    seen.update(canonical_index(s) for s in visited)
    cursor=seed;counts=Counter();sign=Counter()
    for i,op in enumerate(plan):
        geom,first=('straight' if i%2 else 'queen'),(i//2)%2
        # Independently reconstruct the same reserved plan; skipped seeds must be genuine collisions.
        while cursor<min(seed+25000,2**32):
            moves,k=prefix(cursor,geom,first)
            if k not in seen:break
            cursor+=1
        require(cursor<min(seed+25000,2**32) and op==dict(seed=cursor,geometry=geom,first=first,opening=k),'Invalid reserved opening')
        seen.add(k);cursor+=1;score=0
        for side,row in enumerate(rows[2*i:2*i+2]):
            g=row['game'];audit_game(g)
            require(row.get('side')==side and all(row.get(key)==op[key] for key in ('seed','geometry','first','opening')),'Invalid paired metadata')
            require(all(row.get(key)==g.get(key) for key in ('seed','geometry','first','winner','reason')) and row.get('plies')==len(g['moves']),'Game summary mismatch')
            require(len(g['moves'])>=4 and [(m['kind'],m['from'],m['to']) for m in g['moves'][:4]]==moves and canonical_index(board(g['positions'][4]))==k,'Incorrect deterministic opening')
            if g['reason']=='ply cap':counts['capped']+=1;score+=1
            elif g['winner'] is None:counts['draws']+=1;score+=1
            elif g['winner']==side:counts['wins']+=1;score+=2
            else:counts['losses']+=1
        sign['positive' if score>2 else 'negative' if score<2 else 'tied']+=1
    require(all(gate.get(k)==counts[k] for k in ('wins','losses','draws','capped')),'Gate totals mismatch')
    n=sign['positive']+sign['negative'];p=1.0
    if n and sign['positive']:
        # Exact integer binomial tail; avoids floating-point underflow at large sample sizes.
        k=sign['positive'];term=comb(n,k);total=term
        for j in range(k,n):term=term*(n-j)//(j+1);total+=term
        p=total/(1<<n)
    score=(counts['wins']+.5*counts['draws'])/(2*pairs)
    accepted=counts['capped']==0 and n>=12 and score>=.55 and sign['positive']>sign['negative'] and p<=.05
    reported=gate['promotion']
    require(reported.get('verifiedRecords') is True and reported.get('accepted') is accepted and all(reported.get(k)==sign[k] for k in ('positive','negative','tied')) and isclose(reported.get('score',-1),score,abs_tol=1e-12) and isclose(reported.get('oneSidedPairedSignP',-1),p,rel_tol=1e-8,abs_tol=1e-12),'Promotion result mismatch')
    return {'verifiedRecords':True,'accepted':accepted,'games':len(rows),'score':score,'oneSidedPairedSignP':p}
