'use strict';
const {test}=require('node:test'),A=require('node:assert/strict');
const E=require('./engine'),T=require('./tablebase29'),B=require('./terminal_bounds40'),P=require('./bounded_pns40'),X=require('./tactical_pns40');
const ce=require('./evidence/tablebase29/repetition-counterexample.json');
test('exhaustive mobility certificate',()=>{
 const c=B.census();A.equal(c.minimum,7);A.equal(c.placements,367290);
 A.equal(c.histogram[7],6);A.deepEqual(c.witness,[0,2,4,6]);
});
test('fresh opening has no reachable terminal for seven plies',()=>{
 for(const g of ['queen','straight'])for(const first of [0,1]){
  const s=E.initial(g),h=new Map([[E.key(s),1]]);
  A.equal(B.goalLower(s),9);A.equal(B.repetitionLower(s,h),8);
  for(let d=1;d<=7;d++){
   const p=P.prove({state:s},{depth:d,nodes:5000});
   A.equal(p.result,'unknown');A.equal(p.visited,1);A.equal(p.pruned,1);A.equal(P.verify(p),false);
  }
  const p=P.prove({state:s},{depth:8,nodes:100});
  A.ok(p.visited>1);A.equal(p.result,'unknown');
 }
});
test('third repetition not pruned: explicit legal four-ply pass cycle',()=>{
 for(const g of ['queen','straight']){
  const s=E.initial(g);let q=s;const h=[E.key(s)];
  for(let i=0;i<8;i++){
   const target=i%4<2?(q.turn===0?2:51):(q.turn===0?3:52);
   q=E.apply(q,E.legal(q).find(m=>m.kind==='pass'&&m.to===target));h.push(E.key(q));
   const counts=new Map();for(const k of h)counts.set(k,(counts.get(k)||0)+1);
   A.ok(B.repetitionLower(q,counts)<=8-i-1);
  }
  A.equal(P.prove({state:q,history:h},{depth:1,nodes:1}).result,'draw');
 }
});
test('permanent history regression and ordinary certificates',()=>{
 for(const [input,want] of [[ce.fresh,'loss'],[ce.repeated,'draw']]){
  for(const mode of ['guided','shortcut'])for(const bounded of [false,true]){
   const p=P.prove(input,{depth:2,nodes:5000,mode,bounded});
   A.equal(p.result,want);A.equal(P.verify(p),true);
  }
 }
});
test('bound disabled is identical to tactical baseline and invalid options reject',()=>{
 for(const g of ['queen','straight']){
  const input={state:E.initial(g)},opts={depth:4,nodes:1000,mode:'guided'};
  const a=P.prove(input,{...opts,bounded:false}),b=X.prove(input,opts);
  delete a.bounded;delete a.pruned;A.deepEqual(a,b);
 }
 A.throws(()=>P.prove({state:E.initial()},{bounded:'true'}));
 A.throws(()=>P.prove({state:E.initial()},{depth:13}));
 A.throws(()=>P.prove({state:E.initial()},{nodes:0}));
});
