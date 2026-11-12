"""Independent Family Games America Knight Moves 7x8 solver, Python 3.11+.

Non-heuristic three-valued bounded minimax: WIN/LOSS are proved only for
specified depth in individual turns; UNKNOWN includes draw, unresolved and
budget exhaustion. The game-wide winner, cycles and full puzzle count remain
uncomputed. An opponent block obstructs a straight sphere pass only when its
centre lies strictly on the segment (the game's geometrical modeling rule).
"""
from __future__ import annotations
from collections import deque
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from math import gcd
from pathlib import Path
import argparse
import json

WIDTH, HEIGHT, N, BLOCK_COUNT = 7, 8, 56, 5
KNIGHTS = ((-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1))
MODEL = "FGA-KNIGHT-MOVES-7x8-2026-11-12"
WIN, UNKNOWN, LOSS = 1, 0, -1


def sq(text: str) -> int:
    if len(text) != 2 or text[0] not in 'abcdefg' or text[1] not in '12345678':
        raise ValueError(f'invalid square {text!r}')
    return (int(text[1]) - 1)*WIDTH + ord(text[0]) - ord('a')


def name(i: int) -> str:
    if not isinstance(i, int) or not 0 <= i < N:
        raise ValueError('invalid board square')
    return chr(ord('a') + i % WIDTH) + str(i // WIDTH + 1)


@dataclass(frozen=True, slots=True)
class State:
    blocks: tuple[tuple[int,...],tuple[int,...]]
    spheres: tuple[int,int]
    turn: int = 0

    def __post_init__(self):
        if self.turn not in (0,1) or len(self.blocks)!=2 or len(self.spheres)!=2:
            raise ValueError('two players and valid turn required')
        for p in range(2):
            if len(self.blocks[p])!=BLOCK_COUNT or self.blocks[p]!=tuple(sorted(set(self.blocks[p]))):
                raise ValueError('five distinct ordered blocks per player')
            if self.spheres[p] not in self.blocks[p]:
                raise ValueError('sphere must occupy friendly block')
        merged=self.blocks[0]+self.blocks[1]
        if len(set(merged))!=2*BLOCK_COUNT or any(not 0<=p<N for p in merged):
            raise ValueError('overlap or out-of-board block')
        if self.spheres[0]//WIDTH==HEIGHT-1 and self.spheres[1]//WIDTH==0:
            raise ValueError('both players already won')

    def winner(self) -> int | None:
        if self.spheres[0]//WIDTH == HEIGHT-1: return 0
        if self.spheres[1]//WIDTH == 0: return 1
        return None

    def to_json(self):
        return {'blocks':[[name(i) for i in side] for side in self.blocks],
                'spheres':[name(i) for i in self.spheres], 'to_move':self.turn}

    @classmethod
    def from_json(cls, obj):
        return cls(tuple(tuple(sorted(sq(s) for s in row)) for row in obj['blocks']),
                   tuple(sq(s) for s in obj['spheres']),obj['to_move'])


def opening(turn: int = 0) -> State:
    return State(tuple(tuple(sq(c+rank) for c in 'bcdef') for rank in ('1','8')),
                 (sq('d1'),sq('d8')),turn)


@dataclass(frozen=True, slots=True)
class Move:
    kind: str
    path: tuple[int,...]
    def __str__(self):
        return self.kind+':'+ '-'.join(map(name,self.path))


def clear_enemy(src: int, dst: int, enemies: tuple[int,...]) -> bool:
    """No collinear enemy block centre strictly between src and dst."""
    r0,c0=divmod(src,WIDTH); r1,c1=divmod(dst,WIDTH)
    dr,dc=r1-r0,c1-c0
    g=gcd(abs(dr),abs(dc))
    if g==0: return False
    stepr,stepc=dr//g,dc//g
    occupied=set(enemies)
    return all((r0+i*stepr)*WIDTH+c0+i*stepc not in occupied for i in range(1,g))


@lru_cache(maxsize=300000)
def moves(state: State) -> tuple[Move,...]:
    if state.winner() is not None: return ()
    me=state.turn
    own=state.blocks[me]
    occupied=frozenset(state.blocks[0]+state.blocks[1])
    enemy=state.blocks[1-me]
    out=[]
    for src in own:
        if src==state.spheres[me]:continue
        r,c=divmod(src,WIDTH)
        for dr,dc in KNIGHTS:
            rr,cc=r+dr,c+dc
            if 0<=rr<HEIGHT and 0<=cc<WIDTH:
                target=rr*WIDTH+cc
                if target not in occupied:
                    out.append(Move('block',(src,target)))
    # Endpoints are distinct positions: return one deterministic shortest route
    # to each friendly block; intermediate block repetition is disallowed.
    root=state.spheres[me]
    paths={root:(root,)}
    queue=deque([root])
    goal=HEIGHT-1 if me==0 else 0
    while queue:
        cur=queue.popleft()
        if cur!=root and cur//WIDTH==goal: continue
        for nxt in own:
            if nxt in paths: continue
            if clear_enemy(cur,nxt,enemy):
                route=paths[cur]+(nxt,)
                paths[nxt]=route
                out.append(Move('sphere',route))
                queue.append(nxt)
    return tuple(sorted(out,key=lambda m:(m.kind,m.path)))


def play(state: State, move: Move, validate: bool=True) -> State:
    if validate and move not in moves(state):
        raise ValueError(f'illegal move {move}')
    p=state.turn
    if move.kind=='block':
        blocks=list(state.blocks)
        blocks[p]=tuple(sorted((set(blocks[p])-{move.path[0]})|{move.path[-1]}))
        return State(tuple(blocks),state.spheres,1-p)
    if move.kind=='sphere':
        spheres=list(state.spheres)
        spheres[p]=move.path[-1]
        return State(state.blocks,tuple(spheres),1-p)
    raise ValueError('invalid move type')


def win_now(state: State) -> tuple[Move,...]:
    if state.winner() is not None: return ()
    goal=HEIGHT-1 if state.turn==0 else 0
    return tuple(m for m in moves(state) if m.kind=='sphere' and m.path[-1]//WIDTH==goal)


@dataclass(frozen=True)
class Result:
    value: int
    depth: int
    nodes: int
    budget_exhausted: bool
    best_move: str | None
    line: tuple[str,...]
    def json(self):
        return {'status':{1:'PROVEN_WIN',0:'UNKNOWN',-1:'PROVEN_LOSS'}[self.value],
                'depth_plies':self.depth,'nodes':self.nodes,
                'budget_exhausted':self.budget_exhausted,
                'best_move':self.best_move,'illustrative_line':list(self.line)}


class Solver:
    """Proof-preserving bounded adversarial solver with shared TT and node cap."""
    def __init__(self,node_budget: int=200000):
        if node_budget<1: raise ValueError('node_budget must be positive')
        self.limit=node_budget
        self.nodes=0
        self.exhausted=False
        self.memo:dict[tuple[State,int],tuple[int,tuple[str,...]]]={}

    def _search(self,state:State,plies:int)->tuple[int,tuple[str,...]]:
        cached=self.memo.get((state,plies))
        if cached is not None: return cached
        if self.nodes>=self.limit:
            self.exhausted=True
            return UNKNOWN,()
        self.nodes+=1
        victor=state.winner()
        if victor is not None:
            result=(WIN if victor==state.turn else LOSS),()
        elif plies==0:
            result=UNKNOWN,()
        else:
            choices=moves(state)
            if not choices: result=UNKNOWN,()
            else:
                result=(LOSS,())
                unresolved=False
                for m in choices:
                    child=play(state,m,validate=False)
                    v,continuation=self._search(child,plies-1)
                    v=-v
                    if v==WIN:
                        result=(WIN,(str(m),)+continuation)
                        break
                    if v==UNKNOWN:
                        unresolved=True
                        if result[0]!=UNKNOWN:
                            result=(UNKNOWN,(str(m),)+continuation)
                    elif v==LOSS and result[0]==LOSS and not result[1]:
                        result=(LOSS,(str(m),)+continuation)
                if result[0]!=WIN and unresolved:
                    assert result[0]==UNKNOWN
        # Any returned WIN or LOSS is still a valid proof when the cap is hit;
        # UNKNOWN is never promoted to win or loss just due to a cutoff.
        self.memo[(state,plies)]=result
        return result

    def solve(self,state:State,depth:int)->Result:
        if not 0<=depth<=32:raise ValueError('depth must be 0..32')
        before=self.nodes
        v,line=self._search(state,depth)
        return Result(v,depth,self.nodes-before,self.exhausted,line[0] if line else None,line)

    def winning_first_moves(self,state:State,depth:int)->tuple[Move,...]:
        if depth<=0:return ()
        found=[]
        for m in moves(state):
            if self._search(play(state,m,validate=False),depth-1)[0]==LOSS:
                found.append(m)
        return tuple(found)


def reference_sphere_destinations(state:State)->set[int]:
    """Deliberately separate exhaustive DFS and cross-product geometry oracle.

    This can be used to falsify the optimized BFS's sphere reachability.
    """
    p=state.turn
    enemy=state.blocks[1-p]
    own=state.blocks[p]
    goal=HEIGHT-1 if p==0 else 0
    out=set()
    def collinear(a:int,b:int):
        ar,ac=divmod(a,WIDTH);br,bc=divmod(b,WIDTH)
        vector=(br-ar,bc-ac)
        denom=vector[0]**2+vector[1]**2
        if denom==0:return False
        for enemy_cell in enemy:
            r,c=divmod(enemy_cell,WIDTH)
            delta=(r-ar,c-ac)
            cross=delta[0]*vector[1]-delta[1]*vector[0]
            dot=delta[0]*vector[0]+delta[1]*vector[1]
            if cross==0 and 0<dot<denom:return False
        return True
    def visit(cur,visited):
        if cur!=state.spheres[p] and cur//WIDTH==goal:return
        for dst in own:
            if dst in visited:continue
            if collinear(cur,dst):
                out.add(dst)
                visit(dst,visited|{dst})
    visit(state.spheres[p],{state.spheres[p]})
    return out


def render(state:State)->str:
    symbols=[]
    for r in reversed(range(HEIGHT)):
        entries=[]
        for c in range(WIDTH):
            p=r*WIDTH+c
            symbol='.'
            if p in state.blocks[0]:symbol='w'
            if p in state.blocks[1]:symbol='b'
            if p==state.spheres[0]:symbol='W'
            if p==state.spheres[1]:symbol='B'
            entries.append(symbol)
        symbols.append(str(r+1)+' '+' '.join(entries))
    return '\n'.join(symbols+['  a b c d e f g'])


def cli():
    p=argparse.ArgumentParser(description='Independent bounded 7x8 Knight Moves tactical solver')
    p.add_argument('--position',type=Path)
    p.add_argument('--depth',type=int,default=3)
    p.add_argument('--node-budget',type=int,default=100000)
    args=p.parse_args()
    b=opening() if args.position is None else State.from_json(json.loads(args.position.read_text()))
    print(render(b))
    print(json.dumps(Solver(args.node_budget).solve(b,args.depth).json(),indent=2))


if __name__=='__main__':cli()
