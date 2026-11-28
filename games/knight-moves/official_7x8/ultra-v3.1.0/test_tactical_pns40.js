'use strict';
const {test}=require('node:test'),A=require('node:assert/strict');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {spawnSync}=require('node:child_process');
const E=require('./engine'),P=require('./proof_number40'),X=require('./tactical_pns40'),Q=require('./quotient40'),T=require('./tablebase29');
const ce=require('./evidence/tablebase29/repetition-counterexample.json');
function audit(c,mode,valid=true){
 const d=fs.mkdtempSync(path.join(os.tmpdir(),'tactical40-'));
 try{
  const f=path.join(d,'proof.json');fs.writeFileSync(f,JSON.stringify(c));
  const args=mode?['audit_proof_number40.py',mode,f]:['audit_proof_number40.py',f];
  const r=spawnSync(process.env.PYTHON||'python',args,{cwd:__dirname,encoding:'utf8'});
  if(!valid){A.notEqual(r.status,0);return;}
  A.equal(r.status,0,r.stderr);return JSON.parse(r.stdout);
 }finally{fs.rmSync(d,{recursive:true,force:true});}
}
test('exact immediate-goal witness fits two nodes, without allocating alternatives',()=>{
 for(const g of ['queen','straight']){
  const s=E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,g);
  const q=E.fastApply(s,E.legal(s)[0]),input={state:q,history:[E.key(s),E.key(q)]};
  A.ok(E.legal(q).length>1);
  A.equal(P.prove(input,{depth:1,nodes:2}).result,'unknown');
  for(const mode of ['shortcut','guided']){
   const c=X.prove(input,{depth:1,nodes:2,mode});
   A.equal(c.result,'win');A.equal(c.visited,2);A.equal(c.shortcutWins,1);
   A.equal(c.certificates[0].entries.length,2);A.equal(X.verify(c),true);A.equal(audit(c).result,'win');
   A.equal(X.prove(input,{depth:0,nodes:2,mode}).result,'unknown');
   A.equal(X.prove(input,{depth:1,nodes:1,mode}).result,'unknown');
  }
 }
});
test('forced loss preserves all replies and repetition counterexample at tight budget',()=>{
 for(const [input,expected] of [[ce.fresh,'loss'],[ce.repeated,'draw']]){
  for(let g=0;g<4;g++)for(const mode of ['shortcut','guided']){
   const q={state:Q.transform(input.state,g),history:input.history.map(k=>E.key(Q.transform(T.parse(k),g)))};
   const c=X.prove(q,{depth:2,nodes:100,mode});
   A.equal(c.result,expected);A.ok(c.eagerReplies>0);A.equal(X.verify(c),true);A.equal(audit(c).result,expected);
   A.equal(audit(c,'oracle'),expected);
   if(expected==='loss')A.equal(c.certificates[0].entries[0].children.length,E.legal(q.state).length);
  }
 }
});
test('terminal precedence, bounds, exact budget and deterministic replay',()=>{
 for(const g of ['queen','straight'])for(const turn of [0,1]){
  const s=E.state([[3,10,17,24,52],[1,8,15,22,29]],[52,29],turn,g);
  const c=X.prove({state:s},{depth:0,nodes:1});
  A.equal(c.result,turn===0?'win':'loss');A.equal(c.visited,1);A.equal(c.shortcutWins,0);audit(c);
 }
 const q={state:E.initial()};
 for(const mode of ['shortcut','guided'])for(const nodes of [1,2,10,32,100]){
  const opts={depth:3,nodes,mode},c=X.prove(q,opts);
  A.equal(c.result,'unknown');A.ok(c.visited<=nodes);A.equal(X.verify(c),false);A.deepEqual(c,X.prove(q,opts));
 }
 for(const opts of [{mode:'bad'},{nodes:0},{nodes:200001},{depth:13},{depth:-1}])A.throws(()=>X.prove(q,opts));
 A.throws(()=>X.prove({...q,history:[]}));
});
test('shortcut certificates reject illegal moves, missing universal replies and forged terminal',()=>{
 const c=X.prove(ce.fresh,{depth:2,nodes:100});A.equal(c.result,'loss');
 for(const mutate of [
  x=>x.certificates[0].entries[0].children.pop(),
  x=>x.certificates[0].entries[0].children[0].id=0,
  x=>x.certificates[0].entries[0].truth=true,
  x=>x.certificates[0].entries[0].children[0].move.to=99,
  x=>x.certificates[0].entries.at(-1).key='bad',
  x=>x.depth=1,x=>x.history=[]
 ]){const z=structuredClone(c);mutate(z);A.throws(()=>X.verify(z));audit(z,null,false);}
});
test('independent exhaustive bounded oracle on seeded real trajectories',()=>{
 let seed=0x40a710;
 for(const geometry of ['queen','straight']){
  let s=E.initial(geometry),history=[E.key(s)];
  for(let i=0;i<8;i++){
   const input={state:s,history},opts={depth:2,nodes:5000};
   const p=P.prove(input,opts);
   for(const mode of ['shortcut','guided']){
    const c=X.prove(input,{...opts,mode});
    A.equal(c.result,p.result);A.equal(c.result,audit(c,'oracle'));A.equal(X.verify(c),c.result!=='unknown');
   }
   if(E.outcome(s))break;
   const legal=E.legal(s);seed=(Math.imul(seed,1664525)+1013904223)>>>0;
   s=E.fastApply(s,legal[seed%legal.length]);history.push(E.key(s));
   if(history.filter(k=>k===E.key(s)).length>=3)break;
  }
 }
});
