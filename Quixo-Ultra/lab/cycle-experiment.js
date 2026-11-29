'use strict';
// Quixo Lab 04: controlled root repetition preference, no change to game rules.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {performance}=require('node:perf_hooks');
const Q=require('../engine'),B=require('../bitboard'),A=require('../advanced'),T=require('../tournament'),E=require('./adaptive'),C=require('./cycle'),Base=require('./baseline'),Deep=require('./deep-strength');
const root=path.resolve(__dirname,'..'),BUDGET=6000,LIMIT=128;
const key=(board,turn)=>board.join('')+':'+turn;
const canonical=p=>A.canonical(...B.pack(p.board,p.turn),p.turn).key;
const mk=m=>m.from+':'+m.to;
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function sources(){
 const original=Deep.sources();
 const name='lab/deep-strength.js',b=fs.readFileSync(path.join(root,name)),blob=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
 assert.equal(blob,'131e56cf26f5bf19efcb2eda6922bab59eb7a063','Deep baseline drift');
 return {...original,[name]:{blob,sha256:crypto.createHash('sha256').update(b).digest('hex')}};
}
function corpus(){
 const seen=new Set(Base.generate().map(canonical));
 for(const seed of [0x514c0301,0x514c0401])for(const [i,openingPlies] of [8,20].entries())for(const p of T.openings({pairs:4,openingPlies,seed:seed+i}))seen.add(canonical(p));
 const prior=Deep.corpus();for(const p of [...prior.deep,...prior.matches])seen.add(canonical(p));
 const out={oracle:[],games:[]};
 for(const [split,seed,plies] of [['oracle',0x514c0701,[10,22]],['games',0x514c0801,[12,24]]]){
  for(const [i,openingPlies] of plies.entries())for(const p of T.openings({pairs:4,openingPlies,seed:seed+i})){
   const k=canonical(p);assert(!seen.has(k),'Canonical corpus overlap');seen.add(k);
   let b=Array(25).fill(0),turn=1;
   for(const m of p.history){const r=Q.apply(b,turn,m);assert.equal(r.winner,0);b=r.board;turn=r.turn;}
   assert.deepEqual(b,p.board);assert.equal(turn,p.turn);
   out[split].push({...p,id:split+'-'+(out[split].length+1),openingPlies,seed:seed+i});
  }
 }
 return out;
}
function checked(p,engine,depth,budget,history=[]){
 const b=p.board.slice(),h=JSON.stringify(history),start=performance.now();
 const r=engine==='cycle'?C.bestMove(b,p.turn,{depth,budget,history}):engine==='advanced'?A.bestMove(b,p.turn,{depth,budget}):E.bestMove(b,p.turn,{depth,budget,policy:'shallow'});
 const elapsedMs=performance.now()-start;
 assert.deepEqual(b,p.board);assert.equal(JSON.stringify(history),h,'History mutated');
 assert(r&&Q.legalMoves(b,p.turn).some(m=>mk(m)===mk(r.move)));
 assert(Number.isSafeInteger(r.nodes)&&r.nodes>=0&&r.nodes<=budget);
 assert(Number.isInteger(r.depth)&&r.depth>=0&&r.depth<=depth);assert(Number.isFinite(r.score));
 return {...r,elapsedMs};
}
const stable=({elapsedMs,...r})=>r;
function successor(p,m){
 const r=Q.apply(p.board,p.turn,m);return {board:r.board,turn:r.turn};
}
function checkExact(p,r,exact,history){
 assert.equal(r.score,exact.best);assert.equal(exact.scores.get(mk(r.move)),exact.best);
 const occurrences=new Map();for(const h of history){const k=key(h.board,h.turn);occurrences.set(k,(occurrences.get(k)||0)+1);}
 const count=m=>{const s=successor(p,m);return occurrences.get(key(s.board,s.turn))||0;};
 const optimum=Q.legalMoves(p.board,p.turn).filter(m=>exact.scores.get(mk(m))===exact.best);
 assert(optimum.length);
 const min=Math.min(...optimum.map(count));assert.equal(count(r.move),min,'Nonminimal history visits among exact optimal roots');
 return {optimalMoves:optimum.length,optimalSuccessors:new Set(optimum.map(m=>{const s=successor(p,m);return key(s.board,s.turn);})).size,minimumVisits:min,chosenVisits:count(r.move)};
}
function verification(positions){
 const rows=[];let equal=0,bounded=0,strictPreference=0,depthZero=0;
 for(const p of positions){
  const cached=new Map();
  const exact=d=>{if(!cached.has(d))cached.set(d,Deep.oracle(p.board,p.turn,d));return cached.get(d);};
  for(const d of [2,3,4]){
   const e=exact(d),a=checked(p,'shallow',d,1000000),b=checked(p,'cycle',d,1000000);
   assert.deepEqual(stable(a),stable(b),'Empty-history behavior drift');equal++;
   assert.equal(b.depth,d);checkExact(p,b,e,[]);
   const optimal=Q.legalMoves(p.board,p.turn).filter(m=>e.scores.get(mk(m))===e.best);
   const unique=new Map();for(const m of optimal){const s=successor(p,m);unique.set(key(s.board,s.turn),s);}
   // Stress preference with deliberately constructed valid individual positions.
   // These synthetic sequences need not constitute a legal historical trajectory.
   const targets=[...unique.values()];
   const original=successor(p,b.move),origKey=key(original.board,original.turn);
   const history=[original,original,original];
   for(const s of targets)if(key(s.board,s.turn)!==origKey&&targets.length>2){history.push(s);}
   const r=checked(p,'cycle',d,1000000,history);assert.equal(r.depth,d);
   const verdict=checkExact(p,r,e,history);
   if(targets.length>1){assert.notEqual(key(successor(p,r.move).board,successor(p,r.move).turn),origKey);strictPreference++;}
   rows.push({position:p.id,requestedDepth:d,history,baseline:a,candidate:r,verdict});
  }
  for(const budget of [1,128,2000,6000]){
   const history=Q.legalMoves(p.board,p.turn).slice(0,5).map(m=>successor(p,m));
   const a=checked(p,'cycle',6,budget,history),b=checked(p,'cycle',6,budget,history);
   assert.deepEqual(stable(a),stable(b));bounded++;
   let verdict=null;if(a.depth>0)verdict=checkExact(p,a,exact(a.depth),history);else depthZero++;
   rows.push({position:p.id,budget,history,candidate:a,verdict});
  }
 }
 // Test side-to-move and coordinate identity independently of engine search.
 const states=new Map();
 for(const p of positions)for(const m of Q.legalMoves(p.board,p.turn)){
  const s=successor(p,m),[x,o]=B.pack(s.board,s.turn);
  for(const turn of [1,2]){
   const k=C.stateKey(x,o,turn),literal=key(s.board,turn);
   assert(Number.isSafeInteger(k)&&k>=0);
   if(states.has(k))assert.equal(states.get(k),literal);else states.set(k,literal);
  }
  assert.notEqual(C.stateKey(x,o,1),C.stateKey(x,o,2));
 }
 assert.throws(()=>C.bestMove(positions[0].board,positions[0].turn,{history:[{board:[0],turn:1}]}));
 assert.throws(()=>C.bestMove(positions[0].board,positions[0].turn,{history:null}));
 return {rows,emptyHistoryExactChecks:equal,syntheticHistoryExactChecks:equal,strictPreferenceWitnesses:strictPreference,boundedRepeats:bounded,depthZeroFallbacks:depthZero,keyChecks:states.size};
}
function initialHistory(open){
 let board=Array(25).fill(0),turn=1;const history=[{board,turn}];
 for(const move of open.history){const r=Q.apply(board,turn,move);assert.equal(r.winner,0);board=r.board;turn=r.turn;history.push({board,turn});}
 assert.deepEqual(board,open.board);assert.equal(turn,open.turn);return history;
}
function recurrence(states){
 const counts=new Map(),edges=new Map();
 for(let i=0;i<states.length;i++){
  const k=states[i];counts.set(k,(counts.get(k)||0)+1);
  if(i){const e=states[i-1]+'>'+k;edges.set(e,(edges.get(e)||0)+1);}
 }
 let tailPeriod=null;
 // Report only a literal suffix repeated at least three times; not a draw adjudication.
 for(let p=1;p*3<=states.length;p++){
  const n=states.length;let good=true;
  for(let i=n-3*p;i<n-p;i++)if(states[i]!==states[i+p]){good=false;break;}
  if(good){tailPeriod=p;break;}
 }
 return {positions:states.length,uniquePositions:counts.size,repeatedPositions:states.length-counts.size,maxVisits:Math.max(...counts.values()),repeatedTransitions:Math.max(0,states.length-1)-edges.size,tailPeriod};
}
function play(open,opponent,aColor,treatment){
 let board=open.board.slice(),turn=open.turn,winner=0;const moves=[],history=initialHistory(open),states=[key(board,turn)];
 for(let ply=0;ply<LIMIT&&!winner;ply++){
  const lane=turn===aColor?'a':'b',engine=lane==='a'?treatment:opponent;
  const r=checked({board,turn},engine,6,BUDGET,engine==='cycle'?history:[]);
  const result=Q.apply(board,turn,r.move),nextKey=key(result.board,result.turn);
  const visits=history.filter(h=>key(h.board,h.turn)===nextKey).length;
  moves.push({...r,turn,lane,engine,priorSuccessorVisits:visits});
  board=result.board;turn=result.turn;winner=result.winner;history.push({board,turn});states.push(nextKey);
 }
 return {opening:open.id,opponent,aColor,treatment,winner,outcome:winner?(winner===aColor?'a':'b'):'unresolved',moves,finalBoard:board,finalTurn:turn,recurrence:recurrence(states)};
}
function replay(g,open){
 let board=open.board.slice(),turn=open.turn,winner=0;const h=initialHistory(open),states=[key(board,turn)];
 for(const m of g.moves){
  assert(!winner,'Post-terminal move');assert.equal(turn,m.turn);assert.equal(m.lane,turn===g.aColor?'a':'b');assert.equal(m.engine,m.lane==='a'?g.treatment:g.opponent);
  assert(m.nodes<=BUDGET);
  const r=Q.apply(board,turn,m.move);board=r.board;turn=r.turn;winner=r.winner;
  assert.equal(m.priorSuccessorVisits,h.filter(x=>key(x.board,x.turn)===key(board,turn)).length);
  h.push({board,turn});states.push(key(board,turn));
 }
 assert.deepEqual(board,g.finalBoard);assert.equal(turn,g.finalTurn);assert.equal(winner,g.winner);assert.deepEqual(recurrence(states),g.recurrence);
 assert.equal(g.outcome,winner?(winner===g.aColor?'a':'b'):'unresolved');if(!winner)assert.equal(g.moves.length,LIMIT);
}
function games(positions){
 const rows=[];
 for(const opponent of ['advanced','shallow'])for(const [i,p] of positions.entries())for(const color of i%2?[2,1]:[1,2]){
  for(const treatment of (i+color)%2?['cycle','shallow']:['shallow','cycle']){
   const g=play(p,opponent,color,treatment);replay(g,p);rows.push(g);
  }
 }
 assert.equal(rows.length,64);return rows;
}
function summarize(rows){
 const groups=[],paired=[];
 for(const opponent of ['advanced','shallow']){
  const rs=rows.filter(x=>x.opponent===opponent);
  for(const treatment of ['shallow','cycle']){
   const gs=rs.filter(x=>x.treatment===treatment),moves=gs.flatMap(x=>x.moves.filter(m=>m.lane==='a'));
   const total=gs.reduce((n,x)=>n+x.recurrence.positions,0),repeats=gs.reduce((n,x)=>n+x.recurrence.repeatedPositions,0);
   groups.push({opponent,treatment,games:gs.length,wins:gs.filter(x=>x.outcome==='a').length,losses:gs.filter(x=>x.outcome==='b').length,unresolved:gs.filter(x=>x.outcome==='unresolved').length,positions:total,repeatedPositions:repeats,repeatFraction:repeats/total,periodicSuffixGames:gs.filter(x=>x.recurrence.tailPeriod!==null).length,meanDepth:moves.reduce((n,x)=>n+x.depth,0)/moves.length,meanNodes:moves.reduce((n,x)=>n+x.nodes,0)/moves.length});
  }
  for(const a of rs.filter(x=>x.treatment==='shallow')){
   const b=rs.find(x=>x.treatment==='cycle'&&x.opening===a.opening&&x.aColor===a.aColor);assert(b);
   paired.push({opponent,opening:a.opening,color:a.aColor,control:a.outcome,treatment:b.outcome,repeatFractionDelta:b.recurrence.repeatedPositions/b.recurrence.positions-a.recurrence.repeatedPositions/a.recurrence.positions});
  }
 }
 return {groups,paired};
}
function main(){
 assert.equal(process.argv.length,3,'Usage: node lab/cycle-experiment.js OUTPUT.json');
 const fingerprints=sources(),positions=corpus(),verified=verification(positions.oracle),matches=games(positions.games),summary=summarize(matches);
 const result={schema:'quixo-engine-lab-04',scope:'history-aware exact completed-depth root tie-breaking and controlled recurrence experiment; no new draw rule',environment:{node:process.version,platform:process.platform,cpu:os.cpus()[0]?.model,commit:process.env.GITHUB_SHA??null},fingerprints,candidateSHA256:crypto.createHash('sha256').update(fs.readFileSync(require.resolve('./cycle'))).digest('hex'),positions,positionDigest:hash(positions),verified,matches,summary,limitations:['Synthetic history witnesses are valid individual positions, not necessarily reachable sequences','Node counts exclude unequal history preprocessing and are not equal wall time','Repeated positions and periodic suffixes are diagnostics, not adjudicated draws','Finite-depth exactness does not establish optimal full-game strategy','No production promotion']};
 const out=path.resolve(process.argv[2]);fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(result,null,2)+'\n');
 const {rows,...counts}=verified;console.log(JSON.stringify({verification:counts,games:matches.length,summary},null,2));
}
if(require.main===module)main();
module.exports={sources,corpus,verification,recurrence,play,replay,games,summarize};
