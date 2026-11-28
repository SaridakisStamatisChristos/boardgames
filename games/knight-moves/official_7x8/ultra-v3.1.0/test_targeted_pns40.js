'use strict';
const {test}=require('node:test'),A=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {spawnSync}=require('node:child_process');
const E=require('./engine'),T=require('./tablebase29'),Q=require('./quotient40'),X=require('./targeted_pns40');
const ce=require('./evidence/tablebase29/repetition-counterexample.json');
function audit(c,valid=true){
 const d=fs.mkdtempSync(path.join(os.tmpdir(),'targeted40-'));
 try{
  const f=path.join(d,'proof.json');fs.writeFileSync(f,JSON.stringify(c));
  const p=spawnSync(process.env.PYTHON||'python',['audit_targeted_pns40.py',f],{cwd:__dirname,encoding:'utf8'});
  if(!valid){A.notEqual(p.status,0);return;}
  A.equal(p.status,0,p.stderr);const z=JSON.parse(p.stdout);A.equal(z.result,c.result);A.deepEqual(z.bounds,c.bounds);
 }finally{fs.rmSync(d,{recursive:true,force:true});}
}
test('all thresholds, exact-history counterexample, all symmetries',()=>{
 for(const [input,want] of [[ce.fresh,'loss'],[ce.repeated,'draw']])for(let g=0;g<4;g++)for(const mode of ['natural','guided','balanced']){
  const q={state:Q.transform(input.state,g),history:input.history.map(k=>E.key(Q.transform(T.parse(k),g)))};
  const c=X.prove(q,{depth:2,nodes:20000,mode});
  A.equal(c.result,want);A.equal(X.verify(c),true);audit(c);
  if(want==='loss')A.equal(c.certificates[0].entries[0].children.length,E.legal(q.state).length);
 }
});
test('terminal, partial threshold and contradictory intervals',()=>{
 for(const geometry of ['queen','straight'])for(const turn of [0,1]){
  const state=E.state([[3,10,17,24,52],[1,8,15,22,29]],[52,29],turn,geometry);
  const c=X.prove({state},{depth:0,nodes:1});A.equal(c.result,turn===0?'win':'loss');audit(c);
 }
 const draw=X.prove(ce.repeated,{depth:2,nodes:20000});
 for(const cert of draw.certificates){
  const c={...draw,certificates:[cert],bounds:cert.goal==='win'?[-1,0]:[0,1],result:'unknown'};
  A.equal(X.verify(c),true);audit(c);
 }
 A.throws(()=>X.bounds([{goal:'win',truth:true},{goal:'nonloss',truth:false}]));
});
test('strict budget, deterministic results and target-specific distance',()=>{
 for(const geometry of ['queen','straight']){
  const state=E.initial(geometry);
  A.equal(X.winnerLower(state,0),9);A.equal(X.winnerLower(state,1),10);
  for(const mode of ['natural','guided','balanced'])for(const nodes of [1,2,10,100]){
   const opts={depth:7,nodes,mode},c=X.prove({state},opts);
   A.equal(c.result,'unknown');A.ok(c.visited<=nodes);A.equal(c.expanded,0);
   A.deepEqual(c,X.prove({state},opts));A.equal(X.verify(c),false);
  }
  const c=X.prove({state},{depth:12,nodes:2000,mode:'guided'});
  A.ok(c.deepest>=8);A.ok(c.visited<=2000);audit(c);
 }
 for(const opts of [{mode:'bad'},{nodes:0},{nodes:200001},{depth:13}])A.throws(()=>X.prove({state:E.initial()},opts));
 A.throws(()=>X.prove({state:E.initial(),history:[]}));
});
test('independent verifier rejects mutated and incomplete strategies',()=>{
 const c=X.prove(ce.fresh,{depth:2,nodes:20000});A.equal(c.result,'loss');
 for(const mutate of [
  x=>x.certificates=[],x=>x.bounds=[-1,1],
  x=>x.certificates.push(x.certificates[0]),
  x=>x.certificates[0].entries[0].children.pop(),
  x=>x.certificates[0].entries[0].children[0].id=0,
  x=>x.certificates[0].entries[0].children[0].move.to=99,
  x=>x.certificates[0].entries.at(-1).key='bad',
  x=>x.depth=1,x=>x.history=[]
 ]){const b=structuredClone(c);mutate(b);A.throws(()=>X.verify(b));audit(b,false);}
});
