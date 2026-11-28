'use strict';
const {test}=require('node:test'),A=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path'),crypto=require('node:crypto');
const {spawnSync}=require('node:child_process');
const E=require('./engine'),P=require('./proof_number40'),X=require('./tactical_pns40'),{Search}=require('./incremental_pns40');
const ce=require('./evidence/tablebase29/repetition-counterexample.json');
const sign=x=>{x.sha256=crypto.createHash('sha256').update(JSON.stringify(x.payload)).digest('hex');return x;};
function temp(fn){const d=fs.mkdtempSync(path.join(os.tmpdir(),'incremental40-'));try{return fn(d);}finally{fs.rmSync(d,{recursive:true,force:true});}}
function audit(c){temp(d=>{const f=path.join(d,'proof.json');fs.writeFileSync(f,JSON.stringify(c));const p=spawnSync(process.env.PYTHON||'python',['audit_proof_number40.py',f],{cwd:__dirname,encoding:'utf8'});A.equal(p.status,0,p.stderr);A.equal(JSON.parse(p.stdout).result,c.result);});}
test('interruption at fixed budget reproduces uninterrupted search exactly',()=>{
 for(const mode of ['shortcut','guided'])for(const geometry of ['queen','straight']){
  const input={state:E.initial(geometry)},opts={depth:4,mode},full=new Search(input,opts);
  const expected=full.run({nodes:1500});
  let x=new Search(input,opts);
  for(const n of [1,3,7,10]){
   x.run({nodes:1500,maxIterations:n});x=Search.restore(x.snapshot());
  }
  A.deepEqual(x.run({nodes:1500}),expected);
  A.deepEqual(x.snapshot(),full.snapshot());
  A.equal(expected.result,X.prove(input,{depth:4,nodes:1500,mode}).result);
 }
});
test('growing budget revives blocked nodes and preserves exact historical outcomes',()=>{
 for(const [input,want] of [[ce.fresh,'loss'],[ce.repeated,'draw']]){
  let x=new Search(input,{depth:2,mode:'guided'});
  const first=x.run({nodes:1});A.equal(first.result,'unknown');A.equal(first.budgetBlocked,1);
  for(const nodes of [10,20,40,100]){
   const before=x.visited;x=Search.restore(x.snapshot());
   const c=x.run({nodes});A.ok(c.visited>=before);A.ok(c.visited<=nodes);
  }
  const c=x.proof();A.equal(c.result,want);A.equal(P.verify(c),true);audit(c);
  A.throws(()=>x.run({nodes:99}),/shrink/);
  A.deepEqual(Search.restore(x.snapshot()).proof(),c);
 }
});
test('actual process death before publication preserves previous checkpoint',()=>temp(d=>{
 const file=path.join(d,'checkpoint.json'),x=new Search({state:E.initial()},{depth:4});
 x.run({nodes:100,maxIterations:2});x.save(file);const bytes=fs.readFileSync(file);
 const script="const {Search}=require('./incremental_pns40');const x=Search.load(process.argv[1]);x.run({nodes:200,maxIterations:4});if(process.argv[2]==='after')x.save(process.argv[1]);process.exit(79);";
 let p=spawnSync(process.execPath,['-e',script,file,'before'],{cwd:__dirname});
 A.equal(p.status,79);A.deepEqual(fs.readFileSync(file),bytes);
 A.deepEqual(Search.load(file).snapshot(),x.snapshot());
 p=spawnSync(process.execPath,['-e',script,file,'after'],{cwd:__dirname});
 A.equal(p.status,79);const y=Search.load(file);A.equal(y.budget,200);A.ok(y.visited>=x.visited);
 x.run({nodes:200,maxIterations:4});A.deepEqual(y.snapshot(),x.snapshot());
}));
test('reject corruption, forged shortcut, false frontier and topology mutation even with new digest',()=>{
 const x=new Search({state:E.initial()},{depth:3});x.run({nodes:100,maxIterations:1});const doc=x.snapshot();
 const bad=structuredClone(doc);bad.payload.budget=999;A.throws(()=>Search.restore(bad),/digest/);
 for(const mutate of [
  z=>z.payload.source='0'.repeat(64),z=>z.payload.tree[0].children.pop(),
  z=>z.payload.tree[0].children[0].id=0,z=>z.payload.tree[0].children[0].move.to=99,
  z=>z.payload.tree[0].shortcut=true,z=>z.payload.tree[0].blocked=true,
  z=>z.payload.tree[1].blocked=true,z=>z.payload.tree.push({blocked:false,shortcut:false,children:null}),
  z=>z.payload.input.history=[],z=>z.payload.budget=1,z=>z.payload.depth=0
 ]){const b=structuredClone(doc);mutate(b);A.throws(()=>Search.restore(sign(b)));}
});
test('terminal, tiny witness and invalid resource inputs',()=>temp(d=>{
 const q=E.fastApply(ce.fresh.state,E.legal(ce.fresh.state)[0]),x=new Search({state:q},{depth:1});
 A.equal(x.run({nodes:1}).result,'unknown');x.save(path.join(d,'c.json'));
 const y=Search.load(path.join(d,'c.json')),c=y.run({nodes:2});A.equal(c.result,'win');A.equal(c.visited,2);audit(c);
 for(const opts of [{depth:13},{depth:-1},{mode:'bad'}])A.throws(()=>new Search({state:q},opts));
 for(const opts of [{nodes:0},{nodes:200001},{maxIterations:-1},{maxIterations:1.5}])A.throws(()=>y.run(opts));
 A.throws(()=>Search.load(d));fs.writeFileSync(path.join(d,'bad'),'not JSON');A.throws(()=>Search.load(path.join(d,'bad')));
}));
