'use strict';
const {test}=require('node:test'),A=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {spawnSync}=require('node:child_process'),{DatabaseSync}=require('node:sqlite');
const E=require('./engine'),Q=require('./quotient40'),P=require('./packed40'),G=require('./packed_graph40'),{Graph}=require('./external40');
function temp(t){const d=fs.mkdtempSync(path.join(os.tmpdir(),'km40-'));t.after(()=>fs.rmSync(d,{recursive:true,force:true}));return path.join(d,'graph.db');}
function roots(g){return [E.initial(g),E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,g)];}
function snapshot(file){
 const db=new DatabaseSync(file,{readOnly:true});
 try{return {states:db.prepare('SELECT * FROM states ORDER BY seq').all(),edges:db.prepare('SELECT * FROM edges ORDER BY src,dst').all()};}finally{db.close();}
}
function independent(roots,{depth,limit}){
 const seen=new Map(),queue=[],edges=[];
 function add(s,d){const c=Q.canonical(s);if(seen.has(c.k)||queue.length===limit)return;seen.set(c.k,queue.length);queue.push({s:c.s,d});}
 roots.forEach(s=>add(s,0));
 for(const {s,d} of queue){
  if(E.outcome(s))continue;
  const children=new Map();
  for(const m of E.legal(s)){const c=Q.canonical(E.apply(s,m));children.set(c.k,c.s);}
  for(const c of children.values()){if(d<depth)add(c,d+1);edges.push([P.encode(s),P.encode(c)]);}
 }
 return {ids:queue.map(({s,d})=>[P.encode(s),d]),edges:edges.sort((a,b)=>a[0]-b[0]||a[1]-b[1])};
}
function py(file){return spawnSync(process.env.PYTHON||'python',['audit_external40.py',file],{cwd:__dirname,encoding:'utf8'});}
for(const g of ['queen','straight'])for(const opts of [{depth:0,limit:10},{depth:2,limit:100},{depth:2,limit:2000}]){
 test(g+' differential '+JSON.stringify(opts),t=>{
  const file=temp(t),rs=roots(g);rs.push(rs[0],Q.transform(rs[0],1));
  const graph=new Graph(file,rs,opts);let stats;
  try{stats=graph.run({batch:7});}finally{graph.close();}
  const a=Q.build(rs,opts),b=G.build(rs,opts);A.deepEqual(a,b);
  for(const k of ['states','edges','missing','closed'])A.equal(stats[k],a[k],k);
  const x=snapshot(file),ref=independent(rs,opts);
  A.deepEqual(x.states.map(z=>[z.id,z.depth]),ref.ids);
  A.deepEqual(x.edges.map(z=>[z.src,z.dst]),ref.edges);
  const audit=py(file);A.equal(audit.status,0,audit.stderr);
 });
}
test('interruption, atomic publication, actual process death and deterministic resume',t=>{
 const file=temp(t),rs=roots('queen'),opts={depth:2,limit:200};
 let g=new Graph(file,rs,opts);g.run({maxExpansions:5,batch:2});const initial=g.stats();g.close();
 for(const event of ['after-state','before-commit']){
  g=new Graph(file,rs,opts);
  A.throws(()=>g.step({batch:4,fault:e=>{if(e===event)throw Error('injected');}}),/injected/);
  A.deepEqual(g.stats(),initial);g.close();
  const child=spawnSync(process.execPath,['-e','const {Graph}=require("./external40");const [file,rs,opts,event]=JSON.parse(process.argv[1]);const g=new Graph(file,rs,opts);g.step({batch:4,fault:e=>{if(e===event)process.exit(77);}});',JSON.stringify([file,rs,opts,event])],{cwd:__dirname,encoding:'utf8'});
  A.equal(child.status,77,child.stderr);
  g=new Graph(file,rs,opts);A.deepEqual(g.stats(),initial);g.close();
 }
 A.equal(py(file).status,0);
 g=new Graph(file,rs,opts);g.run({batch:9});g.close();
 const other=file+'.other';g=new Graph(other,rs,opts);g.run({batch:32});g.close();
 A.deepEqual(snapshot(file),snapshot(other));
});
test('configuration, source digest, physical and semantic corruption',t=>{
 const file=temp(t),rs=roots('straight'),opts={depth:1,limit:80};
 let g=new Graph(file,rs,opts);g.run();g.close();
 A.throws(()=>new Graph(file,rs,{...opts,depth:2}),/Incompatible/);
 A.throws(()=>new Graph(file,rs.slice(1),opts),/Incompatible/);
 const copy=file+'.corrupt';fs.copyFileSync(file,copy);const fd=fs.openSync(copy,'r+');fs.writeSync(fd,Buffer.from('bad header'),0,10,0);fs.closeSync(fd);
 A.throws(()=>new Graph(copy,rs,opts));
 const db=new DatabaseSync(file);db.exec('DELETE FROM edges WHERE (part,src,dst) IN (SELECT part,src,dst FROM edges LIMIT 1)');db.close();
 A.notEqual(py(file).status,0,'independent replay must reject missing edge');
 const db2=new DatabaseSync(file);db2.exec("UPDATE meta SET digest='bad'");db2.close();
 A.throws(()=>new Graph(file,rs,opts),/Incompatible/);
});
test('limits, resource exhaustion, terminal closure, symmetry stabilizer',t=>{
 const file=temp(t),rs=[E.initial('queen')];
 A.throws(()=>new Graph(file,[],{}));A.throws(()=>new Graph(file,rs,{depth:-1}));A.throws(()=>new Graph(file,rs,{limit:0}));
 let g=new Graph(file,rs,{depth:4,limit:10000,maxPages:32});
 A.throws(()=>g.step({batch:0}));A.throws(()=>g.run({maxExpansions:-1}));
 A.equal(g.run({maxExpansions:0}).closed,false);
 A.throws(()=>g.run({batch:16}),/full/i);g.close();
 g=new Graph(file,rs,{depth:4,limit:10000,maxPages:32});A.equal(g.stats().closed,false);g.close();
 A.equal(py(file).status,0);
 const terminal=E.state([[3,10,17,24,52],[1,8,15,22,29]],[52,29],1,'queen');
 g=new Graph(file+'.terminal',[terminal,Q.transform(terminal,1)],{depth:0,limit:2});
 A.equal(g.stats().closed,false);
 const s=g.run();A.equal(s.states,1);A.equal(s.edges,0);A.equal(s.closed,true);g.close();
 A.equal(py(file+'.terminal').status,0);
 A.equal(Q.orbit(E.initial('queen')).length,2);
});

