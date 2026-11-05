"""Exact finite alternating zero-sum game DAGs: alpha-beta and bounded TT.

Every edge changes side to move. Identical node IDs denote the same player and
state, with path-independent terminal values. No history-sensitive chess claims.
"""
from dataclasses import dataclass
from enum import Enum

INF=10**9
class Flag(str,Enum):
    EXACT="EXACT"
    LOWER="LOWER"
    UPPER="UPPER"

@dataclass(frozen=True)
class Entry:
    value:int
    flag:Flag

def verify_dag(edges,terminal,root):
    colors={}
    def dfs(n):
        if colors.get(n)==1:raise ValueError("directed cycle")
        if colors.get(n)==2:return
        colors[n]=1
        children=edges.get(n,[])
        if children and n in terminal:
            raise ValueError("both terminal and internal")
        if not children and n not in terminal:
            raise ValueError("undefined terminal "+str(n))
        for child in children:dfs(child)
        colors[n]=2
    dfs(root)

def oracle(edges,terminal,root):
    verify_dag(edges,terminal,root)
    nodes=0
    def rec(n):
        nonlocal nodes
        nodes+=1
        if n in terminal:return terminal[n]
        return max(-rec(c) for c in edges[n])
    return {"value":rec(root),"nodes":nodes}

def search(edges,terminal,root,*,cache=False,alpha=-INF,beta=INF):
    verify_dag(edges,terminal,root)
    if alpha>=beta:raise ValueError("invalid window")
    table={}
    nodes=0
    hits=0
    def rec(n,a,b):
        nonlocal nodes,hits
        nodes+=1
        start_a,start_b=a,b
        if cache and n in table:
            e=table[n]
            hits+=1
            if e.flag==Flag.EXACT:return e.value
            if e.flag==Flag.LOWER:a=max(a,e.value)
            if e.flag==Flag.UPPER:b=min(b,e.value)
            if a>=b:return e.value
        if n in terminal:
            score=terminal[n]
        else:
            score=-INF
            for child in edges[n]:
                value=-rec(child,-b,-a)
                score=max(score,value)
                a=max(a,score)
                if a>=b:break
        if cache:
            flag=Flag.UPPER if score<=start_a else (
                 Flag.LOWER if score>=start_b else Flag.EXACT)
            table[n]=Entry(score,flag)
        return score
    result=rec(root,alpha,beta)
    return {"value":result,"nodes":nodes,"hits":hits,
            "window_exact":alpha==-INF and beta==INF,
            "table":{str(k):{"value":v.value,"flag":v.flag.value}
                     for k,v in table.items()}}

def route_count(edges,terminal,root):
    verify_dag(edges,terminal,root)
    memo={}
    def rec(node):
        if node not in memo:
            memo[node]=1 if node in terminal else sum(rec(c) for c in edges[node])
        return memo[node]
    return rec(root)
