'use strict';
const test=require('node:test'),A=require('node:assert/strict'),E=require('./engine'),S=require('./compatible_scoring40');
const q=(W,B,c)=>E.state([W,B],[3,c],1,'straight');
test('one-round scoring certificate with all Black actions',()=>{
 const s=q([3,4,6,53,55],[28,29,30,31,32],30),p=S.scoringProof(s,1);
 A.equal(p.value,true);A.equal(p.entries.length,1);
 A.equal(p.entries[0].answers.length,E.legal(s).length);
 for(const a of p.entries[0].answers)A.equal(E.winner(E.apply(E.apply(s,a.black),a.white)),0);
});
test('two-round scoring policy distinct from one-round scoring',()=>{
 const s=q([3,5,6,39,55],[7,29,30,31,32],31);
 A.equal(S.scoringProof(s,1).value,false);A.equal(S.scoringProof(s,2).value,true);
});
test('unknown at cutoff, no partial scoring proof',()=>{
 const s=q([3,5,6,39,55],[7,29,30,31,32],31);
 const p=S.scoringProof(s,2,1);A.equal(p.value,null);A.deepEqual(p.entries,[]);
 A.throws(()=>S.scoringProof(s,0));A.throws(()=>S.scoringProof(s,5));
});
test('a defensive survivor is not automatically a scoring policy',()=>{
 const s=q([3,5,13,54,55],[7,29,30,31,32],31);
 A.equal(S.scoringProof(s,2).value,false);
});
