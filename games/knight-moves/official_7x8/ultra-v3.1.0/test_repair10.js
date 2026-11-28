'use strict';
const test=require('node:test'),A=require('node:assert/strict'),E=require('./ultra'),R=require('./research');
test('MCTS respects hard node limits, including explicit invalid limits',()=>{
 for(const geometry of ['queen','straight'])for(const first of [0,1]){
  const s=E.initial(geometry,first);
  for(const [nodes,simulations,want] of [[1,10,1],[3,10,3],[10,2,2],[undefined,4,4]]){
   const q=E.mcts(s,{nodes,simulations,ms:10000});A.equal(q.nodes,want);A.equal(q.visits.reduce((a,b)=>a+b.n,0),want);A.equal(q.stopped,false);E.normalize(s,q.move);
  }
  for(const nodes of [0,-1,1.5,NaN,Infinity,null,'2',Number.MAX_SAFE_INTEGER+1])A.throws(()=>E.mcts(s,{nodes,simulations:10}),/Invalid MCTS budget/);
 }
});
test('deterministic self-play recognizes the effective MCTS simulation cap',()=>{
 const p={engine:'mcts',nodes:1,simulations:10};const r=R.play({agents:[p,p],depth:1,plies:6,randomOpening:0,policy:true,ms:30000});A.equal(r.moves.length,6);for(const visits of r.policies)A.equal(visits.reduce((a,b)=>a+b.n,0),1);
 const q=R.duel(p,'native',{pairs:1,depth:1,plies:6});A.equal(q.timeControls.candidate.nodes,1);A.equal(q.timeControls.candidate.simulations,10);
});
test('fractional native deadlines cannot masquerade as equal time controls',()=>{
 const a={engine:'native',ms:1.9},b={engine:'mcts',ms:1.9,simulations:1},opts={pairs:1,depth:1,plies:4,timed:true};A.throws(()=>R.duel(a,b,opts),/Unequal timed budgets/);
 const q=R.duel(a,b,{...opts,allowUnequalTime:true});A.equal(q.timeControls.candidate.ms,1);A.equal(q.timeControls.baseline.ms,1.9);A.equal(q.ms,null);A.equal(q.equalTimeBudget,false);
 const both=R.duel(a,{engine:'native',ms:1.1},opts);A.equal(both.ms,1);A.equal(both.equalTimeBudget,true);
});
