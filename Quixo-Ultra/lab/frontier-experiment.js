'use strict';
// Lab 07: independently verify tactical frontier and quantify costs/benefits.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {performance}=require('node:perf_hooks');
const Q=require('../engine'),B=require('../bitboard'),A=require('../advanced'),T=require('../tournament'),E=require('./adaptive'),F=require('./tactical-frontier'),P=require('../puzzles'),Base=require('./baseline'),Deep=require('./deep-strength'),Previous=require('./cycle-experiment'),Confirm=require('./cycle-confirmation'),Guard=require('./guarded-experiment');
const ROOT=path.resolve(__dirname,'..'),M=1000000,INF=2000000,mk=m=>m.from+':'+m.to,canon=p=>A.canonical(...B.pack(p.board,p.turn),p.turn).key;
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function sources(){
 const original=Guard.sources();
 const name='lab/guarded-experiment.js',b=fs.readFileSync(path.join(ROOT,name)),blob=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
 assert.equal(blob,'3fc4395fd92a4c77c7be07f444d127c1e4150a1c','Guarded baseline drift');
 return {...original,[name]:{blob,sha256:crypto.createHash('sha256').update(b).digest('hex')}};
}
function corpus(){
 const seen=new Set(Base.generate().map(canon));
 for(const seed of [0x514c0301,0x514c0401])for(const [i,openingPlies] of [8,20].entries())for(const p of T.openings({pairs:4,openingPlies,seed:seed+i}))seen.add(canon(p));
 const d=Deep.corpus(),c=Previous.corpus(),g=Guard.corpus();for(const p of [...d.deep,...d.matches,...c.oracle,...c.games,...Confirm.openings(),...g.oracle,...g.games])seen.add(canon(p));
 const rows=[];
 for(const [i,openingPlies] of [10,22].entries())for(const p of T.openings({pairs:3,openingPlies,seed:0x514c0f01+i})){
  const k=canon(p);assert(!seen.has(k),'Canonical opening overlap');seen.add(k);
  let board=Array(25).fill(0),turn=1;
  for(const m of p.history){const r=Q.apply(board,turn,m);assert.equal(r.winner,0);board=r.board;turn=r.turn;}
  assert.deepEqual(board,p.board);assert.equal(turn,p.turn);rows.push({...p,id:'fresh-'+(rows.length+1),openingPlies,seed:0x514c0f01+i});
 }
 assert.equal(rows.length,6);return rows;
}
// Independent array oracle. Exhaustively enumerate legal moves with no bitboard
// cardinality shortcut, no TT, no deduplication, and no experimental kernel calls.
function immediate(board,p){
 return Q.legalMoves(board,p).some(m=>Q.apply(board,p,m).winner===p);
}
function leaf(board,p,ply,mode){
 const fallback={value:Q.evaluate(board,p),kind:'static'};
 if(mode==='static')return fallback;
 if(immediate(board,p))return {value:M-ply,kind:'win'};
 if(mode==='win'||!immediate(board,3-p))return fallback;
 const moves=Q.legalMoves(board,p);
 if(!moves.length)return fallback;
 const children=moves.map(m=>Q.apply(board,p,m));
 if(children.some(r=>r.winner===p||(!r.winner&&!immediate(r.board,r.turn))))return fallback;
 return {value:-M+ply+Number(children.some(r=>!r.winner)),kind:'loss'};
}
function proofCheck(p,ply,mode){
 const expected=leaf(p.board,p.turn,ply,mode),[x,o]=B.pack(p.board,p.turn);let probes=0;
 const actual=F.frontier(x,o,p.turn,ply,mode,()=>probes++);
 assert.deepEqual(actual,expected,'Tactical frontier mismatch');
 assert(Number.isSafeInteger(probes)&&probes>=0&&probes<=44*46,'Probe accounting range');
 // Cross-check every mate claim against actual exhaustive 1/2-ply minimax.
 // A static result makes NO claim that there is no forced loss.
 if(actual.kind!=='static'){
  const exact=Deep.oracle(p.board,p.turn,actual.kind==='win'?1:2);
  assert.equal(actual.value,actual.kind==='win'?M-ply:exact.best+ply);
  if(actual.kind==='win')assert.equal(exact.best,M);
  else assert(exact.best<=-M+1);
 }
 return {...actual,probes};
}
function leafCases(positions){
 const rows=[],counts={win:0,loss:0,static:0},seen=new Set();
 const all=[...positions];
 for(const p of P){
  all.push({id:'puzzle-'+p.id,board:p.board,turn:p.turn});
  const r=Q.apply(p.board,p.turn,p.solution);
  if(!r.winner)all.push({id:'after-'+p.id,board:r.board,turn:r.turn});
 }
 // Check the fresh openings and both sides of each applicable known puzzle.
 for(const p of all){
  const k=p.board.join('')+':'+p.turn;if(seen.has(k))continue;seen.add(k);
  for(const mode of F.MODES){
   const a=proofCheck(p,0,mode),b=proofCheck(p,5,mode);assert.equal(a.kind,b.kind);
   if(a.kind==='win')assert.equal(b.value,a.value-5);
   else if(a.kind==='loss')assert.equal(b.value,a.value+5);
   else assert.equal(a.value,b.value);
   counts[a.kind]++;rows.push({position:p,mode,atZero:a,atFive:b});
  }
 }
 assert(counts.win>0&&counts.loss>0&&counts.static>0,'Expected all frontier dispositions in fixed corpus');
 return {rows,counts,positions:seen.size};
}
// Full window at every root, independent array alpha-beta for changed leaf contract.
function oracle(p,depth,mode){
 let visits=0;
 function value(b,t,d,ply,alpha,beta){
  visits++;
  if(!d)return leaf(b,t,ply,mode).value;
  let best=-INF;
  for(const m of Q.legalMoves(b,t)){
   const r=Q.apply(b,t,m),v=r.winner?(r.winner===t?M-ply:-M+ply):-value(r.board,r.turn,d-1,ply+1,-beta,-alpha);
   best=Math.max(best,v);alpha=Math.max(alpha,v);if(alpha>=beta)break;
  }
  return best===-INF?0:best===0?0:best;
 }
 const scores=new Map();
 for(const m of Q.legalMoves(p.board,p.turn)){
  const r=Q.apply(p.board,p.turn,m),v=r.winner?(r.winner===p.turn?M:-M):-value(r.board,r.turn,depth-1,1,-INF,INF);
  scores.set(mk(m),v===0?0:v);
 }
 assert(scores.size);return {best:Math.max(...scores.values()),scores,visits};
}
function search(p,mode,depth,budget){
 const b=p.board.slice(),start=performance.now();
 const r=mode==='shallow'?E.bestMove(b,p.turn,{depth,budget,policy:'shallow'}):F.bestMove(b,p.turn,{depth,budget,mode});
 const elapsedMs=performance.now()-start;
 assert.deepEqual(b,p.board);assert(r&&Q.legalMoves(p.board,p.turn).some(m=>mk(m)===mk(r.move)));
 assert(Number.isSafeInteger(r.nodes)&&r.nodes>=0&&r.nodes<=budget);assert(Number.isInteger(r.depth)&&r.depth>=0&&r.depth<=depth);assert(Number.isFinite(r.score));
 if(mode!=='shallow'){assert(Number.isSafeInteger(r.stats.probes)&&r.stats.probes>=0&&r.stats.probes<=r.nodes);if(mode==='static')assert.equal(r.stats.probes,0);}
 return {...r,elapsedMs};
}
const stable=({elapsedMs,...r})=>r;
function exact(p,r,e){assert.equal(r.score,e.best,'Exact horizon score mismatch');assert.equal(e.scores.get(mk(r.move)),e.best,'Nonoptimal move under named frontier contract');}
function verification(positions){
 let exactChecks=0,staticControls=0,boundedRepeats=0,depthZeroFallbacks=0;const rows=[];
 for(const p of positions){
  const cache=new Map(),get=(mode,d)=>{const k=mode+':'+d;if(!cache.has(k))cache.set(k,oracle(p,d,mode));return cache.get(k);};
  for(const d of [1,2,3])for(const mode of F.MODES){
   const e=get(mode,d),r=search(p,mode,d,2000000);assert.equal(r.depth,d);exact(p,r,e);exactChecks++;
   if(mode==='static'){
    const base=Deep.oracle(p.board,p.turn,d);assert.deepEqual([...e.scores],[...base.scores]);
    const a=stable(search(p,'shallow',d,2000000)),b=stable(r);const {probes,frontierWins,frontierLosses,...stats}=b.stats;
    assert.deepEqual({...b,stats},a);staticControls++;
   }
   rows.push({position:p.id,mode,requestedDepth:d,result:r,oracle:{best:e.best,optimal:[...e.scores].filter(x=>x[1]===e.best).map(x=>x[0]),visits:e.visits}});
  }
  for(const mode of ['win','threat'])for(const budget of [1,128,2000,6000]){
   const a=search(p,mode,3,budget),b=search(p,mode,3,budget);assert.deepEqual(stable(a),stable(b));boundedRepeats++;
   if(a.depth>0){exact(p,a,get(mode,a.depth));exactChecks++;}else depthZeroFallbacks++;
   rows.push({position:p.id,mode,budget,result:a});
  }
 }
 assert.throws(()=>F.bestMove(positions[0].board,positions[0].turn,{mode:'invalid'}));
 assert.equal(F.bestMove([1,1,1,1,1,...Array(20).fill(0)],2),null);
 return {rows,exactChecks,staticControls,boundedRepeats,depthZeroFallbacks};
}
function tactics(){
 const rows=[];
 for(const p of P)for(const budget of [10000,45000])for(const mode of ['shallow','win','threat']){
  const r=search(p,mode,5,budget),correct=mk(r.move)===mk(p.solution);
  if(p.plies===1)assert.equal(Q.apply(p.board,p.turn,r.move).winner,p.turn,'Immediate win missed');
  rows.push({puzzleId:p.id,plies:p.plies,budget,mode,correct,expected:p.solution,result:r});
 }
 return rows;
}
function summarize(rows){
 const groups=[];
 for(const mode of ['shallow','win','threat'])for(const budget of [10000,45000])for(const plies of [1,3,5]){
  const rs=rows.filter(x=>x.mode===mode&&x.budget===budget&&x.plies===plies);assert(rs.length);
  groups.push({mode,budget,plies,correct:rs.filter(x=>x.correct).length,total:rs.length,meanDepth:rs.reduce((n,x)=>n+x.result.depth,0)/rs.length,meanWork:rs.reduce((n,x)=>n+x.result.nodes,0)/rs.length,probes:rs.reduce((n,x)=>n+(x.result.stats?.probes??0),0),frontierWins:rs.reduce((n,x)=>n+(x.result.stats?.frontierWins??0),0),frontierLosses:rs.reduce((n,x)=>n+(x.result.stats?.frontierLosses??0),0),elapsedMs:rs.reduce((n,x)=>n+x.result.elapsedMs,0)});
 }
 return groups;
}
function main(){
 assert.equal(process.argv.length,3,'Usage: node lab/frontier-experiment.js OUTPUT.json');
 const fingerprints=sources(),positions=corpus(),leaves=leafCases(positions),verified=verification(positions),catalog=tactics(),summary=summarize(catalog);
 const report={schema:'quixo-engine-lab-07',scope:'tactical leaf proof, distinct horizon contract and known-catalog regression; no production promotion',environment:{node:process.version,platform:process.platform,cpu:os.cpus()[0]?.model,commit:process.env.GITHUB_SHA??null},fingerprints,candidateSHA256:crypto.createHash('sha256').update(fs.readFileSync(require.resolve('./tactical-frontier'))).digest('hex'),positions,positionDigest:hash(positions),leaves,verified,catalog,summary,limitations:['Static fallback does not prove a safe position','Selective horizon contract differs from fixed-depth static minimax','Probe-inclusive work units are not directly equal to baseline node work or wall time','Academy catalog is known, not held out','No competitive strength claim or production promotion']};
 const out=path.resolve(process.argv[2]);fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 const {rows,...counts}=verified;console.log(JSON.stringify({freshPositions:positions.length,leafPositions:leaves.positions,leafCases:leaves.rows.length,leafDispositions:leaves.counts,verification:counts,tacticalSearches:catalog.length,summary},null,2));
}
if(require.main===module)main();
module.exports={sources,corpus,leaf,proofCheck,leafCases,oracle,verification,tactics,summarize};
