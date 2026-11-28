'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),Q=require('./quotient40'),P=require('./bounded_pns40'),X=require('./targeted_pns40');
const {inputs}=require('./campaign_proof_number40');
function opening(g){
 const s=E.initial(g),history=[E.key(s)],groups=new Map();
 for(const m of E.legal(s)){
  const q=E.fastApply(s,m),id=Q.canonical(q).k;
  if(!groups.has(id))groups.set(id,{id:g+'-branch-'+groups.size,state:q,history:[...history,E.key(q)]});
 }
 return [{id:g+'-opening',state:s,history},...groups.values()];
}
function campaign(dir){
 fs.mkdirSync(dir,{recursive:true});
 const summaries=[],proofs=[];
 const workloads=inputs().flatMap(q=>[{q,depth:2,nodes:100,completeBudget:false},{q,depth:2,nodes:20000,completeBudget:true}]);
 for(const g of ['queen','straight'])for(const q of opening(g)){
  workloads.push({q,depth:8,nodes:20000,completeBudget:false},{q,depth:12,nodes:60000,completeBudget:false});
 }
 for(const {q,depth,nodes,completeBudget} of workloads){
  const input={state:q.state,history:q.history};
  let lo=-1,hi=1;
  for(const mode of ['baseline','guided','balanced']){
   const start=performance.now(),proof=mode==='baseline'?P.prove(input,{depth,nodes}):X.prove(input,{depth,nodes,mode});
   const ms=performance.now()-start;
   A.equal(mode==='baseline'?P.verify(proof):X.verify(proof),proof.certificates.length>0);
   const v=proof.result,bounds=proof.bounds??(v==='unknown'?[-1,1]:[v==='win'?1:v==='loss'?-1:0,v==='win'?1:v==='loss'?-1:0]);
   lo=Math.max(lo,bounds[0]);hi=Math.min(hi,bounds[1]);A.ok(lo<=hi);
   summaries.push({id:q.id,mode,depth,nodes,result:v,bounds,visited:proof.visited,expanded:proof.expanded,pruned:proof.pruned,deepest:proof.deepest??null,terminalLeaves:proof.terminalLeaves??null,heuristicCalls:proof.heuristicCalls??null,ms,certificateNodes:proof.certificates.reduce((n,c)=>n+c.entries.length,0)});
   proofs.push({id:q.id,mode,result:v,completeBudget,proof});
  }
 }
 fs.writeFileSync(path.join(dir,'summary.json'),JSON.stringify(summaries,null,2));
 fs.writeFileSync(path.join(dir,'proofs.json'),JSON.stringify(proofs));
 for(const [depth,nodes] of [[2,100],[2,20000],[8,20000],[12,60000]])for(const mode of ['baseline','guided','balanced']){
  const rows=summaries.filter(r=>r.depth===depth&&r.nodes===nodes&&r.mode===mode),sum=k=>rows.reduce((n,r)=>n+(r[k]??0),0);
  console.log(JSON.stringify({depth,nodes,mode,queries:rows.length,certified:rows.filter(r=>r.result!=='unknown').length,tightened:rows.filter(r=>r.bounds[0]>-1||r.bounds[1]<1).length,visited:sum('visited'),expanded:sum('expanded'),pruned:sum('pruned'),maxDepth:mode==='baseline'?null:Math.max(...rows.map(r=>r.deepest)),terminalLeaves:mode==='baseline'?null:sum('terminalLeaves'),heuristicCalls:mode==='baseline'?null:sum('heuristicCalls'),ms:sum('ms'),certificateNodes:sum('certificateNodes')}));
 }
}
if(!process.argv[2])throw Error('Usage: node campaign_targeted_pns40.js OUTPUT');
campaign(process.argv[2]);
