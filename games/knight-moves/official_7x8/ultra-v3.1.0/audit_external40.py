"""Independent disk-streaming replay of KM4-03. No JS or producer graph API."""
import hashlib
import json
import sqlite3
import sys
from math import comb
from pathlib import Path
from game_records import board, goal, line, step

N = 448648848648000
B = comb(51, 5)
OFFSETS = ((1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1))

def require(ok, message):
    if not ok:
        raise ValueError(message)

def rank(xs):
    return sum(comb(x,i) for i,x in enumerate(xs,1))

def unrank(r,n):
    out = []
    for k in range(5,0,-1):
        x = n-1
        while comb(x,k)>r:
            x-=1
        out.append(x)
        r-=comb(x,k)
        n=x
    return tuple(reversed(out))

def decode(i):
    require(type(i) is int and 0<=i<2*N,'ID range')
    geometry = 'straight' if i>=N else 'queen'
    r,p=divmod(i%N,2)
    r,bi=divmod(r,5)
    r,wi=divmod(r,5)
    a,b=divmod(r,B)
    w=unrank(a,56)
    available=[x for x in range(56) if x not in w]
    b=tuple(available[x] for x in unrank(b,51))
    return board(dict(blocks=[list(w),list(b)],balls=[w[wi],b[bi]],turn=p,geometry=geometry))

def encode(s):
    (w,b),balls,p,g=s
    available=[x for x in range(56) if x not in w]
    return (rank(w)*B+rank([available.index(x) for x in b]))*50+10*w.index(balls[0])+2*b.index(balls[1])+p+(N if g=='straight' else 0)

def canonical(s):
    blocks,balls,p,g=s
    if p:
        f=lambda x: 7*(7-x//7)+x%7
        blocks=tuple(tuple(sorted(map(f,b))) for b in reversed(blocks))
        balls=tuple(map(f,reversed(balls)))
    f=lambda x: 7*(x//7)+6-x%7
    a=(blocks,balls,0,g)
    b=(tuple(tuple(sorted(map(f,z))) for z in blocks),tuple(map(f,balls)),0,g)
    def key(z):
        return ':'.join(','.join(map(str,v)) for v in (z[1],*z[0]))
    return min((a,b),key=key)

def children(s):
    blocks,balls,p,g=s
    for owner in (0,1):
        if goal(owner,balls[owner]):
            return (1 if owner==p else 2),[]
    queue=[balls[p]]
    seen=set(queue)
    moves=[]
    for a in queue:
        if goal(p,a):
            continue
        for b in blocks[p]:
            if b not in seen and line(s,a,b):
                seen.add(b)
                queue.append(b)
                moves.append(dict(kind='pass',**{'from':balls[p],'to':b}))
    occ=set(blocks[0]+blocks[1])
    for a in blocks[p]:
        if a==balls[p]:
            continue
        for dx,dy in OFFSETS:
            x,y=a%7+dx,a//7+dy
            if 0<=x<7 and 0<=y<8 and y*7+x not in occ:
                moves.append(dict(kind='block',**{'from':a,'to':y*7+x}))
    return (0 if moves else 2),list(dict.fromkeys(encode(canonical(step(s,m))) for m in moves))

def audit(file):
    db=sqlite3.connect(Path(file).resolve().as_uri()+'?mode=ro',uri=True)
    try:
        db.execute('BEGIN')
        require(db.execute('PRAGMA integrity_check').fetchall()==[('ok',)],'physical corruption')
        require(not db.execute('PRAGMA foreign_key_check').fetchone(),'foreign key corruption')
        raw,digest,cursor,size=db.execute('SELECT config,digest,cursor,size FROM meta WHERE k=1').fetchone()
        require(hashlib.sha256(raw.encode()).hexdigest()==digest,'config digest')
        cfg=json.loads(raw)
        files=['engine.js','quotient40.js','packed40.js','external40.js']
        hashes=[[f,hashlib.sha256(Path(__file__).with_name(f).read_bytes()).hexdigest()] for f in files]
        source=hashlib.sha256(json.dumps(hashes,separators=(',',':')).encode()).hexdigest()
        require(cfg['version']==1 and cfg['source']==source,'source provenance')
        roots=cfg['roots']
        require(0<=cursor<=size<=cfg['limit'] and 0<len(roots)<=size and len(set(roots))==len(roots),'checkpoint bounds')
        require(db.execute('SELECT count(*),min(seq),max(seq) FROM states').fetchone()==(size,0,size-1),'state sequence')
        def lookup(i):
            return db.execute('SELECT seq,depth FROM states WHERE part=? AND id=?',(i//2%64,i)).fetchone()
        for seq,i in enumerate(roots):
            require(lookup(i)==(seq,0) and encode(canonical(decode(i)))==i,'root sequence')
        expected=len(roots)
        edges=0
        for seq in range(cursor):
            i,d,t=db.execute('SELECT id,depth,terminal FROM states WHERE seq=?',(seq,)).fetchone()
            require(seq<expected and d<=cfg['depth'],'unreachable expanded state')
            s=decode(i)
            require(encode(canonical(s))==i,'noncanonical state')
            terminal,ids=children(s)
            require(t==terminal,'terminal mismatch')
            actual=[x[0] for x in db.execute('SELECT dst FROM edges WHERE part=? AND src=? ORDER BY dst',(i//2%64,i))]
            require(actual==sorted(ids),'successor mismatch')
            edges+=len(ids)
            for dst in ids:
                found=lookup(dst)
                if found is not None and found[0]<expected:
                    continue
                if d<cfg['depth'] and expected<cfg['limit']:
                    require(found==(expected,d+1),'BFS discovery mismatch')
                    expected+=1
                else:
                    require(found is None,'unexpected future discovery')
        require(expected==size,'unjustified discovered states')
        require(db.execute('SELECT count(*) FROM states WHERE seq>=? AND terminal IS NOT NULL',(cursor,)).fetchone()[0]==0,'pending terminal')
        require(db.execute('SELECT count(*) FROM edges').fetchone()[0]==edges,'unexpected edges')
        missing=db.execute('SELECT count(*) FROM edges e WHERE NOT EXISTS (SELECT 1 FROM states s WHERE s.part=(e.dst/2)%64 AND s.id=e.dst)').fetchone()[0]
        return dict(states=size,explored=cursor,edges=edges,missing=missing,pending=size-cursor,closed=cursor==size and missing==0)
    finally:
        db.close()

if __name__=='__main__':
    for f in sys.argv[1:]:
        print(f,json.dumps(audit(f),sort_keys=True))
