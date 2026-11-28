'use strict';
// Prespecified calibration/holdout experiment, frozen production engines.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {performance}=require('node:perf_hooks');
const Q=require('../engine'),B=require('../bitboard'),A=require('../advanced'),T=require('../tournament'),E=require('./adaptive'),Base=require('./baseline');
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const policies=Object.keys(E.POLICIES);
const variants=['advanced','bitboard',...policies];
const code=m=>m.from+':'+m.to;
const stable=({elapsedMs,...rest})=>rest;
const median=xs=>{const a=xs.slice().sort((x,y)=>x-y),i=a.length>>1;return a.length%2?a[i]:(a[i-1]+a[i])/2;};
const key=p=>A.canonical(...B.pack(p.board,p.turn),p.turn).key;
function corpus(){
 const seen=new Set(Base.generate().map(key)),out={calibration:[],holdout:[]};
 for(const [split,seed] of [['calibration',0x514c0301],['holdout',0x514c0401]]){
  for(const [index,openingPlies] of [8,20].entries()){
   const openings=T.openings({pairs:4,openingPlies,seed:seed+index});
   for(const p of openings){
    let b=Array(25).fill(0),turn=1;
    for(const m of p.history){const r=Q.apply(b,turn,m);assert.equal(r.winner,0);b=r.board;turn=r.turn;}
    assert.deepEqual(b,p.board);assert.equal(turn,p.turn);
    assert(!seen.has(key(p)),'Canonical corpus overlap');seen.add(key(p));
    out[split].push({...p,id:split+'-'+(out[split].length+1),openingPlies,seed:seed+index});
   }
  }
 }
 return out;
}
function search(name,p,depth,budget,tableSize){
 const engine=name==='advanced'?A:name==='bitboard'?B:E;
 const opts={depth,budget,...(name==='bitboard'?{}:{tableSize}),...(engine===E?{policy:name}:{})};
 const board=p.board.slice(),start=performance.now(),r=engine.bestMove(board,p.turn,opts),elapsedMs=performance.now()-start;
 assert.deepEqual(board,p.board,'Input mutated');
 assert(r&&Q.legalMoves(p.board,p.turn).some(m=>code(m)===code(r.move)),'Illegal root move');
 assert(Number.isSafeInteger(r.nodes)&&r.nodes>=0&&r.nodes<=budget);
 assert(Number.isInteger(r.depth)&&r.depth>=0&&r.depth<=depth);
 assert(Number.isFinite(r.score));
 return {name,position:p.id,requestedDepth:depth,budget,tableSize,move:r.move,score:r.score,depth:r.depth,nodes:r.nodes,elapsedMs};
}
function oracleCheck(p,row,exact){
 assert.equal(row.depth,row.requestedDepth,'Incomplete exact search '+JSON.stringify(row));
 assert.equal(row.score,exact.best,'Wrong minimax score '+JSON.stringify(row));
 assert.equal(exact.scores.get(code(row.move)),exact.best,'Non-optimal root '+JSON.stringify(row));
}
function validate(positions,names){
 const oracle=[],rows=[];
 for(const p of positions)for(const d of [2,3,4]){
  const exact=Base.exactRoots(p.board,p.turn,d);
  oracle.push({position:p.id,depth:d,best:exact.best,optimal:[...exact.scores].filter(x=>x[1]===exact.best).map(x=>x[0]),visits:exact.visits});
  for(const name of names){const r=search(name,p,d,1000000,32768);oracleCheck(p,r,exact);rows.push(r);}
 }
 return {oracle,rows};
}
function budgetChecks(positions,names){
 const rows=[];
 for(const p of positions)for(const name of names)for(const budget of [128,2000,10000]){
  const a=search(name,p,6,budget,32768),b=search(name,p,6,budget,32768);
  assert.deepEqual(stable(a),stable(b),'Determinism mismatch');rows.push(a);
 }
 return rows;
}
function edgeChecks(positions){
 const p=positions[0],terminal={board:[1,1,1,1,1,...Array(20).fill(0)],turn:2};
 let checks=0;
 for(const policy of policies){
  assert.equal(E.bestMove(terminal.board,terminal.turn,{policy}),null);checks++;
  assert.throws(()=>E.bestMove(p.board,p.turn,{policy,budget:0}));checks++;
  assert.throws(()=>E.bestMove(p.board,p.turn,{policy,depth:9}));checks++;
  for(const size of [0,1,2,7]){
   const exact=Base.exactRoots(p.board,p.turn,3);
   oracleCheck(p,search(policy,p,3,1000000,size),exact);checks++;
  }
  const exact=Base.exactRoots(p.board,p.turn,2);
  // D4 transforms and swapped colors must preserve the value and root optimality.
  for(let t=0;t<8;t++)for(const swap of [false,true]){
   const [x,o]=B.pack(p.board,p.turn);
   const u=E.transform(x,t),v=E.transform(o,t);
   const q={id:'transform-'+t+'-'+swap,board:B.unpack(swap?v:u,swap?u:v),turn:swap?3-p.turn:p.turn};
   const oracle=Base.exactRoots(q.board,q.turn,2);
   assert.equal(oracle.best,exact.best);
   oracleCheck(q,search(policy,q,2,1000000,7),oracle);checks++;
  }
 }
 assert.throws(()=>E.bestMove(p.board,p.turn,{policy:'invalid'}));checks++;
 return checks;
}
// Counterbalanced deterministic rotation; warm-up separately. Timings descriptive.
function timing(positions,names){
 for(const p of positions)for(const name of names)search(name,p,4,1000000,32768);
 const rows=[];
 for(let rep=0;rep<5;rep++)for(let i=0;i<positions.length;i++){
  const p=positions[(i+rep)%positions.length],shift=(rep+i)%names.length;
  const order=names.slice(shift).concat(names.slice(0,shift));
  if(rep%2)order.reverse();
  for(const name of order)rows.push({...search(name,p,4,1000000,32768),rep});
 }
 const by={};
 for(const name of names){
  const rs=rows.filter(x=>x.name===name);assert(rs.every(x=>x.depth===4));
  const totals=Array.from({length:5},(_,rep)=>rs.filter(x=>x.rep===rep).reduce((n,x)=>n+x.elapsedMs,0));
  const ratios=Array.from({length:5},(_,rep)=>totals[rep]/rows.filter(x=>x.name==='advanced'&&x.rep===rep).reduce((n,x)=>n+x.elapsedMs,0));
  by[name]={medianTotalMs:median(totals),medianRatioToAdvanced:median(ratios),totalNodes:rs.reduce((n,x)=>n+x.nodes,0)/5,repetitions:totals};
 }
 return {rows,summary:by};
}
function main(){
 assert.equal(process.argv.length,3,'Usage: node lab/adaptive-experiment.js OUTPUT.json');
 const sources=Base.checkSources(),positions=corpus();
 const edge=edgeChecks(positions.calibration);
 const calibration=validate(positions.calibration,variants);
 const calibrateTiming=timing(positions.calibration,variants);
 // Choose from the three prespecified mixed policies ONLY on calibration.
 const mixed=['shallow','selective','conservative'];
 const selected=mixed.sort((a,b)=>calibrateTiming.summary[a].medianRatioToAdvanced-calibrateTiming.summary[b].medianRatioToAdvanced||a.localeCompare(b))[0];
 const testNames=['advanced','bitboard','all','none',selected];
 const holdout=validate(positions.holdout,testNames);
 const holdoutTiming=timing(positions.holdout,testNames);
 const bounded=budgetChecks(positions.holdout,testNames);
 const summary={selected,edgeChecks:edge,oracleCases:calibration.oracle.length+holdout.oracle.length,
  exactChecks:calibration.rows.length+holdout.rows.length,determinismChecks:bounded.length,
  calibration:calibrateTiming.summary,holdout:holdoutTiming.summary,
  budgetDepths:Object.fromEntries(testNames.map(name=>[name,Object.fromEntries([128,2000,10000].map(b=>[b,bounded.filter(x=>x.name===name&&x.budget===b).reduce((n,x)=>n+x.depth,0)/positions.holdout.length]))]))};
 const out={schema:'quixo-engine-lab-02',scope:'experimental depth-regime policy; exact completed-depth search, calibration and distinct finite holdout; no strength promotion',environment:{node:process.version,platform:process.platform,cpu:os.cpus()[0]?.model,commit:process.env.GITHUB_SHA??null},sources,experimentalSHA256:crypto.createHash('sha256').update(fs.readFileSync(require.resolve('./adaptive'))).digest('hex'),policies:E.POLICIES,positions,positionDigest:hash(positions),calibration,calibrateTiming,holdout,holdoutTiming,bounded,summary};
 const target=path.resolve(process.argv[2]);fs.mkdirSync(path.dirname(target),{recursive:true});fs.writeFileSync(target,JSON.stringify(out,null,2)+'\n');
 console.log(JSON.stringify(summary,null,2));
}
if(require.main===module)main();
