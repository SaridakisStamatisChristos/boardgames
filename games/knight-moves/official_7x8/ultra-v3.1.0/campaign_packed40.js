'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),Q=require('./quotient40'),P=require('./packed40'),G=require('./packed_graph40');
const dir=process.argv[2];if(!dir)throw Error('Usage: node campaign_packed40.js OUTPUT_DIRECTORY');
fs.mkdirSync(dir,{recursive:true});
let seed=0xb3e27151;const rng=()=>seed=(Math.imul(seed,1664525)+1013904223)>>>0;
const samples=[];
for(const id of [0,2**48-1,2**48,P.PER_VARIANT-1,P.PER_VARIANT,P.SIZE-1,...Array.from({length:4096},()=>(rng()*2**18+(rng()>>>14))%P.SIZE)]){
 const state=P.decodeNominal(id);samples.push({id,state,hex:P.pack(id).toString('hex'),valid:!(E.goal(0,state.balls[0])&&E.goal(1,state.balls[1]))});
}
fs.writeFileSync(path.join(dir,'indices.json'),JSON.stringify(samples));
const rows=[];
for(const geo of ['queen','straight']){
 const roots=[E.initial(geo),E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,geo)];
 const opts={depth:3,limit:30000};
 const start=performance.now(),a=Q.build(roots,opts),mid=performance.now(),b=G.build(roots,opts),end=performance.now();
 A.deepEqual(a,b);const expanded=Q.expand(b);
 fs.writeFileSync(path.join(dir,geo+'-expanded.json'),JSON.stringify(expanded));
 rows.push({geometry:geo,states:b.states,edges:b.edges,missing:b.missing,counts:b.counts,certifiedExpanded:Object.keys(expanded.entries).length,referenceMs:mid-start,packedMs:end-mid,typedArrayBytes:18*opts.limit,nominalIdBytes:7});
}
fs.writeFileSync(path.join(dir,'packed-summary.json'),JSON.stringify(rows));console.log(JSON.stringify(rows));
