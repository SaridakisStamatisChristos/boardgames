"""Independent rules replay of tournament records (not a proof of search provenance)."""
from collections import Counter
from pathlib import Path
import json, sys
from game_records import initial, step, outcome

def audit(root):
    root = Path(root)
    manifest = json.loads((root / 'manifest.json').read_text())
    games = moves = decisions = 0
    for p in sorted((root / 'pairs').glob('*.json')):
        pair = json.loads(p.read_text())
        opening = pair['opening']
        for g in pair['games']:
            s = initial(opening['geometry'], opening['first'])
            counts = Counter({s: 1})
            for i, move in enumerate(g['moves']):
                if outcome(s, counts)[1] != 'ply cap' or i >= manifest['config']['maxPlies']:
                    raise ValueError(f'{p.name}: move after terminal state')
                s = step(s, move)
                counts[s] += 1
                moves += 1
                decisions += g['metrics'][i] is not None
            w, reason = outcome(s, counts)
            if (w, reason) != (g['winner'], g['reason']) or (reason == 'ply cap' and len(g['moves']) != manifest['config']['maxPlies']):
                raise ValueError(f'{p.name}: incorrect adjudication')
            games += 1
    return {'games': games, 'moves': moves, 'search_decisions': decisions, 'status': 'PASS'}

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python audit_tournament27.py DIR')
    print(json.dumps(audit(sys.argv[1]), indent=2))
