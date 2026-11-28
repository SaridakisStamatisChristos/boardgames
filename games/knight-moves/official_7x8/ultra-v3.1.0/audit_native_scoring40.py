"""KM4-17: independent native rule differential and opening proof composition."""
import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path

from audit_bounded_scoring40 import audit, mobility, oracle, RULE
from audit_tablebase29 import key, moves, step, need
from game_records import board, initial

def mirror(q):
    b, balls, p, g = q
    def f(x): return x//7*7+6-x%7
    return tuple(tuple(sorted(map(f, side))) for side in b), tuple(map(f, balls)), p, g

def orbit(q):
    return min(q, mirror(q))

def mid(m):
    return m['kind'], m['from'], m['to']

def line(q, owner, depth):
    b, balls, p, g = q
    return ' '.join(map(str, (int(g=='straight'), p, owner, depth,
                              sum(1<<x for x in b[0]),sum(1<<x for x in b[1]),*balls)))

def differential(binary):
    rng = random.Random(1704)
    fixtures = []
    for g in ('queen','straight'):
        q = initial(g,0)
        for i in range(128):
            legal = moves(q)
            if not legal: q = initial(g,i%2)
            else: q = step(q,rng.choice(legal))
            fixtures.append(q)
        for i in range(128):
            squares = rng.sample(range(56),10)
            sides = [squares[:5],squares[5:]]
            balls = [rng.choice(side) for side in sides]
            if balls[0]//7==7 and balls[1]//7==0:
                balls[0]=next(x for x in sides[0] if x//7!=7) if any(x//7!=7 for x in sides[0]) else balls[0]
                if balls[0]//7==7: continue
            fixtures.append(board(dict(blocks=sides,balls=balls,turn=i%2,geometry=g)))
        # Explicit terminal and immediate goal pass cases.
        for balls in ([3,50],[52,50]):
            fixtures.append(board(dict(blocks=[[1,2,3,4,52],[43,50,51,53,54]],balls=balls,turn=0,geometry=g)))
    cases = [(q,p,d) for q in fixtures for p in (0,1) for d in (0,1,2)]
    cases += [(mirror(q),p,d) for q in fixtures[:16] for p in (0,1) for d in (2,3)]
    run = subprocess.run([binary,'--rules'],input='\n'.join(line(*x) for x in cases)+'\n',
                         text=True,capture_output=True,check=True)
    records = [json.loads(s) for s in run.stdout.splitlines()]
    need(len(records)==len(cases),'missing rule outputs')
    edges = 0
    for (q,p,d), result in zip(cases,records):
        expected = {mid(m):step(q,m) for m in moves(q)}
        actual = {mid(x['move']):board(x['state']) for x in result['moves']}
        need(len(actual)==len(result['moves']) and actual==expected,'native rule/transition disagreement')
        need(result['value']==int(oracle(q,d,p)),'native shallow minimax disagreement')
        edges += len(actual)
    malformed = ['-1 0 0 0 62 34902897112121344 3 52',
                 '0 0 0 0 62 62 3 3','0 0 0 0 62 0 3 52',
                 '0 2 0 0 62 34902897112121344 3 52','0 0 2 0 62 34902897112121344 3 52',
                 '0 0 0 5 62 34902897112121344 3 52','0 0 0 0 62 34902897112121344 56 52',
                 '0 0 0 0 62 34902897112121344 3 52 trailing']
    for bad in malformed:
        run = subprocess.run([binary,'--rules'],input=bad+'\n',text=True,capture_output=True)
        need(run.returncode==2 and not run.stdout,'invalid state accepted or sanitizer failure')
    for args in (['0','9','0','1'],['0','9','1','2'],['0','9x','1','1'],['2','9','1','1'],['0','22','1','1'],['0','9','60000001','1']):
        run = subprocess.run([binary,*args],text=True,capture_output=True)
        need(run.returncode==2,'invalid CLI accepted or sanitizer failure')
    print(json.dumps(dict(differentialCases=len(cases),checkedEdges=edges,invalidRejected=len(malformed)+6)),flush=True)

def compose(directory, geometry, horizon):
    files=sorted(Path(directory).glob('*.json'))
    root=initial(geometry,0)
    legal=moves(root)
    need(mirror(root)==root and len(legal)==18,'opening invariant')
    expected={orbit(step(root,m)) for m in legal}
    need(len(expected)==9 and len(files)==9,'orbit cardinality')
    seen=set()
    rows=[]
    for f in files:
        raw=f.read_bytes()
        c=json.loads(raw)
        q=board(c['state'])
        need(c['depth']==horizon-1 and c['owner']==0 and q[2]==1 and q[3]==geometry,'wrong subquery')
        need(c['rule']==RULE and c['budget']==6000000,'wrong rule or budget')
        need(q in {step(root,m) for m in legal},'not an opening successor')
        k=orbit(q)
        need(k in expected and k not in seen,'duplicate or invalid orbit')
        seen.add(k)
        a=audit(c)
        record=dict(file=f.name,orbit=key(k),sha256=hashlib.sha256(raw).hexdigest(),
                    visited=c['visited'],**a)
        rows.append(record)
        print(json.dumps(record),flush=True)
        del c, raw
    need(seen==expected,'incomplete root coverage')
    count=sum(x['value'] is False for x in rows)
    # A true successor refutes the proposed negative root; unknown is not false.
    value=True if any(x['value'] is True for x in rows) else False if count==9 else None
    if horizon==17:
        need(value is False,'17-ply refutation regression')
    print(json.dumps(dict(geometry=geometry,horizon=horizon,firstMoves=18,orbits=9,
                          refutedOrbits=count,value=value,branches=sum(x['branches'] for x in rows),
                          edges=sum(x['edges'] for x in rows),visits=sum(x['visited'] for x in rows),
                          mobilityPlacements=367290)),flush=True)

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='differential':
        differential(sys.argv[2])
    elif len(sys.argv)==5 and sys.argv[1]=='compose':
        g,h=sys.argv[3],int(sys.argv[4])
        need(g in ('queen','straight') and h in (17,19),'invalid campaign')
        need(mobility()==367290,'mobility census')
        compose(sys.argv[2],g,h)
    else:
        raise SystemExit('Usage: differential BINARY | compose DIR GEOMETRY HORIZON')
