'use strict';
// KM4-03: transactional, disk-resident board-only quotient graph.
const fs=require('node:fs'),crypto=require('node:crypto'),path=require('node:path');
const {DatabaseSync}=require('node:sqlite');
const E=require('./engine'),P=require('./packed40');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const partition=id=>Math.floor(id/2)%64;
const SOURCE=hash(JSON.stringify(['engine.js','quotient40.js','packed40.js','external40.js'].map(f=>[f,hash(fs.readFileSync(path.join(__dirname,f)))])));
function integer(n,min,max){if(!Number.isSafeInteger(n)||n<min||n>max)throw Error('Invalid resource budget');return n;}
function configuration(roots,{depth=3,limit=50000,maxPages=262144}={}){
 integer(depth,0,1000000);integer(limit,1,1000000000);integer(maxPages,32,1073741823);
 if(!Array.isArray(roots)||!roots.length||roots.length>Math.min(limit,4096))throw Error('Invalid roots');
 const ids=[...new Set(roots.map(r=>P.canonicalId(r.state??r)))];
 return {version:1,source:SOURCE,depth,limit,maxPages,roots:ids};
}
const SCHEMA=`
CREATE TABLE meta (k INTEGER PRIMARY KEY CHECK(k=1), config TEXT NOT NULL, digest TEXT NOT NULL, cursor INTEGER NOT NULL, size INTEGER NOT NULL, CHECK(cursor>=0 AND size>=cursor));
CREATE TABLE states (part INTEGER NOT NULL, id INTEGER NOT NULL CHECK(id>=0 AND id<897297697296000), seq INTEGER NOT NULL UNIQUE CHECK(seq>=0), depth INTEGER NOT NULL CHECK(depth>=0), terminal INTEGER CHECK(terminal IN (0,1,2)), CHECK(part=(id/2)%64), PRIMARY KEY(part,id)) WITHOUT ROWID;
CREATE TABLE edges (part INTEGER NOT NULL, src INTEGER NOT NULL, dst INTEGER NOT NULL CHECK(dst>=0 AND dst<897297697296000), CHECK(part=(src/2)%64), PRIMARY KEY(part,src,dst), FOREIGN KEY(part,src) REFERENCES states(part,id)) WITHOUT ROWID;
CREATE INDEX reverse_edges ON edges(dst,src);
`;
class Graph {
 constructor(file,roots,opts={}){
  this.config=configuration(roots,opts);const serialized=JSON.stringify(this.config);
  this.db=new DatabaseSync(file);const db=this.db;
  try {
   db.exec('PRAGMA busy_timeout=5000; PRAGMA journal_mode=DELETE; PRAGMA synchronous=FULL; PRAGMA foreign_keys=ON; PRAGMA cache_size=-4096; PRAGMA temp_store=FILE; PRAGMA mmap_size=0;');
   db.exec('BEGIN IMMEDIATE');
   if(db.prepare('PRAGMA quick_check').get().quick_check!=='ok')throw Error('Database corruption');
   const pages=db.prepare('PRAGMA max_page_count='+this.config.maxPages).get().max_page_count;
   if(pages!==this.config.maxPages)throw Error('Database exceeds page budget');
   const exists=db.prepare("SELECT 1 AS yes FROM sqlite_schema WHERE type='table' AND name='meta'").get();
   if(!exists){
    if(db.prepare("SELECT count(*) AS n FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'").get().n)throw Error('Unrecognized database');
    db.exec(SCHEMA);
    db.prepare('INSERT INTO meta VALUES(1,?,?,0,?)').run(serialized,hash(serialized),this.config.roots.length);
    const add=db.prepare('INSERT INTO states(part,id,seq,depth) VALUES(?,?,?,0)');
    this.config.roots.forEach((id,i)=>add.run(partition(id),id,i));
   }else{
    const m=db.prepare('SELECT * FROM meta WHERE k=1').get();
    if(!m||m.digest!==hash(m.config)||m.config!==serialized)throw Error('Incompatible configuration or provenance');
    if(m.size>this.config.limit)throw Error('Invalid checkpoint');
   }
   db.exec('COMMIT');
   this.meta=db.prepare('SELECT * FROM meta WHERE k=1');
   this.bySeq=db.prepare('SELECT * FROM states WHERE seq=?');
   this.byId=db.prepare('SELECT * FROM states WHERE part=? AND id=?');
   this.add=db.prepare('INSERT INTO states(part,id,seq,depth) VALUES(?,?,?,?)');
   this.edge=db.prepare('INSERT INTO edges VALUES(?,?,?)');
   this.finish=db.prepare('UPDATE states SET terminal=? WHERE seq=? AND terminal IS NULL');
   this.advance=db.prepare('UPDATE meta SET cursor=?,size=? WHERE k=1');
  }catch(e){try{db.exec('ROLLBACK');}catch{}db.close();throw e;}
 }
 step({batch=32,maxExpansions=batch,fault}={}){
  integer(batch,1,128);integer(maxExpansions,0,128);
  const db=this.db;
  db.exec('BEGIN IMMEDIATE');
  try{
   let {cursor,size}=this.meta.get();const start=cursor;
   while(cursor<size&&cursor-start<Math.min(batch,maxExpansions)){
    const row=this.bySeq.get(cursor);
    if(!row||row.terminal!==null)throw Error('Invalid frontier');
    const s=P.decode(row.id),out=E.outcome(s);
    if(!out){
     const children=new Set(E.legal(s).map(m=>P.canonicalId(E.fastApply(s,m))));
     for(const id of children){
      if(!this.byId.get(partition(id),id)&&row.depth<this.config.depth&&size<this.config.limit)
       this.add.run(partition(id),id,size++,row.depth+1);
      // Even if the target is outside the budget, keep its exact ID.
      this.edge.run(row.part,row.id,id);
     }
    }
    if(this.finish.run(out?(out.winner===s.turn?1:2):0,cursor).changes!==1)throw Error('Frontier update failed');
    cursor++;
    if(fault)fault('after-state',cursor);
   }
   this.advance.run(cursor,size);
   if(fault)fault('before-commit',cursor);
   db.exec('COMMIT');
   return {expanded:cursor-start,cursor,size,done:cursor===size};
  }catch(e){try{db.exec('ROLLBACK');}catch{}throw e;}
 }
 run({maxExpansions=1000000000,batch=32}={}){
  integer(maxExpansions,0,1000000000);integer(batch,1,128);
  let left=maxExpansions;
  while(left){const r=this.step({batch,maxExpansions:Math.min(left,batch)});left-=r.expanded;if(r.done)break;}
  return this.stats();
 }
 stats(){
  const db=this.db;
  db.exec('BEGIN');
  try{
   const {cursor,size}=this.meta.get();
   const edges=db.prepare('SELECT count(*) AS n FROM edges').get().n;
   const missing=db.prepare('SELECT count(*) AS n FROM edges e WHERE NOT EXISTS (SELECT 1 FROM states s WHERE s.part=(e.dst/2)%64 AND s.id=e.dst)').get().n;
   const pageCount=db.prepare('PRAGMA page_count').get().page_count,pageSize=db.prepare('PRAGMA page_size').get().page_size;
   const result={states:size,explored:cursor,edges,missing,pending:size-cursor,closed:cursor===size&&missing===0,databaseBytes:pageCount*pageSize};
   db.exec('COMMIT');return result;
  }catch(e){db.exec('ROLLBACK');throw e;}
 }
 close(){this.db.close();}
}
module.exports={Graph,configuration,partition};
