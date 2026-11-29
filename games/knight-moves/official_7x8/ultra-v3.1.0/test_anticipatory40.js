'use strict';
const test=require('node:test'),A=require('node:assert/strict'),E=require('./engine'),D=require('./dynamic_guard_bdd40'),T=require('./anticipatory_threat40');
const {exact2}=require('./campaign_anticipatory40');
test('mandatory four-target maximum fixture and one legal occupancy',()=>{
 const B=[7,29,30,31,32],c=31,w=3;
 A.deepEqual(T.threats(B,c).map(x=>x.to),[22,23,24,25]);
 const p=D.buildAnticipatory(B,c,w);
 A.equal(p.value,true);A.equal(p.staticCount,230300);A.equal(p.necessaryCount,1);A.equal(p.upperCount,1);
 const W=[3,22,23,24,25];A.equal(p.evaluate(W),true);A.equal(exact2(E.state([W,B],[w,c],1,'straight')),true);
});
test('two-round upper relaxation is not exact; exact unique survivor',()=>{
 const B=[28,29,30,31,32],p=D.buildAnticipatory(B,30,3);
 A.equal(p.necessaryCount,47);A.equal(p.upperCount,8);
 for(const x of [16,49,50,51,52,53,54,55]){
  const W=[3,22,23,24,x],q=E.state([W,B],[3,30],1,'straight');
  A.equal(p.evaluate(W),true);A.equal(T.upperReference(q),true);
  A.equal(exact2(q),x===16);
 }
});
test('upper bound narrows previous predicate without changing it',()=>{
 const B=[10,24,27,33,38],p=D.buildAnticipatory(B,33,29),o=D.build(B,33,29);
 A.equal(p.upperCount,10889);A.equal(o.robustCount,93415);A.equal(o.upperCount,undefined);
 A.equal(T.threats(B,33).length,0);
 const q=E.state([[19,29,41,42,51],B],[29,33],1,'straight');
 A.equal(T.eligible(q),true);A.equal(p.evaluate(q.blocks[0]),false);
});
test('budget exhaustion and malformed domains',()=>{
 const B=[50,51,52,53,54];
 for(const opts of [{nodes:1},{ops:1}]){const p=D.buildAnticipatory(B,52,1,opts);A.equal(p.value,null);A.equal(p.upperCount,null);A.equal(p.evaluate,undefined);}
 A.throws(()=>D.buildAnticipatory(B,52,50));
 A.throws(()=>T.threats([1,2,3,3,28],28));
 A.throws(()=>T.threats(B,29));
 A.throws(()=>D.buildAnticipatory(B,52,1,{nodes:D.LIMIT+1}));
});
