"""Independent finite-horizon scoring certificate replay.
Never converts a finite-horizon refutation into a live W=false claim.
"""
import json
import sys
from pathlib import Path
from functools import lru_cache
from audit_tablebase29 import key, moves, step, need, parse
from audit_proof_number40 import integer
from audit_terminal_bounds40 import census
from game_records import board, goal, initial, receivers

RULE = 'finite horizon; no repetition; fixed owner must score by horizon'
LIMIT = 6000000
MAX_DEPTH = 20

def mobility():
    c = census()
    need(c['placements'] == 367290 and c['minimum'] == 7, 'mobility theorem not reproduced')
    return c['placements']

def leaf(s, d, p):
    b, balls, t, _ = s
    for i in (0, 1):
        if goal(i, balls[i]):
            return i == p
    turns = (d + int(t == p)) // 2
    distance = min(1 + (abs(x//7 - (7 if p == 0 else 0))+1)//2
                   + int(x == balls[p]) for x in b[p])
    if distance > turns:
        return False
    if t == p and d <= 2:
        return any(goal(p, x) for x in receivers(s))
    return None

def audit(c):
    need(c['version'] == 1 and c['method'] == 'bounded-adversarial-scoring'
         and c['rule'] == RULE, 'wrong proof semantics')
    s = board(c['state'])
    p = integer(c['owner'], 0, 1)
    d = integer(c['depth'], 0, MAX_DEPTH)
    budget = integer(c['budget'], 1, LIMIT)
    visited = integer(c['visited'], 1, budget)
    integer(c['hits'], 0, visited)
    integer(c['leaves'], 0, visited)
    integer(c['cacheEntries'], 0, visited)
    cutoffs = integer(c['cutoffs'], 0, visited)
    v = c['value']
    need(v is None or type(v) is bool, 'invalid truth value')
    entries = c['entries']
    need(isinstance(entries, list) and len(entries) <= visited, 'invalid certificate size')
    if v is None:
        need(not entries and visited == budget and cutoffs > 0, 'invalid unknown')
        return dict(value=None, branches=0, edges=0, leaves=0)
    index = {}
    for e in entries:
        need(type(e['key']) is str, 'invalid key')
        q = parse(e['key'])
        k = (q, integer(e['remaining'], 1, d))
        need(k not in index, 'duplicate context')
        index[k] = e['move']
    seen = set()
    edges = leaves = 0
    def visit(q, remaining):
        nonlocal edges, leaves
        z = leaf(q, remaining, p)
        if z is not None:
            need(z is v, 'incorrect leaf')
            leaves += 1
            return
        k = q, remaining
        if k in seen:
            return
        need(k in index, 'missing branch')
        seen.add(k)
        witness = index[k]
        legal = moves(q)
        need(bool(legal), 'mobility violation')
        existential = (q[2] == p) == v
        if existential:
            need(isinstance(witness, dict), 'missing existential witness')
            # step checks full legality, including pass routes if provided.
            actions = [witness]
        else:
            need(witness is None, 'incomplete universal branch')
            actions = legal
        for a in actions:
            edges += 1
            visit(step(q, a), remaining-1)
    visit(s, d)
    need(len(seen) == len(index), 'unused certificate contexts')
    return dict(value=v, branches=len(seen), edges=edges, leaves=leaves)

def oracle(s, d, p):
    """No row bound or one-turn shortcut. Independent exhaustive shallow minimax."""
    @lru_cache(None)
    def visit(q, remaining):
        for i in (0, 1):
            if goal(i, q[1][i]):
                return i == p
        if not remaining:
            return False
        legal = moves(q)
        need(bool(legal), 'mobility violation')
        values = (visit(step(q, m), remaining-1) for m in legal)
        return any(values) if q[2] == p else all(values)
    return visit(s, d)

def campaign(file):
    rows = json.loads(Path(file).read_text())
    seen = set()
    checked = shallow = 0
    summaries = []
    shallow_expected = {}
    for g in ('queen','straight'):
        fixtures = [initial(g,0),
            board(dict(blocks=[[1,2,3,4,52],[43,50,51,53,54]],balls=[3,50],turn=0,geometry=g)),
            board(dict(blocks=[[1,2,3,4,52],[24,50,51,53,54]],balls=[3,50],turn=1,geometry=g)),
            board(dict(blocks=[[1,2,3,4,52],[43,50,51,53,54]],balls=[52,50],turn=1,geometry=g))]
        for i,q in enumerate(fixtures):
            for p in (0,1):
                for h in (0,1,2):
                    shallow_expected[(f'shallow-{g}-{i}',p,h)] = q
    for row in rows:
        c = row['proof']
        s = board(c['state'])
        k = row['id'], c['owner'], c['depth']
        need(k not in seen, 'duplicate campaign query')
        seen.add(k)
        result = audit(c)
        checked += int(c['value'] is not None)
        if row['id'].startswith('opening-'):
            need(s == initial(row['id'].split('-')[1], 0) and c['owner'] == 0,
                 'incorrect opening query')
            if c['depth'] <= 15:
                need(c['value'] is False, 'opening refutation not reproduced')
            summaries.append(dict(id=row['id'], depth=c['depth'], visited=c['visited'], **result))
        else:
            need(k in shallow_expected and s == shallow_expected[k], 'wrong shallow query')
            need(c['depth'] <= 2 and c['value'] is oracle(s,c['depth'],c['owner']),
                 'independent shallow oracle disagreement')
            shallow += 1
    expected = {(f'opening-{g}',0,h) for g in ('queen','straight') for h in (9,11,13,15,17)}
    need({k for k in seen if k[0].startswith('opening-')} == expected, 'opening campaign missing')
    need(shallow == 48 and len(rows) == 58, 'shallow campaign cardinality')
    need(seen == expected | set(shallow_expected), 'incorrect campaign identities')
    sample = next(row['proof'] for row in rows if row['id']=='opening-queen' and row['proof']['depth']==9)
    return dict(queries=len(rows), certified=checked, shallow=shallow, opening=summaries, structuralTamperingRejected=structural_tampering(sample))

def structural_tampering(sample):
    import copy
    root = sample['entries'][0]
    need(root['key']==key(board(sample['state'])) and root['remaining']==sample['depth'] and root['move'] is None, 'expected universal root')
    tests = []
    c=copy.deepcopy(sample);c['entries'].pop(0);tests.append(c)
    c=copy.deepcopy(sample);c['entries'][0]['move']=moves(board(c['state']))[0];tests.append(c)
    c=copy.deepcopy(sample);c['entries'].append(copy.deepcopy(root));tests.append(c)
    c=copy.deepcopy(sample);c['entries'][0]['remaining']-=1;tests.append(c)
    c=copy.deepcopy(sample);next(e for e in c['entries'] if e['move'] is not None)['move']={'kind':'block','from':0,'to':0};tests.append(c)
    c=copy.deepcopy(sample);c['value']=True;tests.append(c)
    for c in tests:
        try: audit(c)
        except (ValueError, KeyError, TypeError): continue
        raise AssertionError('tampered structure accepted')
    return len(tests)

def adversarial():
    import copy
    # Deliberately small refutation with a nontrivial universal root.
    s = initial('queen', 0)
    # Use a position with an immediate goal witness; malformed result,
    # missing branches and illegal witnesses are independently rejected.
    state = dict(blocks=[[1,2,3,4,52],[43,50,51,53,54]],balls=[3,50],turn=0,geometry='straight')
    base = dict(version=1,method='bounded-adversarial-scoring',rule=RULE,state=state,
                owner=0,depth=1,budget=1,visited=1,hits=0,leaves=1,cutoffs=0,cacheEntries=0,
                value=True,entries=[])
    # Straight pass 3 -> 52 is unobstructed.
    need(audit(base)['value'] is True, 'positive leaf fixture')
    bad = []
    for field,value in [('value',False),('owner',1),('depth',0),('rule','live'),('value',1)]:
        c=copy.deepcopy(base);c[field]=value;bad.append(c)
    c=copy.deepcopy(base);c['value']=None;bad.append(c)
    c=copy.deepcopy(base);c['entries']=[dict(key=key(board(state)),remaining=1,move=None)];bad.append(c)
    for c in bad:
        try: audit(c)
        except (ValueError, KeyError, TypeError): continue
        raise AssertionError('tampered certificate accepted')
    return len(bad)

if __name__ == '__main__':
    placements = mobility()
    result = campaign(sys.argv[1])
    print(json.dumps(dict(mobilityPlacements=placements,tamperingRejected=adversarial(),**result),sort_keys=True))
