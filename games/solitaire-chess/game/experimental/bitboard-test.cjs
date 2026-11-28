"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),os=require("node:os"),{performance}=require("node:perf_hooks");
const E=require("../engine.js"),P=require("../progress.js"),B=require("./bitboard.cjs")(E);
const equal=(a,b,label)=>assert.deepEqual(a,b,label);
const stats=require("../property-suite.cjs")(B,P,{large:true});
require("../boundary-test.cjs")(B,P);require("../resource-test.cjs")(B,P);
const cards=JSON.parse(fs.readFileSync(path.join(__dirname,"../dist/catalog.json"),"utf8"));
assert.equal(cards.length,28000);
let searches=0,geometry=0;
for(const c of cards)for(const keep of [false,true]){
 const b=E.parse(c.fen),x=E.solve(b,keep,100000),y=B.solve(b,keep,100000);
 equal(x,y,c.id+" solution");assert(y&&y.length===c.n-1);
 equal(B.moves(b,keep),E.moves(b,keep),c.id+" geometry");geometry++;searches++;
 let end=b;for(const m of y)end=E.apply(end,...m,keep);assert.equal(E.count(end),1);
}
const census=fs.readFileSync(path.join(__dirname,"../dist/census.txt"),"ascii");
assert.equal(census.length,380390*16,"Full edition required");
let censusSearches=0;
for(let i=0;i<census.length;i+=16){
 const b=census.slice(i,i+16);
 for(const keep of [false,true]){
  const x=E.solve(b,keep,100000),y=B.solve(b,keep,100000);
  equal(x,y,"census "+i/16);assert(y&&y.length===3);censusSearches++;
 }
}
let seed=0x75fab31;
const rng=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
const cases=[];
for(let n=2;n<=10;n++)for(let j=0;j<20;j++){
 const keep=j%2===0,b=E.generate(n,keep,rng).board;
 cases.push([b,keep,j%5===0?50:50000]);
}
function result(fn){try{return {value:fn()}}catch(e){return {error:e.message}}}
let budgets=0;
for(const [b,keep,limit] of cases){
 equal(B.analyze(b,keep,limit),E.analyze(b,keep,limit),"analysis "+b);
 for(const budget of [1,2,7,50,100000]){
  equal(result(()=>B.solve(b,keep,budget)),result(()=>E.solve(b,keep,budget)),"budget "+b);budgets++;
 }
}
console.log("PASS bitboard differential",JSON.stringify({stats,searches,geometry,censusSearches,analysisCases:cases.length,budgets}));
if(process.argv.includes("--benchmark")){
 const catalog=cards.map(c=>E.parse(c.fen));
 const analysis=cases.filter(([b])=>E.count(b)<=8);
 const time=(fn,task)=>{const t=performance.now();task(fn);return performance.now()-t};
 const solveTask=fn=>{let checksum=0;for(const b of catalog)for(const keep of [false,true])checksum+=fn.solve(b,keep,100000).length;assert.equal(checksum,336000);};
 const analysisTask=fn=>{for(const [b,k,l] of analysis)fn.analyze(b,k,l);};
 for(const [name,task] of [["solve",solveTask],["analysis",analysisTask]]){
  task(E);task(B);const rounds=[];
  for(let i=0;i<5;i++){
   let baseline,candidate;if(i%2){candidate=time(B,task);baseline=time(E,task);}else{baseline=time(E,task);candidate=time(B,task);}
   rounds.push({baseline,candidate});
  }
  const median=a=>a.sort((x,y)=>x-y)[Math.floor(a.length/2)];
  const baseline=median(rounds.map(x=>x.baseline)),candidate=median(rounds.map(x=>x.candidate));
  console.log("BENCHMARK",JSON.stringify({name,rounds,medianBaselineMs:baseline,medianCandidateMs:candidate,speedup:baseline/candidate,node:process.version,platform:process.platform,arch:process.arch,cpu:os.cpus()[0]?.model}));
 }
}
