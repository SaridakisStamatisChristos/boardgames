"""Exact nominal-state SHARD census for the official Figure 1 Knight Moves 7x8 model.

Coverage is exact only for a declared layout-rank interval (NOT global or
official-game reachability). Each layout has 5*5*2 nominal sphere/turn choices.
Lexicographic rank = rank(side0)*C(51,5)+rank(side1 among remaining).
"""
from __future__ import annotations
import argparse
import hashlib
import json
from math import comb
from pathlib import Path
from typing import Iterator
from engine import Board, SIZE, HEIGHT, BLOCKS_PER_SIDE, legal_moves, notation, puzzle_id, model_specification

N = SIZE * HEIGHT
K = BLOCKS_PER_SIDE
SIDE0_LAYOUTS = comb(N, K)
SIDE1_LAYOUTS = comb(N-K, K)
TOTAL_LAYOUTS = SIDE0_LAYOUTS * SIDE1_LAYOUTS
NOMINAL_STATES_PER_LAYOUT = K*K*2
TOTAL_NOMINAL_STATES = TOTAL_LAYOUTS * NOMINAL_STATES_PER_LAYOUT
SCHEMA = 'KNIGHT-MOVES-COVERAGE-7x8-v1'


def unrank_combination(n: int, k: int, rank: int) -> tuple[int, ...]:
    if not (0 <= k <= n and 0 <= rank < comb(n, k)):
        raise ValueError('combination rank out of range')
    result = []
    lowest = 0
    for left in range(k, 0, -1):
        for candidate in range(lowest, n-left+1):
            skipped = comb(n-candidate-1, left-1)
            if rank >= skipped:
                rank -= skipped
            else:
                result.append(candidate)
                lowest = candidate+1
                break
        else:
            raise AssertionError('combination unranking failed')
    return tuple(result)


def rank_combination(n: int, k: int, values: tuple[int, ...]) -> int:
    if len(values) != k or tuple(sorted(set(values))) != values or any(x < 0 or x >= n for x in values):
        raise ValueError('invalid sorted combination')
    rank = 0
    prev = -1
    for i, chosen in enumerate(values):
        for skipped in range(prev+1, chosen):
            rank += comb(n-skipped-1, k-i-1)
        prev = chosen
    return rank


def unrank_layout(rank: int) -> tuple[tuple[int,...], tuple[int,...]]:
    if not 0 <= rank < TOTAL_LAYOUTS:
        raise ValueError('layout index out of range')
    r0, r1 = divmod(rank, SIDE1_LAYOUTS)
    p0 = unrank_combination(N,K,r0)
    remaining = tuple(p for p in range(N) if p not in set(p0))
    p1 = tuple(remaining[i] for i in unrank_combination(N-K,K,r1))
    return p0,p1


def rank_layout(blocks: tuple[tuple[int,...],tuple[int,...]]) -> int:
    p0,p1=blocks
    remaining=tuple(p for p in range(N) if p not in set(p0))
    indices={p:i for i,p in enumerate(remaining)}
    return rank_combination(N,K,p0)*SIDE1_LAYOUTS + rank_combination(N-K,K,tuple(indices[p] for p in p1))


def iter_shard(start: int, count: int) -> Iterator[tuple]:
    if start < 0 or count < 1 or start+count > TOTAL_LAYOUTS:
        raise ValueError('layout shard out of range')
    for rank in range(start,start+count):
        blocks=unrank_layout(rank)
        for a in range(K):
            for b in range(K):
                for turn in (0,1):
                    yield rank,a,b,turn,blocks


