"""KM4-04B: physical shard ownership, durable rank-round message exchange."""
import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing, ExitStack
from pathlib import Path

VERSION=1
SOURCE=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

def require(ok, message):
    if not ok:
        raise ValueError(message)

def digest(file):
    h=hashlib.sha256()
    with open(file,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'))

def sync_dir(path):
    if os.name=='posix':
        fd=os.open(path,os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

def connect(file,readonly=False):
    uri=Path(file).resolve().as_uri()+('?mode=ro' if readonly else '?mode=rw')
    db=sqlite3.connect(uri,uri=True,timeout=30)
    db.execute('PRAGMA cache_size=-4096')
    db.execute('PRAGMA temp_store=FILE')
    if not readonly:
        db.execute('PRAGMA synchronous=FULL')
    return db

def owner(i,n):
    return i//2%n

def shard_path(root,s):
    return Path(root)/('shard-%02d.db'%s)

def bundle(root,r,s):
    return Path(root)/('round-%08d-source-%02d'%(r,s))

def manifest(root):
    cfg=json.loads((Path(root)/'campaign.json').read_text())
    require(cfg['version']==VERSION and cfg['source']==SOURCE,'incompatible campaign source')
    require(type(cfg['shards']) is int and 1<=cfg['shards']<=16,'invalid shard count')
    return cfg

def atomic_json(path,value):
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.manifest-')
    try:
        with os.fdopen(fd,'w') as f:
            f.write(canonical(value)+'\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp,path)
        sync_dir(path.parent)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def prepare(graph,root,shards,max_pages=262144,max_bundle_bytes=268435456):
    require(type(shards) is int and 1<=shards<=16,'invalid shard count')
    require(type(max_pages) is int and 32<=max_pages<=1073741823,'invalid page budget')
    require(type(max_bundle_bytes) is int and max_bundle_bytes>=1,'invalid bundle budget')
    root=Path(root)
    root.mkdir(parents=True,exist_ok=True)
    require(not Path(str(graph)+'-journal').exists() and not Path(str(graph)+'-wal').exists(),'graph must be quiescent')
    with closing(connect(graph,True)) as db:
        cursor,size,source=db.execute('SELECT cursor,size,digest FROM meta WHERE k=1').fetchone()
        require(cursor==size and size>0,'graph exploration must finish first')
        closed=not db.execute('SELECT 1 FROM edges e WHERE NOT EXISTS(SELECT 1 FROM states s WHERE s.part=(e.dst/2)%64 AND s.id=e.dst) LIMIT 1').fetchone()
    cfg=dict(version=VERSION,source=SOURCE,graph=digest(graph),graph_config=source,states=size,closed=closed,shards=shards,max_pages=max_pages,max_bundle_bytes=max_bundle_bytes)
    if (root/'campaign.json').exists():
        require(manifest(root)==cfg,'incompatible campaign')
    else:
        require(not list(root.iterdir()),'unrecognized nonempty campaign')
        atomic_json(root/'campaign.json',cfg)
    return cfg

def initialize(graph,root,s):
    cfg=manifest(root)
    n=cfg['shards']
    require(0<=s<n and digest(graph)==cfg['graph'],'shard or graph mismatch')
    target=shard_path(root,s)
    if target.exists():
        with closing(connect(target)) as db:
            require(db.execute('SELECT provenance FROM checkpoint').fetchone()==(canonical([cfg,s]),),'shard provenance mismatch')
        return
    fd,tmp=tempfile.mkstemp(dir=root,prefix='.shard-')
    os.close(fd)
    try:
        with closing(connect(tmp)) as db:
            db.execute('ATTACH DATABASE ? AS graph',(Path(graph).resolve().as_uri()+'?mode=ro',))
            require(db.execute('PRAGMA max_page_count='+str(cfg['max_pages'])).fetchone()[0]==cfg['max_pages'],'page limit')
            db.executescript("""
                CREATE TABLE checkpoint(provenance TEXT NOT NULL,round INTEGER NOT NULL CHECK(round>=0));
                CREATE TABLE labels(id INTEGER PRIMARY KEY,label INTEGER NOT NULL CHECK(label IN (0,1,2)),
                rank INTEGER NOT NULL CHECK(rank>=0),remaining INTEGER NOT NULL CHECK(remaining>=0),witness INTEGER);
                CREATE INDEX frontier ON labels(rank,label,id);
                CREATE TABLE reverse(child INTEGER NOT NULL,parent INTEGER NOT NULL,PRIMARY KEY(child,parent)) WITHOUT ROWID;
            """)
            with db:
                db.execute('INSERT INTO checkpoint VALUES(?,0)',(canonical([cfg,s]),))
                db.execute('INSERT INTO labels SELECT id,terminal,0,(SELECT count(*) FROM graph.edges e WHERE e.part=t.part AND e.src=t.id),NULL FROM graph.states t WHERE (id/2)%?=?',(n,s))
                db.execute('INSERT INTO reverse SELECT e.dst,e.src FROM graph.edges e JOIN labels l ON l.id=e.dst')
        with open(tmp,'rb') as f:
            os.fsync(f.fileno())
        os.replace(tmp,target)
        sync_dir(Path(root))
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def read_bundle(root,r,s):
    cfg=manifest(root)
    folder=bundle(root,r,s)
    m=json.loads((folder/'manifest.json').read_text())
    require(m['identity']==[cfg,r,s] and type(m['frontier']) is int and m['frontier']>=0,'bundle provenance mismatch')
    require(len(m['files'])==cfg['shards'],'incomplete bundle')
    require(m['frontier']<=cfg['states'],'invalid frontier count')
    total=0
    for d,entry in enumerate(m['files']):
        f=folder/('%02d.jsonl'%d)
        require(type(entry['count']) is int and entry['count']>=0 and f.stat().st_size==entry['bytes'] and digest(f)==entry['sha256'],'corrupt message batch')
        total+=entry['bytes']
    require(total<=cfg['max_bundle_bytes'],'bundle budget exceeded')
    require(m['frontier'] or not any(x['count'] for x in m['files']),'messages without frontier')
    return m

def emit(root,s,r):
    cfg=manifest(root)
    n=cfg['shards']
    require(0<=s<n and r>=0,'invalid emit coordinates')
    target=bundle(root,r,s)
    if target.exists():
        return read_bundle(root,r,s)
    with closing(connect(shard_path(root,s),True)) as db:
        prov,current=db.execute('SELECT * FROM checkpoint').fetchone()
        require(prov==canonical([cfg,s]) and current==r,'out-of-order emit')
        temp=Path(tempfile.mkdtemp(dir=root,prefix='.bundle-'))
        try:
            counts=[0]*n
            lengths=[0]*n
            hashes=[hashlib.sha256() for _ in range(n)]
            total=0
            with ExitStack() as stack:
                outputs=[stack.enter_context(open(temp/('%02d.jsonl'%d),'wb')) for d in range(n)]
                frontier=db.execute('SELECT count(*) FROM labels WHERE rank=? AND label<>0',(r,)).fetchone()[0]
                for child,parent,label in db.execute('SELECT l.id,e.parent,l.label FROM labels l JOIN reverse e ON l.id=e.child WHERE l.rank=? AND l.label<>0 ORDER BY l.id,e.parent',(r,)):
                    d=owner(parent,n)
                    data=(canonical([child,parent,label])+'\n').encode()
                    total+=len(data)
                    require(total<=cfg['max_bundle_bytes'],'bundle budget exceeded')
                    outputs[d].write(data)
                    hashes[d].update(data)
                    counts[d]+=1
                    lengths[d]+=len(data)
                for f in outputs:
                    f.flush()
                    os.fsync(f.fileno())
            m=dict(identity=[cfg,r,s],frontier=frontier,files=[dict(count=counts[d],bytes=lengths[d],sha256=hashes[d].hexdigest()) for d in range(n)])
            atomic_json(temp/'manifest.json',m)
            os.replace(temp,target)
            sync_dir(Path(root))
            return m
        finally:
            if temp.exists():
                shutil.rmtree(temp)

def apply(root,s,r,fault=None):
    cfg=manifest(root)
    n=cfg['shards']
    require(0<=s<n and r>=0,'invalid apply coordinates')
    # All source bundles, including empty ones, must exist and validate.
    batches=[read_bundle(root,r,k) for k in range(n)]
    with closing(connect(shard_path(root,s))) as db:
        require(db.execute('PRAGMA max_page_count='+str(cfg['max_pages'])).fetchone()[0]==cfg['max_pages'],'page limit')
        db.execute('BEGIN IMMEDIATE')
        prov,current=db.execute('SELECT * FROM checkpoint').fetchone()
        require(prov==canonical([cfg,s]),'shard provenance mismatch')
        if current==r+1:
            db.rollback()
            return
        require(current==r,'out-of-order apply')
        for k,m in enumerate(batches):
            entry=m['files'][s]
            prev=None
            count=0
            h=hashlib.sha256()
            with open(bundle(root,r,k)/('%02d.jsonl'%s),'rb') as f:
                # A line is an exact triple of bounded packed integer IDs.
                while data:=f.readline(128):
                    require(data.endswith(b'\n'),'invalid message length')
                    h.update(data)
                    msg=json.loads(data)
                    require(isinstance(msg,list) and len(msg)==3 and all(type(x) is int for x in msg),'invalid message')
                    child,parent,label=msg
                    require(0<=child<897297697296000 and 0<=parent<897297697296000 and owner(child,n)==k and owner(parent,n)==s and label in (1,2),'message ownership')
                    key=(child,parent)
                    require(prev is None or prev<key,'duplicate or unordered notification')
                    prev=key
                    count+=1
                    row=db.execute('SELECT label,remaining FROM labels WHERE id=?',(parent,)).fetchone()
                    require(row is not None,'unknown message target')
                    if row[0]==0:
                        if label==2:
                            db.execute('UPDATE labels SET label=1,rank=?,witness=? WHERE id=?',(r+1,child,parent))
                        else:
                            remaining=row[1]-1
                            require(remaining>=0,'universal obligation underflow')
                            db.execute('UPDATE labels SET label=?,rank=?,remaining=? WHERE id=?',(2 if remaining==0 else 0,r+1,remaining,parent))
                    if fault:
                        fault('after-message')
            require(count==entry['count'] and h.hexdigest()==entry['sha256'],'message count or digest mismatch')
        db.execute('UPDATE checkpoint SET round=?',(r+1,))
        if fault:
            fault('before-commit')
        db.commit()
        if fault:
            fault('after-commit')

def status(root):
    cfg=manifest(root)
    rounds=[]
    frontiers=[]
    counts=dict(win=0,loss=0,unknown=0,draw=0)
    for s in range(cfg['shards']):
        with closing(connect(shard_path(root,s))) as db:
            prov,r=db.execute('SELECT * FROM checkpoint').fetchone()
            require(prov==canonical([cfg,s]),'shard provenance mismatch')
            rounds.append(r)
            frontiers.append(db.execute('SELECT count(*) FROM labels WHERE label<>0 AND rank=?',(r,)).fetchone()[0])
            for label,count in db.execute('SELECT label,count(*) FROM labels GROUP BY label'):
                counts[('unknown','win','loss')[label]]+=count
    require(sum(counts.values())==cfg['states'] and max(rounds)-min(rounds)<=1,'invalid global checkpoint')
    r=min(rounds)
    done=False
    if len(set(rounds))==1 and all(bundle(root,r,s).exists() for s in range(cfg['shards'])):
        published=[read_bundle(root,r,s)['frontier'] for s in range(cfg['shards'])]
        require(published==frontiers,'published frontier disagrees with shard state')
        done=not any(frontiers)
    if done and cfg['closed']:
        counts['draw'],counts['unknown']=counts['unknown'],0
    return dict(round=r,rounds=rounds,done=done,closed=cfg['closed'],counts=counts)

def run(graph,root,shards,max_rounds=1000,workers=None,max_pages=262144,max_bundle_bytes=268435456):
    require(type(max_rounds) is int and max_rounds>=0,'invalid round budget')
    workers=shards if workers is None else workers
    require(type(workers) is int and 1<=workers<=shards,'invalid worker count')
    cfg=prepare(graph,root,shards,max_pages,max_bundle_bytes)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for f in [pool.submit(initialize,graph,root,s) for s in range(shards)]:
            f.result()
        for _ in range(max_rounds):
            st=status(root)
            if st['done']:
                return st
            r=st['round']
            for f in [pool.submit(emit,root,s,r) for s in range(shards)]:
                f.result()
            if status(root)['done']:
                return status(root)
            for f in [pool.submit(apply,root,s,r) for s in range(shards)]:
                f.result()
    return status(root)

def main():
    # Individual operations permit manual file transfer between isolated workers.
    if len(sys.argv)>1 and sys.argv[1] in ('prepare','init','emit','apply','status'):
        op=sys.argv[1]
        a=sys.argv[2:]
        if op=='prepare' and len(a)==3:
            print(canonical(prepare(a[0],a[1],int(a[2]))))
        elif op=='init' and len(a)==3:
            initialize(a[0],a[1],int(a[2]))
        elif op=='emit' and len(a)==3:
            print(canonical(emit(a[0],int(a[1]),int(a[2]))))
        elif op=='apply' and len(a)==3:
            apply(a[0],int(a[1]),int(a[2]))
        elif op=='status' and len(a)==1:
            print(canonical(status(a[0])))
        else:
            raise ValueError('invalid worker command')
        return
    parser=argparse.ArgumentParser()
    parser.add_argument('graph')
    parser.add_argument('root')
    parser.add_argument('--shards',type=int,default=4)
    parser.add_argument('--workers',type=int)
    parser.add_argument('--rounds',type=int,default=1000)
    parser.add_argument('--max-pages',type=int,default=262144)
    parser.add_argument('--max-bundle-bytes',type=int,default=268435456)
    args=parser.parse_args()
    result=run(args.graph,args.root,args.shards,args.rounds,args.workers,args.max_pages,args.max_bundle_bytes)
    if result['done']:
        from audit_sharded40 import audit
        verified=audit(args.graph,args.root)
        require(all(verified[k]==v for k,v in result.items()),'independent audit mismatch')
        result=verified
    print(canonical(result))

if __name__=='__main__':
    main()
