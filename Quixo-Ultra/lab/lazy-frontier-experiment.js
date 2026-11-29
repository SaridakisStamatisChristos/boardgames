'use strict';
// Lab 10: identical tactical contract, lazy candidate enumeration and paired-row table.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {performance}=require('node:perf_hooks');
const Q=require('../engine'),B=require('../bitboard'),A=require('../advanced'),T=require('../tournament'),E=require('./adaptive'),F=require('./fast-frontier'),S=require('./symbolic-frontier'),L=require('./lazy-frontier'),P=require('../puzzles'),Base=require('./baseline'),Deep=require('./deep-strength'),Cycle=require('./cycle-experiment'),Confirm=require('./cycle-confirmation'),Guard=require('./guarded-experiment'),Frontier=require('./frontier-experiment'),Fast=require('./fast-frontier-experiment'),Prev=require('./symbolic-frontier-experiment');
const ROOT=path.resolve(__dirname,'..'),mk=m=>m.from+':'+m.to,canon=p=>A.canonical(...B.pack(p.board,p.turn),p.turn).key;
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function sources(){
 const original=Prev.sources();
 for(const [name,expected] of [['lab/symbolic-frontier.js','3da740ca4fb27cd3e331cff6711bd5a59035c286'],['lab/symbolic-frontier-experiment.js','d8c77e92978bd2ad16e3f4ce4526074399b75fef']]){
  const b=fs.readFileSync(path.join(ROOT,name)),blob=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
  assert.equal(blob,expected,'Reference drift '+name);original[name]={blob,sha256:crypto.createHash('sha256').update(b).digest('hex')};
 }
 return original;
}
function corpus(){
 const seen=new Set(Base.generate().map(canon));
 for(const seed of [0x514c0301,0x514c0401])for(const [i,openingPlies] of [8,20].entries())for(const p of T.openings({pairs:4,openingPlies,seed:seed+i}))seen.add(canon(p));
 const d=Deep.corpus(),c=Cycle.corpus(),g=Guard.corpus();
 for(const p of [...d.deep,...d.matches,...c.oracle,...c.games,...Confirm.openings(),...g.oracle,...g.games,...Frontier.corpus(),...Fast.corpus(),...Prev.corpus()])seen.add(canon(p));
 const rows=[];
 for(const [i,openingPlies] of [8,16,24].entries())for(const p of T.openings({pairs:4,openingPlies,seed:0x514c1501+i})){
  const k=canon(p);assert(!seen.has(k),'Canonical opening overlap');seen.add(k);
  let board=Array(25).fill(0),turn=1;
  for(const m of p.history){const r=Q.apply(board,turn,m);assert.equal(r.winner,0);board=r.board;turn=r.turn;}
  assert.deepEqual(board,p.board);assert.equal(turn,p.turn);rows.push({...p,id:'lazy-'+(rows.length+1),openingPlies,seed:0x514c1501+i});
 }
 assert.equal(rows.length,12);return rows;
}
function samples(positions){
 const rows=Fast.samplePositions(positions),seen=new Set(rows.map(p=>p.board.join('')+':'+p.turn));let seed=0x514c1601,arbitrary=0;
 function next(){seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed>>>0;}
 for(let n=0;n<50000&&arbitrary<4096;n++){
  const board=Array.from({length:25},()=>next()%3),turn=1+(next()&1);
  if(Q.winner(board,3-turn))continue;
  const k=board.join('')+':'+turn;if(seen.has(k))continue;seen.add(k);rows.push({board,turn,id:'arbitrary-'+arbitrary++});
 }
 assert.equal(arbitrary,4096);return rows;
}
function kernelChecks(positions){
 const rows=samples(positions),work={original:0,union:0,lazy:0,paired:0},probes={original:S.createProbe(0,()=>work.original++)};
 for(const k of L.KERNELS)probes[k]=L.createProbe(0,()=>work[k]++,k);
 let winChecks=0,frontierChecks=0,cacheChecks=0,strictWorkReduction=0,strictWorkIncrease=0;
 const caches=[1,64].flatMap(size=>['lazy','paired'].map(kernel=>L.createProbe(size,()=>{},kernel)));
 for(const p of rows){
  const [x,o]=B.pack(p.board,p.turn);
  for(const turn of [1,2]){
   const expected=Q.legalMoves(p.board,turn).some(m=>Q.apply(p.board,turn,m).winner===turn);
   const before={...work};
   for(const probe of Object.values(probes)){assert.equal(probe.wins(x,o,turn),expected);winChecks++;}
   assert.equal(work.original-before.original,work.union-before.union);
   assert.equal(work.lazy-before.lazy,work.paired-before.paired);
   if(work.lazy-before.lazy<work.union-before.union)strictWorkReduction++;
   if(work.lazy-before.lazy>work.union-before.union)strictWorkIncrease++;
   for(const cache of caches){
    assert.equal(cache.wins(x,o,turn),expected);assert.equal(cache.wins(o,x,3-turn),expected);cacheChecks+=2;
   }
  }
  for(const mode of L.MODES){
   const expected=Frontier.leaf(p.board,p.turn,5,mode);
   for(const kernel of L.KERNELS){
    const probe=L.createProbe(0,()=>{},kernel);
    assert.deepEqual(L.frontier(x,o,p.turn,5,mode,()=>{},probe),expected);frontierChecks++;
   }
  }
 }
 for(const c of caches){const s=c.stats();assert(s.entries<=s.capacity);assert.equal(s.lookups,s.hits+s.misses);assert(s.hits>0&&s.evictions>0);}
 const p=rows.find(p=>p.board.filter(v=>v===p.turn).length>=4);assert(p);
 const [x,o]=B.pack(p.board,p.turn);
 for(const kernel of L.KERNELS){
  let n=0,stop=true;const c=L.createProbe(1,()=>{if(stop&&++n===2)throw Error('interrupt');},kernel);
  assert.throws(()=>c.wins(x,o,p.turn),/interrupt/);assert.equal(c.stats().entries,0);
  stop=false;assert.equal(c.wins(x,o,p.turn),S.createProbe(0).wins(x,o,p.turn));assert.equal(c.stats().entries,1);
 }
 assert.throws(()=>L.createProbe(0,()=>{},'invalid'));
 const geometry=L.geometry(),old=S.geometry();assert.deepEqual(geometry.clauses,old.clauses);assert.equal(geometry.pairBytes,2*1024*geometry.words*4);
 return {positions:rows.length,winChecks,frontierChecks,cacheChecks,work,strictWorkReduction,strictWorkIncrease,pairBytes:geometry.pairBytes,lookupBytes:geometry.lookupBytes,interruptedMissChecks:3,sampleDigest:hash(rows)};
}
function search(p,kernel,mode,depth,budget){
 const b=p.board.slice(),start=performance.now();
 const r=kernel==='shallow'?E.bestMove(b,p.turn,{depth,budget,policy:'shallow'}):kernel==='direct'?F.bestMove(b,p.turn,{depth,budget,mode,cacheSize:0}):kernel==='original'?S.bestMove(b,p.turn,{depth,budget,mode,cacheSize:0}):L.bestMove(b,p.turn,{depth,budget,mode,kernel,cacheSize:0});
 const elapsedMs=performance.now()-start;
 assert.deepEqual(b,p.board);assert(r&&Q.legalMoves(b,p.turn).some(m=>mk(m)===mk(r.move)));assert(Number.isSafeInteger(r.nodes)&&r.nodes>=0&&r.nodes<=budget);assert(Number.isInteger(r.depth)&&r.depth>=0&&r.depth<=depth);assert(Number.isFinite(r.score));
 if(kernel!=='shallow')assert(r.stats.probes>=0&&r.stats.probes<=r.nodes);
 return {...r,elapsedMs};
}
const stable=({elapsedMs,...r})=>r;
function verify(positions){
 let exactChecks=0,unionControls=0,pairedControls=0,boundedRepeats=0,depthZeroFallbacks=0;const rows=[];
 for(const p of positions){
  const cache=new Map(),oracle=(mode,d)=>{const k=mode+':'+d;if(!cache.has(k))cache.set(k,Frontier.oracle(p,d,mode));return cache.get(k);};
  const check=(r,e)=>{assert.equal(r.score,e.best);assert.equal(e.scores.get(mk(r.move)),e.best);exactChecks++;};
  for(const mode of L.MODES)for(const d of [1,2,3]){
   const a=search(p,'original',mode,d,2000000),u=search(p,'union',mode,d,2000000),l=search(p,'lazy',mode,d,2000000),q=search(p,'paired',mode,d,2000000);
   assert.deepEqual(stable(a),stable(u));unionControls++;assert.deepEqual(stable(l),stable(q));pairedControls++;
   for(const r of [u,l,q]){assert.equal(r.depth,d);check(r,oracle(mode,d));}
   rows.push({position:p.id,mode,depth:d,union:u,lazy:l,paired:q});
  }
  for(const mode of ['win','threat'])for(const budget of [1,128,2000,6000,10000]){
   const a=search(p,'lazy',mode,3,budget),b=search(p,'paired',mode,3,budget),c=search(p,'lazy',mode,3,budget);
   assert.deepEqual(stable(a),stable(b));pairedControls++;assert.deepEqual(stable(a),stable(c));boundedRepeats++;
   if(a.depth)check(a,oracle(mode,a.depth));else depthZeroFallbacks++;
   rows.push({position:p.id,mode,budget,lazy:a,paired:b});
  }
 }
 return {rows,exactChecks,unionControls,pairedControls,boundedRepeats,depthZeroFallbacks};
}
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const median=a=>{const b=a.slice().sort((x,y)=>x-y);return (b[(b.length-1)>>1]+b[b.length>>1])/2;};
function timings(positions){
 const kernels=['direct','original','lazy','paired'],rows=[];
 // Same requested depth and large cap; warm up; all measured samples retained.
 for(const p of positions)for(const mode of ['win','threat'])for(const kernel of kernels)search(p,kernel,mode,3,2000000);
 for(let rep=0;rep<5;rep++)for(const [i,p] of positions.entries())for(const mode of ['win','threat']){
  const shift=(i+rep+(mode==='threat'?1:0))%kernels.length,order=kernels.slice(shift).concat(kernels.slice(0,shift));if(rep%2)order.reverse();
  for(const kernel of order){const r=search(p,kernel,mode,3,2000000);assert.equal(r.depth,3);rows.push({position:p.id,mode,kernel,rep,result:r});}
 }
 const summary=[];
 for(const mode of ['win','threat'])for(const kernel of kernels){
  const rs=rows.filter(x=>x.mode===mode&&x.kernel===kernel),totals=Array.from({length:5},(_,i)=>rs.filter(x=>x.rep===i).reduce((s,x)=>s+x.result.elapsedMs,0));
  const ratios=totals.map((v,i)=>v/rows.filter(x=>x.mode===mode&&x.kernel==='original'&&x.rep===i).reduce((s,x)=>s+x.result.elapsedMs,0));
  summary.push({mode,kernel,medianTotalMs:median(totals),medianRatioToOriginal:median(ratios),totalNodes:rs.filter(x=>x.rep===0).reduce((s,x)=>s+x.result.nodes,0),repetitions:totals});
 }
 return {rows,summary};
}
function catalog(){
 const rows=[];
 for(const [i,p] of P.entries())for(const budget of [10000,45000]){
  const configs=[['shallow','static'],...['original','lazy','paired'].flatMap(k=>['win','threat'].map(m=>[k,m]))],shift=(i+(budget===45000?1:0))%configs.length,order=configs.slice(shift).concat(configs.slice(0,shift));if(i%2)order.reverse();
  for(const [kernel,mode] of order){const r=search(p,kernel,mode,5,budget);if(p.plies===1)assert.equal(Q.apply(p.board,p.turn,r.move).winner,p.turn);rows.push({puzzleId:p.id,plies:p.plies,budget,kernel,mode,correct:mk(r.move)===mk(p.solution),result:r});}
 }
 assert.equal(rows.length,1848);return rows;
}
function summarize(rows){
 const groups=[];
 for(const [kernel,mode] of [['shallow','static'],...['original','lazy','paired'].flatMap(k=>['win','threat'].map(m=>[k,m]))])for(const budget of [10000,45000]){
  const rs=rows.filter(x=>x.kernel===kernel&&x.mode===mode&&x.budget===budget);assert.equal(rs.length,P.length);
  const hard=rs.filter(x=>x.plies===5);
  groups.push({kernel,mode,budget,correct:rs.filter(x=>x.correct).length,total:rs.length,hardCorrect:hard.filter(x=>x.correct).length,hardTotal:hard.length,meanDepth:mean(rs.map(x=>x.result.depth)),work:rs.reduce((s,x)=>s+x.result.nodes,0),elapsedMs:rs.reduce((s,x)=>s+x.result.elapsedMs,0)});
 }
 return groups;
}
function main(){
 assert.equal(process.argv.length,3,'Usage: node lab/lazy-frontier-experiment.js OUTPUT.json');
 const fingerprints=sources(),positions=corpus(),kernels=kernelChecks(positions),verified=verify(positions),timed=timings(positions),rows=catalog(),summary=summarize(rows);
 const report={schema:'quixo-engine-lab-10',scope:'equivalent lazy symbolic probe and paired lookup, matched fixed-depth timing and known-catalog checks',environment:{node:process.version,platform:process.platform,cpu:os.cpus()[0]?.model,commit:process.env.GITHUB_SHA??null},fingerprints,candidateSHA256:crypto.createHash('sha256').update(fs.readFileSync(require.resolve('./lazy-frontier'))).digest('hex'),positions,positionDigest:hash(positions),kernels,verified,timed,catalog:rows,summary,limitations:['Finite probe sample does not exhaust all two-color boards','Lazy candidate ordering can change charged work and completed depth','Paired tables have additional memory overhead','Fixed-depth timings on shared CI runner are descriptive','Known catalog is not independent strength evidence','No production promotion']};
 const out=path.resolve(process.argv[2]);fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 const {rows:ignored,...checks}=verified;console.log(JSON.stringify({kernels,verification:checks,timing:timed.summary,tacticalSearches:rows.length,summary},null,2));
}
if(require.main===module)main();
module.exports={sources,corpus,samples,kernelChecks,verify,timings,catalog,summarize};
