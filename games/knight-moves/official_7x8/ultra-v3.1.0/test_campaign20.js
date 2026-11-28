'use strict';
const {test}=require('node:test'),A=require('node:assert/strict'),E=require('./engine'),F=require('./advanced'),U=require('./ultra');
const copy=x=>JSON.parse(JSON.stringify(x));
test('public transitions and replay positions do not share mutable block arrays',()=>{
 for(const geometry of ['queen','straight'])for(const first of [0,1]){
  const s=E.initial(geometry,first),before=copy(s);
  for(const kind of ['pass','block']){
   const m=E.legal(s).find(x=>x.kind===kind),q=E.apply(s,m),expected=copy(q);
   for(let p=0;p<2;p++){A.notEqual(q.blocks[p],s.blocks[p]);q.blocks[p][0]=42;q.balls[p]=42;}
   A.deepEqual(s,before);const q2=U.apply(s,m);A.deepEqual(q2,expected);
   const r=E.replay({version:1,geometry,first,moves:[m]});r.positions[1].blocks[0][0]=42;r.positions[1].blocks[1][0]=42;r.positions[1].balls[0]=42;A.deepEqual(r.positions[0],before);
  }
  let q=s,moves=[];for(let i=0;i<8;i++){let m=E.legal(q).find(x=>x.kind==='pass');moves.push(m);q=E.apply(q,m);}
  const r=E.replay({version:1,geometry,first,moves}),baseline=copy(r.positions);for(let i=0;i<r.positions.length;i++){let pos=r.positions[i];for(let j=i+1;j<r.positions.length;j++)for(let p=0;p<2;p++)A.notEqual(pos.blocks[p],r.positions[j].blocks[p]);}
  r.positions.at(-1).blocks[0].splice(0);A.deepEqual(r.positions.slice(0,-1),baseline.slice(0,-1));
 }
});
test('Forge snapshots evaluation weights, model and PVS options before callbacks',()=>{
 for(const geometry of ['queen','straight'])for(const first of [0,1]){
  const s=E.initial(geometry,first),w=F.WEIGHTS.slice(),base={depth:3,nodes:100000,ms:60000};
  const baseline=F.search(s,{...base,weights:w});const opts={...base,weights:w,onProgress:r=>{if(r.depth===1){w.fill(0);opts.pvs=false;}}};const actual=F.search(s,opts);
  A.equal(actual.score,baseline.score);A.equal(actual.depth,baseline.depth);A.equal(actual.nodes,baseline.nodes);A.deepEqual(actual.move,baseline.move);
  const m=copy(F.defaultModel),expected=F.search(s,{...base,model:m,blend:1});const result=F.search(s,{...base,model:m,blend:1,onProgress:r=>{if(r.depth===1){m.output.fill(0);m.hidden[0].fill(0);m.bias=0;}}});A.equal(result.score,expected.score);A.equal(result.nodes,expected.nodes);A.deepEqual(result.move,expected.move);
 }
});
test('exported default-weight and scale arrays cannot change internal defaults',()=>{
 const s=E.initial(),before=F.search(s,{depth:2,ms:60000,hybrid:true}),w=F.WEIGHTS.slice(),sc=F.SCALES.slice();
 try{F.WEIGHTS.fill(0);F.SCALES.fill(0);const after=F.search(s,{depth:2,ms:60000,hybrid:true});A.equal(after.score,before.score);A.equal(after.nodes,before.nodes);A.deepEqual(after.move,before.move);}finally{F.WEIGHTS.splice(0,w.length,...w);F.SCALES.splice(0,sc.length,...sc);}
});
