'use strict';
// Reproducible, isolated campaign workers; no outcome is published before audit.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),P=require('./packed40'),T=require('./tablebase29'),R=require('./reduction40'),N=require('./proof_number40');
const {Graph}=require('./external40'),{Retrograde}=require('./retrograde40');
const {inputs}=require('./campaign_proof_number40'),{DatabaseSync}=require('node:sqlite');
const {atomicWrite}=require('./io_guard');
function corpus(geometry){
 const q=inputs().filter(x=>x.state.geometry===geometry);
 const tactical=E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,geometry);
 // Deliberately separate opening walks from tactical positions in the manifest.
 const roots=[{id:'opening',state:E.initial(geometry)}, {id:'tactical',state:tactical}];
 for(const x of q.filter(x=>/walk-(3|9|15)$/.test(x.id)))roots.push({id:x.id,state:x.state});
 for(const m of E.legal(tactical).slice(0,4))roots.push({id:'tactical-reply-'+roots.length,state:E.fastApply(tactical,m)});
 const unique=new Map();
 for(const x of roots){const id=P.canonicalId(x.state);if(!unique.has(id))unique.set(id,{...x,packedId:id});}
 return {roots:[...unique.values()],queries:q.filter(x=>/counterexample|tactical|reply|walk-(0|9)$/.test(x.id))};
}
function graph(job,dir){
 const roots=job.roots.map(x=>x.state),file=path.join(dir,'graph.db'),opts={depth:job.depth,limit:job.limit,maxPages:job.maxPages};
 let g=new Graph(file,roots,opts),checkpoint;
 const start=performance.now();
 try{checkpoint=g.run({maxExpansions:Math.min(job.limit,257),batch:64});}finally{g.close();}
 g=new Graph(file,roots,opts);let graphStats;
 try{graphStats=g.run({batch:128});}finally{g.close();}
 const graphMs=performance.now()-start;
 let solver=new Retrograde(file,{maxPages:job.maxPages});
 let partial;const begin=performance.now();
 try{partial=solver.run({maxUnits:Math.min(job.limit,137)});}finally{solver.close();}
 solver=new Retrograde(file,{maxPages:job.maxPages});let solved;
 try{solved=solver.run({batch:1024});}finally{solver.close();}
 A.equal(graphStats.pending,0);A.equal(solved.done,true);
 const db=new DatabaseSync(file,{readOnly:true});
 let rootResults,rankHistogram;
 try{
  rootResults=job.roots.map(x=>{const row=db.prepare('SELECT label,rank FROM retro_labels WHERE id=?').get(x.packedId);
   A.ok(row);return {id:x.id,packedId:x.packedId,value:row.label===1?'win':row.label===2?'loss':solved.closed?'draw':'unknown',rank:row.label?row.rank:null};});
  rankHistogram=db.prepare('SELECT label,rank,count(*) n FROM retro_labels WHERE label<>0 GROUP BY label,rank ORDER BY label,rank').all();
 }finally{db.close();}
 return {graph:graphStats,solved,checkpoint:{graph:checkpoint.explored,retro:partial.initialized},rootResults,rankHistogram,graphMs,retroMs:performance.now()-begin,databaseBytes:fs.statSync(file).size,maxRssKiB:process.resourceUsage().maxRSS};
}
function live(job,dir){
 const engine=job.engine==='pns'?N:R,begin=performance.now();
 const proof=engine.prove(job.input,{depth:job.depth,nodes:job.nodes});
 const ms=performance.now()-begin;A.equal(engine.verify(proof),proof.result!=='unknown');
 atomicWrite(path.join(dir,'proof.json'),JSON.stringify(proof));
 return {result:proof.result,visited:proof.visited,proofNodes:proof.entries?.length??proof.certificates.reduce((s,c)=>s+c.entries.length,0),hits:proof.hits??null,ms,maxRssKiB:process.resourceUsage().maxRSS};
}
if(require.main===module){
 const [cmd,arg,dir]=process.argv.slice(2);
 if(cmd==='corpus')console.log(JSON.stringify(corpus(arg)));
 else if(cmd==='work'){
  const job=JSON.parse(fs.readFileSync(arg,'utf8'));
  const result=job.kind==='graph'?graph(job,dir):job.kind==='live'?live(job,dir):(()=>{throw Error('Unknown job')})();
  console.log(JSON.stringify(result));
 }else throw Error('Usage: certified_campaign40.js corpus GEOMETRY | work JOB_JSON DIR');
}
module.exports={corpus,graph,live};
