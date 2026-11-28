'use strict';
const E=require('./advanced'),R=E.reference,L=require('./lab'),os=require('node:os');
const {verifyTrials}=require('./benchmark_check');
const r=L.rng(1631),cases=[];
for(let g of ['queen','straight'])for(let i=0;i<6;i++){
 let s=R.initial(g,i%2);for(let j=0;j<i*2;j++){let ms=R.legal(s);if(!ms.length)break;s=R.apply(s,ms[Math.floor(r()*ms.length)]);}if(!R.outcome(s))cases.push(s);
}
if(cases.length!==12)throw Error('Legacy benchmark corpus changed');
const smoke=process.argv.includes('--smoke'),options={depth:smoke?3:5,ms:30000};
for(let e of [R,E])e.search(cases[0],{depth:Math.min(4,options.depth),ms:30000});
let rows=[];
for(let [i,s] of cases.entries()){
 let runs={},allTrials={};
 for(let name of i%2?['forge','classic']:['classic','forge']){
  let engine=name==='forge'?E:R,trials=[];
  for(let j=0;j<3;j++){
   let x=engine.search(s,options),move=R.normalize(s,x.move);
   if(!Number.isFinite(x.elapsed)||x.elapsed<0||!Number.isSafeInteger(x.nodes)||x.nodes<0||!Number.isFinite(x.score))throw Error('Invalid legacy benchmark telemetry');
   trials.push({ms:x.elapsed,nodes:x.nodes,depth:x.depth,score:x.score,stopped:!!x.stopped,move});
  }
  allTrials[name]=trials.slice();trials.sort((a,b)=>a.ms-b.ms);runs[name]=trials[1];
 }
 const expected=runs.classic.score;
 const sameScore=verifyTrials(s,Object.values(allTrials).flat(),options.depth,expected,R.search);
 rows.push({index:i,geometry:s.geometry,state:s,classic:runs.classic,forge:runs.forge,allTrials,sameScore});
}
let sum=(name,key)=>rows.reduce((a,x)=>a+x[name][key],0),equalScores=rows.filter(x=>x.sameScore).length;
console.log(JSON.stringify({runtime:process.version,cpu:os.cpus()[0].model,logicalCPUs:os.cpus().length,options,method:`${smoke?'Smoke; ':''}median of 3 timing runs, every trial score and selected-move value checked, alternating order, 12 deterministic reachable positions, same heuristic and rules; requested depth ${options.depth}`,rows,totalClassicMs:sum('classic','ms'),totalForgeMs:sum('forge','ms'),speedup:sum('classic','ms')/sum('forge','ms'),totalClassicNodes:sum('classic','nodes'),totalForgeNodes:sum('forge','nodes'),equalScores},null,2));
if(equalScores!==cases.length)process.exitCode=1;
