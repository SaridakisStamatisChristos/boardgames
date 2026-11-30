'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),L=require('./first_nonloss_lab40'),C=require('./barrier_closure40'),S=require('./compatible_scoring40'),D=require('./dynamic_guard_bdd40');
const CASES=[
 {B:[1,14,24,28,31],c:28,w:3,depth:2,survive:[2209,2209,1202,0,0],score:[0,0,0,0,0]},
 {B:[28,29,30,31,32],c:30,w:3,depth:4,survive:[230300,2598,28,3,3],score:[0,3,0,0,0]},
 {B:[7,29,30,31,32],c:31,w:3,depth:4,survive:[230300,2535,43,18,16],score:[3,6,7,0,0]}
];
function campaign(native,dir){
 fs.mkdirSync(dir,{recursive:true});
 const rows=fs.readFileSync(native,'utf8').trim().split('\n').map(JSON.parse);
 const reports=[],policies=[],samples=[];
 let start=0,all=0;
 for(const [i,s] of CASES.entries()){
  const end=rows.findIndex((x,j)=>j>=start&&x.summary===true);A.ok(end>=start);
  const data=rows.slice(start,end),summary=rows[end];start=end+1;
  A.equal(data.length,s.survive[1]);A.equal(summary.total,230300);A.equal(summary.depth,s.depth);
  A.deepEqual(summary.survive,s.survive);A.deepEqual(summary.score,s.score);
  const p=D.buildCompatible(s.B,s.c,s.w),seen=new Set();
  for(const [j,a] of data.entries()){
   const q=E.state([a.W,s.B],[s.w,s.c],1,'straight'),k=E.key(q);
   A.ok(!seen.has(k));seen.add(k);
   A.ok(L.region(q,'barrier'));A.notEqual(p.classify(q.blocks[0]).value,false);
   if(j%97===0){
    const v=E.legal(q).every(b=>E.legal(E.apply(q,b)).some(m=>{
     const z=E.apply(E.apply(q,b),m);return E.winner(z)===0||L.region(z,'barrier');
    }));
    A.equal(v,true);samples.push(q);
   }
   if(s.depth!==4||a.last!==4)continue;
   if(a.scoreRank){
    const proof=S.scoringProof(q,a.scoreRank);A.equal(proof.value,true);
    if(a.scoreRank>1)A.equal(S.scoringProof(q,a.scoreRank-1).value,false);
    policies.push({slice:i,kind:'scoring',proof});
   }else{
    const proof=C.solve(q,{expansions:4000,states:50000,lemmaRounds:2});
    A.equal(proof.value,true);A.equal(proof.reason,'closed-policy');
    policies.push({slice:i,kind:'closure',proof});
   }
  }
  all+=data.length;reports.push({slice:i,...summary});
  console.log(JSON.stringify({slice:i,...summary}));
 }
 A.equal(start,rows.length);A.equal(all,7342);
 A.equal(policies.length,19);
 A.equal(policies.filter(p=>p.kind==='scoring').length,16);
 A.deepEqual(policies.filter(p=>p.kind==='closure').map(p=>p.proof.entries.length),[4,9,3]);
 fs.writeFileSync(path.join(dir,'policies.json'),JSON.stringify({reports,policies,samples}));
 console.log(JSON.stringify({slices:3,p1:all,p2:1273,p3HighPressure:21,p4HighPressure:19,scoring:16,closed:3,samples:samples.length,proofContexts:policies.reduce((n,x)=>n+x.proof.entries.length,0)}));
}
if(require.main===module){
 if(process.argv.length!==4)throw Error('Usage: node campaign_compatible_composition40.js NATIVE_JSONL DIR');
 campaign(process.argv[2],process.argv[3]);
}
module.exports={campaign,CASES};
