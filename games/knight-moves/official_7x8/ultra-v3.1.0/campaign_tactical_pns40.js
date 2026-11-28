'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),Q=require('./quotient40'),P=require('./proof_number40'),X=require('./tactical_pns40');
const {inputs}=require('./campaign_proof_number40');
function opening(geometry){
 const s=E.initial(geometry),history=[E.key(s)],groups=new Map();
 for(const m of E.legal(s)){
  const q=E.fastApply(s,m),id=Q.canonical(q).k;
  if(!groups.has(id))groups.set(id,{id:geometry+'-branch-'+groups.size,state:q,history:[...history,E.key(q)]});
 }
 return [{id:geometry+'-opening',state:s,history},...groups.values()];
}
function campaign(dir){
 fs.mkdirSync(dir,{recursive:true});
 const summaries=[],proofs=[];
 const workloads=inputs().flatMap(q=>[{q,depth:2,nodes:100,completeBudget:false},{q,depth:2,nodes:5000,completeBudget:true}]);
 for(const g of ['queen','straight'])for(const q of opening(g)){
  workloads.push({q,depth:8,nodes:20000,completeBudget:false},{q,depth:12,nodes:60000,completeBudget:false});
 }
 for(const {q,depth,nodes,completeBudget} of workloads){
  const input={state:q.state,history:q.history},known=new Set();
  for(const mode of ['baseline','shortcut','guided']){
   const start=performance.now(),proof=mode==='baseline'?P.prove(input,{depth,nodes}):X.prove(input,{depth,nodes,mode});
   const ms=performance.now()-start;
   A.equal(P.verify(proof),proof.result!=='unknown');
   if(proof.result!=='unknown')known.add(proof.result);
   A.ok(known.size<=1);
   const certificateNodes=proof.certificates.reduce((n,c)=>n+c.entries.length,0);
   summaries.push({id:q.id,mode,depth,nodes,result:proof.result,visited:proof.visited,ms,certificateNodes,shortcutWins:proof.shortcutWins??0,eagerReplies:proof.eagerReplies??0});
   proofs.push({id:q.id,mode,result:proof.result,completeBudget,proof});
  }
 }
 fs.writeFileSync(path.join(dir,'summary.json'),JSON.stringify(summaries,null,2));
 fs.writeFileSync(path.join(dir,'proofs.json'),JSON.stringify(proofs));
 for(const [depth,nodes] of [[2,100],[2,5000],[8,20000],[12,60000]])for(const mode of ['baseline','shortcut','guided']){
  const rows=summaries.filter(r=>r.depth===depth&&r.nodes===nodes&&r.mode===mode),sum=k=>rows.reduce((n,r)=>n+r[k],0);
  console.log(JSON.stringify({depth,nodes,mode,queries:rows.length,certified:rows.filter(r=>r.result!=='unknown').length,visited:sum('visited'),ms:sum('ms'),certificateNodes:sum('certificateNodes'),shortcutWins:sum('shortcutWins'),eagerReplies:sum('eagerReplies')}));
 }
}
if(!process.argv[2])throw Error('Usage: node campaign_tactical_pns40.js OUTPUT');
campaign(process.argv[2]);
