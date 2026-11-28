'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),Q=require('./quotient40'),R=require('./relaxed_race40'),X=require('./targeted_pns40');
const {inputs}=require('./campaign_proof_number40');
function opening(g){
 const s=E.initial(g),history=[E.key(s)],groups=new Map();
 for(const m of E.legal(s)){
  const q=E.fastApply(s,m),id=Q.canonical(q).k;
  if(!groups.has(id))groups.set(id,{id:g+'-branch-'+groups.size,state:q,history:[...history,E.key(q)]});
 }
 A.equal(groups.size,9);
 return [{id:g+'-opening',state:s,history},...groups.values()];
}
function campaign(dir){
 fs.mkdirSync(dir,{recursive:true});
 const rows=[],summaries=[],jobs=inputs().map(q=>({q,depth:2}));
 const fixtures=[
 E.state([[6,26,33,43,53],[50,51,52,54,55]],[6,52],0,'queen'),
 E.state([[18,19,29,44,52],[50,51,53,54,55]],[19,53],0,'straight')];
 for(const state of fixtures)for(const depth of [1,3])jobs.push({q:{id:state.geometry+'-disconnected',state},depth});
 for(const g of ['queen','straight'])for(const q of opening(g))for(const depth of [8,12])jobs.push({q,depth});
 for(const {q,depth} of jobs){
  const input={state:q.state,history:q.history},opts={depth,nodes:3000,raceNodes:20000};
  const start=performance.now(),gated=R.gated(input,opts),ms=performance.now()-start;
  const t=performance.now(),baseline=X.prove(input,opts),baselineMs=performance.now()-t;
  A.equal(X.verify(baseline),baseline.certificates.length>0);
  A.equal(gated.result,baseline.result);
  A.deepEqual(gated.bounds,baseline.bounds);
  rows.push({id:q.id,...gated,baseline});
  summaries.push({id:q.id,depth,skipped:gated.skipped,result:gated.result,raceVisited:gated.race.sides.reduce((n,x)=>n+x.visited,0),
   extraBounds:gated.race.sides.filter(x=>x.status==='unreachable'&&x.rowLower<=x.turns).length,
   unknownSides:gated.race.sides.filter(x=>x.status==='unknown').length,baselineVisited:baseline.visited,
   gatedVisited:gated.proof?.visited??0,ms,baselineMs});
 }
 fs.writeFileSync(path.join(dir,'summary.json'),JSON.stringify(summaries,null,2));
 fs.writeFileSync(path.join(dir,'proofs.json'),JSON.stringify(rows));
 for(const depth of [1,2,3,8,12]){
  const rs=summaries.filter(r=>r.depth===depth),sum=k=>rs.reduce((n,r)=>n+r[k],0);
  console.log(JSON.stringify({depth,queries:rs.length,skipped:rs.filter(r=>r.skipped).length,extraBounds:sum('extraBounds'),unknownSides:sum('unknownSides'),raceVisited:sum('raceVisited'),baselineVisited:sum('baselineVisited'),gatedVisited:sum('gatedVisited'),ms:sum('ms'),baselineMs:sum('baselineMs')}));
 }
}
if(!process.argv[2])throw Error('Usage: node campaign_relaxed_race40.js OUTPUT');
campaign(process.argv[2]);
