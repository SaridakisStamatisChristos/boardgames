'use strict';
const test=require('node:test'),A=require('node:assert/strict');
const E=require('./engine'),S=require('./bounded_scoring40');
const {fixtures}=require('./campaign_bounded_scoring40');
function oracle(s,d,p){
 const v=E.outcome(s);
 if(v)return v.winner===p;
 if(!d)return false;
 const a=E.legal(s).map(m=>E.fastApply(s,m));
 return s.turn===p?a.some(q=>oracle(q,d-1,p)):a.every(q=>oracle(q,d-1,p));
}
test('exact shallow results across geometries, owners and terminals',()=>{
 for(const g of ['queen','straight'])for(const s of fixtures(g))for(const p of [0,1])for(let d=0;d<=2;d++){
  const c=S.solve(s,{owner:p,depth:d,nodes:200000});
  A.equal(c.value,oracle(s,d,p));A.ok(c.entries.length<=c.visited);
 }
});
test('carrier release and row bounds',()=>{
 const s=E.state([[0,1,2,3,42],[48,50,51,53,54]],[42,50],0,'straight');
 A.equal(S.lower(s,0),3);
 A.equal(S.leaf(s,3,0),false);
 const q=E.state(s.blocks,[3,50],0,'straight');
 A.equal(S.lower(q,0),2);
 A.equal(S.leaf(q,3,0),null);
});
test('bounded refutation differs from a live outcome',()=>{
 for(const g of ['queen','straight']){
  const s=E.initial(g),c=S.solve(s,{depth:9,nodes:100000});
  A.equal(c.value,false);A.ok(c.entries.length>0);
  A.equal(c.rule,S.RULE);A.equal(c.result,undefined);
  const root=c.entries.find(e=>e.key===E.key(s)&&e.remaining===9);
  A.equal(root.move,null);
  A.ok(c.entries.some(e=>e.move!==null));
 }
});
test('cutoff cannot become a proof; invalid arguments rejected',()=>{
 const s=E.initial('queen'),c=S.solve(s,{depth:15,nodes:1});
 A.equal(c.value,null);A.equal(c.visited,1);A.ok(c.cutoffs>0);A.deepEqual(c.entries,[]);
 for(const opts of [{owner:2},{depth:21},{depth:-1},{nodes:0},{nodes:S.LIMIT+1},{depth:1.5}])A.throws(()=>S.solve(s,opts));
 A.throws(()=>S.solve({...s,balls:[56,52]}));
});
