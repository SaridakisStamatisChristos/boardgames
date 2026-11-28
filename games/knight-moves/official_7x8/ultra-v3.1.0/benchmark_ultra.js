'use strict';
const E=require('./ultra'),L=require('./lab'),os=require('node:os'),{spawnSync}=require('node:child_process'),path=require('node:path');
const {verifyTrials}=require('./benchmark_check');
let r=L.rng(739182),cases=[];
for(let g of ['queen','straight'])for(let i=0;i<8;i++){
 let s=E.initial(g,i%2);for(let j=0;j<i*2;j++){let ms=E.legal(s);if(!ms.length)break;s=E.apply(s,ms[Math.floor(r()*ms.length)]);}if(!E.outcome(s))cases.push(s);
}
if(cases.length!==16)throw Error('Ultra benchmark corpus changed');
const smoke=process.argv.includes('--smoke'),opts={depth:smoke?3:5,ms:60000};E.forge.search(cases[0],opts);E.nativeSearch(cases[0],opts);
let rows=[];
for(let [i,s] of cases.entries()){
 let row={state:s,allTrials:{}};
 for(let k of i%2?['wasm','forge']:['forge','wasm']){
  let trials=[];
  for(let j=0;j<3;j++){
   let x=k==='wasm'?E.nativeSearch(s,opts):E.forge.search(s,opts);let move=E.normalize(s,x.move);
   if(!Number.isFinite(x.elapsed)||x.elapsed<0||!Number.isSafeInteger(x.nodes)||x.nodes<0||!Number.isFinite(x.score))throw Error('Invalid Ultra benchmark telemetry');
   trials.push({ms:x.elapsed,score:x.score,nodes:x.nodes,depth:x.depth,stopped:!!x.stopped,move});
  }
  row.allTrials[k]=trials.slice();trials.sort((a,b)=>a.ms-b.ms);row[k]=trials[1];
 }
 rows.push(row);
}
const input=cases.map(s=>[...s.blocks.flat(),...s.balls,s.turn,+(s.geometry==='queen'),opts.depth,60000,2147483647,0].join(' ')).join('\n')+'\n';
let p=spawnSync(path.join(__dirname,'native/knight-native'),{input,encoding:'utf8'});
if(p.error)throw p.error;if(p.status!==0)throw Error(p.stderr||'Native benchmark process failed');
let records=p.stdout.trim().split('\n').map(JSON.parse);
if(records.length!==rows.length)throw Error('Native benchmark returned invalid record count');
function decode(s,v){if(!Number.isInteger(v)||v<=0||v>8191)throw Error('Invalid native benchmark move encoding');return E.normalize(s,{kind:v&4096?'pass':'block',from:(v>>6)&63,to:v&63});}
records.forEach((a,i)=>{
 if(!Array.isArray(a)||a[0]!==0||!Number.isInteger(a[10])||a[10]<0||a[10]>32||a.length!==12+a[10]||!a.slice(0,-1).every(Number.isSafeInteger)||a[4]<0||!Number.isFinite(a.at(-1))||a.at(-1)<0)throw Error('Native benchmark returned invalid records');
 const row=rows[i];let q=row.state,move=decode(q,a[1]);
 if(a[10]&&a[11]!==a[1])throw Error('Native benchmark variation mismatch');
 for(let j=0;j<a[10];j++)q=E.apply(q,decode(q,a[11+j]));
 row.native={score:a[2],depth:a[3],nodes:a[4],ms:a.at(-1),stopped:!!a[7],move};
 row.sameScore=verifyTrials(row.state,[...Object.values(row.allTrials).flat(),row.native],opts.depth,row.forge.score,E.forge.search);
});
let sum=k=>rows.reduce((a,x)=>a+x[k].ms,0),matched=rows.filter(x=>x.sameScore).length;
console.log(JSON.stringify({runtime:process.version,cpu:os.cpus()[0].model,method:`${smoke?'Smoke; ':''}16 deterministic reachable positions, same rules/evaluation, depth ${opts.depth}, median 3 alternating WASM/JS timing runs; every trial score and selected-move value checked; native batch one run`,options:opts,rows,matched,totalMs:{forge:sum('forge'),wasm:sum('wasm'),native:sum('native')},speedup:{wasm:sum('forge')/sum('wasm'),native:sum('forge')/sum('native')}},null,2));
if(matched!==cases.length)process.exitCode=1;
