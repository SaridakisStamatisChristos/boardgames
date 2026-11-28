'use strict';
const fs=require('node:fs'),path=require('node:path'),E=require('./engine'),T=require('./tablebase29'),{atomicWrite}=require('./io_guard');
const out='evidence/tablebase29';fs.mkdirSync(out,{recursive:true});
const write=(name,v)=>atomicWrite(path.join(out,name),JSON.stringify(v));
const roots=[],seen=new Set();let counts={queen:0,straight:0};
// Fixed deterministic sampling from existing self-play games, not selected for solver success.
const scale='evidence/selfplay28/scale';
for(let i=0;i<1000;i++){
 const g=JSON.parse(fs.readFileSync(`${scale}/games/${i}.json`));if(g.reason!=='goal'||g.positions.length<6||counts[g.geometry]>=8)continue;
 const positions=g.positions.map(s=>E.state(s.blocks,s.balls,s.turn,s.geometry));
 const group=[];for(const back of [1,2,3,4]){const n=positions.length-1-back,s=positions[n],k=E.key(s);if(seen.has(k))break;group.push({source:i,back,state:s,history:positions.slice(0,n+1).map(E.key)});}
 if(group.length!==4)continue;for(const q of group){seen.add(E.key(q.state));roots.push(q);}counts[g.geometry]++;if(counts.queen===8&&counts.straight===8)break;
}
write('queries.json',roots);const t=Date.now(),table=T.build(roots,{depth:2,limit:60000});T.certify(table);write('board-table.json',table);console.log('board',table.states,table.counts,table.missing,Date.now()-t);
const proofs=[];let summary={win:0,loss:0,draw:0,unknown:0};let visited=0;
for(let i=0;i<roots.length;i++){
 const q=roots[i],p=T.prove(q,{depth:4,nodes:5000,table});T.verifyProof(p);proofs.push({source:q.source,back:q.back,proof:p});summary[p.result]++;visited+=p.visited;
 if(i%8===7){write('proofs.json',proofs);console.log(i+1,summary,visited);}
}
write('proofs.json',proofs);write('summary.json',{queries:roots.length,sourceGames:counts,board:{states:table.states,edges:table.edges,missing:table.missing,closed:table.closed,counts:table.counts,rootCounts:roots.reduce((a,q)=>{let v=table.entries[E.key(q.state)]?.value??'unknown';a[v]=(a[v]||0)+1;return a;},{})},live:{counts:summary,visited,proofNodes:proofs.reduce((a,x)=>a+x.proof.entries.length,0)},elapsedMs:Date.now()-t});
