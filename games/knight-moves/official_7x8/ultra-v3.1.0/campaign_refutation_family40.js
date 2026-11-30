'use strict';
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),A=require('node:assert/strict');
const E=require('./engine'),D=require('./dynamic_guard_bdd40'),L=require('./first_nonloss_lab40');
const CASES=[
 [[50,51,52,53,54],52,1,230300,230300,true],
 [[1,14,24,28,31],28,3,2209,2209,null],
 [[10,24,27,33,38],33,29,230300,109663,true],
 [[13,31,35,38,50],31,16,230300,230300,true],
 [[21,28,40,41,50],28,3,0,0,true],
 [[28,29,30,31,32],30,3,230300,2601,null],
 [[14,21,30,38,52],52,1,230300,187702,true],
 [[7,21,28,40,52],52,1,230300,217954,true],
 [[7,29,30,31,32],31,3,230300,3012,null],
 [[17,29,35,37,47],29,39,230300,38290,true]
];
const safe=q=>E.winner(q)===0||L.region(q,'barrier');
const fails=(q,b)=>!E.legal(E.apply(q,b)).some(a=>safe(E.apply(E.apply(q,b),a)));
const same=(a,b)=>a.kind===b.kind&&a.from===b.from&&a.to===b.to;
function campaign(dir,binary){
 fs.mkdirSync(dir,{recursive:true});
 let seed=2917,yes=0,no=0,unknown=0,witnesses=0;
 function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n);}
 const reports=[],samples=[];
 for(const [B,c,w,sc,pc,complete] of CASES){
  const p=D.buildCompatible(B,c,w);
  A.equal(p.value,complete);A.equal(p.staticCount,sc);A.equal(p.prefixCount,pc);
  A.equal(p.robustCount,complete?pc:null);A.equal(p.refutedCount,sc-pc);
  A.equal(p.families.reduce((n,x)=>n+x.refuted,0),p.refutedCount);
  let y=0,n=0,u=0,k=0;
  for(let j=0;j<128;j++){
   const pool=Array.from({length:56},(_,i)=>i).filter(x=>x!==w&&!B.includes(x)),W=[w];
   for(let z=0;z<4;z++)W.push(pool.splice(rand(pool.length),1)[0]);
   const q=E.state([W,B],[w,c],1,'straight'),a=p.classify(W);
   const staticSafe=L.region(q,'barrier'),legal=E.legal(q);
   const full=staticSafe&&legal.every(b=>!fails(q,b));
   let first=null;
   if(staticSafe)for(const f of p.families){
    if(legal.some(b=>same(b,f.move))&&fails(q,f.move)){first=f.move;break;}
   }
   const expected=!staticSafe||first?false:complete?true:null;
   A.equal(a.value,expected);A.deepEqual(a.black,first);
   if(a.value!==null)A.equal(a.value,full);
   if(a.black)k++;
   if(a.value===true)y++;else if(a.value===false)n++;else u++;
   samples.push({state:q,...a,full});
  }
  yes+=y;no+=n;unknown+=u;witnesses+=k;
  const {classify,...metrics}=p;
  reports.push({B,c,w,...metrics,yes:y,no:n,unknown:u,witnesses:k});
  console.log(JSON.stringify({B,c,w,...metrics,yes:y,no:n,unknown:u,witnesses:k}));
 }
 const input=reports.map(x=>[...x.B,x.c,x.w,x.families.length,...x.families.flatMap(f=>[f.move.kind==='pass'?0:1,f.move.from,f.move.to])].join(' ')).join('\n')+'\n';
 const raw=cp.spawnSync(binary,[],{input,encoding:'utf8',timeout:600000,maxBuffer:1048576});
 A.equal(raw.status,0,raw.stderr||String(raw.error));
 const native=raw.stdout.trim().split('\n').map(JSON.parse);
 A.equal(native.length,reports.length);
 for(let i=0;i<reports.length;i++){
  const p=reports[i],a=native[i];
  A.equal(a.total,p.total);A.equal(a.staticCount,p.staticCount);A.equal(a.prefixCount,p.prefixCount);
  A.deepEqual(a.counts,p.families.map(f=>f.refuted));
  A.ok(a.fullCount<=p.prefixCount);
  if(p.value===true)A.equal(a.fullCount,p.robustCount);
 }
 const summary={slices:reports.length,total:reports.reduce((n,p)=>n+p.total,0),
  completed:reports.filter(p=>p.value===true).length,staticSafe:reports.reduce((n,p)=>n+p.staticCount,0),
  symbolicRefuted:reports.reduce((n,p)=>n+p.refutedCount,0),
  nonemptyFamilies:reports.reduce((n,p)=>n+p.families.filter(f=>f.refuted).length,0),
  exactNativeSafe:native.reduce((n,p)=>n+p.fullCount,0),
  samples:samples.length,yes,no,unknown,witnesses};
 A.deepEqual({...summary,exactNativeSafe:0},{slices:10,total:2303000,completed:7,staticSafe:1844609,symbolicRefuted:822578,nonemptyFamilies:24,exactNativeSafe:0,samples:1280,yes:559,no:716,unknown:5,witnesses:461});
 fs.writeFileSync(path.join(dir,'families.json'),JSON.stringify({summary,reports,native,samples}));
 console.log(JSON.stringify(summary));
}
if(require.main===module){
 if(process.argv.length!==4)throw Error('Usage: node campaign_refutation_family40.js DIR REFERENCE');
 campaign(process.argv[2],process.argv[3]);
}
module.exports={campaign,CASES};
