'use strict';
const {test}=require('node:test'),A=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {spawnSync,spawn}=require('node:child_process'),{DatabaseSync}=require('node:sqlite');
const E=require('./engine'),Q=require('./quotient40'),P=require('./packed40'),G=require('./packed_graph40'),{Graph}=require('./external40'),{Retrograde}=require('./retrograde40');
const roots=g=>[E.initial(g),E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,g)];
const audit=file=>spawnSync(process.env.PYTHON||'python',['audit_retrograde40.py',file],{cwd:__dirname,encoding:'utf8'});
function verify(file,s){const a=audit(file);A.equal(a.status,0,a.stderr);A.deepEqual(JSON.parse(a.stdout),s);}
function temp(t){const d=fs.mkdtempSync(path.join(os.tmpdir(),'retro40-'));t.after(()=>fs.rmSync(d,{recursive:true,force:true}));return path.join(d,'graph.db');}
function create(file,rs,opts){const g=new Graph(file,rs,opts);try{return g.run();}finally{g.close();}}
function snapshot(file){const db=new DatabaseSync(file,{readOnly:true});try{return db.prepare('SELECT * FROM retro_labels ORDER BY id').all();}finally{db.close();}}
function compare(file,rs,opts,s){
 const a=Q.build(rs,opts),b=G.build(rs,opts);A.deepEqual(a,b);A.deepEqual(s.counts,a.counts);
 for(const l of snapshot(file)){
  const e=a.entries[E.key(P.decode(l.id))];
  if(l.label)A.deepEqual(e,{value:l.label===1?'win':'loss',rank:l.rank});
  else if(s.closed)A.deepEqual(e,{value:'draw',rank:null});
  else A.equal(e,undefined);
 }
}
for(const g of ['queen','straight'])for(const opts of [{depth:0,limit:10},{depth:2,limit:100},{depth:3,limit:2000}]){
 test(g+' proof differential '+JSON.stringify(opts),t=>{
  const file=temp(t),rs=roots(g);create(file,rs,opts);
  let solver=new Retrograde(file);let s=solver.run({maxUnits:1});solver.close();verify(file,s);
  solver=new Retrograde(file);s=solver.run({batch:19});solver.close();A.equal(s.done,true);
  verify(file,s);compare(file,rs,opts,s);
 });
}
test('terminal closure and unexpanded graph rejection',t=>{
 const file=temp(t),rs=[E.state([[3,10,17,24,52],[1,8,15,22,29]],[52,29],1,'queen')],opts={depth:0,limit:2};
 const g=new Graph(file,rs,opts);A.throws(()=>new Retrograde(file),/finish first/);g.run();g.close();
 const solver=new Retrograde(file);const s=solver.run();solver.close();A.equal(s.closed,true);A.deepEqual(s.counts,{win:0,loss:1,draw:0,unknown:0});verify(file,s);
 A.throws(()=>new Retrograde(file+'.missing'),/not found/);A.throws(()=>new Retrograde(file,{maxPages:32}),/Incompatible|budget/);
});
test('checkpoint rollback, death before and after commit, exact resume',t=>{
 const file=temp(t),rs=roots('queen'),opts={depth:2,limit:300};create(file,rs,opts);
 let s=new Retrograde(file);s.run({maxUnits:301,batch:32});const prior=s.stats();s.close();verify(file,prior);
 for(const event of ['after-unit','before-commit']){
  s=new Retrograde(file);A.throws(()=>s.step({units:3,fault:e=>{if(e===event)throw Error('injected');}}),/injected/);A.deepEqual(s.stats(),prior);s.close();
  const child=spawnSync(process.execPath,['-e','const {Retrograde}=require("./retrograde40");const [file,event]=JSON.parse(process.argv[1]);const r=new Retrograde(file);r.step({units:3,fault:e=>{if(e===event)process.exit(77);}});',JSON.stringify([file,event])],{cwd:__dirname,encoding:'utf8'});A.equal(child.status,77,child.stderr);
  s=new Retrograde(file);A.deepEqual(s.stats(),prior);s.close();
 }
 const child=spawnSync(process.execPath,['-e','const {Retrograde}=require("./retrograde40");const r=new Retrograde(process.argv[1]);r.step({units:3});process.exit(78);',file],{cwd:__dirname,encoding:'utf8'});A.equal(child.status,78,child.stderr);
 s=new Retrograde(file);const partial=s.stats();s.close();verify(file,partial);
 s=new Retrograde(file);const final=s.run({batch:7});s.close();verify(file,final);
 const other=file+'.other';create(other,rs,opts);s=new Retrograde(other);s.run({batch:256});s.close();A.deepEqual(snapshot(file),snapshot(other));
});
test('semantic tampering and malformed budget rejection',t=>{
 const file=temp(t);create(file,roots('queen'),{depth:2,limit:300});const s=new Retrograde(file);
 A.throws(()=>s.step({units:0}),/budget/);A.throws(()=>s.run({maxUnits:-1}),/budget/);
 const result=s.run();s.close();verify(file,result);
 const db=new DatabaseSync(file);db.exec('UPDATE retro_labels SET rank=rank+1 WHERE id=(SELECT id FROM retro_labels WHERE witness IS NOT NULL LIMIT 1)');db.close();
 A.notEqual(audit(file).status,0);
});
function worker(file){return new Promise((resolve,reject)=>{
 const p=spawn(process.execPath,['-e','const {Retrograde}=require("./retrograde40");const r=new Retrograde(process.argv[1]);r.run({batch:7});r.close();',file],{cwd:__dirname,stdio:['ignore','ignore','pipe']});
 let err='';p.stderr.on('data',x=>err+=x);p.on('error',reject);p.on('close',code=>code===0?resolve():reject(Error(err)));
});}
test('three independent local processes share exactly-once transactional queue',async t=>{
 const file=temp(t),rs=roots('straight'),opts={depth:3,limit:1000};create(file,rs,opts);
 await Promise.all([worker(file),worker(file),worker(file)]);
 const s=new Retrograde(file),result=s.stats();s.close();A.equal(result.done,true);verify(file,result);compare(file,rs,opts,result);
 const other=file+'.serial';create(other,rs,opts);const one=new Retrograde(other);one.run();one.close();A.deepEqual(snapshot(file),snapshot(other));
});
