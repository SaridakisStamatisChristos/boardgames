'use strict';
const test=require('node:test'),A=require('node:assert/strict');
const E=require('./engine'),C=require('./barrier_closure40'),N=require('./barrier_lemma40'),R=require('./exact_barrier_rank40'),T=require('./anticipatory_threat40');
const q=()=>E.state([[3,16,22,23,24],[28,29,30,31,32]],[3,30],1,'straight');
test('negative lemma imports a complete ranked proof, fail-first order reduces its size',()=>{
 const a=C.solve(q(),{lemmaRounds:3}),b=C.solve(q(),{lemmaRounds:3,lemmaPressure:true});
 A.equal(a.value,false);A.equal(a.entries.length,495);A.equal(a.lemma.imported,495);
 A.equal(b.value,false);A.equal(b.entries.length,47);A.equal(b.lemma.imported,47);
});
test('restricted proof cannot prune an actual White scoring escape',()=>{
 const s=E.state([[24,25,39,44,52],[17,29,35,37,47]],[39,29],1,'straight');
 A.equal(R.solve(s,1).value,false);
 const a=N.create(C.terminal,{rounds:1}).probe(s);
 A.equal(a.value,true);A.deepEqual(a.entries,[]);
 const z=E.apply(s,{kind:'block',from:17,to:22});
 const y=E.apply(z,{kind:'pass',from:39,to:52});
 A.equal(T.barrier(y),false);A.equal(C.terminal(y),true);
});
test('import and probe budgets do not convert unknown to false',()=>{
 for(const opts of [{expansions:1,lemmaRounds:3},{states:1,lemmaRounds:3},{expansions:3,lemmaRounds:3,lemmaVisits:1}]){
  const c=C.solve(q(),opts);A.equal(c.value,null);A.deepEqual(c.entries,[]);A.equal(c.lemma.imported,0);
 }
 for(const opts of [{lemmaRounds:5},{lemmaVisits:250001},{lemmaPressure:1}])A.throws(()=>C.solve(q(),opts));
 A.throws(()=>N.create(C.terminal,{lemmas:4001}));
});
test('old default contract and known positive mirror remain unchanged',()=>{
 const s=E.initial('straight',1),a=C.solve(s),b=C.solve(s,{lemmaRounds:2});
 A.equal(a.value,true);A.equal(b.value,true);A.equal(a.lemma,undefined);
 A.equal(b.lemma.imported,0);A.deepEqual(b.entries,[]);
});
