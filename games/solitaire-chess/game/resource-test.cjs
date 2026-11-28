"use strict";
const assert=require("node:assert/strict"),E=require("./engine.js"),P=require("./progress.js");
function verify(E,P){
 const singleton="K...............",unsafe=Number.MAX_SAFE_INTEGER+1;
 assert.throws(()=>E.solve(singleton,true,unsafe),/budget/);
 assert.throws(()=>E.analyze(singleton,true,unsafe),/budget/);
 assert.throws(()=>E.generate(2,true,()=>0,10001),/parameters/);
 let calls=0;
 // A pawn on the bottom rank cannot be produced by reversing a capture.
 assert.equal(E.generate(2,true,()=>calls++%2===0?0:0.99,3),null);
 assert.equal(calls,6);
 let seed=12345678;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
 let exhausted=0,solved=0;
 for(let i=0;i<60;i++){
  const keep=i%2===0,g=E.generate(10,keep,rnd);assert(g);
  const a=E.analyze(g.board,keep,500);
  if(!a.complete){assert.equal(a.visited,500);exhausted++;}
  else assert(a.visited<=500);
  const line=E.solve(g.board,keep,100000);assert(line);assert.equal(line.length,9);
  let b=g.board;for(const [x,y] of line)b=E.apply(b,x,y,keep);
  assert.equal(E.count(b),1);solved++;
 }
 const p=P.create(),q=P.create();
 const clean=p.encode();
 for(const bad of [null,undefined,123,{},clean+"0",clean.slice(1),"x"+clean.slice(1),"f".repeat(clean.length+1000000)]){
  assert.equal(p.merge(bad),false);assert.equal(p.encode(),clean);
 }
 p.merge("f".repeat(clean.length));assert.equal(p.count("atlas"),28000);assert.equal(p.count("census"),380390);
 assert(q.merge(p.encode()));assert.equal(q.encode(),p.encode());
 assert.equal(q.merge(p.encode()),false);
 return {denseBoardsSolved:solved,analysisBudgetExhaustions:exhausted,progressCapacity:408390,invalidSnapshots:8};
}
module.exports=verify;
if(require.main===module)console.log("PASS resource boundaries",JSON.stringify(verify(E,P)));
