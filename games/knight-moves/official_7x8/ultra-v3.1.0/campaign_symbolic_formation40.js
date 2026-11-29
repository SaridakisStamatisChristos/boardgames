'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const cp=require('node:child_process'),E=require('./engine'),F=require('./symbolic_formation40');
function campaign(dir,binary){
 fs.mkdirSync(dir,{recursive:true});
 let seed=4359;function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n);}
 const totals={formations:0,carriers:0,impossible:0,minimum:[0,0,0,0,0,0],universal:[0,0,0,0],represented:0,safe:0,checks:0};
 const formations=[];
 for(let i=0;i<2048;i++){
  const pool=Array.from({length:56},(_,i)=>i),B=[];
  for(let j=0;j<5;j++)B.push(pool.splice(rand(pool.length),1)[0]);
  const a=F.analyze(B);formations.push(a);totals.formations++;
  const u=a.allHome.findIndex(x=>x>0);totals.universal[u<0?3:u]++;
  for(const c of a.carrier.filter(x=>x.square>=28)){
   totals.carriers++;totals.represented+=F.choose(51,5);totals.safe+=c.safe[5];
   const min=c.safe.findIndex(x=>x>0);if(min<0)totals.impossible++;else totals.minimum[min]++;
   A.ok(min<=2);
  }
  if(a.universalWitness!==null){
   A.equal(a.universalWitness.length,u);
   for(const c of B.filter(x=>x>=28))A.equal(F.classify(B,a.universalWitness,c),true);
  }else A.equal(u,-1);
  for(let j=0;j<8;j++){
   const P=pool.slice(),W=[];for(let k=0;k<5;k++)W.push(P.splice(rand(P.length),1)[0]);
   const ca=B[rand(5)],ball=W.find(x=>x<49)??W[0];
   if(E.goal(1,ca)&&E.goal(0,ball))continue;
   const q=E.state([W,B],[ball,ca],1,'straight');
   const want=ca>=28&&!E.routes(q,1).some(p=>p.at(-1)<28);
   A.equal(F.classify(B,W,ca),want);totals.checks++;
  }
 }
 const input=formations.map(a=>a.blocks.join(' ')).join('\n')+'\n';
 const run=cp.spawnSync(binary,['--query'],{input,encoding:'utf8',maxBuffer:16*1024*1024});
 A.equal(run.status,0,run.stderr);
 const rows=run.stdout.trim().split('\n').map(JSON.parse);A.equal(rows.length,formations.length);
 for(let i=0;i<rows.length;i++){
  A.deepEqual(rows[i].carrier,formations[i].carrier.map(c=>c.safe));
  A.deepEqual(rows[i].allHome,formations[i].allHome);
 }
 A.deepEqual(totals,{formations:2048,carriers:5107,impossible:95,minimum:[3244,1692,76,0,0,0],
   universal:[887,963,115,83],represented:11996649420,safe:8845577400,checks:16384});
 console.log(JSON.stringify({...totals,nativePerFormationMatches:rows.length}));
 fs.writeFileSync(path.join(dir,'sample.json'),JSON.stringify({totals,formations}));
}
if(require.main===module){
 if(process.argv.length!==4)throw Error('Usage: node campaign_symbolic_formation40.js DIR BINARY');
 campaign(process.argv[2],process.argv[3]);
}
module.exports={campaign};
