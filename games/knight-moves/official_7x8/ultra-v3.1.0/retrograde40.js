'use strict';
// KM4-04: resumable board-only retrograde over an immutable explored prefix.
const fs=require('node:fs'),crypto=require('node:crypto'),{DatabaseSync}=require('node:sqlite');
const {partition,configuration}=require('./external40');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const SOURCE=hash(fs.readFileSync(__filename));
function budget(n,min,max){if(!Number.isSafeInteger(n)||n<min||n>max)throw Error('Invalid budget');return n;}
const schema=`
CREATE TABLE retro_meta(k INTEGER PRIMARY KEY CHECK(k=1), provenance TEXT NOT NULL, size INTEGER NOT NULL,
 init INTEGER NOT NULL, head INTEGER NOT NULL, tail INTEGER NOT NULL, last_src INTEGER NOT NULL,
 closed INTEGER NOT NULL CHECK(closed IN (0,1)),
 CHECK(init>=0 AND init<=size AND head>=0 AND head<=tail AND tail<=init AND last_src>=-1));
CREATE TABLE retro_labels(id INTEGER PRIMARY KEY, label INTEGER NOT NULL CHECK(label IN (0,1,2)),
 rank INTEGER NOT NULL CHECK(rank>=0), remaining INTEGER NOT NULL CHECK(remaining>=0),
 witness INTEGER, event INTEGER UNIQUE,
 CHECK((label=0 AND event IS NULL) OR (label<>0 AND event IS NOT NULL)));
`;
class Retrograde{
 constructor(file,{maxPages=524288}={}){
  budget(maxPages,32,1073741823);
  if(!fs.existsSync(file))throw Error('Graph database not found');
  const db=this.db=new DatabaseSync(file);
  try{
   db.exec('PRAGMA busy_timeout=30000; PRAGMA journal_mode=DELETE; PRAGMA synchronous=FULL; PRAGMA cache_size=-4096; PRAGMA temp_store=FILE; PRAGMA mmap_size=0; PRAGMA foreign_keys=ON; BEGIN IMMEDIATE;');
   if(db.prepare('PRAGMA quick_check').get().quick_check!=='ok')throw Error('Database corruption');
   if(db.prepare('PRAGMA max_page_count='+maxPages).get().max_page_count!==maxPages)throw Error('Page budget too small');
   const m=db.prepare('SELECT * FROM meta WHERE k=1').get();
   if(!m||m.cursor!==m.size||m.size<1)throw Error('Graph exploration must finish first');
   const cfg=JSON.parse(m.config);
   // Reconstruct source fingerprint without trusting stored configuration.
   const P=require('./packed40');
   const expected=configuration(cfg.roots.map(P.decode),cfg);
   if(JSON.stringify(expected)!==m.config||hash(m.config)!==m.digest)throw Error('Incompatible graph provenance');
   const provenance=JSON.stringify({version:1,source:SOURCE,graph:m.digest,size:m.size,maxPages});
   const exists=db.prepare("SELECT 1 FROM sqlite_schema WHERE name='retro_meta'").get();
   if(!exists){
    const missing=db.prepare('SELECT 1 FROM edges e WHERE NOT EXISTS(SELECT 1 FROM states s WHERE s.part=(e.dst/2)%64 AND s.id=e.dst) LIMIT 1').get();
    db.exec(schema);
    db.prepare('INSERT INTO retro_meta VALUES(1,?,?,0,0,0,-1,?)').run(provenance,m.size,missing?0:1);
   }else{
    const r=db.prepare('SELECT * FROM retro_meta WHERE k=1').get();
    if(!r||r.provenance!==provenance||r.size!==m.size)throw Error('Incompatible retrograde checkpoint');
   }
   db.exec('COMMIT');
   this.meta=db.prepare('SELECT * FROM retro_meta WHERE k=1');
   this.state=db.prepare('SELECT id,part,terminal FROM states WHERE seq=?');
   this.degree=db.prepare('SELECT count(*) n FROM edges WHERE part=? AND src=?');
   this.insert=db.prepare('INSERT INTO retro_labels VALUES(?,?,?,?,?,?)');
   this.event=db.prepare('SELECT id,label,rank FROM retro_labels WHERE event=?');
   this.parent=db.prepare('SELECT src FROM edges WHERE dst=? AND src>? ORDER BY src LIMIT 1');
   this.label=db.prepare('SELECT * FROM retro_labels WHERE id=?');
   this.update=db.prepare('UPDATE retro_labels SET label=?,rank=?,remaining=?,witness=?,event=? WHERE id=? AND label=0');
   this.advance=db.prepare('UPDATE retro_meta SET init=?,head=?,tail=?,last_src=? WHERE k=1');
  }catch(e){try{db.exec('ROLLBACK');}catch{}db.close();throw e;}
 }
 step({units=256,fault}={}){
  budget(units,1,4096);const db=this.db;db.exec('BEGIN IMMEDIATE');
  try{
   let {size,init,head,tail,last_src:last}=this.meta.get(),work=0;
   while(work<units){
    if(init<size){
     const s=this.state.get(init);
     if(!s||s.terminal===null)throw Error('Invalid explored state');
     const n=this.degree.get(s.part,s.id).n;
     if((s.terminal===0)===(n===0))throw Error('Invalid terminal degree');
     this.insert.run(s.id,s.terminal,0,n,null,s.terminal?tail++:null);init++;
    }else if(head<tail){
     const child=this.event.get(head);
     if(!child)throw Error('Missing propagation event');
     const parent=this.parent.get(child.id,last);
     if(!parent){head++;last=-1;}
     else{
      const p=this.label.get(parent.src);
      if(!p)throw Error('Missing predecessor label');
      if(p.label===0){
       if(child.label===2){
        this.update.run(1,child.rank+1,p.remaining,child.id,tail++,p.id);
       }else{
        const n=p.remaining-1,r=Math.max(p.rank,child.rank+1);
        if(n<0)throw Error('Duplicate propagation');
        this.update.run(n===0?2:0,r,n,null,n===0?tail++:null,p.id);
       }
      }
      last=parent.src;
     }
    }else break;
    work++;
    if(fault)fault('after-unit',work);
   }
   this.advance.run(init,head,tail,last);
   if(fault)fault('before-commit',work);
   db.exec('COMMIT');
   return {work,done:init===size&&head===tail};
  }catch(e){try{db.exec('ROLLBACK');}catch{}throw e;}
 }
 run({maxUnits=1000000000,batch=256}={}){
  budget(maxUnits,0,1000000000);budget(batch,1,4096);
  let left=maxUnits;
  while(left){const r=this.step({units:Math.min(left,batch)});left-=r.work;if(r.done)break;}
  return this.stats();
 }
 stats(){
  const db=this.db;db.exec('BEGIN');
  try{
   const m=this.meta.get(),done=m.init===m.size&&m.head===m.tail;
   const counts={win:0,loss:0,draw:0,unknown:m.size-m.init};
   for(const {label,n} of db.prepare('SELECT label,count(*) n FROM retro_labels GROUP BY label').iterate()){
    counts[label===1?'win':label===2?'loss':done&&m.closed?'draw':'unknown']+=n;
   }
   const result={states:m.size,initialized:m.init,processedEvents:m.head,queuedEvents:m.tail,partialPredecessor:m.last_src,closed:!!m.closed,done,counts};
   db.exec('COMMIT');return result;
  }catch(e){db.exec('ROLLBACK');throw e;}
 }
 close(){this.db.close();}
}
module.exports={Retrograde};
