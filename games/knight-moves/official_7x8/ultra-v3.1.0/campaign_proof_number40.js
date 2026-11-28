'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),T=require('./tablebase29'),P=require('./proof_number40');
const ce=require('./evidence/tablebase29/repetition-counterexample.json');
function inputs(){
 const result=[{id:'fresh-counterexample',state:ce.fresh.state,history:ce.fresh.history},{id:'repeated-counterexample',state:ce.repeated.state,history:ce.repeated.history}];
 let seed=0x40b051;const random=n=>(seed=(Math.imul(seed,1664525)+1013904223)>>>0)%n;
 for(const geometry of ['queen','straight']){
  const tactical=E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,geometry);
  for(const [name,state] of [['tactical',tactical],['reply',E.fastApply(tactical,E.legal(tactical)[0])]])
   result.push({id:geometry+'-'+name,state,history:[E.key(state)]});
  let state=E.initial(geometry),history=[E.key(state)];
  for(let ply=0;ply<16;ply++){
   if(ply%3===0)result.push({id:geometry+'-walk-'+ply,state,history:history.slice()});
   if(E.outcome(state))break;
   const legal=E.legal(state);state=E.fastApply(state,legal[random(legal.length)]);history.push(E.key(state));
   if(history.filter(k=>k===E.key(state)).length>=3)break;
  }
 }
 return result;
}
function campaign(dir){
 fs.mkdirSync(dir,{recursive:true});
 const rows=[],summary=[];
 for(const q of inputs()){
  for(const [depth,nodes] of [[2,5000],[3,128],[3,1024],[3,5000]]){
   const input={state:q.state,history:q.history},opts={depth,nodes};
   const begin=performance.now(),proof=P.prove(input,opts),pnsMs=performance.now()-begin;
   const bstart=performance.now(),base=T.prove(input,opts),baselineMs=performance.now()-bstart;
   A.equal(P.verify(proof),proof.result!=='unknown');A.equal(T.verifyProof(base),base.result!=='unknown');
   if(proof.result!=='unknown'&&base.result!=='unknown')A.equal(proof.result,base.result);
   if(depth===2&&base.result!=='unknown')A.equal(proof.result,base.result);
   const certificateNodes=proof.certificates.reduce((sum,c)=>sum+c.entries.length,0);
   rows.push({id:q.id,result:proof.result,completeBudget:depth===2,proof});
   summary.push({id:q.id,geometry:q.state.geometry,depth,nodes,result:proof.result,baseline:base.result,pnsVisited:proof.visited,baselineVisited:base.visited,expanded:proof.expanded,budgetBlocked:proof.budgetBlocked,pnsMs,baselineMs,certificateNodes});
  }
 }
 fs.writeFileSync(path.join(dir,'proofs.json'),JSON.stringify(rows));
 fs.writeFileSync(path.join(dir,'summary.json'),JSON.stringify(summary,null,2));
 for(const [depth,nodes] of [[2,5000],[3,128],[3,1024],[3,5000]]){
  const rs=summary.filter(r=>r.depth===depth&&r.nodes===nodes);
  const sum=k=>rs.reduce((s,r)=>s+r[k],0);
  console.log(JSON.stringify({depth,nodes,queries:rs.length,pnsCertified:rs.filter(r=>r.result!=='unknown').length,baselineCertified:rs.filter(r=>r.baseline!=='unknown').length,pnsVisited:sum('pnsVisited'),baselineVisited:sum('baselineVisited'),pnsMs:sum('pnsMs'),baselineMs:sum('baselineMs'),certificateNodes:sum('certificateNodes')}));
 }
}
if(require.main===module){if(!process.argv[2])throw Error('Usage: node campaign_proof_number40.js OUTPUT');campaign(process.argv[2]);}
module.exports={inputs,campaign};
