'use strict';
const {test}=require('node:test'),A=require('node:assert/strict');
const E=require('./engine'),R=require('./relaxed_race40'),T=require('./targeted_pns40');
const ce=require('./evidence/tablebase29/repetition-counterexample.json');
const mid=m=>m.kind+':'+m.from+':'+m.to;
const fixtures=[
 E.state([[6,26,33,43,53],[50,51,52,54,55]],[6,52],0,'queen'),
 E.state([[18,19,29,44,52],[50,51,53,54,55]],[19,53],0,'straight')];
test('exact cooperative opening race: four turns impossible, five reachable',()=>{
 for(const g of ['queen','straight'])for(const p of [0,1]){
  const q=R.position(E.initial(g),p);
  A.equal(R.solve(q,{turns:4}).status,'unreachable');
  const c=R.solve(q,{turns:5});A.equal(c.status,'reachable');A.equal(c.witness.length,5);A.equal(R.verifyWitness(c),true);
  A.equal(R.solve(q,{turns:5,nodes:1}).status,'unknown');
  const bad=structuredClone(c);bad.witness[0].to=99;A.throws(()=>R.verifyWitness(bad));
 }
});
test('stronger bound than row distance on disconnected scoring blocks',()=>{
 for(const state of fixtures){
  const c=R.analyze({state},{depth:1});
  A.equal(c.sides[0].rowLower,1);A.equal(c.sides[0].status,'unreachable');A.equal(c.terminalFree,true);
  const x=R.gated({state},{depth:1,nodes:100});A.equal(x.skipped,true);A.equal(x.result,'unknown');A.deepEqual(x.bounds,[-1,1]);
  A.equal(T.prove({state},{depth:1,nodes:100}).result,'unknown');
 }
});
test('every real move projects to a legal relaxed move along seeded trajectories',()=>{
 let seed=0x4515;
 for(const g of ['queen','straight']){
  let s=E.initial(g);
  for(let i=0;i<30&&!E.outcome(s);i++){
   const p=s.turn,original=R.position(s,p),relaxed=R.moves(original);
   const f=x=>p===0?x:(7-Math.floor(x/7))*7+x%7;
   const legal=E.legal(s);
   for(const m of legal){
    const target={kind:m.kind,from:f(m.from),to:f(m.to)};
    A.ok(relaxed.some(z=>mid(z)===mid(target)));
    A.deepEqual(R.apply(original,target),R.position(E.fastApply(s,m),p));
   }
   seed=(Math.imul(seed,1664525)+1013904223)>>>0;s=E.fastApply(s,legal[seed%legal.length]);
  }
 }
});
test('repetition history, resource cutoffs and fallback never assert a draw',()=>{
 for(const [input,want] of [[ce.fresh,'loss'],[ce.repeated,'draw']]){
  const c=R.gated(input,{depth:2,nodes:20000,raceNodes:1});
  A.equal(c.skipped,false);A.equal(c.result,want);A.equal(T.verify(c.proof),true);
 }
 const c=R.analyze({state:E.initial()},{depth:12,nodes:1});
 A.ok(c.sides.some(x=>x.status==='unknown'));A.equal(c.terminalFree,false);
 for(const opts of [{turns:7},{turns:-1},{nodes:0},{nodes:200001}])A.throws(()=>R.solve(R.position(E.initial(),0),opts));
 A.throws(()=>R.analyze({state:E.initial(),history:[]}));
});
module.exports={fixtures};
