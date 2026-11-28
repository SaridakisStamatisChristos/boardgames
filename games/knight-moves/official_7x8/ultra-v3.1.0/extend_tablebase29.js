'use strict';
const fs=require('node:fs'),T=require('./tablebase29'),E=require('./engine'),{atomicWrite}=require('./io_guard');
const dir='evidence/tablebase29/',read=f=>JSON.parse(fs.readFileSync(dir+f)),write=(f,v)=>atomicWrite(dir+f,JSON.stringify(v,null,2));
const queries=read('queries.json'),previous=read('proofs.json');let start=Date.now();
const table=T.build(queries,{depth:3,limit:160000}),index=T.openTable(table),lift={};
for(const q of queries){const r=index.live(q);lift[r.value]=(lift[r.value]||0)+1;}
write('board-table-deep.json',table);write('deep-summary.json',{states:table.states,edges:table.edges,missing:table.missing,closed:table.closed,counts:table.counts,liveLift:lift,elapsedMs:Date.now()-start});
// A second budget is applied to unresolved queries only; not an independent holdout.
let extra=[],counts={win:0,loss:0,draw:0,unknown:0};start=Date.now();
for(let i=0;i<queries.length;i++)if(previous[i].proof.result==='unknown'){
 const q=queries[i],p=T.prove(q,{depth:5,nodes:20000,table});T.verifyProof(p);extra.push({source:q.source,back:q.back,proof:p});counts[p.result]++;console.log(i,p.result,p.visited);write('extended-proofs.json',extra);
}
write('extended-summary.json',{queries:extra.length,counts,visited:extra.reduce((a,x)=>a+x.proof.visited,0),proofNodes:extra.reduce((a,x)=>a+x.proof.entries.length,0),elapsedMs:Date.now()-start});
// Concrete history counterexample: a reversible block cycle changes a loss into a draw.
const s=E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,'queen'),m={kind:'block',from:6,to:19},n={kind:'block',from:2,to:17};
const q=E.apply(s,m),a=E.apply(q,n),b=E.apply(a,{...m,from:19,to:6}),c=E.apply(b,{...n,from:17,to:2}),history=[q,a,b,c,q,a,b,c].map(E.key);
const board=T.build([s],{depth:2,limit:3000}),fresh=T.prove({state:s},{depth:2,nodes:3000,table:board}),repeated=T.prove({state:s,history},{depth:2,nodes:3000,table:board});
if(!T.verifyProof(fresh)||!T.verifyProof(repeated)||fresh.result!=='loss'||repeated.result!=='draw')throw Error('Counterexample changed');write('repetition-counterexample.json',{fresh,repeated,board});
let differential=[];for(const q of queries)for(const depth of [0,1,2]){const p=T.prove(q,{depth,nodes:5000});differential.push({source:q.source,back:q.back,depth,result:p.result});}write('differential.json',differential);
