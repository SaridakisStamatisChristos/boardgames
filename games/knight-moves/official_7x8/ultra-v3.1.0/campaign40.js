'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),T=require('./tablebase29'),Q=require('./quotient40');
const dir=process.argv[2];if(!dir)throw Error('Usage: node campaign40.js OUTPUT_DIRECTORY');
fs.mkdirSync(dir,{recursive:true});
const write=(name,data)=>fs.writeFileSync(path.join(dir,name),JSON.stringify(data,null,2));
const rows=[];
for(const geo of ['queen','straight']){
 const seeds=[E.initial(geo),E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,geo)];
 const roots=seeds.flatMap(s=>Q.orbit(s).map(T.parse));
 const opts={depth:2,limit:50000};
 const start=performance.now(),a=T.build(roots,opts),mid=performance.now(),q=Q.build(roots,opts),end=performance.now(),b=Q.expand(q);
 A.deepEqual(Object.keys(a.entries).sort(),Object.keys(b.entries).sort());for(const [k,v] of Object.entries(a.entries))A.equal(v.value,b.entries[k].value);
 write(geo+'-expanded.json',b);
 rows.push({geometry:geo,baselineStates:a.states,quotientStates:q.states,baselineEdges:a.edges,quotientEdges:q.edges,certifiedExpanded:Object.keys(b.entries).length,baselineMs:mid-start,quotientMs:end-mid,closed:q.closed});
}
const c=require('./evidence/tablebase29/repetition-counterexample.json'),proofs=[c.fresh,c.repeated].flatMap(p=>[0,1,2,3].map(g=>Q.prove({state:Q.transform(p.state,g),history:p.history.map(k=>E.key(Q.transform(T.parse(k),g)))},{depth:2,nodes:5000})));
write('proofs.json',proofs);write('summary.json',rows);console.log(JSON.stringify(rows));
