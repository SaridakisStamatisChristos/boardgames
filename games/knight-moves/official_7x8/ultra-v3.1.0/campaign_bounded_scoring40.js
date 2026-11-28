'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),S=require('./bounded_scoring40');
function fixtures(g){
 return [
  E.initial(g),
  E.state([[1,2,3,4,52],[43,50,51,53,54]],[3,50],0,g),
  E.state([[1,2,3,4,52],[24,50,51,53,54]],[3,50],1,g),
  E.state([[1,2,3,4,52],[43,50,51,53,54]],[52,50],1,g)
 ];
}
function campaign(dir){
 fs.mkdirSync(dir,{recursive:true});
 const rows=[];
 function run(id,state,owner,depth,nodes){
  const start=performance.now(),proof=S.solve(state,{owner,depth,nodes});
  const ms=performance.now()-start;
  if(id.startsWith('opening-')&&depth<=15)A.equal(proof.value,false);
  rows.push({id,proof});
  console.log(JSON.stringify({id,owner,depth,budget:nodes,value:proof.value,visited:proof.visited,
   hits:proof.hits,cacheEntries:proof.cacheEntries,branches:proof.entries.length,ms}));
 }
 for(const g of ['queen','straight']){
  fixtures(g).forEach((s,i)=>{for(const p of [0,1])for(const h of [0,1,2])run('shallow-'+g+'-'+i,s,p,h,200000);});
  for(const h of [9,11,13,15,17])run('opening-'+g,E.initial(g),0,h,h===17?6000000:2200000);
 }
 // Unknown queries never carry a proof. Keep full replayable evidence.
 fs.writeFileSync(path.join(dir,'proofs.json'),JSON.stringify(rows));
}
if(require.main===module){if(!process.argv[2])throw Error('Usage: node campaign_bounded_scoring40.js OUTPUT');campaign(process.argv[2]);}
module.exports={fixtures,campaign};
