'use strict';
const {test}=require('node:test'),A=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {spawnSync}=require('node:child_process');
const E=require('./engine'),T=require('./tablebase29'),Q=require('./quotient40'),M=require('./memo_strategy40'),X=require('./targeted_pns40');
const ce=require('./evidence/tablebase29/repetition-counterexample.json');
function audit(c,valid=true){
 const d=fs.mkdtempSync(path.join(os.tmpdir(),'memo-strategy40-'));
 try{
  const f=path.join(d,'proof.json');fs.writeFileSync(f,JSON.stringify(c));
  const p=spawnSync(process.env.PYTHON||'python',['audit_dag_pns40.py',f],{cwd:__dirname,encoding:'utf8'});
  if(!valid){A.notEqual(p.status,0);return;}
  A.equal(p.status,0,p.stderr);const z=JSON.parse(p.stdout);A.equal(z.result,c.result);A.deepEqual(z.bounds,c.bounds);
 }finally{fs.rmSync(d,{recursive:true,force:true});}
}
test('exact history, global symmetry, memo on/off and independent replay',()=>{
 for(const [input,want] of [[ce.fresh,'loss'],[ce.repeated,'draw']])for(let g=0;g<4;g++)for(const memo of [false,true]){
  const q={state:Q.transform(input.state,g),history:input.history.map(k=>E.key(Q.transform(T.parse(k),g)))};
  const c=M.prove(q,{depth:2,nodes:20000,memo});
  A.equal(c.result,want);A.equal(M.verify(c),true);audit(c);
  if(!memo){A.equal(c.cacheEntries,0);A.equal(c.failedHits+c.provedHits,0);}
 }
});
test('terminal, partial thresholds and exact budget',()=>{
 for(const geometry of ['queen','straight'])for(const turn of [0,1]){
  const state=E.state([[3,10,17,24,52],[1,8,15,22,29]],[52,29],turn,geometry);
  const c=M.prove({state},{depth:0,nodes:1});A.equal(c.result,turn===0?'win':'loss');audit(c);
 }
 const draw=M.prove(ce.repeated,{depth:2,nodes:20000});
 for(const cert of draw.certificates){
  const c={...draw,certificates:[cert],bounds:cert.goal==='win'?[-1,0]:[0,1],result:'unknown'};
  A.equal(M.verify(c),true);audit(c);
 }
 for(const nodes of [1,2,10,100]){
  const opts={depth:12,nodes},input={state:E.initial()};
  const c=M.prove(input,opts);A.ok(c.visited<=nodes);A.equal(c.result,'unknown');A.deepEqual(c,M.prove(input,opts));A.equal(M.verify(c),false);
  A.ok(c.attempts.some(x=>!x.completed)||nodes===1||c.visited===nodes);
 }
});
test('completed symmetric obligations reused without changing shallow result',()=>{
 const input={state:E.initial()};
 const options={depth:8,nodes:20000,order:'natural'};
 const a=M.prove(input,{...options,memo:false}),b=M.prove(input,{...options,memo:true});
 A.equal(a.result,'unknown');A.equal(b.result,'unknown');
 A.ok(b.failedHits>0,'expected exact exhausted context reuse');
 A.ok(b.cacheEntries>0);A.ok(b.visited<=options.nodes);audit(b);
});
test('corrupt DAG obligations fail both verifiers',()=>{
 const c=M.prove(ce.fresh,{depth:2,nodes:20000});A.equal(c.result,'loss');
 for(const mutate of [
  x=>x.certificates=[],x=>x.bounds=[-1,1],
  x=>x.certificates.push(x.certificates[0]),
  x=>x.certificates[0].entries[0].children.pop(),
  x=>x.certificates[0].entries[0].children[0].id=0,
  x=>x.certificates[0].entries[0].children[0].move.to=99,
  x=>x.certificates[0].entries.at(-1).context='bad',
  x=>x.depth=1,x=>x.history=[]
 ]){const b=structuredClone(c);mutate(b);A.throws(()=>M.verify(b));audit(b,false);}
});
test('invalid resource limits and options reject',()=>{
 for(const opts of [{memo:1},{order:'bad'},{nodes:0},{nodes:200001},{depth:13}])A.throws(()=>M.prove({state:E.initial()},opts));
 A.throws(()=>M.prove({state:E.initial(),history:[]}));
});
