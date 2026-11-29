'use strict';
const test=require('node:test'),A=require('node:assert/strict'),E=require('./engine'),L=require('./first_nonloss_lab40'),D=require('./barrier_cut40'),C=require('./barrier_closure40');
const fixture=(w,b,balls)=>E.state([w,b],balls,1,'straight'),id=m=>m.kind+':'+m.from+':'+m.to;
test('exact simultaneous cut on all first and second moves',()=>{
 const root=E.initial('straight');
 for(const a of E.legal(root))for(const b of E.legal(E.apply(root,a))){
  const q=E.apply(E.apply(root,a),b);
  const expected=E.legal(q).filter(m=>{const z=E.apply(q,m);return E.winner(z)===0||L.region(z,'barrier');});
  A.deepEqual(D.safeReplies(q).map(id),expected.map(id));
 }
});
test('nonadjacent failure, moving a blocker and unblocking a path',()=>{
 const q=fixture([19,29,41,42,51],[10,24,27,33,38],[29,33]),p=D.predecessor(q);
 A.equal(p.value,false);
 const z=E.apply(q,p.black);
 A.equal(D.adjacencyCross(z),false);A.ok(E.legal(z).length);A.equal(D.safeReplies(z).length,0);
 const a=E.state([[1,2,31,45,52],[10,24,33,38,40]],[31,33],0,'straight');
 A.deepEqual(D.safeReplies(a).map(id),E.legal(a).filter(m=>{const y=E.apply(a,m);return E.winner(y)===0||L.region(y,'barrier');}).map(id));
});
test('closure proof polarities and ranked propagation',()=>{
 const q=fixture([16,19,25,34,37],[13,31,35,38,50],[16,31]);
 A.equal(D.predecessor(q).value,true);
 const c=C.solve(q,{expansions:48,states:5000});A.equal(c.value,false);A.ok(c.entries.length>1);A.ok(c.stats.switches>0);
 const p=fixture([1,2,3,45,52],[50,51,53,54,55],[45,55]);
 A.equal(C.solve(p).value,true);
 A.equal(C.solve(E.initial('straight',1)).reason,'implicit');
});
test('budgets, strict geometry and turn',()=>{
 const q=E.apply(E.initial('straight'),{kind:'pass',from:3,to:1});
 A.equal(C.solve(q,{expansions:0}).value,null);
 A.equal(C.solve(q,{states:1}).reason,'state-budget');
 A.throws(()=>C.solve(E.initial('queen',1)),/straight/);
 A.throws(()=>D.safeReplies(q),/white-turn/);
 for(const opts of [{expansions:-1},{expansions:4001},{states:0},{states:50001}])A.throws(()=>C.solve(q,opts));
});
