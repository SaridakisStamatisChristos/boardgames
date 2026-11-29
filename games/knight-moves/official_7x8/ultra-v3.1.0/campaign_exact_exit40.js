'use strict';
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),A=require('node:assert/strict');
const E=require('./engine'),D=require('./dynamic_guard_bdd40'),T=require('./anticipatory_threat40'),R=require('./exact_barrier_rank40');
const CASES=[
 [[50,51,52,53,54],52,1,230300,230300,230300,230300],
 [[1,14,24,28,31],28,3,2209,2209,1201,1194],
 [[10,24,27,33,38],33,29,230300,230300,10889,6850],
 [[13,31,35,38,50],31,16,230300,230300,79696,40997],
 [[21,28,40,41,50],28,3,0,0,0,0],
 [[28,29,30,31,32],30,3,230300,47,8,1],
 [[14,21,30,38,52],52,1,230300,230300,186130,186130],
 [[7,21,28,40,52],52,1,230300,230300,217650,217650],
 [[7,29,30,31,32],31,3,230300,1,1,1]
];
const LIMIT=10000;
function reference(q){
 return T.eligible(q)&&E.legal(q).every(b=>{
  const z=E.fastApply(q,b);
  return E.legal(z).some(a=>{
   const y=E.fastApply(z,a);
   return T.barrier(y)&&(E.winner(y)===0||T.eligible(y));
  });
 });
}
function run(binary,args,input){
 const p=cp.spawnSync(binary,args,{input,encoding:'utf8',timeout:600000,maxBuffer:32*1024*1024});
 A.equal(p.status,0,p.stderr||String(p.error));
 return p.stdout.trim().split('\n').filter(Boolean).map(JSON.parse);
}
function campaign(dir,oracle,ranked){
 fs.mkdirSync(dir,{recursive:true});
 const native=run(oracle,[],CASES.map(([B,c,w])=>B.concat(c,w).join(' ')).join('\n')+'\n');
 A.equal(native.length,9);
 let seed=2917,checks=0,yes=0;const reports=[],samples=[],refinements=[],regressions=[];
 function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n);}
 for(const [i,[B,c,w,sc,nc,uc,ec]] of CASES.entries()){
  const p=D.buildExactExit(B,c,w),u=D.buildAnticipatory(B,c,w);
  A.equal(p.value,true);A.equal(u.value,true);
  A.equal(p.staticCount,sc);A.equal(p.necessaryCount,nc);A.equal(p.exitCount,ec);A.equal(u.upperCount,uc);
  A.ok(ec<=uc);
  A.deepEqual({total:native[i].total,staticCount:native[i].staticCount,necessaryCount:native[i].necessaryCount,exitCount:native[i].exitCount},{total:230300,staticCount:sc,necessaryCount:nc,exitCount:ec});
  let accepted=0;
  for(let j=0;j<128;j++){
   const pool=Array.from({length:56},(_,i)=>i).filter(x=>x!==w&&!B.includes(x)),W=[w];
   for(let k=0;k<4;k++)W.push(pool.splice(rand(pool.length),1)[0]);
   const q=E.state([W,B],[w,c],1,'straight'),v=reference(q);
   A.equal(p.evaluate(W),v);A.ok(!v||u.evaluate(W));checks++;accepted+=Number(v);
   samples.push({state:q,exit:v,upper:u.evaluate(W)});
  }
  yes+=accepted;
  const {evaluate,initial,...metrics}=p;
  reports.push({B,c,w,...metrics,upperCount:uc,checked:128,accepted,twoCount:native[i].twoCount});
  if(ec<=LIMIT){
   const f=Array.from({length:56},(_,x)=>x).filter(x=>x!==w&&!B.includes(x)),candidates=[];
   for(let a=0;a<47;a++)for(let b=a+1;b<48;b++)for(let j=b+1;j<49;j++)for(let k=j+1;k<50;k++){
    const W=[w,f[a],f[b],f[j],f[k]];
    if(p.evaluate(W))candidates.push(E.state([W,B],[w,c],1,'straight'));
   }
   A.equal(candidates.length,ec);
   const input=candidates.map(q=>q.blocks[0].concat(q.blocks[1],q.balls,2).join(' ')).join('\n')+'\n';
   const rows=candidates.length?run(ranked,['--query'],input):[];
   A.equal(rows.length,candidates.length);
   for(const row of rows){A.ok(row.value===0||row.value===1);A.ok(row.visits>=1&&row.visits<=250000);}
   const count=rows.filter(x=>x.value===1).length;A.equal(count,native[i].twoCount);
   refinements.push({slice:i,rows:candidates.map((q,j)=>({state:q,two:rows[j].value===1,visits:rows[j].visits}))});
  }else A.equal(native[i].twoCount,null);
  if(i===5)for(let x=49;x<56;x++){
   const q=E.state([[3,22,23,24,x],B],[w,c],1,'straight');
   A.equal(u.evaluate(q.blocks[0]),true);A.equal(p.evaluate(q.blocks[0]),false);A.equal(reference(q),false);
   regressions.push(q);
  }
  console.log(JSON.stringify(reports.at(-1)));
 }
 const proofs=[];
 for(const [B,c,W,w,fail] of [[[28,29,30,31,32],30,[3,16,22,23,24],3,3],[[7,29,30,31,32],31,[3,22,23,24,25],3,4]]){
  const q=E.state([W,B],[w,c],1,'straight');
  for(const h of [fail-1,fail]){
   const p=R.solve(q,h);A.equal(p.value,h<fail);proofs.push(p);
   console.log(JSON.stringify({B,c,W,w,rounds:h,value:p.value,visited:p.visited,entries:p.entries.length}));
  }
 }
 const summary={slices:9,total:2072700,upperCount:reports.reduce((n,x)=>n+x.upperCount,0),exitCount:reports.reduce((n,x)=>n+x.exitCount,0),checks,yes,
  exactSlices:refinements.length,exactCandidates:refinements.reduce((n,x)=>n+x.rows.length,0),exactTwo:refinements.reduce((n,x)=>n+x.rows.filter(y=>y.two).length,0),regressions:regressions.length,proofs:proofs.length};
 A.equal(summary.upperCount,725875);A.equal(summary.exitCount,683123);A.equal(summary.checks,1152);A.equal(summary.exactSlices,5);A.equal(summary.exactCandidates,8046);A.equal(summary.regressions,7);
 fs.writeFileSync(path.join(dir,'exact-exit.json'),JSON.stringify({summary,reports,native,samples,refinements,regressions,proofs}));
 console.log(JSON.stringify(summary));
}
if(require.main===module){
 if(process.argv.length!==5)throw Error('Usage: node campaign_exact_exit40.js DIR ORACLE RANKED');
 campaign(process.argv[2],process.argv[3],process.argv[4]);
}
module.exports={campaign,CASES,reference};
