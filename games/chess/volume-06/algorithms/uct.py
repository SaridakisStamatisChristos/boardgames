"""Toy finite UCT tree from reproducible seeded rollouts.

Returns means from the ROOT player's perspective. At opponent nodes choose
moves using the negative of that perspective; the exploration bonus stays
positive. No learned chess model, no claim of optimal global game solution.
"""
from dataclasses import dataclass
from collections import defaultdict
import math
import random

@dataclass(frozen=True)
class Result:
    action:str | None
    visits:dict
    means:dict
    rollouts:int

def uct(edges,terminals,root,*,rollouts=1000,seed=17,c=1.4):
    if rollouts<1 or c<=0:raise ValueError("invalid UCT parameters")
    rng=random.Random(seed)
    visited=defaultdict(int)
    rewards=defaultdict(float)
    def descend(node,depth,path):
        if node in terminals:
            payoff=terminals[node]
            if payoff not in (-1,0,1):raise ValueError("invalid payoff")
            return payoff*(1 if depth%2==0 else -1),path
        children=edges.get(node)
        if not children:raise ValueError("missing terminal at "+str(node))
        unseen=[child for child in children if visited[(node,child)]==0]
        if unseen:child=rng.choice(unseen)
        else:
            total=sum(visited[(node,x)] for x in children)
            sign=1 if depth%2==0 else -1
            def ucb(x):
                key=node,x
                return (sign*rewards[key]/visited[key] +
                        c*math.sqrt(math.log(total)/visited[key]))
            child=max(sorted(children),key=ucb)
        return descend(child,depth+1,path+[(node,child)])
    for _ in range(rollouts):
        payoff,path=descend(root,0,[])
        for edge in path:
            visited[edge]+=1
            rewards[edge]+=payoff
    choices=edges.get(root,[])
    best=max(sorted(choices),key=lambda x:visited[(root,x)]) if choices else None
    return Result(best,
      {x:visited[(root,x)] for x in choices},
      {x:(rewards[(root,x)]/visited[(root,x)] if visited[(root,x)] else 0.0)
       for x in choices},rollouts)
