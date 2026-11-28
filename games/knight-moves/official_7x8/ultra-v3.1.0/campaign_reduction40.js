'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const R=require('./reduction40'),{inputs}=require('./campaign_proof_number40');
function main(dir){
 fs.mkdirSync(dir,{recursive:true});
 const proofs=[],summary=[];
 for(const q of inputs()){
  const input={state:q.state,history:q.history};
  for(const [depth,nodes] of [[2,5000],[3,5000]]){
   const cases=[];
   for(const [reduce,symmetry] of [[false,false],[true,false],[false,true],[true,true]]){
    const t=performance.now(),proof=R.prove(input,{depth,nodes,reduce,symmetry}),ms=performance.now()-t;
    A.equal(R.verify(proof),proof.result!=='unknown');
    cases.push(proof.result);
    proofs.push({id:q.id,result:proof.result,proof});
    summary.push({id:q.id,depth,nodes,reduce,symmetry,ms,result:proof.result,visited:proof.visited,calls:proof.calls,hits:proof.hits,discarded:proof.discarded,retained:proof.retained,full:proof.full,proofNodes:proof.entries.length,cutoff:proof.cutoff});
   }
   if(depth===2)A.equal(new Set(cases).size,1);
   A.ok(new Set(cases.filter(v=>v!=='unknown')).size<=1);
  }
 }
 fs.writeFileSync(path.join(dir,'proofs.json'),JSON.stringify(proofs));
 fs.writeFileSync(path.join(dir,'summary.json'),JSON.stringify(summary,null,2));
 for(const depth of [2,3])for(const [reduce,symmetry] of [[false,false],[true,false],[false,true],[true,true]]){
  const rs=summary.filter(r=>r.depth===depth&&r.reduce===reduce&&r.symmetry===symmetry);
  const sum=k=>rs.reduce((s,r)=>s+r[k],0);
  console.log(JSON.stringify({depth,reduce,symmetry,queries:rs.length,certified:rs.filter(r=>r.result!=='unknown').length,visited:sum('visited'),hits:sum('hits'),discarded:sum('discarded'),retained:sum('retained'),full:sum('full'),ms:sum('ms'),proofNodes:sum('proofNodes'),cutoffs:rs.filter(r=>r.cutoff).length}));
 }
}
if(!process.argv[2])throw Error('Usage: node campaign_reduction40.js OUTPUT');
main(process.argv[2]);
