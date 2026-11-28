'use strict';
const {test}=require('node:test'), A=require('node:assert/strict');
const E=require('./engine'),T=require('./tablebase29'),Q=require('./quotient40');
const fixture=g=>E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,g);
const identity=m=>m.kind+':'+m.from+':'+m.to;
const label=(t,s)=>t.entries[E.key(s)]?.value??'unknown';
test('four automorphisms preserve legal endpoint sets, terminal values and legal routes',()=>{
 let checks=0;
 for(const geo of ['queen','straight']){
  let s=E.initial(geo);
  for(let ply=0;ply<28;ply++){
   const legal=E.legal(s);
   for(let g=0;g<4;g++){
    const q=Q.transform(s,g);
    A.equal(E.key(Q.transform(q,g)),E.key(s));
    A.equal(Q.canonical(q).k,Q.canonical(s).k);
    A.deepEqual(legal.map(m=>identity(Q.move(m,g))).sort(),E.legal(q).map(identity).sort());
    const a=E.outcome(s),b=E.outcome(q);A.equal(a?.winner===s.turn,b?.winner===q.turn);
    for(const m of legal){A.equal(E.key(E.apply(q,Q.move(m,g))),E.key(Q.transform(E.apply(s,m),g)));checks++;}
   }
   if(!legal.length)break;s=E.apply(s,legal[(ply*19+3)%legal.length]);
  }
 }
 A.ok(checks>1000);
});
test('quotient is strictly smaller than full graph on orbit-closed roots, same labels',()=>{
 for(const geo of ['queen','straight']){
  const roots=Q.orbit(fixture(geo)).map(T.parse);
  const a=T.build(roots,{depth:2,limit:20000}),b=Q.build(roots,{depth:2,limit:20000}),expanded=Q.expand(b);
  A.ok(a.states>b.states);A.equal(a.closed,b.closed);
  A.deepEqual(Object.keys(expanded.entries).sort(),Object.keys(a.entries).sort());
  for(const [k,e] of Object.entries(a.entries))A.equal(expanded.entries[k].value,e.value);
  for(const s of roots)A.equal(label(expanded,s),label(a,s));
 }
});
test('frontier, terminal closure, symmetry stabilizers, malformed certificate',()=>{
 const s=fixture('queen'),t=Q.build([s],{depth:0,limit:1});
 A.equal(t.counts.unknown,1);A.equal(t.closed,false);A.equal(Object.keys(Q.expand(t).entries).length,0);
 const q=E.apply(s,E.legal(s)[0]),goal=E.apply(q,E.legal(q).find(m=>m.kind==='pass'&&E.goal(q.turn,m.to)));
 const terminal=Q.build([goal],{depth:0,limit:1});A.equal(terminal.closed,true);A.equal(label(Q.expand(terminal),goal),'loss');
 A.equal(Q.orbit(E.initial()).length,2);
 const b=Q.build([s],{depth:2,limit:3000}),k=Q.canonical(s).k;
 A.equal(b.entries[k].value,'loss');
 const corrupt=structuredClone(b);corrupt.entries[k].rank=0;A.throws(()=>Q.expand(corrupt));
 const falseClosure=structuredClone(b);falseClosure.closed=true;A.throws(()=>Q.expand(falseClosure));
 const bad=structuredClone(b);bad.entries[Q.orbit(s).find(x=>x!==k)]=bad.entries[k];A.throws(()=>Q.expand(bad));
 for(const opts of [{depth:-1},{limit:0},{limit:200001}])A.throws(()=>Q.build([s],opts));
 A.throws(()=>Q.build([]));A.throws(()=>Q.square(56,0));A.throws(()=>Q.square(0,4));A.throws(()=>Q.expand(null));
});
test('one symmetry for entire history, replayable exact certificates and budget exhaustion',()=>{
 const c=require('./evidence/tablebase29/repetition-counterexample.json');
 for(const [p,v] of [[c.fresh,'loss'],[c.repeated,'draw']]){
  for(let g=0;g<4;g++){
   const input={state:Q.transform(p.state,g),history:p.history.map(k=>E.key(Q.transform(T.parse(k),g)))};
   const proof=Q.prove(input,{depth:2,nodes:5000});
   A.equal(proof.result,v);A.equal(T.verifyProof(proof),true);A.deepEqual(proof.history,input.history);
  }
 }
 const unknown=Q.prove({state:E.initial()},{depth:1,nodes:1});A.equal(unknown.result,'unknown');A.equal(T.verifyProof(unknown),false);
 A.throws(()=>Q.prove({state:E.initial(),history:[]}));
});
