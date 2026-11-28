"""Independent terminal/fixed-point and complete message transcript audit."""
import hashlib
import json
import sqlite3
import sys
from contextlib import ExitStack, closing
from pathlib import Path
from audit_external40 import audit as graph_audit, require

def sha(file):
    h=hashlib.sha256()
    with open(file,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()

def ro(file):
    return sqlite3.connect(Path(file).resolve().as_uri()+'?mode=ro',uri=True)

def canon(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'))

def audit(graph,root):
    root=Path(root)
    cfg=json.loads((root/'campaign.json').read_text())
    n=cfg['shards']
    g=graph_audit(graph)
    require(cfg['version']==1 and cfg['source']==sha(Path(__file__).with_name('sharded40.py')) and cfg['graph']==sha(graph),'campaign provenance')
    require(1<=n<=16 and cfg['states']==g['states'] and cfg['closed']==g['closed'] and g['pending']==0,'graph contract')
    with ExitStack() as stack:
        db=stack.enter_context(closing(ro(graph)))
        require(db.execute('SELECT digest FROM meta').fetchone()==(cfg['graph_config'],),'graph config mismatch')
        shards=[stack.enter_context(closing(ro(root/('shard-%02d.db'%s)))) for s in range(n)]
        rounds=[]
        total=0
        for s,z in enumerate(shards):
            require(z.execute('PRAGMA integrity_check').fetchall()==[('ok',)],'shard corruption')
            prov,r=z.execute('SELECT * FROM checkpoint').fetchone()
            require(prov==canon([cfg,s]) and r>=0,'shard provenance')
            rounds.append(r)
            total+=z.execute('SELECT count(*) FROM labels').fetchone()[0]
            require(not z.execute('SELECT 1 FROM labels WHERE (id/2)%?<>? LIMIT 1',(n,s)).fetchone(),'foreign owned state')
        require(total==g['states'] and len(set(rounds))==1,'incomplete global barrier')
        end=rounds[0]
        require(end<=g['states']+1,'invalid terminal round')
        def label(i):
            return shards[i//2%n].execute('SELECT label,rank,remaining,witness FROM labels WHERE id=?',(i,)).fetchone()
        counts=dict(win=0,loss=0,draw=0,unknown=0)
        max_rank=-1
        for i,part,terminal in db.execute('SELECT id,part,terminal FROM states'):
            row=label(i)
            require(row is not None,'missing owned state')
            v,r,remaining,witness=row
            require(v in (0,1,2) and 0<=r<=end,'invalid proof label')
            children=[(dst,label(dst)) for (dst,) in db.execute('SELECT dst FROM edges WHERE part=? AND src=?',(part,i))]
            degree=len(children)
            losses=[(d,x[1]) for d,x in children if x is not None and x[0]==2]
            wins=[x[1] for _,x in children if x is not None and x[0]==1]
            if terminal:
                require(v==terminal and r==0 and remaining==0 and witness is None and not children,'terminal proof')
            elif v==1:
                require(losses and r==1+min(k for _,k in losses) and (witness,r-1) in losses,'winning witness/rank')
                # Apply order is rank, source owner, then child ID.
                order=lambda d,k:(k,d//2%n,d)
                first=min((order(d,k),d) for d,k in losses)
                require(witness==first[1],'noncanonical winning witness order')
                prior=sum(1 for d,x in children if x is not None and x[0]==1 and order(d,x[1])<first[0])
                require(remaining==degree-prior,'invalid frozen obligations')
            elif v==2:
                require(degree>0 and len(wins)==degree and r==1+max(wins) and remaining==0 and witness is None,'universal losing proof')
            else:
                require(not losses and len(wins)<degree and remaining==degree-len(wins) and witness is None and r==max([0]+[k+1 for k in wins]),'unresolved fixed-point invariant')
                if g['closed']:
                    require(any(x is not None and x[0]==0 for _,x in children),'draw continuation missing')
            if v:
                max_rank=max(max_rank,r)
            counts['win' if v==1 else 'loss' if v==2 else 'draw' if g['closed'] else 'unknown']+=1
        require(end==max_rank+1,'premature or extra termination round')
        # Check physical reverse partitions against the immutable graph and exact
        # outgoing transcript, using one source's frontier and bounded streams.
        for s,z in enumerate(shards):
            expected=db.execute('SELECT e.dst,e.src FROM edges e JOIN states t ON t.id=e.dst WHERE (e.dst/2)%?=? ORDER BY e.dst,e.src',(n,s))
            actual=z.execute('SELECT child,parent FROM reverse ORDER BY child,parent')
            from itertools import zip_longest
            require(all(a==b for a,b in zip_longest(expected,actual)),'reverse ownership mismatch')
        messages=0
        for r in range(end+1):
            for s,z in enumerate(shards):
                folder=root/('round-%08d-source-%02d'%(r,s))
                m=json.loads((folder/'manifest.json').read_text())
                frontier=z.execute('SELECT count(*) FROM labels WHERE label<>0 AND rank=?',(r,)).fetchone()[0]
                require(m['identity']==[cfg,r,s] and m['frontier']==frontier and len(m['files'])==n,'incorrect frontier manifest')
                size=0
                for d in range(n):
                    f=folder/('%02d.jsonl'%d)
                    entry=m['files'][d]
                    require(entry['bytes']==f.stat().st_size and entry['sha256']==sha(f),'batch corruption')
                    size+=entry['bytes']
                    expected=z.execute('SELECT l.id,e.parent,l.label FROM labels l JOIN reverse e ON l.id=e.child WHERE l.label<>0 AND l.rank=? AND (e.parent/2)%?=? ORDER BY l.id,e.parent',(r,n,d))
                    count=0
                    with open(f,'rb') as stream:
                        for a,b in zip_longest(expected,stream):
                            require(a is not None and b is not None and (canon(list(a))+'\n').encode()==b,'dropped, duplicated or invented message')
                            count+=1
                    require(count==entry['count'],'message count mismatch')
                    messages+=count
                require(size<=cfg['max_bundle_bytes'],'bundle resource limit')
        return dict(round=end,rounds=rounds,done=True,closed=g['closed'],counts=counts,messages=messages)

if __name__=='__main__':
    print(canon(audit(sys.argv[1],sys.argv[2])))
