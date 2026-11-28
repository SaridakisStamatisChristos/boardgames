'use strict';
const {test}=require('node:test'),A=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {spawnSync}=require('node:child_process');
const E=require('./engine'),T=require('./tablebase29'),Q=require('./quotient40'),P=require('./proof_number40');
const fixture=g=>E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,g);
const counter=require('./evidence/tablebase29/repetition-counterexample.json');
function python(c,t,mode){
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'pns40-'));try{
  const file=path.join(dir,'proof.json');fs.writeFileSync(file,JSON.stringify(c));
  const args=mode?['audit_proof_number40.py',mode,file]:['audit_proof_number40.py',file];
  const r=spawnSync(process.env.PYTHON||'python',args,{cwd:__dirname,encoding:'utf8'});
  if(t===false){A.notEqual(r.status,0);return;}
  A.equal(r.status,0,r.stderr);return JSON.parse(r.stdout);
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
}
function check(input,opts,expected){
 const c=P.prove(input,opts);A.equal(P.verify(c),c.result!=='unknown');
 if(expected!==undefined)A.equal(c.result,expected);
 A.equal(python(c,true).result,c.result);
 A.ok(c.visited<=opts.nodes);return c;
}
test('same board different exact histories, all four symmetries',()=>{
 for(const [input,v] of [[counter.fresh,'loss'],[counter.repeated,'draw']]){
  for(let g=0;g<4;g++){
   const q={state:Q.transform(input.state,g),history:input.history.map(k=>E.key(Q.transform(T.parse(k),g)))};
   const c=check(q,{depth:2,nodes:5000},v);
   A.equal(python(c,true,'oracle'),v);
  }
 }
});
test('both geometries, immediate win and forced loss, complete horizon',()=>{
 for(const geometry of ['queen','straight']){
  const s=fixture(geometry);
  for(const q of [s,E.fastApply(s,E.legal(s)[0]),E.initial(geometry)]){
   for(const depth of [0,1,2]){
    const c=check({state:q},{depth,nodes:5000});
    A.equal(c.result,python(c,true,'oracle'));
    const baseline=T.prove({state:q},{depth,nodes:5000});
    if(baseline.result!=='unknown')A.equal(c.result,baseline.result);
   }
  }
 }
});
test('terminal precedence and both winner orientations',()=>{
 for(const g of ['queen','straight'])for(const turn of [0,1]){
  const s=E.state([[3,10,17,24,52],[1,8,15,22,29]],[52,29],turn,g);
  const c=check({state:s},{depth:0,nodes:1},turn===0?'win':'loss');
  A.equal(c.visited,1);A.equal(c.expanded,0);
 }
});
test('strict budget, no false draw, deterministic replay',()=>{
 const input={state:E.initial('queen')};
 for(const nodes of [1,2,10,32,100]){
  const c=P.prove(input,{depth:3,nodes});
  A.equal(c.result,'unknown');A.ok(c.visited<=nodes);A.equal(P.verify(c),false);
  A.deepEqual(c,P.prove(input,{depth:3,nodes}));
 }
 for(const opts of [{depth:-1},{depth:13},{nodes:0},{nodes:200001},{nodes:1.5}])A.throws(()=>P.prove(input,opts));
 A.throws(()=>P.prove({state:input.state,history:[]}));
 A.throws(()=>P.prove({state:input.state,history:[E.key(input.state),E.key(input.state)]}));
});
test('adversarial certificate corruption rejected by both verifiers',()=>{
 const c=P.prove(counter.fresh,{depth:2,nodes:5000});A.equal(c.result,'loss');
 const mutations=[
  x=>x.certificates.pop(),
  x=>x.certificates[0].entries[0].children.pop(),
  x=>x.certificates[0].entries[0].children[0].id=0,
  x=>x.certificates[0].entries[0].truth=true,
  x=>x.certificates[0].entries[0].key='invalid',
  x=>x.certificates[0].entries.push(structuredClone(x.certificates[0].entries.at(-1))),
  x=>x.depth=0,
  x=>x.result='draw',
  x=>x.history=[],
  x=>x.visited=1,
 ];
 for(const mutate of mutations){const x=structuredClone(c);mutate(x);A.throws(()=>P.verify(x));python(x,false);}
 const draw=P.prove(counter.repeated,{depth:2,nodes:5000});A.equal(draw.result,'draw');
 draw.certificates.pop();A.throws(()=>P.verify(draw));python(draw,false);
});
test('legal random trajectories with real histories, independent bounded oracle',()=>{
 let seed=0x5ca1ab1e;const random=n=>(seed=(Math.imul(seed,1664525)+1013904223)>>>0)%n;
 for(const g of ['queen','straight']){
  let s=E.initial(g),history=[E.key(s)];
  for(let i=0;i<12;i++){
   const c=P.prove({state:s,history},{depth:2,nodes:5000});
   A.equal(c.result,python(c,true,'oracle'));A.equal(P.verify(c),c.result!=='unknown');
   const ms=E.legal(s);if(!ms.length)break;
   s=E.fastApply(s,ms[random(ms.length)]);history.push(E.key(s));
   if(history.filter(k=>k===E.key(s)).length>=3)break;
  }
 }
});
