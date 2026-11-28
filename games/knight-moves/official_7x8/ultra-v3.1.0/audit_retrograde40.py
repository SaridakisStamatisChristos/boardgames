"""Independent streaming proof audit for KM4-04; also validates KM4-03 graph."""
import hashlib
import json
import sqlite3
import sys
from pathlib import Path
from audit_external40 import audit as audit_graph, require

def audit(file):
    graph=audit_graph(file)
    require(graph['pending']==0,'unfinished graph')
    db=sqlite3.connect(Path(file).resolve().as_uri()+'?mode=ro',uri=True)
    try:
        db.execute('BEGIN')
        provenance,size,init,head,tail,last,closed=db.execute(
            'SELECT provenance,size,init,head,tail,last_src,closed FROM retro_meta WHERE k=1').fetchone()
        cfg=json.loads(provenance)
        source=hashlib.sha256(Path(__file__).with_name('retrograde40.js').read_bytes()).hexdigest()
        digest=db.execute('SELECT digest FROM meta WHERE k=1').fetchone()[0]
        require(cfg==dict(version=1,source=source,graph=digest,size=size,maxPages=cfg['maxPages']),'retro provenance')
        require(size==graph['states'] and bool(closed)==graph['closed'],'graph identity or closure')
        require(0<=head<=tail<=init<=size and last>=-1,'checkpoint')
        require(last==-1 or (init==size and head<tail),'partial event boundary')
        require(init==size or head==0,'premature propagation')
        require(db.execute('SELECT count(*) FROM retro_labels').fetchone()[0]==init,'label count')
        require(db.execute('SELECT count(*),min(event),max(event) FROM retro_labels WHERE event IS NOT NULL').fetchone()==
                (tail,0 if tail else None,tail-1 if tail else None),'event sequence')
        if last!=-1:
            child=db.execute('SELECT id FROM retro_labels WHERE event=?',(head,)).fetchone()
            require(child is not None and db.execute('SELECT 1 FROM edges WHERE dst=? AND src=?',(child[0],last)).fetchone(),'invalid predecessor cursor')
        counts=dict(win=0,loss=0,draw=0,unknown=size-init)
        done=init==size and head==tail
        terminal_events=0
        prev_rank=-1
        for seq,event_rank in db.execute('SELECT event,rank FROM retro_labels WHERE event IS NOT NULL ORDER BY event'):
            require(event_rank>=prev_rank,'nonmonotone proof queue')
            prev_rank=event_rank
        def processed(event,parent):
            return event is not None and (event<head or event==head and parent<=last)
        for i,seq,terminal,label,rank,remaining,witness,event in db.execute(
            'SELECT s.id,s.seq,s.terminal,l.label,l.rank,l.remaining,l.witness,l.event FROM states s LEFT JOIN retro_labels l ON s.id=l.id ORDER BY s.seq'):
            if seq>=init:
                require(label is None,'unexpected initialized row')
                continue
            require(label in (0,1,2) and terminal in (0,1,2),'missing or invalid label')
            children=list(db.execute('SELECT e.dst,l.label,l.rank,l.event FROM edges e LEFT JOIN retro_labels l ON e.dst=l.id WHERE e.part=? AND e.src=?',(i//2%64,i)))
            degree=len(children)
            require((label==0)==(event is None),'event label mismatch')
            if terminal:
                require(label==terminal and rank==0 and remaining==0 and witness is None and event==terminal_events and degree==0,'terminal proof')
                terminal_events+=1
            else:
                require(degree>0,'nonterminal without moves')
                wins=[(r,ev) for _,v,r,ev in children if v==1 and processed(ev,i)]
                losses=[(d,r,ev) for d,v,r,ev in children if v==2 and processed(ev,i)]
                if label==1:
                    candidates=[(ev,d,r) for d,r,ev in losses]
                    require(bool(candidates),'win witness absent')
                    ev,d,r=min(candidates)
                    require(witness==d and rank==r+1 and ev<event,'win witness rank/order')
                    # The count froze when the first losing child was propagated.
                    earlier=[(r0,ev0) for r0,ev0 in wins if ev0<ev]
                    require(remaining==degree-len(earlier),'win frozen degree')
                elif label==2:
                    require(len(wins)==degree and remaining==0 and witness is None and rank==1+max(r for r,_ in wins)
                            and max(ev for _,ev in wins)<event,'loss universal proof')
                else:
                    require(not losses and remaining==degree-len(wins)>0 and witness is None and
                            rank==max([0]+[r+1 for r,_ in wins]),'unknown propagation invariant')
                    if done and closed:
                        require(any(v==0 for _,v,_,_ in children),'draw has no drawing continuation')
            counts['win' if label==1 else 'loss' if label==2 else 'draw' if done and closed else 'unknown']+=1
        require(sum(counts.values())==size,'classification count')
        return dict(states=size,initialized=init,processedEvents=head,queuedEvents=tail,partialPredecessor=last,closed=bool(closed),done=done,counts=counts)
    finally:
        db.close()

if __name__=='__main__':
    for f in sys.argv[1:]:
        print(json.dumps(audit(f),sort_keys=True))
