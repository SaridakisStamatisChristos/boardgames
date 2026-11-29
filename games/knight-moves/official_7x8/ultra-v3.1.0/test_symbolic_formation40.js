'use strict';
const test=require('node:test'),A=require('node:assert/strict'),F=require('./symbolic_formation40');
test('empty crossing and unguardable adjacent crossing',()=>{
 const a=F.analyze([28,29,30,31,32]);
 A.deepEqual(a.allHome,Array.from({length:6},(_,k)=>F.choose(51,k)));
 A.deepEqual(a.universalWitness,[]);
 const b=F.analyze([21,28,40,41,50]);
 A.deepEqual(b.carrier.find(c=>c.square===28).safe,[0,0,0,0,0,0]);
 A.equal(b.universalWitness,null);
});
test('two guards necessary fixture and universal two-column witness',()=>{
 const a=F.analyze([1,14,24,28,31]);
 A.deepEqual(a.carrier.find(c=>c.square===28).safe,[0,0,2,97,2304,35720]);
 const b=F.analyze([0,2,10,49,51]);
 A.equal(b.cuts.length,2);A.equal(b.universalWitness.length,2);
 for(const c of b.blocks.filter(x=>x>=28))A.equal(F.classify(b.blocks,b.universalWitness,c),true);
});
test('actual blocker on line versus irrelevant blocker and removal',()=>{
 const B=[0,7,28,29,30];
 A.equal(F.classify(B,[],28),false);
 A.equal(F.classify(B,[14],28),true);
 A.equal(F.classify(B,[15],28),false);
 A.equal(F.classify(B,[14,15],28),true);
});
test('strict formation and occupancy validation',()=>{
 for(const a of [[0,1,2,3],[0,1,2,3,3],[0,1,2,3,56],[0,1,2,3,4.5]])A.throws(()=>F.analyze(a));
 const B=[1,2,3,28,29];
 for(const W of [[1],[4,4],[56],[5,6,7,8,9,10]])A.throws(()=>F.classify(B,W,28));
 A.throws(()=>F.classify(B,[],30));A.equal(F.classify(B,[],1),false);
});
