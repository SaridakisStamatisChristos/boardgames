'use strict';
const assert=require('node:assert/strict'),E=require('./engine'),{a,b,search,randomState}=require('./test_history24');
const median=a=>a.slice().sort((x,y)=>x-y)[Math.floor(a.length/2)];
let s=E.initial('queen'),hist=[],cur=s;
for(let i=0;i<10000;i++){try{hist.push(randomState('queen'));}catch{i--;}}
let cases=[['off',null],['opening',[s]],['synthetic-100',hist.slice(0,99).concat(s)],['synthetic-1000',hist.slice(0,999).concat(s)],['synthetic-10001',hist.concat(s)]];
// One genuine reachable history, avoid repeating a position in the fixture.
let path=[cur];for(let i=0;i<20;i++){let ms=E.legal(cur).map(m=>E.apply(cur,m)).filter(q=>!E.outcome(q)&&!path.some(p=>E.key(p)===E.key(q)));if(!ms.length)break;cur=ms[(i*13+3)%ms.length];path.push(cur);}cases.push(['legal-'+path.length,path,cur]);
let rows=[];for(let [name,h,root=s] of cases){for(let mode of [0,1,3]){const depth=5;let samples=[];for(let i=-5;i<15;i++){let x,y;if(i%2===0){x=search(a,root,h,mode,depth,false);y=search(b,root,h,mode,depth,false);}else{y=search(b,root,h,mode,depth,false);x=search(a,root,h,mode,depth,false);}assert(!x.stopped&&!y.stopped&&x.depth===y.depth&&x.score===y.score,JSON.stringify({name,mode,x,y}));if(i>=0)samples.push({baseline:x,candidate:y});}let oldMs=median(samples.map(x=>x.baseline.ms)),newMs=median(samples.map(x=>x.candidate.ms));rows.push({case:name,history:h?.length??null,mode,depth:samples[0].candidate.depth,score:samples[0].candidate.score,baselineNodes:samples[0].baseline.nodes,candidateNodes:samples[0].candidate.nodes,baselineMs:oldMs,candidateMs:newMs,speedup:oldMs/newMs,samples});}}
console.log(JSON.stringify({protocol:'WASM kernel only, same fixed depth 5, cold caches, 5 warmups + 15 alternating pairs, synthetic histories are valid states but not continuous matches',rows},null,2));
