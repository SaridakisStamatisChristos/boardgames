"""Independent, deterministic game-record validation for training data.

All coordinates are canonical 0..55 indices. Only exact queen or orthogonal
passes are legal; opposing blocks obstruct the interior. No model is trusted
until its source games have been replayed and adjudicated.
"""
from collections import Counter
import math


def coord(x):
    return type(x) is int and 0 <= x < 56


def board(s):
    b, balls, t, g = s['blocks'], s['balls'], s['turn'], s['geometry']
    if (type(t) is not int or t not in (0, 1) or g not in ('queen', 'straight')
            or len(b) != 2 or len(balls) != 2 or any(len(side) != 5 for side in b)
            or not all(coord(x) for side in b for x in side)
            or len(set(b[0] + b[1])) != 10 or not all(coord(x) for x in balls)
            or any(balls[p] not in b[p] for p in (0, 1))
            or goal(0, balls[0]) and goal(1, balls[1])):
        raise ValueError('Invalid board')
    return tuple(tuple(sorted(side)) for side in b), tuple(balls), t, g


def goal(p, x):
    return x // 7 == (7 if p == 0 else 0)


def initial(g, t):
    return board(dict(blocks=[[1, 2, 3, 4, 5], [50, 51, 52, 53, 54]],
                      balls=[3, 52], turn=t, geometry=g))


def line(s, a, b):
    blocks, _, p, g = s
    if a == b or a not in blocks[p] or b not in blocks[p]:
        return False
    dx, dy = b % 7 - a % 7, b // 7 - a // 7
    if dx and dy and (g == 'straight' or abs(dx) != abs(dy)):
        return False
    step = (dx > 0) - (dx < 0) + 7 * ((dy > 0) - (dy < 0))
    return all(a + i * step not in blocks[1-p] for i in range(1, max(abs(dx), abs(dy))))


def receivers(s):
    blocks, balls, p, _ = s
    seen = {balls[p]}
    queue = [balls[p]]
    for a in queue:
        if goal(p, a):
            continue
        for b in blocks[p]:
            if b not in seen and line(s, a, b):
                seen.add(b)
                queue.append(b)
    return seen - {balls[p]}


def knight(a, b):
    return abs(a % 7 - b % 7) * abs(a // 7 - b // 7) == 2


def step(s, m):
    blocks, balls, p, g = s
    a, b, kind = m['from'], m['to'], m['kind']
    if not coord(a) or not coord(b):
        raise ValueError('Invalid move coordinates')
    if kind == 'block':
        if a not in blocks[p] or a == balls[p] or b in blocks[0]+blocks[1] or not knight(a, b):
            raise ValueError('Illegal knight move')
        bb = list(blocks)
        bb[p] = tuple(sorted(b if x == a else x for x in blocks[p]))
        return tuple(bb), balls, 1-p, g
    if kind != 'pass' or a != balls[p]:
        raise ValueError('Illegal pass')
    if 'path' in m:
        path = m['path']
        if (not isinstance(path, list) or not 2 <= len(path) <= 5 or not all(coord(x) for x in path)
                or path[0] != a or path[-1] != b or len(set(path)) != len(path)
                or any(goal(p, x) or not line(s, x, y) for x, y in zip(path, path[1:]))):
            raise ValueError('Illegal pass route')
    elif b not in receivers(s):
        raise ValueError('Illegal pass endpoint')
    bs = list(balls)
    bs[p] = b
    return blocks, tuple(bs), 1-p, g


def outcome(s, counts):
    blocks, balls, p, _ = s
    for owner in (0, 1):
        if goal(owner, balls[owner]):
            return owner, 'goal'
    occ = set(blocks[0] + blocks[1])
    if not receivers(s) and not any(knight(a, b) for a in blocks[p] if a != balls[p] for b in range(56) if b not in occ):
        return 1-p, 'no legal moves'
    if counts[s] >= 3:
        return None, 'threefold repetition'
    return None, 'ply cap'


def audit_game(g):
    positions, moves = g['positions'], g['moves']
    if not isinstance(positions, list) or not isinstance(moves, list) or len(positions) != len(moves)+1 or len(moves) > 10000:
        raise ValueError('Invalid game record')
    if g['winner'] is not None and (type(g['winner']) is not int or g['winner'] not in (0, 1)):
        raise ValueError('Invalid winner')
    if g['reason'] not in ('goal', 'no legal moves', 'threefold repetition', 'ply cap'):
        raise ValueError('Invalid result reason')
    for label in ('scores', 'policies'):
        if g.get(label) is not None and (not isinstance(g[label], list) or len(g[label]) != len(moves)):
            raise ValueError('Mismatched '+label+' labels')
    if g.get('scores') is not None:
        for score in g['scores']:
            if score is not None and (type(score) not in (int, float) or not -100000 <= score <= 100000 or not math.isfinite(score)):
                raise ValueError('Invalid teacher score')
    s = initial(g['geometry'], g['first'])
    counts = Counter({s: 1})
    identity = []
    for i, m in enumerate(moves):
        if outcome(s, counts)[1] != 'ply cap' or board(positions[i]) != s:
            raise ValueError('Game continues after adjudication or position mismatch')
        if g.get('policies') is not None and g['policies'][i] is not None:
            visits = g['policies'][i]
            if not isinstance(visits, list):
                raise ValueError('Invalid policy visits')
            seen = set()
            for z in visits:
                move = z['move']
                if type(z['n']) is not int or not 0 <= z['n'] <= 50000:
                    raise ValueError('Invalid policy visit count')
                step(s, move)
                k = (move['kind'], move['from'], move['to'])
                if k in seen:
                    raise ValueError('Duplicate policy move')
                seen.add(k)
        s = step(s, m)
        counts[s] += 1
        identity.append((m['kind'], m['from'], m['to']))
    if board(positions[-1]) != s or outcome(s, counts) != (g['winner'], g['reason']):
        raise ValueError('Final board or outcome mismatch')
    # Both reflections and 180-degree rotation + color swap preserve rules and labels.
    # The trainer augments reflected boards, so equivalent trajectories must not cross splits.
    mirror = lambda x: x - x % 7 + 6 - x % 7
    transforms = ((0, lambda x: x), (0, mirror), (1, lambda x: 55-x), (1, lambda x: mirror(55-x)))
    return min((g['geometry'], g['first'] ^ swap, tuple((kind, f(a), f(b)) for kind, a, b in identity))
               for swap, f in transforms)


def audit_games(games):
    if not isinstance(games, list) or not games:
        raise ValueError('Expected nonempty games array')
    unique = {}
    for game in games:
        identity = audit_game(game)
        unique.setdefault(identity, game)
    return unique
