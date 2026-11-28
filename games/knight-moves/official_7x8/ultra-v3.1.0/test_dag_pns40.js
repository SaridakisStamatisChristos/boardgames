'use strict';
const {test}=require('node:test'),A=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {spawnSync}=require('node:child_process');
const E=require('./engine'),Q=require('./quotient40'),T=require('./tablebase29'),D=require('./dag_pns40'),P=require('./proof_number40');
const ce=require('./evidence/tablebase29/repetition-counterexample.json');
function audit(c,valid=true){
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'dag-pns-'));
 try{
  const file=path.join(dir,'proof.json');fs.writeFileSync(file,JSON.stringify(c));
  const p=spawnSync(process.env.PYTHON||'python',['audit_dag_pns40.py',file],{cwd:__dirname,encoding:'utf8'});
  if(!valid){A.notEqual(p.status,0);return;}
  A.equal(p.status,0,p.stderr);const z=JSON.parse(p.stdout);A.equal(z.result,c.result);A.deepEqual(z.bounds,c.bounds);
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
}
test('permanent repetition counterexample, global symmetries and both orderings',()=>{
 for(const [input,expected] of [[ce.fresh,'loss'],[ce.repeated,'draw']]){
  for(let g=0;g<4;g++)for(const order of ['natural','progress']){
   const q={state:Q.transform(input.state,g),history:input.history.map(k=>E.key(Q.transform(T.parse(k),g)))};
   const c=D.prove(q,{depth:2,nodes:5000,order});
   A.equal(c.result,expected);A.equal(D.verify(c),true);audit(c);
  }
 }
});
test('terminal thresholds, partial intervals and contradiction rejection',()=>{
 for(const geo of ['queen','straight'])for(const turn of [0,1]){
  const s=E.state([[3,10,17,24,52],[1,8,15,22,29]],[52,29],turn,geo);
  const c=D.prove({state:s},{depth:0,nodes:1});
  A.equal(c.result,turn===0?'win':'loss');A.equal(c.visited,1);audit(c);
  const partial=structuredClone(c);
  partial.certificates=partial.certificates.filter(z=>turn===0?z.goal==='nonloss':z.goal==='win');
  partial.bounds=turn===0?[0,1]:[-1,0];partial.result='unknown';
  A.equal(D.verify(partial),true);audit(partial);
 }
 A.deepEqual(D.outcomeBounds([]),[-1,1]);
 A.throws(()=>D.outcomeBounds([{goal:'win',truth:true},{goal:'nonloss',truth:false}]));
});
test('strict budget, deterministic results and shared opening frontier',()=>{
 for(const geo of ['queen','straight']){
  const q={state:E.initial(geo)};
  const c=D.prove(q,{depth:2,nodes:5000});
  A.equal(c.result,'unknown');A.ok(c.reused>0);A.equal(D.verify(c),false);audit(c);
  for(const nodes of [1,2,10,100]){
   const z=D.prove(q,{depth:4,nodes});A.ok(z.visited<=nodes);A.equal(z.result,'unknown');A.deepEqual(z,D.prove(q,{depth:4,nodes}));
  }
 }
 A.throws(()=>D.prove({state:E.initial()},{depth:13}));
 A.throws(()=>D.prove({state:E.initial()},{nodes:0}));
 A.throws(()=>D.prove({state:E.initial()},{order:'bad'}));
 A.throws(()=>D.prove({state:E.initial(),history:[]}));
});
test('certificate mutations, duplicate threshold and unsupported bounds rejected',()=>{
 const c=D.prove(ce.fresh,{depth:2,nodes:5000});A.equal(c.result,'loss');
 for(const mutate of [
  x=>x.certificates=[],x=>x.bounds=[-1,1],
  x=>x.certificates.push(x.certificates[0]),
  x=>x.certificates[0].entries[0].context='[]',
  x=>x.certificates[0].entries[0].children.pop(),
  x=>x.certificates[0].entries[0].children[0].id=0,
  x=>x.certificates[0].entries[0].truth=!x.certificates[0].entries[0].truth,
  x=>x.certificates[0].entries[0].children[0].move.to=99,
  x=>x.depth=0,x=>x.history=[],
  x=>x.certificates[0].entries.push(structuredClone(x.certificates[0].entries.at(-1)))
 ]){const z=structuredClone(c);mutate(z);A.throws(()=>D.verify(z));audit(z,false);}
});
test('complete depth-two search agrees with prior PNS on seeded trajectories',()=>{
 let seed=0x9aa31;
 for(const geo of ['queen','straight']){
  let s=E.initial(geo),history=[E.key(s)];
  for(let i=0;i<8;i++){
   const input={state:s,history},opts={depth:2,nodes:5000};
   const c=D.prove(input,opts),p=P.prove(input,opts);A.equal(c.result,p.result);
   A.equal(D.verify(c),c.certificates.length>0);audit(c);
   if(E.outcome(s))break;
   const legal=E.legal(s);seed=(Math.imul(seed,1664525)+1013904223)>>>0;
   s=E.fastApply(s,legal[seed%legal.length]);history.push(E.key(s));
   if(history.filter(k=>k===E.key(s)).length>=3)break;
  }
 }
});