def scan_shard(start: int, count: int, output: Path) -> dict:
    if count > 100000 or output.suffix != '.jsonl':
        raise ValueError('maximum 100000 layouts per shard; output must end in .jsonl')
    output.parent.mkdir(parents=True,exist_ok=True)
    counts = dict(excluded_simultaneous_goals=0, already_terminal=0,
                  nonterminal_no_one_ply_win=0, nonterminal_win_in_one_ply=0,
                  nonterminal_unique_winning_first_move=0, nominal_examined=0)
    digest=hashlib.sha256()
    winners=set()
    with output.open('w',encoding='utf-8',newline='\n') as fp:
        for rank,a,b,turn,blocks in iter_shard(start,count):
            s0,s1=blocks[0][a],blocks[1][b]
            zero_goal=s0//SIZE == HEIGHT-1
            one_goal=s1//SIZE == 0
            record={'layout_rank':rank,'sphere0_index':a,'sphere1_index':b,
                    'to_move':turn,'spheres':[notation(s0),notation(s1)],
                    'blocks':[[notation(x) for x in side] for side in blocks]}
            if zero_goal and one_goal:
                record['classification']='EXCLUDED_SIMULTANEOUS_GOALS'
                counts['excluded_simultaneous_goals']+=1
            else:
                state=Board(blocks,(s0,s1),turn)
                if state.winner() is not None:
                    record['classification']='ALREADY_TERMINAL'
                    record['winner']=state.winner()
                    counts['already_terminal']+=1
                else:
                    goal=HEIGHT-1 if turn==0 else 0
                    wins=[m for m in legal_moves(state)
                          if m.kind=='sphere' and m.path[-1]//SIZE==goal]
                    if wins:
                        record['classification']='WIN_IN_ONE_PLY'
                        record['winning_moves']=[str(m) for m in wins]
                        record['puzzle_id']=puzzle_id(state)
                        winners.add(record['puzzle_id'])
                        counts['nonterminal_win_in_one_ply']+=1
                        if len(wins)==1:
                            counts['nonterminal_unique_winning_first_move']+=1
                    else:
                        record['classification']='NO_WIN_IN_ONE_PLY'
                        counts['nonterminal_no_one_ply_win']+=1
            line=json.dumps(record,sort_keys=True,separators=(',',':'))+'\n'
            fp.write(line)
            digest.update(line.encode('utf-8'))
            counts['nominal_examined']+=1
    assert counts['nominal_examined']==count*NOMINAL_STATES_PER_LAYOUT
    assert counts['nominal_examined']==sum(counts[k] for k in (
        'excluded_simultaneous_goals','already_terminal',
        'nonterminal_no_one_ply_win','nonterminal_win_in_one_ply'))
    manifest={
        'schema':'KNIGHT-MOVES-COVERAGE-7x8-v1',
        'model':model_specification()['model_id'],
        'claim':'EXHAUSTIVE_ONE_PLY_CLASSIFICATION_WITHIN_DECLARED_LAYOUT_INTERVAL',
        'global_game_census_complete':False,
        'official_rules_and_opening_confirmed':True,
        'reachability_from_opening_verified':False,
        'layout_interval_half_open':[start,start+count],
        'layouts_examined':count,
        'layout_space_total':TOTAL_LAYOUTS,
        'nominal_states_per_layout':NOMINAL_STATES_PER_LAYOUT,
        'nominal_state_space_total':TOTAL_NOMINAL_STATES,
        'coverage_fraction_of_nominal_state_space':f'{count}/{TOTAL_LAYOUTS}',
        'full_coverage_of_declared_interval':True,
        'classifications':counts,
        'winning_puzzle_ids_unique_within_shard':len(winners),
        'sha256_jsonl':digest.hexdigest(),
        'output_filename':output.name,
        'symmetry_warning':'IDs are symmetry-invariant; this shard is not a global orbit census',
        'no_one_ply_win_warning':'NO_WIN_IN_ONE_PLY is not a game-theoretic loss or draw'
    }
    output.with_suffix('.manifest.json').write_text(
        json.dumps(manifest,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return manifest


def main() -> None:
    ap=argparse.ArgumentParser(description='Exact one-ply census for an explicit layout shard')
    ap.add_argument('--start',type=int,default=0)
    ap.add_argument('--count',type=int,default=16)
    ap.add_argument('--output',type=Path,default=Path('data/coverage_official_shard.jsonl'))
    args=ap.parse_args()
    print(json.dumps(scan_shard(args.start,args.count,args.output),indent=2,sort_keys=True))


if __name__ == '__main__':
    main()
