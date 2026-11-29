'use strict';
const test=require('node:test'),A=require('node:assert/strict');
const E=require('./engine'),D=require('./dynamic_guard_bdd40'),R=require('./exact_barrier_rank40');
test('real scoring reachability removes all seven previous false positives',()=>{
 const B=[28,29,30,31,32],p=D.buildExactExit(B,30,3),u=D.buildAnticipatory(B,30,3);
 A.equal(p.value,true);A.equal(p.exitCount,1);A.equal(u.upperCount,8);
 A.equal(p.evaluate([3,16,22,23,24]),true);
 for(let x=49;x<56;x++){const W=[3,22,23,24,x];A.equal(u.evaluate(W),true);A.equal(p.evaluate(W),false);}
});
test('exact general scoring formula and unchanged prior API',()=>{
 const B=[10,24,27,33,38],p=D.buildExactExit(B,33,29);
 A.equal(p.exitCount,6850);A.equal(D.buildAnticipatory(B,33,29).upperCount,10889);
 A.equal(D.build(B,33,29).robustCount,93415);
});
test('exact restricted barrier rank, horizon and cutoff',()=>{
 const q=E.state([[3,16,22,23,24],[28,29,30,31,32]],[3,30],1,'straight');
 const t=R.solve(q,2),f=R.solve(q,3),u=R.solve(q,3,1);
 A.equal(t.value,true);A.equal(f.value,false);A.ok(f.entries.length>0);
 A.equal(u.value,null);A.deepEqual(u.entries,[]);
 A.throws(()=>R.solve(q,6));A.throws(()=>R.solve(q,1,0));
});
test('BDD construction cutoff remains unknown',()=>{
 const p=D.buildExactExit([28,29,30,31,32],30,3,{nodes:1});
 A.equal(p.value,null);A.equal(p.exitCount,null);A.equal(p.evaluate,undefined);
});
