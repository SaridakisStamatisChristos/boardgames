"""Independent local-lemma audit of the straight-pass mirror strategy.

The proof is inductive, not bounded game-tree search. Local geometry and
occupancy configurations are exhaustively checked; random full-board tests
are differential regression evidence, not the basis for completeness.
"""
import json
import random
from collections import Counter
from itertools import product
from math import comb

from game_records import board, goal, initial, knight, step
from audit_tablebase29 import moves, need
from audit_bounded_scoring40 import mobility

def reflect(x):
    return 7*(7-x//7)+x%7

def own_half(p,x):
    return x//7<4 if p==0 else x//7>=4

def paired(q,first):
    b,balls,t,g=q
    return (g=='straight' and t==first and
            set(map(reflect,b[first]))==set(b[1-first]) and
            reflect(balls[first])==balls[1-first] and
            own_half(first,balls[first]) and own_half(1-first,balls[1-first]))

def mirrored(m):
    return dict(kind=m['kind'],**{'from':reflect(m['from']),'to':reflect(m['to'])})

def pair_round(q,m,first):
    need(paired(q,first),'invalid initial invariant')
    a=step(q,m)
    need(not any(goal(i,a[1][i]) for i in (0,1)),'first goal violates theorem')
    z=step(a,mirrored(m))
    need(paired(z,first),'invariant not closed')
    return z

def segment(a,b):
    if a==b: return None
    if a//7==b//7: delta=1
    elif a%7==b%7: delta=7
    else: return None
    return set(range(min(a,b)+delta,max(a,b),delta))

def lemmas():
    need(len({reflect(x) for x in range(56)})==56,'reflection bijection')
    for x in range(56):
        need(reflect(reflect(x))==x and reflect(x)!=x,'free involution')
        need(own_half(0,x)==own_half(1,reflect(x)),'half reversal')
    crossings=overlaps=blocked=segments=knights=occupancies=0
    for a,b in product(range(56),repeat=2):
        s=segment(a,b)
        if s is not None:
            segments+=1
            need(segment(reflect(a),reflect(b))==set(map(reflect,s)),'segment reflection')
            if own_half(0,a)!=own_half(0,b):
                crossings+=1
                if b==reflect(a):
                    overlaps+=1
                else:
                    need(bool(s&{reflect(a),reflect(b)}),'unblocked crossing')
                    blocked+=1
        if not knight(a,b): continue
        knights+=1
        ra,rb=reflect(a),reflect(b)
        need(knight(ra,rb),'knight reflection')
        # Exhaust all relevant orbit occupancies: 0 empty, 1 first, 2 second.
        roots=sorted({min(a,ra),min(b,rb)})
        for labels in product(range(3),repeat=len(roots)):
            occ={}
            for x,v in zip(roots,labels):
                occ[x]=v
                occ[reflect(x)]=0 if v==0 else 3-v
            if occ[a]!=1 or occ[b]!=0: continue
            occupancies+=1
            need(occ[ra]==2 and occ[rb]==0,'precondition reflection')
            post=dict(occ);post[a]=0;post[b]=1
            need(post[ra]==2 and post[rb]==0,'reply collision')
            post[ra]=0;post[rb]=2
            need(all(post[reflect(x)]==(0 if v==0 else 3-v) for x,v in post.items()),'occupancy closure')
    need(crossings==224 and overlaps==56 and blocked==168,'crossing case count')
    need(segments>0 and knights>0 and occupancies==knights,'incomplete local coverage')
    # One carrier orbit forced to point home; four remaining orbits freely oriented.
    invariant_boards=comb(28,5)*5*2**4
    return dict(straightSegments=segments,crossings=crossings,overlapExcluded=overlaps,
                mirrorBlocked=blocked,knightPairs=knights,localOccupancies=occupancies,
                invariantBoardsPerFirstIdentity=invariant_boards)

def board_regressions():
    rng=random.Random(741817)
    boards=edges=0
    for first in (0,1):
        need(paired(initial('straight',first),first),'opening invariant')
        for _ in range(512):
            a=rng.sample(range(28),5)
            if first: a[0]=reflect(a[0])
            for i in range(1,5):
                if rng.randrange(2): a[i]=reflect(a[i])
            b=[None,None];balls=[None,None]
            b[first]=a;b[1-first]=list(map(reflect,a))
            balls[first]=a[0];balls[1-first]=reflect(a[0])
            q=board(dict(blocks=b,balls=balls,turn=first,geometry='straight'))
            need(paired(q,first),'generated invalid board')
            legal=moves(q);need(bool(legal),'mobility')
            for m in legal:
                pair_round(q,m,first);edges+=1
            boards+=1
    return dict(regressionBoards=boards,regressionRounds=edges)

def negative_controls():
    # A two-square diagonal crosses the centreline without an interior
    # square: queen geometry cannot use the straight-line barrier lemma.
    a,b=21,29
    need(own_half(0,a) and not own_half(0,b) and len({a,b,reflect(a),reflect(b)})==4,'diagonal fixture')
    q=initial('queen',0)
    seq=[('block',1,16),('block',50,37),('block',16,31),('block',37,24),
         ('block',31,46),('block',24,11),('block',46,55),('block',11,6),
         ('block',2,15),('block',51,36),('pass',3,55)]
    counts=Counter({q:1});prev=None
    for i,(kind,a,b) in enumerate(seq):
        need(counts[q]<3 and not any(goal(p,q[1][p]) for p in (0,1)),'premature live terminal')
        m=dict(kind=kind,**{'from':a,'to':b})
        if i%2: need(m==mirrored(prev),'not a mirrored response')
        q=step(q,m);counts[q]+=1;prev=m
    need(goal(0,q[1][0]),'queen counterexample did not score')
    # A concrete live draw under straight mirror. Threefold is a terminal;
    # do not execute any further reply after adjudication.
    for first in (0,1):
        q=initial('straight',first);root=q;counts=Counter({q:1})
        a,b=(3,2) if first==0 else (52,51)
        for i in range(4):
            m=dict(kind='pass',**{'from':a,'to':b})
            need(counts[q]<3,'unexpected early draw')
            after=step(q,m);counts[after]+=1
            need(counts[after]<3,'unexpected mid-round draw')
            q=step(after,mirrored(m));counts[q]+=1;a,b=b,a
        need(q==root and counts[q]==3,'live draw fixture')
    return dict(queenMirrorCounterexamplePlies=len(seq),liveDrawFixtures=2)

def adaptive_queen_counterexample():
    # These two traces are the leaves of a restricted-policy strategy tree.
    # The independent checker regenerates all allowed defensive moves.
    traces=[
        [('block',1,16),('block',50,37),('block',16,31),('block',37,24),
         ('block',31,46),('block',24,11),('block',46,55),('block',11,6),
         ('block',2,15),('block',51,36),('pass',3,55)],
        [('block',1,16),('block',54,39),('block',16,31),('block',39,24),
         ('block',31,46),('block',24,9),('block',2,15),('block',53,40),
         ('block',46,55),('block',9,0),('pass',3,55)]
    ]
    def move_id(m): return m['kind'],m['from'],m['to']
    def symmetric(q):
        b,balls,t,g=q
        return t==0 and any(set(map(f,b[0]))==set(b[1]) and f(balls[0])==balls[1]
                            for f in (reflect,lambda x:55-x))
    nodes=edges=defensive_nodes=leaves=0
    def visit(q,paths,history,depth):
        nonlocal nodes,edges,defensive_nodes,leaves
        nodes+=1
        if goal(0,q[1][0]):
            need(all(not p for p in paths) and depth==11,'wrong goal or length')
            leaves+=1
            return
        need(not goal(1,q[1][1]) and history[q]<3 and depth<11,'defender win, draw or cutoff')
        legal={move_id(m):step(q,m) for m in moves(q)}
        groups={}
        for p in paths:
            need(bool(p),'unfinished strategy')
            groups.setdefault(p[0],[]).append(p[1:])
        if q[2]==0:
            need(symmetric(q) and len(groups)==1 and set(groups)<=set(legal),'invalid first-player witness')
        else:
            defensive_nodes+=1
            # A terminal black win is always allowed, even if not symmetric.
            allowed={m for m,z in legal.items() if goal(1,z[1][1]) or symmetric(z)}
            need(bool(allowed) and set(groups)==allowed,'incomplete restricted defensive replies')
        for m,ps in groups.items():
            z=legal[m];next_history=history.copy();next_history[z]+=1;edges+=1
            visit(z,ps,next_history,depth+1)
    root=initial('queen',0)
    visit(root,traces,Counter({root:1}),0)
    need(leaves==2,'missing adaptive strategy leaf')
    return dict(adaptiveQueenPolicyRefuted=True,adaptiveProofNodes=nodes,
                adaptiveProofEdges=edges,adaptiveDefensiveNodes=defensive_nodes,
                adaptiveQueenWinPlies=11,adaptiveProofLeaves=leaves)

if __name__=='__main__':
    print(json.dumps(dict(mobilityPlacements=mobility(),**lemmas(),**board_regressions(),
                          **negative_controls(),**adaptive_queen_counterexample()),sort_keys=True))
