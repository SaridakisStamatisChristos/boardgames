'use strict';
// Frozen candidate selection: same in-search deadline for static and lazy win.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {performance}=require('node:perf_hooks');
const Q=require('../engine'),B=require('../bitboard'),A=require('../advanced'),T=require('../tournament'),E=require('./adaptive'),L=require('./lazy-frontier'),D=require('./deadline-frontier'),Base=require('./baseline'),Deep=require('./deep-strength'),Cycle=require('./cycle-experiment'),Confirm=require('./cycle-confirmation'),Guard=require('./guarded-experiment'),Frontier=require('./frontier-experiment'),Fast=require('./fast-frontier-experiment'),Symbolic=require('./symbolic-frontier-experiment'),Prev=require('./lazy-frontier-experiment');
const ROOT=path.resolve(__dirname,'..'),CAP=150000,LIMIT=128,mk=m=>m.from+':'+m.to,key=(b,t)=>b.join('')+':'+t,canon=p=>A.canonical(...B.pack(p.board,p.turn),p.turn).key;
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function sources(){
 const original=Prev.sources();
 for(const [name,expected] of [['lab/lazy-frontier.js','587051eceb0d1cc2c3e45f219daa7c14cba22ed7'],['lab/lazy-frontier-experiment.js','db200fc7907c4c58aad3e383e10ae44663de37ad']]){
  const b=fs.readFileSync(path.join(ROOT,name)),blob=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
  assert.equal(blob,expected,'Reference drift '+name);original[name]={blob,sha256:crypto.createHash('sha256').update(b).digest('hex')};
 }
 return original;
}
function corpus(){
 const seen=new Set(Base.generate().map(canon));
 for(const seed of [0x514c0301,0x514c0401])for(const [i,openingPlies] of [8,20].entries())for(const p of T.openings({pairs:4,openingPlies,seed:seed+i}))seen.add(canon(p));
 const d=Deep.corpus(),c=Cycle.corpus(),g=Guard.corpus();
 for(const p of [...d.deep,...d.matches,...c.oracle,...c.games,...Confirm.openings(),...g.oracle,...g.games,...Frontier.corpus(),...Fast.corpus(),...Symbolic.corpus(),...Prev.corpus()])seen.add(canon(p));
 const out={oracle:[],games:[]};
 for(const [split,seed,plies,n] of [['oracle',0x514c1701,[10,22],3],['games',0x514c1801,[8,16,24],4]]){
  for(const [i,openingPlies] of plies.entries())for(const p of T.openings({pairs:n,openingPlies,seed:seed+i})){
   const k=canon(p);assert(!seen.has(k),'Canonical opening overlap');seen.add(k);
   let board=Array(25).fill(0),turn=1;
   for(const m of p.history){const r=Q.apply(board,turn,m);assert.equal(r.winner,0);board=r.board;turn=r.turn;}
   assert.deepEqual(board,p.board);assert.equal(turn,p.turn);out[split].push({...p,id:split+'-'+(out[split].length+1),openingPlies,seed:seed+i});
  }
 }
 assert.equal(out.oracle.length,6);assert.equal(out.games.length,12);return out;
}
function search(p,mode,options={}){
 const b=p.board.slice(),start=performance.now(),r=D.bestMove(b,p.turn,{mode,depth:6,budget:CAP,...options}),elapsedMs=performance.now()-start;
 assert.deepEqual(b,p.board);
 assert(r&&Q.legalMoves(b,p.turn).some(m=>mk(m)===mk(r.move)));assert(Number.isSafeInteger(r.nodes)&&r.nodes>=0&&r.nodes<=(options.budget??CAP));assert(Number.isInteger(r.depth)&&r.depth>=0&&r.depth<=(options.depth??6));
 assert(Number.isFinite(r.score));assert.equal(r.passes.length,r.depth);
 let last=0;
 for(const [i,q] of r.passes.entries()){assert.equal(q.depth,i+1);assert(q.nodes>=last&&q.nodes<=r.nodes);last=q.nodes;}
 if(r.depth){const q=r.passes.at(-1);assert.equal(r.score,q.score);assert.deepEqual(r.move,q.move);}
 assert(['deadline','budget','depth','immediate-win'].includes(r.stopReason));
 return {...r,elapsedMs};
}
const stable=({elapsedMs,...r})=>r;
function oldShape(r){const {elapsedMs,passes,clockChecks,stopReason,...base}=r;return base;}
function verification(positions){
 let referenceChecks=0,clockRepeats=0,oracleChecks=0,expired=0,fallbacks=0,finished=0,budgetStops=0;const rows=[];
 for(const p of positions){
  const cache=new Map(),oracle=(mode,d)=>{const k=mode+':'+d;if(!cache.has(k))cache.set(k,Frontier.oracle(p,d,mode));return cache.get(k);};
  function exact(r,mode){for(const pass of r.passes){const e=oracle(mode,pass.depth);assert.equal(pass.score,e.best);assert.equal(e.scores.get(mk(pass.move)),e.best);oracleChecks++;}}
  for(const mode of ['static','win']){
   for(const budget of [1,128,2000,45000,2000000]){
    const a=search(p,mode,{depth:3,budget}),b=L.bestMove(p.board,p.turn,{mode,depth:3,budget,kernel:'lazy',cacheSize:0});
    assert.deepEqual(oldShape(a),b);assert.equal(a.clockChecks,0);referenceChecks++;exact(a,mode);
    rows.push({position:p.id,mode,budget,untimed:a});
   }
   for(const timeMs of [0,1,16,128,1024,4096,10000000]){
    const run=()=>{let tick=0;return search(p,mode,{depth:3,budget:2000000,timeMs,clock:()=>tick++});};
    const a=run(),b=run();assert.deepEqual(stable(a),stable(b));clockRepeats++;exact(a,mode);
    if(a.stopReason==='deadline')expired++;else finished++;
    if(!a.depth)fallbacks++;
    if(timeMs===0)assert.equal(a.depth,0);
    if(a.stopReason==='deadline')assert.equal(a.clockChecks,Math.max(1,timeMs));
    rows.push({position:p.id,mode,fakeTime:timeMs,result:a});
   }
   const bounded=search(p,mode,{depth:3,budget:1,timeMs:10000000,clock:()=>0});
   assert.equal(bounded.stopReason,'budget');budgetStops++;
  }
 }
 assert(expired>0&&fallbacks>0&&finished>0);
 const p=positions[0];
 for(const timeMs of [-1,NaN,'20',null])assert.throws(()=>D.bestMove(p.board,p.turn,{timeMs}));
 assert.throws(()=>D.bestMove(p.board,p.turn,{timeMs:1,clock:()=>NaN}));
 let tick=2;assert.throws(()=>D.bestMove(p.board,p.turn,{timeMs:1,clock:()=>tick--}),/monotonic/);
 assert.equal(D.bestMove([1,1,1,1,1,...Array(20).fill(0)],2,{timeMs:0}),null);
 return {rows,referenceChecks,clockRepeats,oracleChecks,expired,fallbacks,finished,budgetStops};
}
function game(open,winColor,timeMs){
 let board=open.board.slice(),turn=open.turn,winner=0;const moves=[],states=[key(board,turn)];
 for(let ply=0;ply<LIMIT&&!winner;ply++){
  const mode=turn===winColor?'win':'static',r=search({board,turn},mode,{timeMs});
  const result=Q.apply(board,turn,r.move);moves.push({...r,mode,turn,targetMs:timeMs,overrunMs:Math.max(0,r.elapsedMs-timeMs)});
  board=result.board;turn=result.turn;winner=result.winner;states.push(key(board,turn));
 }
 return {opening:open.id,winColor,timeMs,winner,outcome:winner?(winner===winColor?'win':'static'):'unresolved',moves,finalBoard:board,finalTurn:turn,recurrence:Cycle.recurrence(states)};
}
function replay(g,open){
 let board=open.board.slice(),turn=open.turn,winner=0;const states=[key(board,turn)];
 for(const m of g.moves){assert(!winner);assert.equal(m.turn,turn);assert.equal(m.mode,turn===g.winColor?'win':'static');assert(m.nodes<=CAP);assert.equal(m.targetMs,g.timeMs);assert.equal(m.overrunMs,Math.max(0,m.elapsedMs-g.timeMs));
  const result=Q.apply(board,turn,m.move);board=result.board;turn=result.turn;winner=result.winner;states.push(key(board,turn));
 }
 assert.deepEqual(board,g.finalBoard);assert.equal(turn,g.finalTurn);assert.equal(winner,g.winner);assert.deepEqual(Cycle.recurrence(states),g.recurrence);assert.equal(g.outcome,winner?(winner===g.winColor?'win':'static'):'unresolved');if(!winner)assert.equal(g.moves.length,LIMIT);
}
function games(positions){
 // Warm up both modes before timed competition.
 for(const p of positions)for(const mode of ['static','win'])search(p,mode,{depth:3,budget:45000});
 const rows=[];
 for(const [i,p] of positions.entries())for(const timeMs of i%2?[30,10]:[10,30])for(const color of (i+(timeMs===30?1:0))%2?[2,1]:[1,2]){
  const g=game(p,color,timeMs);replay(g,p);rows.push(g);
 }
 assert.equal(rows.length,48);return rows;
}
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
function summarize(rows){
 const groups=[];
 for(const timeMs of [10,30]){
  const gs=rows.filter(g=>g.timeMs===timeMs);assert.equal(gs.length,24);
  const modes={};
  for(const mode of ['static','win']){
   const ms=gs.flatMap(g=>g.moves.filter(m=>m.mode===mode));
   modes[mode]={moves:ms.length,meanDepth:mean(ms.map(m=>m.depth)),meanElapsedMs:mean(ms.map(m=>m.elapsedMs)),meanWork:mean(ms.map(m=>m.nodes)),overruns:ms.filter(m=>m.overrunMs>0).length,overrunsAbove2ms:ms.filter(m=>m.overrunMs>2).length,maxOverrunMs:Math.max(...ms.map(m=>m.overrunMs)),fallbacks:ms.filter(m=>!m.depth).length,stops:Object.fromEntries(['depth','deadline','budget','immediate-win'].map(s=>[s,ms.filter(m=>m.stopReason===s).length]))};
  }
  groups.push({timeMs,games:gs.length,winWins:gs.filter(g=>g.outcome==='win').length,staticWins:gs.filter(g=>g.outcome==='static').length,unresolved:gs.filter(g=>g.outcome==='unresolved').length,modes,pairs:gs.filter(g=>g.winColor===1).map(g=>({opening:g.opening,outcomes:[g.outcome,gs.find(x=>x.opening===g.opening&&x.winColor===2).outcome]}))});
 }
 return groups;
}
function main(){
 assert.equal(process.argv.length,3,'Usage: node lab/deadline-experiment.js OUTPUT.json');
 const fingerprints=sources(),positions=corpus(),verified=verification(positions.oracle),matches=games(positions.games),summary=summarize(matches);
 const report={schema:'quixo-engine-lab-11',scope:'frozen lazy win candidate, same cooperative deadline static control, fresh paired matches',environment:{node:process.version,platform:process.platform,cpu:os.cpus()[0]?.model,commit:process.env.GITHUB_SHA??null},fingerprints,candidateSHA256:crypto.createHash('sha256').update(fs.readFileSync(require.resolve('./deadline-frontier'))).digest('hex'),positions,positionDigest:hash(positions),verified,matches,summary,limitations:['Deadline is cooperative, not hard real time; root setup, individual synchronous operations and runtime pauses can overrun','Actual wall-time trials are nondeterministic and shared-runner dependent','Depth and work ceilings can bind before time expires','Static and win have different frontier contracts','Unresolved games are censored, not draws','Twelve opening clusters per time target are exploratory; no production promotion']};
 const out=path.resolve(process.argv[2]);fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 const {rows,...counts}=verified;console.log(JSON.stringify({verification:counts,openings:positions.games.length,games:matches.length,summary},null,2));
}
if(require.main===module)main();
module.exports={sources,corpus,verification,game,replay,games,summarize};
