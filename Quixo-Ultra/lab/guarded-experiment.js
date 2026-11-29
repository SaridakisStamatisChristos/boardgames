'use strict';
// Lab 06: restrained cycle escape, matched comparison, no production changes.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {performance}=require('node:perf_hooks');
const Q=require('../engine'),B=require('../bitboard'),A=require('../advanced'),T=require('../tournament'),E=require('./adaptive'),C=require('./cycle'),G=require('./guarded-cycle'),Base=require('./baseline'),Deep=require('./deep-strength'),Previous=require('./cycle-experiment'),Confirm=require('./cycle-confirmation');
const ROOT=path.resolve(__dirname,'..'),BUDGET=6000,LIMIT=128;
const treatments=['shallow','cycle','threshold','guarded'],opponents=['advanced','cycle'];
const key=(b,p)=>b.join('')+':'+p,mk=m=>m.from+':'+m.to,canon=p=>A.canonical(...B.pack(p.board,p.turn),p.turn).key;
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function sources(){
 const original=Confirm.sources();
 const name='lab/cycle-confirmation.js',b=fs.readFileSync(path.join(ROOT,name)),blob=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
 assert.equal(blob,'8c4453fd15357ada7932a253874272748b9bf265','Confirmation drift');
 return {...original,[name]:{blob,sha256:crypto.createHash('sha256').update(b).digest('hex')}};
}
function corpus(){
 const seen=new Set(Base.generate().map(canon));
 for(const seed of [0x514c0301,0x514c0401])for(const [i,openingPlies] of [8,20].entries())for(const p of T.openings({pairs:4,openingPlies,seed:seed+i}))seen.add(canon(p));
 const d=Deep.corpus(),c=Previous.corpus();for(const p of [...d.deep,...d.matches,...c.oracle,...c.games,...Confirm.openings()])seen.add(canon(p));
 const rows={oracle:[],games:[]};
 for(const [split,seed,plies] of [['oracle',0x514c0c01,[10,22]],['games',0x514c0d01,[12,24]]]){
  for(const [i,openingPlies] of plies.entries())for(const p of T.openings({pairs:4,openingPlies,seed:seed+i})){
   const k=canon(p);assert(!seen.has(k),'Canonical opening overlap');seen.add(k);
   let board=Array(25).fill(0),turn=1;
   for(const m of p.history){const r=Q.apply(board,turn,m);assert.equal(r.winner,0);board=r.board;turn=r.turn;}
   assert.deepEqual(board,p.board);assert.equal(turn,p.turn);rows[split].push({...p,id:split+'-'+(rows[split].length+1),openingPlies,seed:seed+i});
  }
 }
 return rows;
}
function history(open){
 let board=Array(25).fill(0),turn=1;const h=[{board,turn}];
 for(const m of open.history){const r=Q.apply(board,turn,m);assert.equal(r.winner,0);board=r.board;turn=r.turn;h.push({board,turn});}
 assert.deepEqual(board,open.board);assert.equal(turn,open.turn);return h;
}
function search(p,name,h,depth=6,budget=BUDGET){
 const b=p.board.slice(),before=JSON.stringify(h),start=performance.now();
 const r=name==='advanced'?A.bestMove(b,p.turn,{depth,budget}):name==='shallow'?E.bestMove(b,p.turn,{depth,budget,policy:'shallow'}):name==='cycle'?C.bestMove(b,p.turn,{depth,budget,history:h}):G.bestMove(b,p.turn,{depth,budget,history:h,mode:name});
 const elapsedMs=performance.now()-start;
 assert.deepEqual(b,p.board);assert.equal(JSON.stringify(h),before);
 assert(r&&Q.legalMoves(b,p.turn).some(m=>mk(m)===mk(r.move)));assert(Number.isSafeInteger(r.nodes)&&r.nodes>=0&&r.nodes<=budget);assert(Number.isInteger(r.depth)&&r.depth>=0&&r.depth<=depth);assert(Number.isFinite(r.score));
 return {...r,elapsedMs};
}
const stable=({elapsedMs,...r})=>r;
function verifyPasses(p,r,h,mode,oracle,counts){
 let prior=null;const visits=m=>{const x=Q.apply(p.board,p.turn,m);return counts.get(key(x.board,x.turn))||0;};
 const penalty=(v,last)=>mode==='cycle'?v:mode==='guarded'&&!(last&&last.score>0)?0:Math.max(0,v-1);
 assert.equal(r.passes.length,r.depth); // corpus excludes immediate wins
 for(const pass of r.passes){
  assert.equal(pass.depth,(prior?.depth??0)+1);assert.equal(pass.priorDepth,prior?.depth??0);
  if(prior)assert.equal(pass.priorScore,prior.score);
  const e=oracle(pass.depth),optimal=Q.legalMoves(p.board,p.turn).filter(m=>e.scores.get(mk(m))===e.best);
  assert.equal(pass.score,e.best);assert.equal(e.scores.get(mk(pass.move)),e.best);
  assert.equal(pass.visits,visits(pass.move));assert.equal(pass.penalty,penalty(pass.visits,prior));
  assert.equal(pass.penalty,Math.min(...optimal.map(m=>penalty(visits(m),prior))));
  prior=pass;
 }
 if(prior){assert.equal(r.score,prior.score);assert.deepEqual(r.move,prior.move);}
 return r.passes.length;
}
function verification(positions){
 const rows=[];let oraclePasses=0,emptyControls=0,cycleControls=0,boundedRepeats=0,activeGuardPasses=0,inactiveGuardPasses=0;
 for(const p of positions){
  const cache=new Map(),oracle=d=>{if(!cache.has(d))cache.set(d,Deep.oracle(p.board,p.turn,d));return cache.get(d);};
  const real=history(p),moves=Q.legalMoves(p.board,p.turn),synthetic=[];
  for(const [i,m] of moves.entries()){
   const x=Q.apply(p.board,p.turn,m);for(let n=0;n<i%4;n++)synthetic.push({board:x.board,turn:x.turn});
  }
  for(const h of [[],real,synthetic]){
   const counts=new Map();for(const x of h){const k=key(x.board,x.turn);counts.set(k,(counts.get(k)||0)+1);}
   for(const mode of ['cycle','threshold','guarded']){
    const r=G.bestMove(p.board,p.turn,{depth:4,budget:1000000,history:h,mode});
    assert.equal(r.depth,4);
    oraclePasses+=verifyPasses(p,r,h,mode,oracle,counts);
    const {passes,...rest}=r;
    if(mode==='cycle'){assert.deepEqual(rest,C.bestMove(p.board,p.turn,{depth:4,budget:1000000,history:h}));cycleControls++;}
    if(h.length===0){assert.deepEqual(rest,E.bestMove(p.board,p.turn,{depth:4,budget:1000000,policy:'shallow'}));emptyControls++;}
    if(mode==='guarded')for(const q of passes){if(q.priorDepth>0&&q.priorScore>0)activeGuardPasses++;else inactiveGuardPasses++;}
    rows.push({position:p.id,history:h,mode,result:r});
   }
  }
  const counts=new Map();for(const x of synthetic){const k=key(x.board,x.turn);counts.set(k,(counts.get(k)||0)+1);}
  for(const mode of ['threshold','guarded'])for(const budget of [1,128,2000,6000]){
   const a=search(p,mode,synthetic,4,budget),b=search(p,mode,synthetic,4,budget);
   assert.deepEqual(stable(a),stable(b));boundedRepeats++;
   oraclePasses+=verifyPasses(p,a,synthetic,mode,oracle,counts);
   rows.push({position:p.id,history:synthetic,mode,budget,result:a});
  }
 }
 // Explicitly test policy thresholds and sign boundary independent of the search.
 let policyChecks=0;
 for(const v of [0,1,2,3,1024])for(const score of [-1,0,1,999999])for(const d of [0,1,4]){
  assert.equal(G.penalty('cycle',v,score,d),v);
  assert.equal(G.penalty('threshold',v,score,d),Math.max(0,v-1));
  assert.equal(G.penalty('guarded',v,score,d),d>0&&score>0?Math.max(0,v-1):0);policyChecks+=3;
 }
 assert.throws(()=>G.bestMove(positions[0].board,positions[0].turn,{mode:'invalid'}));
 assert(activeGuardPasses>0&&inactiveGuardPasses>0,'Both guard regimes must be exercised');
 return {rows,oraclePasses,emptyControls,cycleControls,boundedRepeats,activeGuardPasses,inactiveGuardPasses,policyChecks};
}
function play(open,opponent,aColor,treatment){
 let board=open.board.slice(),turn=open.turn,winner=0;const h=history(open),states=[key(board,turn)],moves=[];
 for(let ply=0;ply<LIMIT&&!winner;ply++){
  const lane=turn===aColor?'a':'b',engine=lane==='a'?treatment:opponent,r=search({board,turn},engine,h);
  const next=Q.apply(board,turn,r.move),k=key(next.board,next.turn),visits=h.filter(x=>key(x.board,x.turn)===k).length;
  moves.push({...r,turn,lane,engine,priorSuccessorVisits:visits});board=next.board;turn=next.turn;winner=next.winner;h.push({board,turn});states.push(k);
 }
 const g={opening:open.id,opponent,aColor,treatment,winner,outcome:winner?(winner===aColor?'a':'b'):'unresolved',moves,finalBoard:board,finalTurn:turn,recurrence:Previous.recurrence(states)};
 Previous.replay(g,open);return g;
}
function games(positions){
 const rows=[];
 for(const opponent of opponents)for(const [i,p] of positions.entries())for(const color of i%2?[2,1]:[1,2]){
  const shift=(i+color)%treatments.length,order=treatments.slice(shift).concat(treatments.slice(0,shift));if(i%2)order.reverse();
  for(const treatment of order)rows.push(play(p,opponent,color,treatment));
 }
 assert.equal(rows.length,128);return rows;
}
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length,rep=g=>g.recurrence.repeatedPositions/g.recurrence.positions,net=g=>g.outcome==='a'?1:g.outcome==='b'?-1:0;
function bootstrap(xs,seed){
 let s=seed>>>0;
 const next=n=>{s^=s<<13;s^=s>>>17;s^=s<<5;return Math.floor((s>>>0)/4294967296*n);};
 const a=Array.from({length:4000},()=>mean(Array.from({length:xs.length},()=>xs[next(xs.length)]))).sort((a,b)=>a-b);return [a[100],a[3899]];
}
function summarize(games,positions){
 const groups=[],contrasts=[];
 for(const [oi,opponent] of opponents.entries())for(const [ti,treatment] of treatments.entries()){
  const gs=games.filter(g=>g.opponent===opponent&&g.treatment===treatment);assert.equal(gs.length,16);
  const ms=gs.flatMap(g=>g.moves.filter(m=>m.lane==='a'));
  groups.push({opponent,treatment,games:gs.length,wins:gs.filter(g=>g.outcome==='a').length,losses:gs.filter(g=>g.outcome==='b').length,unresolved:gs.filter(g=>g.outcome==='unresolved').length,meanRepeatFraction:mean(gs.map(rep)),periodicSuffixGames:gs.filter(g=>g.recurrence.tailPeriod!==null).length,meanDepth:mean(ms.map(m=>m.depth)),meanElapsedMs:mean(ms.map(m=>m.elapsedMs)),meanNodes:mean(ms.map(m=>m.nodes))});
  if(treatment==='shallow')continue;
  for(const [bi,baseline] of ['shallow','cycle'].entries()){
   if(treatment===baseline)continue;
   const clusters=positions.map(p=>{
    const ds=[1,2].map(color=>{
     const select=t=>{const xs=games.filter(g=>g.opponent===opponent&&g.opening===p.id&&g.aColor===color&&g.treatment===t);assert.equal(xs.length,1);return xs[0];};
     const a=select(baseline),b=select(treatment);return {color,repeatDelta:rep(b)-rep(a),netDelta:net(b)-net(a),control:a.outcome,treatment:b.outcome};
    });
    return {opening:p.id,repeatDelta:mean(ds.map(x=>x.repeatDelta)),netDelta:mean(ds.map(x=>x.netDelta)),colors:ds};
   });
   const rd=clusters.map(x=>x.repeatDelta),nd=clusters.map(x=>x.netDelta),seed=0x514c0e01+oi*16+ti*2+bi;
   contrasts.push({opponent,treatment,baseline,meanRepeatDelta:mean(rd),repeatBootstrap95:bootstrap(rd,seed),meanNetDecisiveDelta:mean(nd),netBootstrap95:bootstrap(nd,seed+256),clusters});
  }
 }
 return {groups,contrasts};
}
function main(){
 assert.equal(process.argv.length,3,'Usage: node lab/guarded-experiment.js OUTPUT.json');
 const fingerprints=sources(),positions=corpus(),verified=verification(positions.oracle),matches=games(positions.games),summary=summarize(matches,positions.games);
 const report={schema:'quixo-engine-lab-06',scope:'prespecified restrained cycle policies and exact completed-depth verification; exploratory paired trials',environment:{node:process.version,platform:process.platform,cpu:os.cpus()[0]?.model,commit:process.env.GITHUB_SHA??null},fingerprints,candidateSHA256:crypto.createHash('sha256').update(fs.readFileSync(require.resolve('./guarded-cycle'))).digest('hex'),positions,positionDigest:hash(positions),verified,matches,summary,limitations:['Prior-depth advantage is a heuristic, not a proof of current or full-game advantage','Unresolved games are censored, not adjudicated draws','Equal node budget is not equal wall time','Eight opening clusters per opponent; intervals exploratory','No engine promotion or post-hoc policy selection']};
 const out=path.resolve(process.argv[2]);fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 const {rows,...counts}=verified;console.log(JSON.stringify({verification:counts,games:matches.length,groups:summary.groups,contrasts:summary.contrasts.map(({clusters,...x})=>x)},null,2));
}
if(require.main===module)main();
module.exports={sources,corpus,verification,play,games,summarize};
