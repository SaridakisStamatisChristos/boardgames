'use strict';
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),A=require('node:assert/strict');
const E=require('./engine'),D=require('./dynamic_guard_bdd40');
const CASES=[
 [[50,51,52,53,54],52,1,230300,230300],
 [[1,14,24,28,31],28,3,2209,2209],
 [[10,24,27,33,38],33,29,230300,93415],
 [[13,31,35,38,50],31,16,230300,230300],
 [[21,28,40,41,50],28,3,0,0],
 [[28,29,30,31,32],30,3,230300,47],
 [[14,21,30,38,52],52,1,230300,186130],
 [[7,21,28,40,52],52,1,230300,217650]
];
function campaign(dir,binary){
 fs.mkdirSync(dir,{recursive:true});
 const raw=cp.spawnSync(binary,[],{input:CASES.map(([B,c,w])=>B.concat(c,w).join(' ')).join('\n')+'\n',encoding:'utf8',timeout:120000,maxBuffer:1048576});
 A.equal(raw.status,0,raw.stderr);
 const native=raw.stdout.trim().split('\n').map(JSON.parse);A.equal(native.length,CASES.length);
 let seed=2929,checks=0,yes=0,staticCount=0,robustCount=0,total=0;
 function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n);}
 const reports=[],samples=[];
 for(const [i,[B,c,w,sc,rc]] of CASES.entries()){
  const p=D.build(B,c,w);A.equal(p.value,true);
  A.equal(p.staticCount,sc);A.equal(p.robustCount,rc);
  A.deepEqual(native[i],{total:p.total,staticCount:sc,robustCount:rc});
  let accepted=0;
  for(let j=0;j<256;j++){
   const pool=Array.from({length:56},(_,i)=>i).filter(x=>x!==w&&!B.includes(x)),W=[w];
   for(let k=0;k<4;k++)W.push(pool.splice(rand(pool.length),1)[0]);
   const q=E.state([W,B],[w,c],1,'straight'),v=D.reference(q);
   A.equal(p.evaluate(W),v);
   A.equal(p.initial(W),!E.routes(q,1).some(a=>a.at(-1)<28));
   samples.push({state:q,value:v,static:p.initial(W)});
   checks++;accepted+=Number(v);
  }
  total+=p.total;staticCount+=sc;robustCount+=rc;yes+=accepted;
  const {evaluate,initial,...metrics}=p;
  const report={B,c,w,...metrics,checked:256,accepted};reports.push(report);console.log(JSON.stringify(report));
 }
 // Prove the compact 47-layout description by complete domain comparison,
 // and replay all 47 positive witnesses with the concrete rules engine.
 const B=CASES[5][0],c=30,w=3,p=D.build(B,c,w);
 const free=Array.from({length:56},(_,i)=>i).filter(x=>x!==w&&!B.includes(x));
 let formulaChecks=0,formulaAccepted=0;
 for(let i=0;i<47;i++)for(let j=i+1;j<48;j++)for(let k=j+1;k<49;k++)for(let l=k+1;l<50;l++){
  const W=[w,free[i],free[j],free[k],free[l]],expected=[22,23,24].every(x=>W.includes(x));
  A.equal(p.evaluate(W),expected);formulaChecks++;
  if(expected){A.equal(D.reference(E.state([W,B],[w,c],1,'straight')),true);formulaAccepted++;}
 }
 A.equal(formulaChecks,230300);A.equal(formulaAccepted,47);
 const summary={slices:reports.length,total,staticCount,robustCount,checks,yes,formulaChecks,formulaAccepted};
 A.deepEqual(summary,{slices:8,total:1842400,staticCount:1384009,robustCount:960051,checks:2048,yes:1074,formulaChecks:230300,formulaAccepted:47});
 fs.writeFileSync(path.join(dir,'report.json'),JSON.stringify({summary,reports,samples,native}));
 console.log(JSON.stringify(summary));
}
if(require.main===module){
 if(process.argv.length!==4)throw Error('Usage: node campaign_dynamic_guard40.js DIR REFERENCE');
 campaign(process.argv[2],process.argv[3]);
}
module.exports={campaign,CASES};
