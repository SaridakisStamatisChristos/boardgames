'use strict';
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),A=require('node:assert/strict');
const E=require('./engine'),D=require('./dynamic_guard_bdd40'),T=require('./anticipatory_threat40');
const CASES=[
 [[50,51,52,53,54],52,1,230300,230300,230300,230300],
 [[1,14,24,28,31],28,3,2209,2209,2209,1201],
 [[10,24,27,33,38],33,29,230300,230300,93415,10889],
 [[13,31,35,38,50],31,16,230300,230300,230300,79696],
 [[21,28,40,41,50],28,3,0,0,0,0],
 [[28,29,30,31,32],30,3,230300,47,47,8],
 [[14,21,30,38,52],52,1,230300,230300,186130,186130],
 [[7,21,28,40,52],52,1,230300,230300,217650,217650],
 [[7,29,30,31,32],31,3,230300,1,1,1]
];
function exact2(q){
 if(!T.barrier(q)||E.winner(q)!==null)return false;
 for(const b of E.legal(q)){
  const z=E.fastApply(q,b);
  if(!E.legal(z).some(a=>{
   const y=E.fastApply(z,a);
   return T.barrier(y)&&(E.winner(y)===0||D.reference(y));
  }))return false;
 }
 return true;
}
function campaign(dir,binary){
 fs.mkdirSync(dir,{recursive:true});
 const raw=cp.spawnSync(binary,[],{input:CASES.map(([B,c,w])=>B.concat(c,w).join(' ')).join('\n')+'\n',encoding:'utf8',timeout:120000,maxBuffer:1048576});
 A.equal(raw.status,0,raw.stderr);
 const native=raw.stdout.trim().split('\n').map(JSON.parse);A.equal(native.length,CASES.length);
 let seed=2929,checks=0,yes=0;
 function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n);}
 const reports=[],samples=[],exact=[];
 for(const [i,[B,c,w,sc,nc,oc,uc]] of CASES.entries()){
  const p=D.buildAnticipatory(B,c,w),old=D.build(B,c,w);A.equal(p.value,true);A.equal(old.value,true);
  A.equal(p.staticCount,sc);A.equal(p.necessaryCount,nc);A.equal(p.upperCount,uc);A.equal(old.robustCount,oc);
  A.deepEqual(native[i],{total:230300,staticCount:sc,necessaryCount:nc,upperCount:uc});
  A.ok(uc<=nc&&uc<=oc&&oc<=sc);
  let accepted=0;
  for(let j=0;j<256;j++){
   const pool=Array.from({length:56},(_,i)=>i).filter(x=>x!==w&&!B.includes(x)),W=[w];
   for(let k=0;k<4;k++)W.push(pool.splice(rand(pool.length),1)[0]);
   const q=E.state([W,B],[w,c],1,'straight'),v=T.upperReference(q);
   A.equal(p.evaluate(W),v);
   A.equal(old.evaluate(W),D.reference(q));A.ok(!v||old.evaluate(W));
   samples.push({state:q,upper:v,one:old.evaluate(W),eligible:T.eligible(q)});
   checks++;accepted+=Number(v);
  }
  yes+=accepted;
  const {evaluate,initial,...metrics}=p;
  const report={B,c,w,...metrics,oneRoundCount:oc,targets:T.threats(B,c),checked:256,accepted};reports.push(report);console.log(JSON.stringify(report));
  if(i===5||i===8){
   // Mandatory-target necessity excludes all other layouts. Enumerate
   // every occupancy containing the fixed carrier and mandatory targets.
   const fixed=[w,...T.threats(B,c).map(m=>m.to)],pool=Array.from({length:56},(_,x)=>x).filter(x=>!B.includes(x)&&!fixed.includes(x));
   const candidates=fixed.length===5?[fixed]:pool.map(x=>fixed.concat(x));
   const rows=[];
   for(const W of candidates){
    const q=E.state([W,B],[w,c],1,'straight'),u=p.evaluate(W),v=exact2(q);
    A.ok(!v||u);A.ok(old.evaluate(W));rows.push({state:q,upper:u,two:v});
   }
   const surviving=rows.filter(x=>x.two).map(x=>x.state.blocks[0]);
   A.deepEqual(surviving,i===5?[[3,16,22,23,24]]:[[3,22,23,24,25]]);
   A.equal(rows.filter(x=>x.upper).length,uc);
   exact.push({slice:i,rows,surviving});
  }
 }
 const summary={slices:reports.length,total:reports.reduce((n,x)=>n+x.total,0),staticCount:reports.reduce((n,x)=>n+x.staticCount,0),
 necessaryCount:reports.reduce((n,x)=>n+x.necessaryCount,0),oneRoundCount:reports.reduce((n,x)=>n+x.oneRoundCount,0),
 upperCount:reports.reduce((n,x)=>n+x.upperCount,0),checks,yes,exactCandidates:exact.reduce((n,x)=>n+x.rows.length,0),exactSurvivors:2};
 A.deepEqual(summary,{slices:9,total:2072700,staticCount:1614309,necessaryCount:1153757,oneRoundCount:960052,upperCount:725875,checks:2304,yes:812,exactCandidates:48,exactSurvivors:2});
 fs.writeFileSync(path.join(dir,'report.json'),JSON.stringify({summary,reports,samples,native,exact}));
 console.log(JSON.stringify(summary));
}
if(require.main===module){
 if(process.argv.length!==4)throw Error('Usage: node campaign_anticipatory40.js DIR REFERENCE');
 campaign(process.argv[2],process.argv[3]);
}
module.exports={campaign,CASES,exact2};
