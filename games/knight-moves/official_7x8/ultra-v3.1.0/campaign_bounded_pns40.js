'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),T=require('./tablebase29'),Q=require('./quotient40'),B=require('./terminal_bounds40'),P=require('./bounded_pns40');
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
 const summaries=[],proofs=[],work=inputs().map(q=>({q,depth:2,nodes:5000}));
 for(const g of ['queen','straight'])for(const q of opening(g)){
  for(const [depth,nodes] of [[6,5000],[8,20000],[12,60000]])work.push({q,depth,nodes});
 }
 for(const {q,depth,nodes} of work){
  const input={state:q.state,history:q.history},h=T.history(input),rootLower=B.terminalLower(h.s,h.counts);
  const known=new Set();
  for(const bounded of [false,true]){
   const start=performance.now(),proof=P.prove(input,{depth,nodes,bounded}),ms=performance.now()-start;
   A.equal(P.verify(proof),proof.result!=='unknown');
   if(proof.result!=='unknown')known.add(proof.result);
   A.ok(known.size<=1);
   summaries.push({id:q.id,depth,nodes,bounded,rootLower,result:proof.result,visited:proof.visited,expanded:proof.expanded,pruned:proof.pruned,ms});
   proofs.push({id:q.id,bounded,rootLower,result:proof.result,proof});
  }
 }
 fs.writeFileSync(path.join(dir,'summary.json'),JSON.stringify(summaries,null,2));
 fs.writeFileSync(path.join(dir,'proofs.json'),JSON.stringify(proofs));
 fs.writeFileSync(path.join(dir,'census.json'),JSON.stringify(B.census()));
 for(const depth of [2,6,8,12])for(const bounded of [false,true]){
  const rows=summaries.filter(r=>r.depth===depth&&r.bounded===bounded),sum=k=>rows.reduce((n,r)=>n+r[k],0);
  console.log(JSON.stringify({depth,bounded,queries:rows.length,certified:rows.filter(r=>r.result!=='unknown').length,visited:sum('visited'),expanded:sum('expanded'),pruned:sum('pruned'),ms:sum('ms')}));
 }
}
if(!process.argv[2])throw Error('Usage: node campaign_bounded_pns40.js OUTPUT');
campaign(process.argv[2]);
