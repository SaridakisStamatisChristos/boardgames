"""Independent rules replay, shard integrity and cross-campaign opening audit."""
import argparse, json, hashlib
from pathlib import Path
from collections import Counter
from game_records import audit_game, initial, step
from audit_tournament27 import audit as audit_tournament


def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def canonical_state(s):
    blocks, balls, turn, geom=s
    mirror=lambda x:x-x%7+6-x%7
    return min((geom,turn^swap,tuple(tuple(sorted(f(x) for x in blocks[p^swap])) for p in (0,1)),tuple(f(balls[p^swap]) for p in (0,1))) for swap,f in [(0,lambda x:x),(0,mirror),(1,lambda x:55-x),(1,lambda x:mirror(55-x))])

def opening(g):
    s=initial(g['geometry'],g['first'])
    for move in g['moves'][:4]:s=step(s,move)
    return canonical_state(s)

def audit(root):
    root=Path(root); seen=set(); results={}; identities=set()
    for name,training in [('pilot','training'),('scale','scale-training')]:
        d=root/name; m=read(d/'manifest.json');t=read(root/training/'report.json');stats=Counter();splits=Counter()
        if t['manifestSHA256']!=sha(d/'manifest.json') or t['candidateSHA256']!=sha(root/training/'candidate.json'):raise ValueError('Model or campaign digest mismatch')
        if len(list((d/'games').glob('*.json')))!=len(m['openings']) or len(t['shardSHA256'])!=len(m['openings']):raise ValueError('Missing or extra shards')
        for i,o in enumerate(m['openings']):
            p=d/'games'/f'{i}.json';g=read(p);identity=audit_game(g);key=opening(g)
            if key in seen or identity in identities:raise ValueError('Overlapping canonical opening or game')
            seen.add(key);identities.add(identity)
            if sha(p)!=t['shardSHA256'][str(i)] or any(g[k]!=o[k] for k in ('geometry','first','seed')):raise ValueError('Shard provenance mismatch')
            if g['reason']=='ply cap' and len(g['moves'])!=m['config']['maxPlies']:raise ValueError('Incorrect cap')
            if len(g['moves'])>m['config']['maxPlies'] or any(x is not None for x in g['scores'][:4]):raise ValueError('Invalid supervision boundary')
            for score,visits in zip(g['scores'],g['policies']):
                if visits is not None and (score is None or o['teacher']!='mcts'):raise ValueError('Invalid policy supervision')
                if score is not None and o['teacher']=='mcts' and not visits:raise ValueError('Missing MCTS supervision')
            stats['games']+=1;stats['moves']+=len(g['moves']);stats['supervised']+=sum(s is not None for s in g['scores']);stats['visitRows']+=sum(p is not None for p in g['policies']);stats[g['reason']]+=1;splits[o['split']]+=1
        results[name]={**stats,'splits':dict(splits)}
    for name in ['eval-teacher','eval-native','scale-eval-teacher','scale-eval-native']:
        d=root/name; m=read(d/'manifest.json');stats=audit_tournament(d)
        if stats['games']!=2*len(m['openings']):raise ValueError('Incomplete evaluation')
        for i,o in enumerate(m['openings']):
            p=read(d/'pairs'/f'{i}.json');keys=[opening({**o,'moves':g['moves']}) for g in p['games']]
            if keys[0]!=keys[1] or keys[0] in seen:raise ValueError('Evaluation opening leakage or unpaired opening')
            seen.add(keys[0])
        results[name]=stats
    return {'status':'PASS','distinctCanonicalOpenings':len(seen),'campaigns':results}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('root');a=ap.parse_args();print(json.dumps(audit(a.root),indent=2))
