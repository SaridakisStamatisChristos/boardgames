'use strict';
const {test}=require('node:test'),A=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {spawnSync}=require('node:child_process');
const E=require('./engine'),T=require('./tablebase29'),Q=require('./quotient40'),R=require('./reduction40');
const ce=require('./evidence/tablebase29/repetition-counterexample.json');
function audit(c,valid=true){
 const d=fs.mkdtempSync(path.join(os.tmpdir(),'reduce40-'));
 try{
  const f=path.join(d,'proof.json');fs.writeFileSync(f,JSON.stringify(c));
  const p=spawnSync(process.env.PYTHON||'python',['audit_reduction40.py',f],{cwd:__dirname,encoding:'utf8'});
  if(!valid){A.notEqual(p.status,0);return;}
  A.equal(p.status,0,p.stderr);A.equal(JSON.parse(p.stdout).result,c.result);
 }finally{fs.rmSync(d,{recursive:true,force:true});}
}
test('lower bound never exceeds reachable path length across seeded legal walks',()=>{
 let seed=1271;
 for(const geo of ['queen','straight']){
  let s=E.initial(geo);const history=[s];
  for(let i=0;i<80;i++){
   const moves=E.legal(s);if(!moves.length)break;
   seed=(Math.imul(seed,1664525)+1013904223)>>>0;
   s=E.fastApply(s,moves[seed%moves.length]);history.push(s);
   for(let j=0;j<history.length;j++)A.ok(R.lowerBound(history[j],s)<=i+1-j);
  }
  A.equal(R.futureRepetition(history[0],history[0],1),8);
  A.equal(R.futureRepetition(history[0],history[0],2),4);
  A.equal(R.lowerBound(E.initial(geo),E.initial(geo==='queen'?'straight':'queen')),Infinity);
 }
});
test('repetition counterexample remains distinguished at all global orientations',()=>{
 for(const [input,expected] of [[ce.fresh,'loss'],[ce.repeated,'draw']]){
  for(let g=0;g<4;g++){
   const q={state:Q.transform(input.state,g),history:input.history.map(k=>E.key(Q.transform(T.parse(k),g)))};
   const c=R.prove(q,{depth:2,nodes:5000});
   A.equal(c.result,expected);A.equal(R.verify(c),true);audit(c);
   if(g===0){
    for(const reduce of [false,true])for(const symmetry of [false,true]){
     const ab=R.prove(q,{depth:2,nodes:5000,reduce,symmetry});
     A.equal(ab.result,expected);A.equal(R.verify(ab),true);audit(ab);
    }
   }
  }
 }
});
test('whole-context symmetry and exact horizon cutoffs',()=>{
 const s=E.initial('queen'),k=E.key(s);
 const a=new Map([[k,1]]),b=new Map([[k,2]]),c=new Map([[k,3]]);
 A.equal(R.context(s,a,3).id,R.context(s,b,3).id);
 A.notEqual(R.context(s,a,4).id,R.context(s,b,4).id);
 A.notEqual(R.context(s,a,0).id,R.context(s,c,0).id);
 A.equal(R.context(s,a,7).retained,0);A.equal(R.context(s,a,8).retained,1);
 const h=T.history(ce.repeated),baseline=R.context(h.s,h.counts,2);
 for(let g=0;g<4;g++){
  const q=Q.transform(h.s,g),counts=new Map([...h.counts].map(([k,n])=>[E.key(Q.transform(T.parse(k),g)),n]));
  A.equal(R.context(q,counts,2).id,baseline.id);
 }
});
test('bounded ablations agree with original solver and retain all legal obligations',()=>{
 for(const geo of ['queen','straight']){
  const s=E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,geo);
  for(const q of [E.initial(geo),s,E.fastApply(s,E.legal(s)[0])]){
   const baseline=T.prove({state:q},{depth:2,nodes:5000});
   for(const reduce of [false,true])for(const symmetry of [false,true]){
    const c=R.prove({state:q},{depth:2,nodes:5000,reduce,symmetry});
    A.equal(c.result,baseline.result);A.equal(R.verify(c),c.result!=='unknown');audit(c);
   }
  }
 }
 const c=R.prove({state:E.initial()},{depth:2,nodes:5000});
 A.ok(c.discarded>0);A.equal(c.retained,0);A.ok(c.hits>0);
});
test('invalid history, resource boundaries and deterministic unknown',()=>{
 const q={state:E.initial()};
 for(const nodes of [1,2,10,100]){
  const c=R.prove(q,{depth:3,nodes});
  A.equal(c.result,'unknown');A.ok(c.visited<=nodes);A.equal(R.verify(c),false);
  A.deepEqual(c,R.prove(q,{depth:3,nodes}));
 }
 for(const opts of [{depth:-1},{depth:13},{nodes:0},{nodes:200001},{reduce:1},{symmetry:null}])A.throws(()=>R.prove(q,opts));
 A.throws(()=>R.prove({...q,history:[]}));
});
test('proof DAG mutation, illegal moves, missing obligations and context aliasing rejected',()=>{
 const c=R.prove(ce.fresh,{depth:2,nodes:5000});
 A.equal(c.result,'loss');A.equal(R.verify(c),true);
 for(const mutate of [
  x=>x.entries[0].context='[]',x=>x.entries[0].key='bad',
  x=>x.entries[0].children.pop(),x=>x.entries[0].children[0].id=0,
  x=>x.entries[0].children[0].move.to=99,x=>x.result='draw',
  x=>x.entries.push(structuredClone(x.entries.at(-1))),
  x=>x.reduce=false,x=>x.depth=0,x=>x.history=[],
  x=>x.entries[0].children[0].id=x.entries[0].children[1].id
 ]){const z=structuredClone(c);mutate(z);A.throws(()=>R.verify(z));audit(z,false);}
});
