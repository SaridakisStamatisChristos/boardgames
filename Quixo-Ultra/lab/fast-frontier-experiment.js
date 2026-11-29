'use strict';
// Lab 08: frozen tactical contract, exact fast scan and bounded probe reuse.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {performance}=require('node:perf_hooks');
const Q=require('../engine'),B=require('../bitboard'),A=require('../advanced'),T=require('../tournament'),E=require('./adaptive'),Old=require('./tactical-frontier'),F=require('./fast-frontier'),P=require('../puzzles'),Base=require('./baseline'),Deep=require('./deep-strength'),Cycle=require('./cycle-experiment'),Confirm=require('./cycle-confirmation'),Guard=require('./guarded-experiment'),Prev=require('./frontier-experiment');
const ROOT=path.resolve(__dirname,'..'),mk=m=>m.from+':'+m.to,canon=p=>A.canonical(...B.pack(p.board,p.turn),p.turn).key;
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function sources(){
 const original=Prev.sources();
 for(const [name,expected] of [['lab/tactical-frontier.js','1b1785369f6046d9b8ff79fbef69231cf4e2fd5f'],['lab/frontier-experiment.js','a4efcaa6a3764f6f0a0cbf4cc1b658a348feb674']]){
  const b=fs.readFileSync(path.join(ROOT,name)),blob=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
  assert.equal(blob,expected,'Reference drift '+name);
  original[name]={blob,sha256:crypto.createHash('sha256').update(b).digest('hex')};
 }
 return original;
}
function corpus(){
 const seen=new Set(Base.generate().map(canon));
 for(const seed of [0x514c0301,0x514c0401])for(const [i,openingPlies] of [8,20].entries())for(const p of T.openings({pairs:4,openingPlies,seed:seed+i}))seen.add(canon(p));
 const d=Deep.corpus(),c=Cycle.corpus(),g=Guard.corpus();
 for(const p of [...d.deep,...d.matches,...c.oracle,...c.games,...Confirm.openings(),...g.oracle,...g.games,...Prev.corpus()])seen.add(canon(p));
 const rows=[];
 for(const [i,openingPlies] of [12,24].entries())for(const p of T.openings({pairs:3,openingPlies,seed:0x514c1001+i})){
  const k=canon(p);assert(!seen.has(k),'Canonical opening overlap');seen.add(k);
  let board=Array(25).fill(0),turn=1;
  for(const m of p.history){const r=Q.apply(board,turn,m);assert.equal(r.winner,0);board=r.board;turn=r.turn;}
  assert.deepEqual(board,p.board);assert.equal(turn,p.turn);rows.push({...p,id:'fast-'+(rows.length+1),openingPlies,seed:0x514c1001+i});
 }
 assert.equal(rows.length,6);return rows;
}
function exhaustiveLines(){
 // Construct the 12 reference masks independently from row/column coordinates.
 const lines=[];
 for(let i=0;i<5;i++){
  let row=0,col=0;
  for(let j=0;j<5;j++){row|=1<<(5*i+j);col|=1<<(5*j+i);}
  lines.push(row,col);
 }
 let a=0,b=0;for(let i=0;i<5;i++){a|=1<<(6*i);b|=1<<(5*i+4-i);}lines.push(a,b);
 let winners=0;
 const start=performance.now();
 for(let m=0;m<2**25;m++){
  let expected=false;
  for(let j=0;j<lines.length;j++)if((m&lines[j])===lines[j]){expected=true;break;}
  if(F.hasLine(m)!==expected)throw Error('Line predicate counterexample mask '+m);
  winners+=Number(expected);
 }
 return {masks:2**25,winners,elapsedMs:performance.now()-start};
}
function samplePositions(fresh){
 const out=[],seen=new Set();
 const add=(board,turn,id)=>{
  if(Q.winner(board,3-turn))return;
  const k=board.join('')+':'+turn;if(seen.has(k))return;seen.add(k);out.push({board,turn,id});
 };
 for(const p of [...fresh,...Prev.corpus(),...P]){
  add(p.board,p.turn,p.id);
  if(p.solution){const r=Q.apply(p.board,p.turn,p.solution);if(!r.winner)add(r.board,r.turn,'after-'+p.id);}
 }
 // Deterministic reachable histories; retain early, mid and dense nonterminal states.
 let seed=0x514c1101;
 const rng=n=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return Math.floor((seed>>>0)/4294967296*n);};
 for(let game=0;game<32;game++){
  let board=Array(25).fill(0),turn=1;
  for(let ply=0;ply<48;ply++){
   add(board,turn,'walk-'+game+'-'+ply);
   const moves=Q.legalMoves(board,turn);if(!moves.length)break;
   const r=Q.apply(board,turn,moves[rng(moves.length)]);if(r.winner)break;
   board=r.board;turn=r.turn;
  }
 }
 return out;
}
function expectedWin(p,t){return Q.legalMoves(p.board,t).some(m=>Q.apply(p.board,t,m).winner===t);}
function probeChecks(positions){
 const rows=[];let directChecks=0,cachedChecks=0,frontierChecks=0;
 const cacheSizes=[0,1,2,64,32768];
 const caches=cacheSizes.map(size=>{let charged=0;const p=F.createProbe(size,()=>charged++);return {size,p,charged:()=>charged};});
 for(const p of positions){
  const [x,o]=B.pack(p.board,p.turn);
  for(const t of [1,2]){
   const expected=expectedWin(p,t);
   for(const c of caches){
    assert.equal(c.p.wins(x,o,t),expected,'Win probe mismatch');
    assert.equal(c.p.wins(o,x,3-t),expected,'Color-normalized probe mismatch');
    if(c.size)cachedChecks+=2;else directChecks+=2;
   }
  }
  for(const mode of F.MODES){
   let oldCharge=0,fastCharge=0;
   const a=Old.frontier(x,o,p.turn,5,mode,()=>oldCharge++),b=F.frontier(x,o,p.turn,5,mode,()=>fastCharge++);
   assert.deepEqual(a,Prev.leaf(p.board,p.turn,5,mode));
   assert.deepEqual(b,a);assert.equal(fastCharge,oldCharge,'Uncached probe order/accounting changed');
   frontierChecks++;
  }
 }
 for(const c of caches){
  const s=c.p.stats();assert(s.entries<=c.size);assert.equal(s.lookups,s.hits+s.misses);
  if(c.size){assert.equal(s.scans,s.misses);assert.equal(s.evictions,s.misses-s.entries);assert(s.hits>0);}
  else assert.equal(s.lookups,0);
  rows.push({size:c.size,charged:c.charged(),stats:s});
 }
 assert(rows.find(x=>x.size===1).stats.evictions>0,'Expected forced collisions');
 // A thrown budget charge on a cache miss must never store a partial result.
 const eligible=positions.find(p=>p.board.filter(v=>v===p.turn).length>=4&&Q.legalMoves(p.board,p.turn).length>0);
 assert(eligible);const [x,o]=B.pack(eligible.board,eligible.turn);
 let charges=0,interrupt=true;const cache=F.createProbe(1,()=>{if(interrupt&&++charges===2)throw Error('stop');});
 assert.throws(()=>cache.wins(x,o,eligible.turn),/stop/);assert.equal(cache.stats().entries,0);
 interrupt=false;assert.equal(cache.wins(x,o,eligible.turn),expectedWin(eligible,eligible.turn));
 assert.equal(cache.stats().entries,1);
 for(const size of [-1,3,262145,1.5,NaN])assert.throws(()=>F.createProbe(size));
 return {directChecks,cachedChecks,frontierChecks,rows,interruptedMissVerified:true};
}
function search(p,variant,mode,depth,budget){
 const b=p.board.slice(),start=performance.now();
 const r=variant==='shallow'?E.bestMove(b,p.turn,{depth,budget,policy:'shallow'}):variant==='original'?Old.bestMove(b,p.turn,{depth,budget,mode}):F.bestMove(b,p.turn,{depth,budget,mode,cacheSize:variant==='cached'?32768:0});
 const elapsedMs=performance.now()-start;
 assert.deepEqual(b,p.board);assert(r&&Q.legalMoves(b,p.turn).some(m=>mk(m)===mk(r.move)));
 assert(Number.isSafeInteger(r.nodes)&&r.nodes>=0&&r.nodes<=budget);assert(Number.isInteger(r.depth)&&r.depth>=0&&r.depth<=depth);assert(Number.isFinite(r.score));
 if(r.stats?.probeCache){
  const s=r.stats.probeCache;assert(s.entries<=s.capacity);assert.equal(s.lookups,s.hits+s.misses);
  assert(s.lookups<=r.stats.probes&&r.stats.probes<=r.nodes);
 }
 return {...r,elapsedMs};
}
const stable=({elapsedMs,...r})=>r;
function comparable(r){const {elapsedMs,stats,...rest}=r;const {probeCache,...oldStats}=stats;return {...rest,stats:oldStats};}
function exact(p,r,e){assert.equal(r.score,e.best);assert.equal(e.scores.get(mk(r.move)),e.best);}
function verification(positions){
 let uncachedExactControls=0,cachedExactChecks=0,deterministicChecks=0,depthZeroFallbacks=0;const rows=[];
 for(const p of positions){
  const memo=new Map(),oracle=(mode,d)=>{const k=mode+':'+d;if(!memo.has(k))memo.set(k,Prev.oracle(p,d,mode));return memo.get(k);};
  for(const d of [1,2,3])for(const mode of F.MODES){
   const a=search(p,'original',mode,d,2000000),b=search(p,'direct',mode,d,2000000),c=search(p,'cached',mode,d,2000000);
   assert.deepEqual(comparable(a),comparable(b));uncachedExactControls++;
   assert.equal(c.depth,d);exact(p,c,oracle(mode,d));cachedExactChecks++;
   rows.push({position:p.id,mode,depth:d,original:a,direct:b,cached:c});
  }
  for(const mode of ['win','threat'])for(const budget of [1,128,2000,6000,10000]){
   const a=search(p,'original',mode,3,budget),b=search(p,'direct',mode,3,budget),c=search(p,'cached',mode,3,budget),d=search(p,'cached',mode,3,budget);
   assert.deepEqual(comparable(a),comparable(b));uncachedExactControls++;
   assert.deepEqual(stable(c),stable(d));deterministicChecks++;
   if(c.depth){exact(p,c,oracle(mode,c.depth));cachedExactChecks++;}else depthZeroFallbacks++;
   rows.push({position:p.id,mode,budget,original:a,direct:b,cached:c});
  }
 }
 return {rows,uncachedExactControls,cachedExactChecks,deterministicChecks,depthZeroFallbacks};
}
function catalog(){
 const rows=[];
 for(const [i,p] of P.entries())for(const budget of [10000,45000]){
  const base=search(p,'shallow','static',5,budget);
  if(p.plies===1)assert.equal(Q.apply(p.board,p.turn,base.move).winner,p.turn);
  rows.push({puzzleId:p.id,plies:p.plies,budget,variant:'shallow',mode:'static',correct:mk(base.move)===mk(p.solution),result:base});
  for(const mode of ['win','threat']){
   const variants=['original','direct','cached'],shift=(i+(budget===45000?1:0)+(mode==='threat'?1:0))%3;
   const order=variants.slice(shift).concat(variants.slice(0,shift)),results={};
   if(i%2)order.reverse();
   for(const variant of order){
    const r=search(p,variant,mode,5,budget);results[variant]=r;
    if(p.plies===1)assert.equal(Q.apply(p.board,p.turn,r.move).winner,p.turn);
    rows.push({puzzleId:p.id,plies:p.plies,budget,variant,mode,correct:mk(r.move)===mk(p.solution),result:r});
   }
   assert.deepEqual(comparable(results.original),comparable(results.direct),'Uncached catalog behavior changed');
  }
 }
 return rows;
}
function summarize(rows){
 const groups=[];
 for(const [variant,mode] of [['shallow','static'],...['original','direct','cached'].flatMap(v=>['win','threat'].map(m=>[v,m]))])for(const budget of [10000,45000]){
  const rs=rows.filter(x=>x.variant===variant&&x.mode===mode&&x.budget===budget);assert.equal(rs.length,P.length);
  const sum=f=>rs.reduce((n,x)=>n+f(x.result),0);
  const hard=rs.filter(x=>x.plies===5);
  groups.push({variant,mode,budget,correct:rs.filter(x=>x.correct).length,total:rs.length,hardCorrect:hard.filter(x=>x.correct).length,hardTotal:hard.length,meanDepth:sum(x=>x.depth)/rs.length,work:sum(x=>x.nodes),probes:sum(x=>x.stats?.probes??0),cacheHits:sum(x=>x.stats?.probeCache?.hits??0),cacheMisses:sum(x=>x.stats?.probeCache?.misses??0),elapsedMs:sum(x=>x.elapsedMs)});
 }
 return groups;
}
function main(){
 assert.equal(process.argv.length,3,'Usage: node lab/fast-frontier-experiment.js OUTPUT.json');
 const fingerprints=sources(),positions=corpus(),lines=exhaustiveLines(),samples=samplePositions(positions),probes=probeChecks(samples),verified=verification(positions),rows=catalog(),summary=summarize(rows);
 const report={schema:'quixo-engine-lab-08',scope:'unchanged tactical frontier semantics, exact cached probe and charged-work comparison',environment:{node:process.version,platform:process.platform,cpu:os.cpus()[0]?.model,commit:process.env.GITHUB_SHA??null},fingerprints,candidateSHA256:crypto.createHash('sha256').update(fs.readFileSync(require.resolve('./fast-frontier'))).digest('hex'),positions,positionDigest:hash(positions),lines,samples,probes,verified,catalog:rows,summary,limitations:['Only the single-mask line predicate is exhaustively enumerated; complete board space is not','Cached searches may complete a different depth due to changed work accounting','Each eligible lookup is charged; ordinary child generation remains uncharged','Known catalog and shared runner timings are exploratory, not held-out strength or controlled speed claims','No production promotion']};
 const out=path.resolve(process.argv[2]);fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 const {rows:ignored,...counts}=verified;console.log(JSON.stringify({lines,samplePositions:samples.length,probes,verification:counts,tacticalSearches:rows.length,summary},null,2));
}
if(require.main===module)main();
module.exports={sources,corpus,exhaustiveLines,samplePositions,probeChecks,verification,catalog,summarize};
