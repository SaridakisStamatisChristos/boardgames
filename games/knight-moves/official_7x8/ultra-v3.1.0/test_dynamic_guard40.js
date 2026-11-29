'use strict';
const test=require('node:test'),A=require('node:assert/strict'),E=require('./engine'),D=require('./dynamic_guard_bdd40');
test('opening static and dynamic occupancy counts agree',()=>{
 const p=D.build([50,51,52,53,54],52,1);
 A.equal(p.value,true);A.equal(p.total,230300);A.equal(p.staticCount,p.total);A.equal(p.robustCount,p.total);
 A.equal(p.evaluate([1,2,3,4,5]),true);
});
test('three mandatory anticipatory guards despite zero static guards',()=>{
 const B=[28,29,30,31,32],p=D.build(B,30,3);
 A.equal(p.staticCount,230300);A.equal(p.robustCount,47);
 const W=[0,3,22,23,24];A.equal(p.evaluate(W),true);
 for(const x of [22,23,24]){
  const y=W.map(z=>z===x?1:z);A.equal(p.initial(y),true);A.equal(p.evaluate(y),false);
  A.equal(D.reference(E.state([y,B],[3,30],1,'straight')),false);
 }
});
test('two-guard static fixture, nonadjacent obstruction and impossible adjacency',()=>{
 let p=D.build([1,14,24,28,31],28,3);A.equal(p.staticCount,2209);A.equal(p.robustCount,2209);
 p=D.build([10,24,27,33,38],33,29);A.equal(p.robustCount,93415);
 A.equal(p.evaluate([19,29,41,42,51]),false);
 p=D.build([21,28,40,41,50],28,3);A.equal(p.staticCount,0);A.equal(p.robustCount,0);
});
test('resource limits are unknown, malformed domains rejected',()=>{
 const B=[50,51,52,53,54];
 for(const opts of [{nodes:1},{ops:1}]){const p=D.build(B,52,1,opts);A.equal(p.value,null);A.equal(p.robustCount,null);A.equal(p.evaluate,undefined);}
 for(const args of [[[1,2,3,4,4],4,0],[B,28,1],[B,52,50],[B,52,55],[B,52,1,{nodes:D.LIMIT+1}],[B,52,1,{ops:0}]])A.throws(()=>D.build(...args));
 const p=D.build(B,52,1);
 for(const W of [[1,2,3,4],[1,1,2,3,4],[1,2,3,4,50],[0,2,3,4,5]])A.throws(()=>p.evaluate(W));
});
