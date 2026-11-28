'use strict';
const {test}=require('node:test'),A=require('node:assert/strict');
const E=require('./engine'),Q=require('./quotient40'),P=require('./packed40'),G=require('./packed_graph40'),T=require('./tablebase29');
let seed=0x5ab918e3;
function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed;}
function sample(){return (next()*2**18+(next()>>>14))%P.SIZE;}
test('exact mixed-radix range and colex bijection, exhaustive small universe',()=>{
 A.equal(P.PER_VARIANT,448648848648000);A.equal(P.SIZE,897297697296000);A.ok(P.SIZE<2**50);
 for(let n=5;n<=12;n++){
  let seen=new Set(),xs=[];
  function go(x){if(xs.length===5){const r=P.combinationRank(xs,n);A.ok(!seen.has(r));seen.add(r);A.deepEqual(P.combinationUnrank(r,n),xs);return;}
   for(let i=x;i<n;i++){xs.push(i);go(i+1);xs.pop();}}
  go(0);A.equal(Math.max(...seen)+1,seen.size);
 }
});
test('20,000 nominal IDs plus boundaries; invalid double goals rejected by strict decode',()=>{
 let rejected=0,accepted=0;
 for(const id of [0,1,2**32-1,2**32,2**48-1,2**48,P.PER_VARIANT-1,P.PER_VARIANT,P.SIZE-1,...Array.from({length:20000},sample)]){
  const n=P.decodeNominal(id);A.equal(P.unpack(P.pack(id)),id);
  if(E.goal(0,n.balls[0])&&E.goal(1,n.balls[1])){A.throws(()=>P.decode(id));rejected++;continue;}
  const s=P.decode(id);A.deepEqual(s,n);A.equal(P.encode(s),id);accepted++;
 }
 A.ok(rejected>0&&accepted>19000);
});
test('malformed indices, occupancy and serialized bytes',()=>{
 for(const id of [-1,1.5,NaN,Infinity,P.SIZE,Number.MAX_SAFE_INTEGER,'1',null]){A.throws(()=>P.decodeNominal(id));A.throws(()=>P.pack(id));}
 for(const b of [Buffer.alloc(6),Buffer.alloc(8),Buffer.alloc(7,255),new Uint8Array(7),null])A.throws(()=>P.unpack(b));
 for(const xs of [[0,0,1,2,3],[0,2,1,3,4],[-1,0,1,2,3],[0,1,2,3,56],[],[0,1,2,3,4.5]])A.throws(()=>P.combinationRank(xs,56));
 for(const r of [-1,1.5,3819816])A.throws(()=>P.combinationUnrank(r,56));
 A.throws(()=>P.encode({...E.initial(),balls:[0,52]}));A.throws(()=>P.encode({...E.initial(),geometry:'other'}));
});
test('canonical packed IDs invariant under all four symmetries; legal moves remain distinct',()=>{
 for(const geo of ['queen','straight']){
  let s=E.initial(geo);
  for(let i=0;i<80;i++){
   for(let g=0;g<4;g++)A.equal(P.canonicalId(Q.transform(s,g)),P.canonicalId(s));
   const ms=E.legal(s);const ids=ms.map(m=>P.encode(E.apply(s,m)));A.equal(new Set(ids).size,ids.length);
   if(!ms.length)s=E.initial(geo);else s=E.apply(s,ms[next()%ms.length]);
  }
 }
});
test('packed graph matches reference quotient under full and deliberately truncated budgets',()=>{
 for(const geo of ['queen','straight']){
  const roots=[E.initial(geo),E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,geo)];
  for(const opts of [{depth:0,limit:2},{depth:1,limit:10},{depth:2,limit:5000},{depth:3,limit:10000}]){
   const a=Q.build(roots,opts),b=G.build(roots,opts);
   A.deepEqual(b,a);Q.expand(b);
  }
  const s=roots[1],q=E.apply(s,E.legal(s)[0]),goal=E.apply(q,E.legal(q).find(m=>m.kind==='pass'&&E.goal(q.turn,m.to)));
  const terminal=G.build([goal],{depth:0,limit:1});A.equal(terminal.closed,true);A.equal(Object.values(terminal.entries)[0].value,'loss');
 }
 for(const opts of [{depth:-1},{limit:0},{limit:200001}])A.throws(()=>G.build([E.initial()],opts));
 A.throws(()=>G.build([]));
});