test('CLI independently audits before publishing and resumes exact committed prefix',t=>{
 const file=temp(t),rs=roots('straight'),input=file+'.json';
 fs.writeFileSync(input,JSON.stringify(rs));
 const invoke=budget=>spawnSync(process.execPath,['external_cli40.js',file,input,'2','100',String(budget),'262144'],{cwd:__dirname,encoding:'utf8'});
 let p=invoke(3);A.equal(p.status,0,p.stderr);A.equal(JSON.parse(p.stdout.trim().split('\n').at(-1)).explored,3);
 p=invoke(100);A.equal(p.status,0,p.stderr);A.equal(JSON.parse(p.stdout.trim().split('\n').at(-1)).pending,0);
 const db=new DatabaseSync(file);db.exec('DELETE FROM edges WHERE (part,src,dst) IN (SELECT part,src,dst FROM edges LIMIT 1)');db.close();
 p=invoke(1);A.notEqual(p.status,0);A.equal(p.stdout.trim(),'');
});
test('committed transaction survives immediate child process exit',t=>{
 const file=temp(t),rs=roots('queen'),opts={depth:2,limit:200};
 const g=new Graph(file,rs,opts);g.close();
 const p=spawnSync(process.execPath,['-e','const {Graph}=require("./external40");const [file,rs,opts]=JSON.parse(process.argv[1]);const g=new Graph(file,rs,opts);g.step({batch:3});process.exit(78);',JSON.stringify([file,rs,opts])],{cwd:__dirname,encoding:'utf8'});
 A.equal(p.status,78,p.stderr);
 const resumed=new Graph(file,rs,opts);A.equal(resumed.stats().explored,3);resumed.close();
 const expected=file+'.expected';const other=new Graph(expected,rs,opts);other.step({batch:3});other.close();
 A.deepEqual(snapshot(file),snapshot(expected));A.equal(py(file).status,0);
});
