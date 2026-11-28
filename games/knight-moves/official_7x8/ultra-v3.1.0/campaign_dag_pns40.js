'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),Q=require('./quotient40'),D=require('./dag_pns40'),P=require('./proof_number40'),R=require('./reduction40');
const {inputs}=require('./campaign_proof_number40');
function opening(geometry){
 const s=E.initial(geometry),history=[E.key(s)],groups=new Map();
 for(const m of E.legal(s)){
  const q=E.fastApply(s,m),id=Q.canonical(q).k;
  if(!groups.has(id))groups.set(id,{id:geometry+'-branch-'+groups.size,state:q,history:[...history,E.key(q)]});
 }
 return [{id:geometry+'-opening',state:s,history},...groups.values()];
}
function main(dir){
 fs.mkdirSync(dir,{recursive:true});
 const proofs=[],summary=[];
 const workload=inputs().map(q=>({q,depth:2,nodes:5000,completeBudget:true}));
 for(const geometry of ['queen','straight'])for(const q of opening(geometry)){
  for(const [depth,nodes] of [[6,5000],[8,20000]])workload.push({q,depth,nodes,completeBudget:false});
 }
 for(const {q,depth,nodes,completeBudget} of workload){
  const input={state:q.state,history:q.history},opts={depth,nodes};
  const known=new Set();
  for(const [engine,order,solver] of [['tree-pns',null,P],['reduced-dfs',null,R],['dag-pns','natural',D],['dag-pns','progress',D]]){
   const begin=performance.now(),proof=solver.prove(input,order?{...opts,order}:opts),ms=performance.now()-begin;
   const verified=solver.verify(proof);
   A.equal(verified,engine==='dag-pns'?proof.certificates.length>0:proof.result!=='unknown');
   if(proof.result!=='unknown')known.add(proof.result);
   A.ok(known.size<=1);
   const bounds=proof.bounds??(proof.result==='unknown'?[-1,1]:[proof.result==='loss'?-1:proof.result==='win'?1:0,proof.result==='loss'?-1:proof.result==='win'?1:0]);
   const certNodes=proof.entries?.length??proof.certificates.reduce((n,c)=>n+c.entries.length,0);
   summary.push({id:q.id,engine,order,depth,nodes,result:proof.result,bounds,visited:proof.visited,ms,certNodes,reused:proof.reused??proof.hits??0});
   // Preserve the actual proof from every engine, not merely the new engine.
   proofs.push({id:q.id,engine,order,result:proof.result,completeBudget,proof});
  }
 }
 fs.writeFileSync(path.join(dir,'summary.json'),JSON.stringify(summary,null,2));
 fs.writeFileSync(path.join(dir,'proofs.json'),JSON.stringify(proofs));
 for(const depth of [2,6,8])for(const [engine,order] of [['tree-pns',null],['reduced-dfs',null],['dag-pns','natural'],['dag-pns','progress']]){
  const rows=summary.filter(r=>r.depth===depth&&r.engine===engine&&r.order===order);
  const sum=k=>rows.reduce((n,r)=>n+r[k],0);
  console.log(JSON.stringify({depth,engine,order,queries:rows.length,certified:rows.filter(r=>r.result!=='unknown').length,tightened:rows.filter(r=>r.bounds[0]>-1||r.bounds[1]<1).length,visited:sum('visited'),reused:sum('reused'),ms:sum('ms'),certNodes:sum('certNodes')}));
 }
}
if(!process.argv[2])throw Error('Usage: node campaign_dag_pns40.js OUTPUT');
main(process.argv[2]);
