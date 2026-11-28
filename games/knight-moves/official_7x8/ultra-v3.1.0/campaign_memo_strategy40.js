'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),Q=require('./quotient40'),X=require('./targeted_pns40'),M=require('./memo_strategy40');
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
 const rows=[],proofs=[],jobs=inputs().map(q=>({q,depth:2,nodes:20000,completeBudget:true}));
 for(const g of ['queen','straight'])for(const q of opening(g)){
  jobs.push({q,depth:8,nodes:5000,completeBudget:false},{q,depth:12,nodes:20000,completeBudget:false});
 }
 for(const {q,depth,nodes,completeBudget} of jobs){
  const input={state:q.state,history:q.history};let lo=-1,hi=1;
  for(const mode of ['guided','normalized','memo']){
   const start=performance.now();
   const proof=mode==='guided'?X.prove(input,{depth,nodes}):M.prove(input,{depth,nodes,memo:mode==='memo'});
   const ms=performance.now()-start;
   A.equal((mode==='guided'?X:M).verify(proof),proof.certificates.length>0);
   lo=Math.max(lo,proof.bounds[0]);hi=Math.min(hi,proof.bounds[1]);A.ok(lo<=hi);
   rows.push({id:q.id,mode,depth,nodes,result:proof.result,bounds:proof.bounds,visited:proof.visited,expanded:proof.expanded,pruned:proof.pruned,deepest:proof.deepest,terminalLeaves:proof.terminalLeaves,failedHits:proof.failedHits??0,provedHits:proof.provedHits??0,cacheEntries:proof.cacheEntries??0,cutoffs:proof.cutoffs??null,heuristicCalls:proof.heuristicCalls,ms,proofNodes:proof.certificates.reduce((n,c)=>n+c.entries.length,0)});
   proofs.push({id:q.id,mode,completeBudget,result:proof.result,proof});
  }
 }
 fs.writeFileSync(path.join(dir,'summary.json'),JSON.stringify(rows,null,2));
 fs.writeFileSync(path.join(dir,'proofs.json'),JSON.stringify(proofs));
 for(const depth of [2,8,12])for(const mode of ['guided','normalized','memo']){
  const rs=rows.filter(r=>r.depth===depth&&r.mode===mode),sum=k=>rs.reduce((n,r)=>n+(r[k]??0),0);
  console.log(JSON.stringify({depth,mode,queries:rs.length,certified:rs.filter(r=>r.result!=='unknown').length,tightened:rs.filter(r=>r.bounds[0]>-1||r.bounds[1]<1).length,visited:sum('visited'),expanded:sum('expanded'),pruned:sum('pruned'),failedHits:sum('failedHits'),provedHits:sum('provedHits'),cacheEntries:sum('cacheEntries'),terminalLeaves:sum('terminalLeaves'),heuristicCalls:sum('heuristicCalls'),ms:sum('ms'),proofNodes:sum('proofNodes')}));
 }
}
if(!process.argv[2])throw Error('Usage: node campaign_memo_strategy40.js OUTPUT');
campaign(process.argv[2]);
