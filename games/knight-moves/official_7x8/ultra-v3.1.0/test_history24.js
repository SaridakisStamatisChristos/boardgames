'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),E=require('./engine'),{performance}=require('node:perf_hooks');
const base=fs.readFileSync(require('node:path').join(__dirname,'evidence/history24/baseline-knight.wasm')),candidate=fs.readFileSync(require('node:path').join(__dirname,'native/knight.wasm'));
function instance(buf){return new WebAssembly.Instance(new WebAssembly.Module(buf),{env:{now:()=>performance.now()}}).exports;}
const a=instance(base),b=instance(candidate);
const raw=s=>[...s.blocks.flat(),...s.balls,s.turn,+(s.geometry==='queen')];
function search(x,s,h,mode=0,depth=4,keep=false,budget=2e6,weights=[5,-9,-12,8,-5]){
  const mem=(p,n)=>new Int32Array(x.memory.buffer,p,n); mem(x.km_input(),14).set(raw(s)); mem(x.km_weights(),5).set(weights);
  if(h!==null){let v=mem(x.km_history(),14*h.length);h.forEach((q,i)=>v.set(raw(q),14*i));}
  assert.equal(x.km_set_history(h===null?-1:h.length),0);x.km_set_cache(+keep);let t=performance.now();assert.equal(x.km_search(depth,60000,budget,mode),0);let r=Array.from(mem(x.km_output(),80));return {move:r[0],score:r[1],depth:r[2],nodes:r[3],hits:r[4],stopped:!!r[6],pv:r.slice(10,10+r[9]),reused:!!r[43],ms:performance.now()-t};
}
const id=m=>(m.kind==='pass'?4096:0)+m.from*64+m.to;
function validatePV(s,h,r){let counts=new Map();if(h!==null){for(const q of h){let k=E.key(q);counts.set(k,(counts.get(k)||0)+1);}let k=E.key(s);if(!h.length||E.key(h.at(-1))!==k)counts.set(k,(counts.get(k)||0)+1);}
  if(!r.move){assert.equal(r.pv.length,0);assert(E.outcome(s)||h!==null&&counts.get(E.key(s))>=3);return;}
  assert.equal(r.pv[0],r.move);for(const move of r.pv){assert(!E.outcome(s),'PV continues after game ends');assert(h===null||(counts.get(E.key(s))||0)<3,'PV continues after draw');const m=E.legal(s).find(x=>id(x)===move);assert(m,'illegal PV');s=E.apply(s,m);if(h!==null){let k=E.key(s);counts.set(k,(counts.get(k)||0)+1);}}
}
let seed=90210;function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n;}
function randomState(g){const pool=Array.from({length:56},(_,i)=>i);for(let i=0;i<10;i++){let j=i+rnd(56-i);[pool[i],pool[j]]=[pool[j],pool[i]];}let p=pool.slice(0,5),q=pool.slice(5,10);return E.state([p,q],[p.find(i=>i<49)||p[0],q.find(i=>i>=7)||q[0]],rnd(2),g);}
let total=0;function compare(s,h,mode,d,keep=false,weights){const x=search(a,s,h,mode,d,false,2e6,weights),y=search(b,s,h,mode,d,keep,2e6,weights);assert(!x.stopped&&!y.stopped,JSON.stringify({x,y}));assert.equal(y.depth,x.depth);assert.equal(y.score,x.score,JSON.stringify({s,h:h?.length,mode,d,x,y}));validatePV(s,h,y);total++;return {x,y};}
if(require.main===module){
let examples=[];for(const g of ['queen','straight']){let s=E.initial(g),h=[s];for(let i=0;i<24;i++){if(E.outcome(s)){s=E.initial(g);h=[s];}if(i%3===0){examples.push({s,h:h.slice()});for(let mode=0;mode<5;mode++)compare(s,h,mode,3,true);const q=E.apply(s,E.legal(s)[0]);compare(s,[q,q,...h],0,3,true);compare(s,[s,s,s],0,3,true);compare(s,[],0,3,true);compare(s,null,0,3,true);}const moves=E.legal(s);s=E.apply(s,moves[rnd(moves.length)]);h.push(s);}}
// Explicitly contrast a normal position with the same board under a forced draw.
const s=E.initial('queen');const q=E.apply(s,E.legal(s)[0]);compare(s,[s],1,4);compare(s,[q,q,s],1,4,true);compare(s,[s],1,4,true);compare(s,[s],1,4,true,[6,-9,-12,8,-5]);
// Compare a cold search, same-context repeat and genuine descendant root with retained TT.
let cold=compare(s,[s],0,5).y,warm=compare(s,[s],0,5,true).y;console.log(JSON.stringify({cold,warm}));assert(warm.reused&&warm.hits>0&&warm.nodes<cold.nodes,JSON.stringify({cold,warm}));
let move=E.legal(s).find(m=>id(m)===cold.move),next=E.apply(s,move);let nextWarm=compare(next,[s,next],0,4,true).y;assert(nextWarm.reused&&nextWarm.hits>0);const nextCold=compare(next,[s,next],0,4).y;assert(nextWarm.nodes<nextCold.nodes);
// Budget stop, then search again against fresh baseline; catches unbalanced rollback.
let interrupted=search(b,s,[s],0,8,true,17);assert(interrupted.stopped);compare(s,[s],0,4,true);compare(s,[s,s,s],0,4,true);
let long=[];for(let i=0;i<10001;i++){try{long.push(randomState('straight'));}catch{ i--; }};compare(s,long,0,3,true);compare(s,long.slice(0,10000).concat(s),0,3,true);compare(s,Array(10001).fill(q),0,3,true);
console.log(JSON.stringify({comparisons:total,cold,warm,nextWarm,nextCold}));
}
module.exports={a,b,search,randomState,validatePV};
