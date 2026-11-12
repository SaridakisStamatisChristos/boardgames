"""Exact bounded legal-play BFS from an EXPLICITLY supplied initial state.

Default initial state is the Figure 1 official 7x8 opening. Coverage means
all positions reachable within completed plies from that input only.
"""
from __future__ import annotations
import argparse
from collections import deque, Counter
from hashlib import sha256
import json
from pathlib import Path
from engine import Board, apply_move, legal_moves, model_specification, official_opening


def state_key(board: Board) -> str:
    txt=json.dumps(board.to_dict(),sort_keys=True,separators=(',',':'))
    return sha256(txt.encode('ascii')).hexdigest()[:24]


def explore(initial: Board, max_depth: int, max_states: int, output: Path) -> dict:
    if max_depth < 0 or max_states < 1:
        raise ValueError('depth >=0 and max_states >=1 required')
    output.parent.mkdir(parents=True,exist_ok=True)
    visited={initial:(0,None,None)}
    queue=deque([initial])
    generated_edges=0
    capped=False
    complete_depth=max_depth
    while queue:
        board=queue.popleft()
        depth=visited[board][0]
        if depth>=max_depth or board.winner() is not None:
            continue
        for move in legal_moves(board):
            generated_edges+=1
            nxt=apply_move(board,move)
            if nxt not in visited:
                if len(visited)>=max_states:
                    capped=True
                    complete_depth=depth
                    break
                visited[nxt]=(depth+1,board,str(move))
                queue.append(nxt)
        if capped:
            break
    counts=Counter(item[0] for item in visited.values())
    digest=sha256()
    ordered=sorted(visited.items(),key=lambda item:(item[1][0],state_key(item[0])))
    with output.open('w',encoding='utf-8',newline='\n') as fp:
        for board,(depth,parent,move) in ordered:
            record={'state_id':state_key(board),'depth':depth,'board':board.to_dict(),
                    'parent_id':state_key(parent) if parent is not None else None,
                    'parent_move':move,'winner':board.winner()}
            line=json.dumps(record,sort_keys=True,separators=(',',':'))+'\n'
            fp.write(line)
            digest.update(line.encode('utf-8'))
    manifest={'schema':'KNIGHT-MOVES-REACHABILITY-v1',
              'initial_state':initial.to_dict(),
              'opening_confirmed_official':initial == official_opening(initial.to_move),
              'model':model_specification()['model_id'],
              'depth_requested':max_depth,
              'complete_through_depth':complete_depth,
              'requested_depth_completely_explored':not capped,
              'max_states':max_states,
              'distinct_states_seen':len(visited),
              'generated_edges_explored':generated_edges,
              'distinct_by_depth':{str(k):counts[k] for k in sorted(counts)},
              'sha256_jsonl':digest.hexdigest(),
              'output_filename':output.name,
              'warning':'exact only through stated depth from supplied position, not a full-game census'}
    output.with_suffix('.manifest.json').write_text(
        json.dumps(manifest,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return manifest


def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument('--initial',type=Path,default=Path('data/official_opening.json'))
    ap.add_argument('--depth',type=int,default=1)
    ap.add_argument('--max-states',type=int,default=50000)
    ap.add_argument('--output',type=Path,default=Path('data/reachable_official.jsonl'))
    args=ap.parse_args()
    state=Board.from_dict(json.loads(args.initial.read_text(encoding='utf-8')))
    print(json.dumps(explore(state,args.depth,args.max_states,args.output),indent=2))


if __name__=='__main__':
    main()
