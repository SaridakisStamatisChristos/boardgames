'use strict';
const test=require('node:test'),A=require('node:assert/strict');
const E=require('./engine'),L=require('./first_nonloss_lab40');
const pass={kind:'pass',from:3,to:1};
test('opening orbit cardinality and all legal opening states in initial regions',()=>{
 A.equal(L.openingOrbits().length,9);
 for(const m of E.legal(E.initial('straight'))){
  const q=E.apply(E.initial('straight'),m);
  for(const name of L.REGIONS)A.equal(L.region(q,name),true);
 }
});
test('roles-reversed rank theorem accepted as safe base, not queen',()=>{
 const s=E.initial('straight',1);
 for(const name of L.REGIONS){
  A.ok(L.region(s,name));const c=L.solve(s,{name,rounds:5,nodes:1});
  A.equal(c.value,true);A.deepEqual(c.entries,[]);
 }
 A.throws(()=>L.solve(E.initial('queen',1)),/straight/);
});
test('near reflection is not closed on an explicit legal paired-board descendant',()=>{
 const q=E.state([[7,12,20,23,51],[2,30,41,42,47]],[7,47],1,'straight');
 A.ok(L.region(q,'rank1'));
 const z=E.apply(q,{kind:'block',from:2,to:11});
 for(const a of E.legal(z)){
  const y=E.apply(z,a);A.notEqual(E.winner(y),0);A.equal(L.region(y,'rank1'),false);
 }
 const c=L.solve(q,{name:'rank1',rounds:1});A.equal(c.value,false);
});
test('proof polarity and budget boundary',()=>{
 const q=E.apply(E.initial('straight'),pass);
 const f=L.solve(q,{name:'shadow1',rounds:2});A.equal(f.value,false);A.ok(f.entries.length>0);
 const t=L.solve(q,{name:'barrier',rounds:2});A.equal(t.value,true);A.ok(t.entries.length>0);
 const u=L.solve(q,{name:'barrier',rounds:5,nodes:1});A.equal(u.value,null);A.equal(u.visited,1);A.deepEqual(u.entries,[]);
 for(const opts of [{name:'invalid'},{rounds:6},{rounds:-1},{nodes:0},{nodes:L.LIMIT+1}])A.throws(()=>L.solve(q,opts));
});
