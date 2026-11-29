'use strict';
// Frozen candidate, broader paired confirmation. No engine tuning.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {performance}=require('node:perf_hooks');
const Q=require('../engine'),B=require('../bitboard'),A=require('../advanced'),T=require('../tournament'),D=require('./deadline-frontier'),Base=require('./baseline'),Deep=require('./deep-strength'),Cycle=require('./cycle-experiment'),Confirm=require('./cycle-confirmation'),Guard=require('./guarded-experiment'),Frontier=require('./frontier-experiment'),Fast=require('./fast-frontier-experiment'),Symbolic=require('./symbolic-frontier-experiment'),Lazy=require('./lazy-frontier-experiment'),Prev=require('./deadline-experiment');
const ROOT=path.resolve(__dirname,'..'),CAP=2000000,DEPTH=8,LIMIT=128;
const canon=p=>A.canonical(...B.pack(p.board,p.turn),p.turn).key,mk=m=>m.from+':'+m.to,key=(b,p)=>b.join('')+':'+p;
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const policies=Object.freeze({candidate:{mode:'win',policy:'shallow'},shallow:{mode:'static',policy:'shallow'},all:{mode:'static',policy:'all'}});
function sources(){
 const original=Prev.sources();
 for(const [name,expected] of [['lab/deadline-frontier.js','fc6e0f3d9a35b40c048be9a57fd2a8d9f52380a2'],['lab/deadline-experiment.js','c74fac413be9b46f914ac2fbdf14a784bb896507']]){
  const b=fs.readFileSync(path.join(ROOT,name)),blob=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
  assert.equal(blob,expected,'Reference drift '+name);original[name]={blob,sha256:crypto.createHash('sha256').update(b).digest('hex')};
 }
 return original;
}
function corpus(){
 const seen=new Set(Base.generate().map(canon));
 for(const seed of [0x514c0301,0x514c0401])for(const [i,openingPlies] of [8,20].entries())for(const p of T.openings({pairs:4,openingPlies,seed:seed+i}))seen.add(canon(p));
 const d=Deep.corpus(),c=Cycle.corpus(),g=Guard.corpus(),p=Prev.corpus();
 for(const x of [...d.deep,...d.matches,...c.oracle,...c.games,...Confirm.openings(),...g.oracle,...g.games,...Frontier.corpus(),...Fast.corpus(),...Symbolic.corpus(),...Lazy.corpus(),...p.oracle,...p.games])seen.add(canon(x));
 const out={oracle:[],games:[]};
 for(const [split,seed,plies,n] of [['oracle',0x514c1901,[9,23],3],['games',0x514c1a01,[7,18,29],4]]){
  for(const [i,openingPlies] of plies.entries())for(const p of T.openings({pairs:n,openingPlies,seed:seed+i})){
   const k=canon(p);assert(!seen.has(k),'Canonical opening overlap');seen.add(k);
   let board=Array(25).fill(0),turn=1;
   for(const m of p.history){const r=Q.apply(board,turn,m);assert.equal(r.winner,0);board=r.board;turn=r.turn;}
   assert.deepEqual(board,p.board);assert.equal(turn,p.turn);out[split].push({...p,id:split+'-'+(out[split].length+1),openingPlies,seed:seed+i});
  }
 }
 assert.equal(out.oracle.length,6);assert.equal(out.games.length,12);assert.equal(new Set(out.games.map(p=>p.turn)).size,2);return out;
}
function search(p,name,opts={}){
 assert(Object.hasOwn(policies,name));const b=p.board.slice(),start=performance.now();
 const r=D.bestMove(b,p.turn,{...policies[name],depth:DEPTH,budget:CAP,...opts}),elapsedMs=performance.now()-start;
 assert.deepEqual(b,p.board);assert(r&&Q.legalMoves(b,p.turn).some(m=>mk(m)===mk(r.move)));assert(Number.isSafeInteger(r.nodes)&&r.nodes>=0&&r.nodes<=(opts.budget??CAP));assert(Number.isInteger(r.depth)&&r.depth>=0&&r.depth<=(opts.depth??DEPTH));
 assert(Number.isFinite(r.score));assert.equal(r.passes.length,r.depth);assert(['depth','deadline','budget','immediate-win'].includes(r.stopReason));
 let last=0;for(const [i,q] of r.passes.entries()){assert.equal(q.depth,i+1);assert(q.nodes>=last&&q.nodes<=r.nodes);last=q.nodes;}
 if(r.depth){const q=r.passes.at(-1);assert.equal(r.score,q.score);assert.deepEqual(r.move,q.move);}
 return {...r,elapsedMs};
}
const stable=({elapsedMs,...r})=>r;
function verify(positions){
 let oracleChecks=0,advancedChecks=0,clockRepeats=0;const rows=[];
 for(const p of positions){
  const cache=new Map(),oracle=(mode,d)=>{const k=mode+':'+d;if(!cache.has(k))cache.set(k,Frontier.oracle(p,d,mode));return cache.get(k);};
  for(const name of Object.keys(policies)){
   const mode=policies[name].mode;
   const check=r=>{for(const pass of r.passes){const e=oracle(mode,pass.depth);assert.equal(pass.score,e.best);assert.equal(e.scores.get(mk(pass.move)),e.best);oracleChecks++;}};
   const a=search(p,name,{depth:4});assert.equal(a.depth,4);check(a);
   if(name==='all'){
    const b=A.bestMove(p.board,p.turn,{depth:4,budget:CAP});const e=oracle('static',4);
    assert.equal(b.depth,4);assert.equal(b.score,e.best);assert.equal(e.scores.get(mk(b.move)),e.best);advancedChecks++;
   }
   for(const timeMs of [0,256,4096]){
    const run=()=>{let tick=0;return search(p,name,{depth:4,timeMs,clock:()=>tick++});};
    const b=run(),c=run();assert.deepEqual(stable(b),stable(c));clockRepeats++;check(b);
    rows.push({position:p.id,name,timeMs,result:b});
   }
   rows.push({position:p.id,name,untimed:a});
  }
 }
 return {rows,oracleChecks,advancedChecks,clockRepeats};
}
function game(open,opponent,color,timeMs){
 let board=open.board.slice(),turn=open.turn,winner=0;const moves=[],states=[key(board,turn)];
 for(let ply=0;ply<LIMIT&&!winner;ply++){
  const name=turn===color?'candidate':opponent,r=search({board,turn},name,{timeMs});
  const result=Q.apply(board,turn,r.move);moves.push({...r,name,turn,targetMs:timeMs,overrunMs:Math.max(0,r.elapsedMs-timeMs)});
  board=result.board;turn=result.turn;winner=result.winner;states.push(key(board,turn));
 }
 return {opening:open.id,opponent,color,timeMs,winner,outcome:winner?(winner===color?'candidate':'control'):'unresolved',moves,finalBoard:board,finalTurn:turn,recurrence:Cycle.recurrence(states)};
}
function replay(g,open){
 let board=open.board.slice(),turn=open.turn,winner=0;const states=[key(board,turn)];
 for(const m of g.moves){
  assert(!winner);assert.equal(m.turn,turn);assert.equal(m.name,turn===g.color?'candidate':g.opponent);assert(m.nodes<=CAP);assert.equal(m.targetMs,g.timeMs);assert.equal(m.overrunMs,Math.max(0,m.elapsedMs-g.timeMs));
  const result=Q.apply(board,turn,m.move);board=result.board;turn=result.turn;winner=result.winner;states.push(key(board,turn));
 }
 assert.deepEqual(board,g.finalBoard);assert.equal(turn,g.finalTurn);assert.equal(winner,g.winner);assert.deepEqual(Cycle.recurrence(states),g.recurrence);assert.equal(g.outcome,winner?(winner===g.color?'candidate':'control'):'unresolved');if(!winner)assert.equal(g.moves.length,LIMIT);
}
function games(positions,timeMs){
 const rows=[];
 for(const p of positions)for(const name of Object.keys(policies))search(p,name,{depth:3,budget:45000});
 for(const [i,p] of positions.entries())for(const opponent of i%2?['all','shallow']:['shallow','all'])for(const color of (i+(opponent==='all'?1:0))%2?[2,1]:[1,2]){
  const g=game(p,opponent,color,timeMs);replay(g,p);rows.push(g);
 }
 assert.equal(rows.length,48);return rows;
}
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length,net=g=>g.outcome==='candidate'?1:g.outcome==='control'?-1:0;
function bootstrap(xs,seed){
 let s=seed>>>0;
 const next=n=>{s^=s<<13;s^=s>>>17;s^=s<<5;return Math.floor((s>>>0)/4294967296*n);};
 const a=Array.from({length:4000},()=>mean(Array.from({length:xs.length},()=>xs[next(xs.length)]))).sort((a,b)=>a-b);return [a[100],a[3899]];
}
function summarize(rows,positions,timeMs){
 const groups=[];
 for(const [i,opponent] of ['shallow','all'].entries()){
  const gs=rows.filter(g=>g.opponent===opponent);assert.equal(gs.length,24);
  const modes={};
  for(const name of ['candidate',opponent]){
   const ms=gs.flatMap(g=>g.moves.filter(m=>m.name===name));
   modes[name]={moves:ms.length,meanDepth:mean(ms.map(m=>m.depth)),meanElapsedMs:mean(ms.map(m=>m.elapsedMs)),meanWork:mean(ms.map(m=>m.nodes)),overrunsAbove2ms:ms.filter(m=>m.overrunMs>2).length,maxOverrunMs:Math.max(...ms.map(m=>m.overrunMs)),fallbacks:ms.filter(m=>!m.depth).length,stops:Object.fromEntries(['depth','deadline','budget','immediate-win'].map(s=>[s,ms.filter(m=>m.stopReason===s).length]))};
  }
  const pairs=positions.map(p=>{
   const a=gs.filter(g=>g.opening===p.id);assert.equal(a.length,2);assert.equal(new Set(a.map(g=>g.color)).size,2);
   return {opening:p.id,openingPlies:p.openingPlies,outcomes:a.map(g=>({color:g.color,outcome:g.outcome})),net:mean(a.map(net))};
  });
  const stratum=[7,18,29].map(openingPlies=>{const ps=pairs.filter(p=>p.openingPlies===openingPlies),outcomes=ps.flatMap(p=>p.outcomes);return {openingPlies,wins:outcomes.filter(x=>x.outcome==='candidate').length,losses:outcomes.filter(x=>x.outcome==='control').length,unresolved:outcomes.filter(x=>x.outcome==='unresolved').length};});
  const xs=pairs.map(p=>p.net);
  groups.push({opponent,timeMs,games:gs.length,wins:gs.filter(g=>g.outcome==='candidate').length,losses:gs.filter(g=>g.outcome==='control').length,unresolved:gs.filter(g=>g.outcome==='unresolved').length,meanNet:mean(xs),openingClusterBootstrap95:bootstrap(xs,0x514c1b01+timeMs*2+i),modes,stratum,pairs});
 }
 return groups;
}
function main(){
 assert.equal(process.argv.length,4,'Usage: node lab/generalization-experiment.js verify|5|20|60 OUTPUT.json');
 const arg=process.argv[2];assert(['verify','5','20','60'].includes(arg));
 const fingerprints=sources(),positions=corpus(),metadata={schema:'quixo-engine-lab-12',environment:{node:process.version,platform:process.platform,cpu:os.cpus()[0]?.model,commit:process.env.GITHUB_SHA??null},fingerprints,positionDigest:hash(positions),positions,policies,cap:CAP,depth:DEPTH,plyLimit:LIMIT};
 let report,summary;
 if(arg==='verify'){
  const verified=verify(positions.oracle),{rows,...counts}=verified;summary=counts;report={...metadata,verified,summary};
 }else{
  const timeMs=Number(arg),matches=games(positions.games,timeMs);summary=summarize(matches,positions.games,timeMs);report={...metadata,timeMs,matches,summary};
 }
 report.limitations=['Cooperative deadlines are not hard real time','Depth and work ceilings can still bind; record all stops','Static all is a policy under the same controller, not the unchanged Advanced executable','Same openings across operating systems and time targets are repeated measures, not independent samples','Unresolved is censored at the ply cap, not an adjudicated draw','No production promotion or broad strength claim'];
 const out=path.resolve(process.argv[3]);fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 console.log(JSON.stringify({argument:arg,platform:process.platform,positionDigest:metadata.positionDigest,summary},null,2));
}
if(require.main===module)main();
module.exports={sources,corpus,verify,game,replay,games,summarize};
