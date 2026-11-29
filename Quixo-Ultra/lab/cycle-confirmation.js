'use strict';
// Confirm frozen cycle policy on fresh paired openings and a cycle-aware opponent.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const Q=require('../engine'),B=require('../bitboard'),A=require('../advanced'),T=require('../tournament'),E=require('./adaptive'),C=require('./cycle'),Base=require('./baseline'),Deep=require('./deep-strength'),Previous=require('./cycle-experiment');
const ROOT=path.resolve(__dirname,'..'),BUDGET=6000,LIMIT=128;
const key=(b,p)=>b.join('')+':'+p,canon=p=>A.canonical(...B.pack(p.board,p.turn),p.turn).key,mk=m=>m.from+':'+m.to;
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function sources(){
 const sources=Previous.sources();
 for(const [name,expected] of [['lab/cycle.js','420c3b25485e1b1715b73aaf2645a4680815c101'],['lab/cycle-experiment.js','fcc766162ceec7454f6778bdd118742e2ffa08eb']]){
  const b=fs.readFileSync(path.join(ROOT,name)),blob=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
  assert.equal(blob,expected,'Reference drift '+name);
  sources[name]={blob,sha256:crypto.createHash('sha256').update(b).digest('hex')};
 }
 return sources;
}
function openings(){
 const seen=new Set(Base.generate().map(canon));
 for(const seed of [0x514c0301,0x514c0401])for(const [i,openingPlies] of [8,20].entries())for(const p of T.openings({pairs:4,openingPlies,seed:seed+i}))seen.add(canon(p));
 const d=Deep.corpus(),c=Previous.corpus();
 for(const p of [...d.deep,...d.matches,...c.oracle,...c.games])seen.add(canon(p));
 const rows=[];
 for(const [i,openingPlies] of [8,16,24].entries())for(const p of T.openings({pairs:4,openingPlies,seed:0x514c0901+i})){
  const k=canon(p);assert(!seen.has(k),'Canonical opening overlap');seen.add(k);
  let b=Array(25).fill(0),turn=1;
  for(const m of p.history){const r=Q.apply(b,turn,m);assert.equal(r.winner,0);b=r.board;turn=r.turn;}
  assert.deepEqual(b,p.board);assert.equal(turn,p.turn);
  rows.push({...p,id:'confirmation-'+(rows.length+1),openingPlies,seed:0x514c0901+i});
 }
 assert.equal(rows.length,12);return rows;
}
function history(open){
 let board=Array(25).fill(0),turn=1;const h=[{board,turn}];
 for(const m of open.history){const r=Q.apply(board,turn,m);assert.equal(r.winner,0);board=r.board;turn=r.turn;h.push({board,turn});}
 assert.deepEqual(board,open.board);assert.equal(turn,open.turn);return h;
}
function oracleWitnesses(games,positions){
 // Prespecified first repeated-successor decision by the cycle treatment in each
 // of the first eight opening clusters; retain missing witnesses, no cherry-picking.
 const witnesses=[];
 for(const open of positions.slice(0,8)){
  let found=null;
  for(const g of games.filter(x=>x.opening===open.id&&x.treatment==='cycle')){
   const h=history(open);let b=open.board.slice(),p=open.turn;
   for(const m of g.moves){
    if(m.lane==='a'&&m.priorSuccessorVisits>0&&m.depth>0&&m.depth<=4){
     const oracle=Deep.oracle(b,p,m.depth),counts=new Map();
     for(const x of h){const k=key(x.board,x.turn);counts.set(k,(counts.get(k)||0)+1);}
     const visits=x=>{const r=Q.apply(b,p,x);return counts.get(key(r.board,r.turn))||0;};
     const opts=Q.legalMoves(b,p).filter(x=>oracle.scores.get(mk(x))===oracle.best);
     assert(opts.length);assert.equal(m.score,oracle.best,'Real history score mismatch');assert.equal(oracle.scores.get(mk(m.move)),oracle.best,'Real history move not optimal');
     assert.equal(visits(m.move),Math.min(...opts.map(visits)),'Real history nonminimal visits among optimal roots');
     found={opening:open.id,opponent:g.opponent,color:g.aColor,ply:h.length-open.history.length-1,depth:m.depth,score:m.score,chosen:m.move,visits:visits(m.move),optimal:opts.map(x=>({move:x,visits:visits(x)})),history:h.slice()};break;
    }
    const r=Q.apply(b,p,m.move);b=r.board;p=r.turn;h.push({board:b,turn:p});
   }
   if(found)break;
  }
  witnesses.push(found??{opening:open.id,missing:'No qualifying repeated-successor decision at completed depth 1–4'});
 }
 return witnesses;
}
function contest(positions){
 const rows=[];
 // Both treatments face the same fixed opponent, even when it also uses history.
 for(const opponent of ['advanced','cycle'])for(const [i,p] of positions.entries())for(const color of i%2?[2,1]:[1,2]){
  for(const treatment of (i+color)%2?['cycle','shallow']:['shallow','cycle']){
   const g=Previous.play(p,opponent,color,treatment);
   Previous.replay(g,p);rows.push(g);
  }
 }
 assert.equal(rows.length,96);return rows;
}
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const points=g=>g.outcome==='a'?1:g.outcome==='b'?-1:0; // signed decisive outcome, NOT draw or Elo
const repeat=g=>g.recurrence.repeatedPositions/g.recurrence.positions;
function interval(values,seed){
 let s=seed>>>0;
 const next=n=>{s^=s<<13;s^=s>>>17;s^=s<<5;return Math.floor((s>>>0)/4294967296*n);};
 const samples=Array.from({length:4000},()=>mean(Array.from({length:values.length},()=>values[next(values.length)]))).sort((a,b)=>a-b);
 return [samples[100],samples[3899]];
}
function summarize(games,positions){
 const groups=[],pairs=[],clusters=[];
 for(const opponent of ['advanced','cycle']){
  for(const treatment of ['shallow','cycle']){
   const gs=games.filter(g=>g.opponent===opponent&&g.treatment===treatment);assert.equal(gs.length,24);
   const moves=gs.flatMap(g=>g.moves.filter(m=>m.lane==='a'));
   groups.push({opponent,treatment,games:gs.length,wins:gs.filter(g=>g.outcome==='a').length,losses:gs.filter(g=>g.outcome==='b').length,unresolved:gs.filter(g=>g.outcome==='unresolved').length,meanGameRepeatFraction:mean(gs.map(repeat)),periodicSuffixGames:gs.filter(g=>g.recurrence.tailPeriod!==null).length,meanDepth:mean(moves.map(m=>m.depth)),meanElapsedMs:mean(moves.map(m=>m.elapsedMs)),meanNodes:mean(moves.map(m=>m.nodes))});
  }
  for(const p of positions){
   const cluster=[];
   for(const color of [1,2]){
    const get=t=>games.filter(g=>g.opponent===opponent&&g.opening===p.id&&g.aColor===color&&g.treatment===t);
    const a=get('shallow'),b=get('cycle');assert.equal(a.length,1);assert.equal(b.length,1);
    const x={opponent,opening:p.id,color,control:a[0].outcome,treatment:b[0].outcome,repeatDelta:repeat(b[0])-repeat(a[0]),netDecisiveDelta:points(b[0])-points(a[0])};pairs.push(x);cluster.push(x);
   }
   clusters.push({opponent,opening:p.id,repeatDelta:mean(cluster.map(x=>x.repeatDelta)),netDecisiveDelta:mean(cluster.map(x=>x.netDecisiveDelta))});
  }
 }
 const contrasts=['advanced','cycle'].map((opponent,i)=>{
  const xs=clusters.filter(x=>x.opponent===opponent);assert.equal(xs.length,12);
  return {opponent,openingClusters:xs.length,meanRepeatDelta:mean(xs.map(x=>x.repeatDelta)),repeatClusterBootstrap95:interval(xs.map(x=>x.repeatDelta),0x514c0a01+i),meanNetDecisiveDelta:mean(xs.map(x=>x.netDecisiveDelta)),netDecisiveClusterBootstrap95:interval(xs.map(x=>x.netDecisiveDelta),0x514c0b01+i),improvedRepeatClusters:xs.filter(x=>x.repeatDelta<0).length,worsenedRepeatClusters:xs.filter(x=>x.repeatDelta>0).length};
 });
 return {groups,pairs,clusters,contrasts};
}
function main(){
 assert.equal(process.argv.length,3,'Usage: node lab/cycle-confirmation.js OUTPUT.json');
 const fingerprints=sources(),positions=openings(),games=contest(positions),witnesses=oracleWitnesses(games,positions),summary=summarize(games,positions);
 const report={schema:'quixo-engine-lab-05',scope:'fresh fixed-policy paired confirmation, including history-aware opponent; no tuning or production promotion',environment:{node:process.version,platform:process.platform,cpu:os.cpus()[0]?.model,commit:process.env.GITHUB_SHA??null},fingerprints,positions,positionDigest:hash(positions),budget:BUDGET,plyLimit:LIMIT,games,witnesses,summary,limitations:['Unresolved games are censored at the ply cap, not draws','Signed decisive outcome gives unresolved zero only as a descriptive contrast, not game points','Bootstrap resamples opening clusters, not individual games; small finite sample, not a population guarantee','Equal node cap does not imply equal wall time','Witness sampling limited to first qualifying actual histories at depths 1–4','No production promotion']};
 const out=path.resolve(process.argv[2]);fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 console.log(JSON.stringify({openings:positions.length,games:games.length,realHistoryOracleChecks:witnesses.filter(x=>!x.missing).length,missingWitnesses:witnesses.filter(x=>x.missing).length,groups:summary.groups,contrasts:summary.contrasts},null,2));
}
if(require.main===module)main();
module.exports={sources,openings,contest,oracleWitnesses,summarize};
