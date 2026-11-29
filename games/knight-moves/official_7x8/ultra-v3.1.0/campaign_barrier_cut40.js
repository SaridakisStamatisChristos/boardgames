'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),L=require('./first_nonloss_lab40'),D=require('./barrier_cut40'),C=require('./barrier_closure40');
const compact=m=>({kind:m.kind,from:m.from,to:m.to});
const mid=m=>m.kind+':'+m.from+':'+m.to;
const fixture=(w,b,balls)=>E.state([w,b],balls,1,'straight');
function campaign(dir){
 fs.mkdirSync(dir,{recursive:true});
 let seed=4029;function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n);}
 const classifications=[],preimages=[];
 let legal=0,safe=0,preTrue=0,preFalse=0,adj=0;
 function check(q){
  const moves=E.legal(q),expected=moves.filter(m=>{const z=E.apply(q,m);return E.winner(z)===0||L.region(z,'barrier');});
  const actual=D.safeReplies(q);A.deepEqual(actual.map(mid),expected.map(mid));
  classifications.push({state:q,replies:actual.map(compact)});legal+=moves.length;safe+=actual.length;
  return actual;
 }
 for(let i=0;i<6000;i++){
  const pool=Array.from({length:56},(_,i)=>i),w=[],k=[];
  for(let j=0;j<5;j++)w.push(pool.splice(rand(pool.length),1)[0]);
  for(let j=0;j<5;j++)k.push(pool.splice(rand(pool.length),1)[0]);
  if(E.goal(0,w[0])&&E.goal(1,k[0]))continue;
  const q=E.state([w,k],[w[0],k[0]],i%2,'straight');
  if(q.turn===0)check(q);
  else if(L.region(q,'barrier')){
   const c=D.predecessor(q);let f=null;
   for(const m of E.legal(q)){const z=E.apply(q,m);if(!check(z).length){f=m;break;}}
   A.equal(c.value,!f);
   if(c.value)preTrue++;
   else{preFalse++;if(D.adjacencyCross(E.apply(q,c.black)))adj++;}
   preimages.push({state:q,result:c});
  }
 }
 A.equal(classifications.length,16936);A.equal(legal,295964);A.equal(safe,246164);
 A.equal(preimages.length,957);A.equal(preTrue,678);A.equal(preFalse,279);A.equal(adj,72);
 console.log(JSON.stringify({classifications:classifications.length,legal,safe,preimages:preimages.length,preTrue,preFalse,adj}));
 fs.writeFileSync(path.join(dir,'cuts.json'),JSON.stringify({classifications,preimages}));
 const queries=[];
 function run(id,q,opts,expected){
  const proof=C.solve(q,opts);
  if(expected!==undefined)A.equal(proof.value,expected);
  queries.push({id,proof});
  console.log(JSON.stringify({id,value:proof.value,reason:proof.reason,entries:proof.entries.length,...proof.stats}));
 }
 const negative=fixture([19,29,41,42,51],[10,24,27,33,38],[29,33]);
 const positive=fixture([1,2,3,45,52],[50,51,53,54,55],[45,55]);
 const ranked=fixture([16,19,25,34,37],[13,31,35,38,50],[16,31]);
 run('nonadjacent-cut',negative,{},false);
 run('immediate-score-policy',positive,{},true);
 run('ranked-elimination',ranked,{expansions:48,states:5000},false);
 A.ok(queries.at(-1).proof.entries.length>1);
 run('mirror-base',E.initial('straight',1),{},true);
 run('outside-barrier',E.state([[1,2,3,4,5],[21,50,51,53,54]],[3,21],1,'straight'),{},false);
 const root=E.initial('straight'),orbits=L.openingOrbits();
 A.equal(orbits.length,9);
 const q=E.apply(root,orbits[0]);
 run('zero-expansions',q,{expansions:0,states:50000},null);
 run('one-state',q,{expansions:4000,states:1},null);
 for(const [i,m] of orbits.entries()){
  run('opening-'+mid(m),E.apply(root,m),{expansions:i===0?4000:1000,states:50000},undefined);
 }
 fs.writeFileSync(path.join(dir,'closure.json'),JSON.stringify(queries));
}
if(require.main===module){if(!process.argv[2])throw Error('Usage: node campaign_barrier_cut40.js DIR');campaign(process.argv[2]);}
module.exports={campaign};
