'use strict';
// Quixo Lab 03: prespecified deep search, tactical regression and paired strength.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {performance}=require('node:perf_hooks');
const Q=require('../engine'),B=require('../bitboard'),A=require('../advanced'),T=require('../tournament'),E=require('./adaptive'),Base=require('./baseline'),P=require('../puzzles');
const M=1000000,INF=2000000,root=path.resolve(__dirname,'..');
const names=['advanced','bitboard','shallow'];
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const moveKey=m=>m.from+':'+m.to;
const posKey=p=>A.canonical(...B.pack(p.board,p.turn),p.turn).key;
function sources(){
 const original=Base.checkSources();
 for(const [name,expected] of [['lab/adaptive.js','1f75a1679096a360cf1f4a0fdf1d8fb29d828cc8'],['lab/baseline.js','5090304273043eb4d7a1379f533663f135263c3d'],['lab/adaptive-experiment.js','281751e2dee0fc19ce780f92dfad3eee0d2c0702']]){
  const b=fs.readFileSync(path.join(root,name)),blob=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
  assert.equal(blob,expected,'Reference source drift: '+name);
  original[name]={blob,sha256:crypto.createHash('sha256').update(b).digest('hex')};
 }
 return original;
}
function corpus(){
 const seen=new Set(Base.generate().map(posKey));
 // Reconstruct the prior calibration and holdout sets exactly, before generating fresh positions.
 for(const seed of [0x514c0301,0x514c0401])for(const [i,openingPlies] of [8,20].entries()){
  for(const p of T.openings({pairs:4,openingPlies,seed:seed+i}))seen.add(posKey(p));
 }
 const out={deep:[],matches:[]};
 for(const [split,seed,plies,pairs] of [['deep',0x514c0501,[12,24],4],['matches',0x514c0601,[12,20],4]]){
  for(const [i,openingPlies] of plies.entries()){
   for(const p of T.openings({pairs,openingPlies,seed:seed+i})){
    assert(!seen.has(posKey(p)),'Canonical overlap');seen.add(posKey(p));
    let board=Array(25).fill(0),turn=1;
    for(const m of p.history){const r=Q.apply(board,turn,m);assert.equal(r.winner,0);board=r.board;turn=r.turn;}
    assert.deepEqual(board,p.board);assert.equal(turn,p.turn);
    out[split].push({...p,id:split+'-'+(out[split].length+1),seed:seed+i,openingPlies});
   }
  }
 }
 return out;
}
// Independent array alpha-beta: full window at EACH root, no transposition,
// deduplication, iterative deepening, symmetry, PVS, or production search.
function oracle(board,turn,depth){
 let visits=0;
 function value(b,p,d,ply,alpha,beta){
  visits++;if(!d)return Q.evaluate(b,p);
  let best=-INF;
  for(const move of Q.legalMoves(b,p)){
   const r=Q.apply(b,p,move),v=r.winner?(r.winner===p?M-ply:-M+ply):-value(r.board,r.turn,d-1,ply+1,-beta,-alpha);
   best=Math.max(best,v);alpha=Math.max(alpha,v);if(alpha>=beta)break;
  }
  return best===-INF?0:best===0?0:best;
 }
 const scores=new Map();
 for(const m of Q.legalMoves(board,turn)){
  const r=Q.apply(board,turn,m),v=r.winner?(r.winner===turn?M:-M):-value(r.board,r.turn,depth-1,1,-INF,INF);
  scores.set(moveKey(m),v===0?0:v);
 }
 assert(scores.size);return {best:Math.max(...scores.values()),scores,visits};
}
function search(name,p,depth,budget){
 assert(names.includes(name));const engine=name==='advanced'?A:name==='bitboard'?B:E;
 const b=p.board.slice(),start=performance.now(),r=engine.bestMove(b,p.turn,{depth,budget,...(name==='shallow'?{policy:'shallow'}:{})}),elapsedMs=performance.now()-start;
 assert.deepEqual(b,p.board);assert(r&&Q.legalMoves(p.board,p.turn).some(m=>moveKey(m)===moveKey(r.move)));
 assert(Number.isSafeInteger(r.nodes)&&r.nodes>=0&&r.nodes<=budget);
 assert(Number.isInteger(r.depth)&&r.depth>=0&&r.depth<=depth);assert(Number.isFinite(r.score));
 return {engine:name,position:p.id,requestedDepth:depth,budget,move:r.move,score:r.score,depth:r.depth,nodes:r.nodes,elapsedMs};
}
const stable=({elapsedMs,...r})=>r;
function deep(positions){
 const rows=[],oracles=[],budgets=[],timings=[];
 for(const p of positions){
  const u=Base.exactRoots(p.board,p.turn,3),v=oracle(p.board,p.turn,3);
  assert.deepEqual([...v.scores],[...u.scores],'Independent oracle disagreement at depth 3');
  for(const d of [4,5]){
   const exact=oracle(p.board,p.turn,d);
   oracles.push({position:p.id,depth:d,best:exact.best,optimal:[...exact.scores].filter(x=>x[1]===exact.best).map(x=>x[0]),visits:exact.visits});
   for(const name of names){
    const row=search(name,p,d,1000000);
    // Exact agreement must hold whenever the requested depth completes.
    // Incomplete cases remain visible and are not given exact-depth credit.
    if(row.depth===d){assert.equal(row.score,exact.best);assert.equal(exact.scores.get(moveKey(row.move)),exact.best);}
    else if(row.depth>0){const e=oracle(p.board,p.turn,row.depth);assert.equal(row.score,e.best);assert.equal(e.scores.get(moveKey(row.move)),e.best);}
    rows.push({...row,exactRequestedDepth:row.depth===d});
   }
  }
  for(const budget of [10000,45000,150000])for(const name of names){
   const a=search(name,p,6,budget),b=search(name,p,6,budget);
   assert.deepEqual(stable(a),stable(b),'Nondeterministic node-budget search');budgets.push(a);
  }
 }
 // Warm-up by previous searches; counterbalance across positions and repetitions.
 // All calls remain in the report, including incomplete depth-5 results.
 for(let rep=0;rep<5;rep++)for(let i=0;i<positions.length;i++){
  const p=positions[(i+rep)%positions.length],shift=(rep+i)%names.length;
  const order=names.slice(shift).concat(names.slice(0,shift));if(rep%2)order.reverse();
  for(const name of order)timings.push({...search(name,p,5,1000000),rep});
 }
 for(const row of timings){const control=rows.find(x=>x.engine===row.engine&&x.position===row.position&&x.requestedDepth===5);assert(control,'Missing deterministic control');
  for(const k of ['depth','score','nodes'])assert.equal(row[k],control[k]);
  assert.deepEqual(row.move,control.move);
 }
 return {rows,oracles,budgets,timings};
}
function tactics(){
 const rows=[];
 for(const p of P)for(const budget of [10000,45000])for(const name of names){
  const r=search(name,p,5,budget);
  const correct=moveKey(r.move)===moveKey(p.solution);
  if(p.plies===1)assert.equal(Q.apply(p.board,p.turn,r.move).winner,p.turn,'Missed immediate win');
  rows.push({...r,puzzleId:p.id,plies:p.plies,correct,expected:p.solution});
 }
 return rows;
}
// Equal-time target is SOFT: calls are synchronous and not interruptible.
// The entire restart ladder is charged to elapsed wall time and cumulative nodes.
// No result from a shallower iteration can replace a deeper completed result.
function timed(name,p,ms,maxBudget=45000){
 const start=performance.now();let cap=256,best=null,attempts=0,nodes=0;
 while(nodes<maxBudget){
  cap=Math.min(cap,maxBudget-nodes);if(cap<1)break;
  const before=performance.now(),r=search(name,p,6,cap),cost=performance.now()-before;
  attempts++;nodes+=r.nodes;
  if(!best||r.depth>=best.depth)best=r;
  const elapsed=performance.now()-start,remaining=ms-elapsed;
  if(r.depth===6||Math.abs(r.score)>=999900||remaining<=0||cap>=maxBudget||nodes>=maxBudget)break;
  const next=Math.min(cap*2,maxBudget-nodes);
  if(next<=cap||cost*next/cap*1.25>remaining)break;
  cap=next;
 }
 assert(best&&nodes<=maxBudget);
 const elapsedMs=performance.now()-start;
 return {...best,nodes,attempts,elapsedMs,targetMs:ms,overrunMs:Math.max(0,elapsedMs-ms)};
}
function game(open,opponent,aColor,mode){
 let board=open.board.slice(),turn=open.turn,winner=0;const moves=[],seen=new Map();
 let maxRepeat=0;
 for(let ply=0;ply<96&&!winner;ply++){
  const k=board.join('')+':'+turn,c=(seen.get(k)||0)+1;seen.set(k,c);maxRepeat=Math.max(maxRepeat,c);
  const lane=turn===aColor?'a':'b',name=lane==='a'?'shallow':opponent,p={id:open.id+'-'+ply,board,turn};
  const r=mode==='nodes'?{...search(name,p,6,6000),attempts:1,targetMs:null,overrunMs:0}:timed(name,p,20);
  assert(r.nodes<=(mode==='nodes'?6000:45000));
  const next=Q.apply(board,turn,r.move);moves.push({...r,turn,lane});board=next.board;turn=next.turn;winner=next.winner;
 }
 return {opening:open.id,aColor,opponent,mode,winner,outcome:winner?(winner===aColor?'a':'b'):'unresolved',reason:winner?'line':'move-limit',maxRepeat,moves,finalBoard:board,finalTurn:turn};
}
function replay(g,open){
 let b=open.board.slice(),p=open.turn,w=0;assert.equal(g.opening,open.id);
 for(const m of g.moves){assert(!w);assert.equal(m.turn,p);assert.equal(m.lane,p===g.aColor?'a':'b');assert.equal(m.engine,m.lane==='a'?'shallow':g.opponent);
  assert(m.nodes<=(g.mode==='nodes'?6000:45000));const r=Q.apply(b,p,m.move);b=r.board;p=r.turn;w=r.winner;}
 assert.deepEqual(b,g.finalBoard);assert.equal(p,g.finalTurn);assert.equal(w,g.winner);
 assert.equal(g.outcome,w?(w===g.aColor?'a':'b'):'unresolved');
 if(!w)assert.equal(g.moves.length,96);
}
function matches(positions){
 const games=[];
 for(const mode of ['nodes','time'])for(const opponent of ['advanced','bitboard'])for(const [i,open] of positions.entries()){
  // Alternate which color runs first; both colors share the exact opening.
  for(const color of i%2?[2,1]:[1,2]){const g=game(open,opponent,color,mode);replay(g,open);games.push(g);}
 }
 return games;
}
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const median=a=>{const b=a.slice().sort((x,y)=>x-y);return (b[(b.length-1)>>1]+b[b.length>>1])/2;};
function summarize(d,t,g){
 const out={deep:[],budgets:[],tactics:[],matches:[]};
 for(const name of names){
  const rr=d.rows.filter(x=>x.engine===name),tt=d.timings.filter(x=>x.engine===name);
  const totals=Array.from({length:5},(_,i)=>tt.filter(x=>x.rep===i).reduce((s,x)=>s+x.elapsedMs,0));
  out.deep.push({engine:name,exactCompleted:rr.filter(x=>x.exactRequestedDepth).length,total:rr.length,depth5Complete:rr.filter(x=>x.requestedDepth===5&&x.depth===5).length,medianDepth5TotalMs:median(totals),timingsComparable:tt.every(x=>x.depth===5),depth5Nodes:rr.filter(x=>x.requestedDepth===5).reduce((s,x)=>s+x.nodes,0)});
  for(const budget of [10000,45000,150000]){
   const rs=d.budgets.filter(x=>x.engine===name&&x.budget===budget);
   out.budgets.push({engine:name,budget,meanDepth:mean(rs.map(x=>x.depth)),maxDepth:Math.max(...rs.map(x=>x.depth))});
  }
  for(const budget of [10000,45000])for(const plies of [1,3,5]){
   const rs=t.filter(x=>x.engine===name&&x.budget===budget&&x.plies===plies);
   out.tactics.push({engine:name,budget,plies,correct:rs.filter(x=>x.correct).length,total:rs.length,meanDepth:mean(rs.map(x=>x.depth))});
  }
 }
 for(const mode of ['nodes','time'])for(const opponent of ['advanced','bitboard']){
  const rs=g.filter(x=>x.mode===mode&&x.opponent===opponent);assert.equal(rs.length,16);
  const laneStats=lane=>{const ms=rs.flatMap(x=>x.moves.filter(m=>m.lane===lane));return {moves:ms.length,meanDepth:mean(ms.map(x=>x.depth)),meanElapsedMs:mean(ms.map(x=>x.elapsedMs)),meanNodes:mean(ms.map(x=>x.nodes)),overruns:ms.filter(x=>x.overrunMs>0).length,maxOverrunMs:Math.max(...ms.map(x=>x.overrunMs))};};
  const aWins=rs.filter(x=>x.outcome==='a').length,bWins=rs.filter(x=>x.outcome==='b').length,unresolved=rs.length-aWins-bWins;
  out.matches.push({mode,opponent,aWins,bWins,unresolved,playedMoves:rs.reduce((s,x)=>s+x.moves.length,0),pairOutcomes:rs.filter(x=>x.aColor===1).map(x=>({opening:x.opening,colors:[x.outcome,rs.find(y=>y.opening===x.opening&&y.aColor===2).outcome]})),a:laneStats('a'),b:laneStats('b')});
 }
 return out;
}
function main(){
 assert.equal(process.argv.length,3,'Usage: node lab/deep-strength.js OUTPUT.json');
 const fingerprints=sources(),positions=corpus(),d=deep(positions.deep),t=tactics(),g=matches(positions.matches),summary=summarize(d,t,g);
 const report={schema:'quixo-engine-lab-03',scope:'prespecified shallow policy, deeper independent-oracle validation, known tactical catalog and exploratory paired matches',environment:{node:process.version,platform:process.platform,cpu:os.cpus()[0]?.model,commit:process.env.GITHUB_SHA??null},fingerprints,positionDigest:sha(positions),positions,deep:d,tactics:t,games:g,summary,limitations:['Academy catalog is known, not held out','Time target is soft and overruns retained','Unresolved games are not proven draws','Shared CI timings and 8 pairs per comparison are exploratory','Do not promote production engine based on this alone']};
 const out=path.resolve(process.argv[2]);fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 console.log(JSON.stringify({deepPositions:positions.deep.length,matchOpenings:positions.matches.length,oracleCases:d.oracles.length,deepSearches:d.rows.length,deterministicChecks:d.budgets.length,tacticalSearches:t.length,games:g.length,summary},null,2));
}
if(require.main===module)main();
module.exports={sources,corpus,oracle,search,deep,tactics,timed,game,replay,matches};
