'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),E=require('./engine'),{performance}=require('node:perf_hooks'),{search,validatePV}=require('./test_history24');
const load=p=>new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(path.join(__dirname,p))),{env:{now:()=>performance.now()}}).exports;
const baseline=load('evidence/search25/baseline-knight.wasm'),candidate=load('native/knight.wasm');
const raw=s=>[...s.blocks.flat(),...s.balls,s.turn,+(s.geometry==='queen')];
const id=m=>(m.kind==='pass'?4096:0)+m.from*64+m.to;
const winThreat=(s,p)=>E.routes(s,p).some(r=>E.goal(p,r.at(-1)));
// Independent exhaustive traversal: no TT, no PVS, no ordering, no alpha-beta.
// Leaf evaluation uses pinned baseline evaluator, not new candidate search.
function leaf(s,mode){new Int32Array(baseline.memory.buffer,baseline.km_input(),14).set(raw(s));return baseline.km_eval(mode);}
function oracle(s,h,mode,depth){const count=new Map();const key=E.key(s);function add(q,n){const k=E.key(q),v=(count.get(k)||0)+n;if(v)count.set(k,v);else count.delete(k);}
 if(h!==null){h.forEach(q=>add(q,1));if(!h.length||E.key(h.at(-1))!==key)add(s,1);}
 function neg(q,d,ply,ext){const o=E.outcome(q);if(o)return o.winner===q.turn?100000-ply:-100000+ply;if(h!==null&&(count.get(E.key(q))||0)>=3)return 0;if(winThreat(q,q.turn))return 100000-ply-1;if(!d&&ext&&winThreat(q,1-q.turn)){d=1;ext--;}if(!d)return leaf(q,mode);return Math.max(...E.legal(q).map(m=>-child(q,m,d-1,ply+1,ext)));}
 function child(q,m,d,ply,ext){const t=E.apply(q,m);if(h!==null)add(t,1);try{return neg(t,d,ply,ext);}finally{if(h!==null)add(t,-1);}}
 const o=E.outcome(s);if(o)return {score:o.winner===s.turn?100000:-100000,moves:[]};if(h!==null&&(count.get(key)||0)>=3)return {score:0,moves:[]};const vals=E.legal(s).map(m=>[id(m),-child(s,m,depth-1,1,mode===2?2:0)]);const score=Math.max(...vals.map(x=>x[1]));return {score,moves:vals.filter(x=>x[1]===score).map(x=>x[0])};}
let seed=832733;const rnd=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n};let checks=0,stops=0,selective=0;
for(const g of ['straight','queen']){let s=E.initial(g),h=[s];for(let i=0;i<16&&!E.outcome(s);i++){if(i%3===0){for(const mode of [0,1,2,4])for(const history of [null,h.slice(),[s,s,s]]){const r=search(candidate,s,history,mode,2,true);assert(!r.stopped);const o=oracle(s,history,mode,r.depth||2);assert.equal(r.score,o.score,JSON.stringify({s,mode,r,o}));assert(o.moves.length?o.moves.includes(r.move):r.move===0);validatePV(s,history,r);checks++;}let x=search(baseline,s,h,3,5,false),y=search(candidate,s,h,3,5,false);assert(!x.stopped&&!y.stopped);for(const field of ['score','depth','nodes','move'])assert.equal(y[field],x[field],field);selective++;for(const budget of [1,2,17,257]){const r=search(candidate,s,h,4,10,true,budget);assert(r.stopped);assert(r.nodes<=budget);validatePV(s,h,r);const recovered=search(candidate,s,h,4,3,true);const old=search(baseline,s,h,4,3,false);assert.equal(recovered.score,old.score);validatePV(s,h,recovered);stops++;}}const ms=E.legal(s);s=E.apply(s,ms[rnd(ms.length)]);h.push(s);}}
console.log(JSON.stringify({exhaustiveOracleChecks:checks,selectiveExactTraceChecks:selective,interruptionRecoveryChecks:stops}));
