'use strict';
const test=require('node:test'),A=require('node:assert/strict'),E=require('./engine'),D=require('./dynamic_guard_bdd40'),L=require('./first_nonloss_lab40');
test('complete compatible slice admits scoring escapes missed by restricted predicate',()=>{
 const B=[17,29,35,37,47],W=[24,25,39,44,52];
 const p=D.buildCompatible(B,29,39);
 A.equal(p.value,true);A.equal(p.robustCount,38290);
 A.deepEqual(p.classify(W),{value:true,black:null});
 A.equal(D.build(B,29,39).evaluate(W),false);
});
test('partial symbolic prefix retains sound negatives, never calls surviving layouts proved',()=>{
 const B=[28,29,30,31,32],p=D.buildCompatible(B,30,3);
 A.equal(p.value,null);A.equal(p.robustCount,null);A.equal(p.refutedCount,227699);
 A.deepEqual(p.classify([3,16,22,23,24]),{value:null,black:null});
 const W=[1,2,3,4,5],r=p.classify(W);
 A.equal(r.value,false);A.ok(r.black);
 const record=p.families.find(f=>f.move.kind===r.black.kind&&f.move.from===r.black.from&&f.move.to===r.black.to);
 record.move.to=0;
 A.deepEqual(p.classify(W),r);
 const q=E.state([W,B],[3,30],1,'straight'),z=E.apply(q,r.black);
 A.ok(E.legal(z).every(a=>{const y=E.apply(z,a);return E.winner(y)!==0&&!L.region(y,'barrier');}));
});
test('complete disjoint witness partition and old restricted API',()=>{
 const B=[10,24,27,33,38],p=D.buildCompatible(B,33,29);
 A.equal(p.robustCount,109663);A.equal(p.refutedCount,120637);
 A.deepEqual(p.families.filter(f=>f.refuted).map(f=>f.refuted),[39471,58877,22289]);
 A.equal(D.build(B,33,29).robustCount,93415);
 A.equal(D.buildExactExit(B,33,29).exitCount,6850);
});
test('cutoff before obligations and invalid occupancy cannot imply proof',()=>{
 const p=D.buildCompatible([50,51,52,53,54],52,1,{ops:1});
 A.equal(p.value,null);A.equal(p.robustCount,null);A.deepEqual(p.classify([1,2,3,4,5]),{value:null,black:null});
 A.throws(()=>p.classify([1,1,2,3,4]));
 A.throws(()=>p.classify([1,2,3,4,50]));
});
