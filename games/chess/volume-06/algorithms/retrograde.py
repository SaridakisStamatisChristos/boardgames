"""Win/Draw/Loss attractor propagation on finite games with cycles.

A nonterminated infinite play is defined as DRAW. This is not Syzygy DTZ
nor a faithful replacement for history-dependent FIDE threefold/50-move rules.
"""
from collections import defaultdict,deque

def solve_wdl(edges,terminal):
    nodes=set(edges)|set(terminal)
    for parent,children in edges.items():nodes.update(children)
    if not nodes:raise ValueError("empty graph")
    if any(value not in (-1,0,1) for value in terminal.values()):
        raise ValueError("terminal WDL outside -1/0/1")
    for node in nodes:
        children=edges.get(node,[])
        if node in terminal and children:
            raise ValueError("terminal has successors")
        if node not in terminal and not children:
            raise ValueError("nonterminal has no successors")
    parents=defaultdict(list)
    remaining={}
    for node,children in edges.items():
        remaining[node]=len(children)
        for child in children:parents[child].append(node)
    values=dict(terminal)
    queue=deque((k,v) for k,v in terminal.items() if v in (-1,1))
    while queue:
        child,val=queue.popleft()
        for parent in parents[child]:
            if parent in values:continue
            if val==-1:
                values[parent]=1
                queue.append((parent,1))
            else:
                remaining[parent]-=1
                if remaining[parent]==0:
                    values[parent]=-1
                    queue.append((parent,-1))
    # All remaining positions can avoid proved loss indefinitely and draw.
    for node in nodes:values.setdefault(node,0)
    return values

def documented_route_edges(routes):
    """Every observed (position key, UCI move) maps to observed path witnesses."""
    edges={}
    for i,route in enumerate(routes):
        for ply,(key,move) in enumerate(route):
            if not key or not move:raise ValueError("empty move provenance")
            edges.setdefault((key,move),set()).add((i,ply))
    return {k:sorted(v) for k,v in edges.items()}
