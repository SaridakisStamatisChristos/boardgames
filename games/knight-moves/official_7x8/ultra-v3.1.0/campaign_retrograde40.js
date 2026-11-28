'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const {spawnSync}=require('node:child_process'),{DatabaseSync}=require('node:sqlite');
const E=require('./engine'),Q=require('./quotient40'),P=require('./packed40'),G=require('./packed_graph40'),{Graph}=require('./external40'),{Retrograde}=require('./retrograde40');
const roots=g=>[E.initial(g),E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,g)];
function worker(kind,geometry,limit,file){
 const rs=roots(geometry),opts={depth:4,limit};
 if(kind==='disk'){
  const graph=new Graph(file,rs,opts);const graphStart=performance.now();graph.run({batch:64});graph.close();
  const graphMs=performance.now()-graphStart,before=fs.statSync(file).size,start=performance.now();
  let r=new Retrograde(file);r.run({maxUnits:Math.min(137,limit)});const checkpoint=r.stats();r.close();
  r=new Retrograde(file);A.deepEqual(r.stats(),checkpoint);
  const stats=r.run();r.close();
  console.log(JSON.stringify({stats,graphMs,retroMs:performance.now()-start,graphBytes:before,totalBytes:fs.statSync(file).size,maxRssKiB:process.resourceUsage().maxRSS,checkpoint:checkpoint.initialized}));
 }else{
  const start=performance.now(),a=(kind==='reference'?Q:G).build(rs,opts);
  fs.writeFileSync(file,JSON.stringify(a));
  console.log(JSON.stringify({ms:performance.now()-start,maxRssKiB:process.resourceUsage().maxRSS,counts:a.counts}));
 }
}
function child(args){
 const p=spawnSync(process.execPath,[__filename,'worker',...args],{encoding:'utf8',maxBuffer:1024*1024});
 A.equal(p.status,0,p.stderr);return JSON.parse(p.stdout);
}
if(process.argv[2]==='worker')worker(process.argv[3],process.argv[4],Number(process.argv[5]),process.argv[6]);
else{
 const dir=process.argv[2];if(!dir)throw Error('Usage: node campaign_retrograde40.js FRESH_OUTPUT');
 fs.mkdirSync(dir,{recursive:true});const rows=[];
 for(const limit of [5000,20000])for(const geo of ['queen','straight']){
  const file=path.resolve(dir,geo+'-'+limit+'.db'),aFile=file+'.reference.json',bFile=file+'.packed.json';
  if(fs.existsSync(file))throw Error('Use fresh directory');
  const disk=child(['disk',geo,String(limit),file]),reference=child(['reference',geo,String(limit),aFile]),packed=child(['packed',geo,String(limit),bFile]);
  A.deepEqual(reference.counts,packed.counts);A.deepEqual(disk.stats.counts,reference.counts);
  const a=JSON.parse(fs.readFileSync(aFile)),b=JSON.parse(fs.readFileSync(bFile));A.deepEqual(a,b);
  const db=new DatabaseSync(file,{readOnly:true});let certified=0;
  try{
   for(const l of db.prepare('SELECT * FROM retro_labels').iterate()){
    const e=a.entries[E.key(P.decode(l.id))];
    if(l.label){A.deepEqual(e,{value:l.label===1?'win':'loss',rank:l.rank});certified++;}
    else if(disk.stats.closed)A.deepEqual(e,{value:'draw',rank:null});
    else A.equal(e,undefined);
   }
  }finally{db.close();}
  const audit=spawnSync(process.env.PYTHON||'python',['audit_retrograde40.py',file],{cwd:__dirname,encoding:'utf8'});A.equal(audit.status,0,audit.stderr);A.deepEqual(JSON.parse(audit.stdout),disk.stats);
  const row={geometry:geo,limit,disk,reference,packed,certified,extraBytes:disk.totalBytes-disk.graphBytes};rows.push(row);
  console.log(JSON.stringify(row));fs.writeFileSync(path.join(dir,'summary.json'),JSON.stringify(rows,null,2));
 }
}
