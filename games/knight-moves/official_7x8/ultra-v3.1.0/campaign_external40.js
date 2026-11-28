'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
const E=require('./engine'),Q=require('./quotient40'),G=require('./packed_graph40'),{Graph}=require('./external40');
function roots(g){return [E.initial(g),E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,g)];}
function worker(kind,geometry,limit,file){
 const rs=roots(geometry),opts={depth:4,limit},start=performance.now();
 let out;
 if(kind==='disk'){
  let g=new Graph(file,rs,opts);
  g.run({maxExpansions:Math.min(37,limit),batch:8});
  const checkpoint=g.stats();g.close();
  g=new Graph(file,rs,opts);A.deepEqual(g.stats(),checkpoint);
  try{out=g.run({batch:64});}finally{g.close();}
  out.resumeCheckpoint=checkpoint.explored;
  A.equal(fs.statSync(file).size,out.databaseBytes);
 }else{
  const a=(kind==='reference'?Q:G).build(rs,opts);
  out={states:a.states,edges:a.edges,missing:a.missing,closed:a.closed,counts:a.counts};
 }
 const ms=performance.now()-start;
 console.log(JSON.stringify({...out,ms,maxRssKiB:process.resourceUsage().maxRSS,statesPerSecond:out.states/(ms/1000)}));
}
function child(args){
 const p=spawnSync(process.execPath,[__filename,'worker',...args],{encoding:'utf8',maxBuffer:1024*1024});
 if(p.status!==0)throw Error(p.stderr||'worker failed '+p.status);
 return JSON.parse(p.stdout);
}
if(process.argv[2]==='worker')worker(process.argv[3],process.argv[4],Number(process.argv[5]),process.argv[6]);
else{
 const dir=process.argv[2];if(!dir)throw Error('Usage: node campaign_external40.js OUTPUT_DIRECTORY');
 fs.mkdirSync(dir,{recursive:true});
 const rows=[];
 for(const limit of [1000,5000,20000])for(const geo of ['queen','straight']){
  const file=path.resolve(dir,geo+'-'+limit+'.db');
  if(fs.existsSync(file))throw Error('Use a fresh campaign directory');
  const disk=child(['disk',geo,String(limit),file]),reference=child(['reference',geo,String(limit),file]),packed=child(['packed',geo,String(limit),file]);
  for(const key of ['states','edges','missing','closed']){A.equal(disk[key],reference[key]);A.equal(disk[key],packed[key]);}
  A.deepEqual(reference.counts,packed.counts);
  const audit=spawnSync(process.env.PYTHON||'python',['audit_external40.py',file],{cwd:__dirname,encoding:'utf8'});
  A.equal(audit.status,0,audit.stderr);
  const verified=JSON.parse(audit.stdout.slice(audit.stdout.indexOf('{')));
  for(const k of Object.keys(verified))A.equal(verified[k],disk[k],k);
  const row={geometry:geo,limit,disk,reference,packed,bytesPerState:disk.databaseBytes/disk.states,bytesPerEdge:disk.databaseBytes/Math.max(1,disk.edges)};
  rows.push(row);console.log(JSON.stringify(row));
  fs.writeFileSync(path.join(dir,'summary.json'),JSON.stringify(rows,null,2));
 }
}
