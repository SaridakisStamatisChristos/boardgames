"""Reproducible local sandbox validation with honest bounded-search reporting."""
import hashlib
import json
import platform
import random
import sys
import time
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from sandbox_solver import State, Solver, Move, WIN, LOSS, UNKNOWN, opening, sq, moves, play, win_now, reference_sphere_destinations


def official_bfs(max_depth=3):
    root=opening()
    frontier={root}
    visited={root}
    rows=[1]
    edges=0
    for depth in range(max_depth):
        nxt=set()
        for state in frontier:
            transitions=moves(state)
            edges+=len(transitions)
            for move in transitions:
                child=play(state,move,False)
                if child not in visited:
                    visited.add(child)
                    nxt.add(child)
        frontier=nxt
        rows.append(len(nxt))
    return {'new_distinct_states_per_depth':rows,'total_unique_states':len(visited),
            'legal_edges_processed':edges, 'max_depth':max_depth}


def run():
    started=time.perf_counter()
    bfs=official_bfs(3)
    assert bfs['new_distinct_states_per_depth']==[1,18,324,3492]
    assert bfs['total_unique_states']==3835
    assert bfs['legal_edges_processed']==6606

    exact=Solver(100000)
    opening3=exact.solve(opening(),3).json()
    assert opening3['status']=='UNKNOWN' and not opening3['budget_exhausted']

    exemplar=State((tuple(sorted(map(sq,['a1','b3','d4','f6','e5']))),
                    tuple(sorted(map(sq,['a8','b8','c8','d8','e8'])))),
                   (sq('a1'),sq('d8')),0)
    forced=Solver(100000)
    forced3=forced.solve(exemplar,3).json()
    options=forced.winning_first_moves(exemplar,3)
    assert forced3['status']=='PROVEN_WIN' and len(options)>0
    first=options[0]
    replies=moves(play(exemplar,first))
    reply_count=len(replies)
    for reply in replies:
        assert len(win_now(play(play(exemplar,first),reply)))>0

    budgeted=Solver(10000)
    begun=time.perf_counter()
    deeper=budgeted.solve(opening(),5).json()
    deep_elapsed=time.perf_counter()-begun
    assert deeper['status']=='UNKNOWN' and deeper['budget_exhausted']

    rng=random.Random(20261112)
    random_board=opening()
    sampled=0
    for i in range(250):
        if random_board.winner() is not None:
            random_board=opening()
        expected=reference_sphere_destinations(random_board)
        got={m.path[-1] for m in moves(random_board) if m.kind=='sphere'}
        assert got == expected
        sampled += 1
        choices=moves(random_board)
        random_board=play(random_board,rng.choice(choices)) if choices else opening()

    report={
        'model':'FGA-KNIGHT-MOVES-7x8-2026-11-12',
        'solver':'independent standard-library negamax, complete-enumeration until a specified ply limit, explicit unknown on cap',
        'environment':{'python':sys.version.split()[0], 'platform':platform.platform()},
        'official_opening_three_ply_bfs':bfs,
        'official_opening_depth3_solver':opening3,
        'forced_three_ply_scenario':{'result':forced3,
             'number_of_winning_first_moves':len(options),
             'first_winning_move':str(first),'opponent_replies_checked':reply_count},
        'bounded_depth5_stress':{'result':deeper,'elapsed_seconds':round(deep_elapsed,5)},
        'independent_geometry_oracle_positions_checked':sampled,
        'overall_elapsed_seconds':round(time.perf_counter()-started,4),
        'claim_boundary':'No global puzzle count computed. UNKNOWN never means DRAW. This is verified bounded tactical search only.'
    }
    dest=Path('data/sandbox_validation.json')
    dest.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2,sort_keys=True))

if __name__=='__main__':run()
