'use strict';
// Quixo Engine Laboratory 01: frozen baseline, no modifications to production engines.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const Q=require('../engine'),B=require('../bitboard'),A=require('../advanced'),T=require('../tournament');
const {performance}=require('node:perf_hooks');
const BASE=path.resolve(__dirname,'..'),M=1000000;
const pins={
  'engine.js':'9e87efac0181f3e1cb77a519bcc7cf05ce7eb26d',
  'bitboard.js':'089adbe2c0877c4d0aae38b86a6d0dce41591d40',
  'advanced.js':'a1ad3bac3b6cd78b918466ffdc019430c4b6b96b',
  'tournament.js':'a473aaa8a0143376085de4aa8c6848de64a7aae7',
  'puzzles.js':'21666fc1a5593e8986b506892ec12eeb297b47d4',
};
function checkSources(){
  return Object.fromEntries(Object.entries(pins).map(([name,expected])=>{
    const data=fs.readFileSync(path.join(BASE,name));
    const blob=crypto.createHash('sha1').update('blob '+data.length+'\0').update(data).digest('hex');
    assert.equal(blob,expected,'Baseline changed: '+name);
    return [name,{blob,sha256:crypto.createHash('sha256').update(data).digest('hex')}];
  }));
}
const variants={
  array:{engine:Q,options:{}},
  bitboard:{engine:B,options:{}},
  advanced:{engine:A,options:{}},
  'no-table':{engine:A,options:{tableSize:0}},
  'no-symmetry':{engine:A,options:{symmetry:false}},
  'no-pvs':{engine:A,options:{pvs:false}},
  'no-ordering':{engine:A,options:{ordering:false}},
};
const mk=m=>m.from+':'+m.to;
const same=(a,b)=>a.from===b.from&&a.to===b.to;
const sha=data=>crypto.createHash('sha256').update(JSON.stringify(data)).digest('hex');
// Independent unpruned array minimax. Rules and evaluator are the frozen reference,
// but no production search implementation, TT, move ordering, pruning or deduplication.
function exactRoots(board,turn,depth){
  let visits=0;
  function value(b,p,d,ply){
    visits++;
    if(d===0)return Q.evaluate(b,p);
    const moves=Q.legalMoves(b,p);
    if(!moves.length)return 0;
    let v=-Infinity;
    for(const move of moves){
      const r=Q.apply(b,p,move);
      const s=r.winner?(r.winner===p?M-ply:-M+ply):-value(r.board,r.turn,d-1,ply+1);
      if(s>v)v=s;
    }
    return v===0?0:v;
  }
  const scores=new Map();
  for(const move of Q.legalMoves(board,turn)){
    const r=Q.apply(board,turn,move);
    const v=r.winner?(r.winner===turn?M:-M):-value(r.board,r.turn,depth-1,1);
    scores.set(mk(move),v===0?0:v);
  }
  assert(scores.size>0);
  return {scores,best:Math.max(...scores.values()),visits};
}
function generate(){
  const groups=[[8,0x514c0101],[16,0x514c0102],[24,0x514c0103]];
  const rows=[],seen=new Set();
  for(const [openingPlies,seed] of groups){
    for(const open of T.openings({pairs:4,openingPlies,seed})){
      let board=Array(25).fill(0),turn=1;
      for(const move of open.history){
        const r=Q.apply(board,turn,move);assert.equal(r.winner,0);board=r.board;turn=r.turn;
      }
      assert.deepEqual(board,open.board);assert.equal(turn,open.turn);
      const key=A.canonical(...B.pack(board,turn),turn).key;
      assert(!seen.has(key),'Cross-group canonical duplicate');seen.add(key);
      rows.push({...open,id:rows.length+1,openingPlies,seed});
    }
  }
  assert.equal(rows.length,12);return rows;
}
function checkedSearch(name,pos,depth,budget){
  const {engine,options}=variants[name];
  const before=JSON.stringify(pos.board),start=performance.now();
  const result=engine.bestMove(pos.board,pos.turn,{depth,budget,...options});
  const elapsedMs=performance.now()-start;
  assert.equal(JSON.stringify(pos.board),before,'Engine mutated input');
  assert(result&&Q.legalMoves(pos.board,pos.turn).some(m=>same(m,result.move)),'Illegal root move');
  assert(Number.isSafeInteger(result.nodes)&&result.nodes>=0&&result.nodes<=budget,'Node cap violated');
  assert(Number.isInteger(result.depth)&&result.depth>=0&&result.depth<=depth);
  assert(Number.isFinite(result.score));
  return {engine:name,position:pos.id,depth,budget,move:result.move,score:result.score,completedDepth:result.depth,nodes:result.nodes,elapsedMs,stats:result.stats??null};
}
function fixedDepth(positions){
  const rows=[],oracle=[];
  for(const pos of positions){
    // Full depth 2 exact, and full depth 3 on the same positions using independent unpruned oracle.
    for(const depth of [2,3]){
      const exact=exactRoots(pos.board,pos.turn,depth);
      oracle.push({position:pos.id,depth,best:exact.best,optimal:[...exact.scores].filter(x=>x[1]===exact.best).map(x=>x[0]),visits:exact.visits});
      for(const name of Object.keys(variants)){
        const row=checkedSearch(name,pos,depth,1000000);
        assert.equal(row.completedDepth,depth,'Fixed-depth search incomplete: '+name+' '+pos.id);
        assert.equal(row.score,exact.best,'Fixed-depth score disagreement: '+name+' '+pos.id);
        assert.equal(exact.scores.get(mk(row.move)),exact.best,'Returned move not optimal at tested depth');
        rows.push(row);
      }
    }
  }
  return {oracle,rows};
}
function bounded(positions){
  const rows=[];
  for(const pos of positions)for(const budget of [128,600,2000])for(const name of Object.keys(variants)){
    const a=checkedSearch(name,pos,5,budget),b=checkedSearch(name,pos,5,budget);
    const stable=({elapsedMs,...rest})=>rest;
    assert.deepEqual(stable(a),stable(b),'Deterministic budget repeat mismatch');
    rows.push(a);
  }
  return rows;
}
function replay(report){
  let a=0,b=0,u=0;const pairs=new Map();
  assert.equal(report.games.length,report.config.pairs*2);
  assert.equal(report.openings.length,report.config.pairs);
  for(const g of report.games){
    const open=report.openings.find(x=>x.id===g.opening);assert(open);
    const colors=pairs.get(g.opening)||new Set();assert(!colors.has(g.aColor));colors.add(g.aColor);pairs.set(g.opening,colors);
    let board=open.board.slice(),turn=open.turn,winner=Q.winner(board,3-turn);
    assert.equal(winner,0);
    for(const m of g.moves){
      assert(!winner,'Post-terminal move');assert.equal(m.turn,turn);
      assert.equal(m.lane,turn===g.aColor?'a':'b');
      assert.equal(m.engine,report.config[m.lane]);
      assert(Number.isSafeInteger(m.nodes)&&m.nodes>=0&&m.nodes<=report.config.budget);
      assert(Number.isInteger(m.depth)&&m.depth>=0&&m.depth<=report.config.depth);
      const r=Q.apply(board,turn,m.move);board=r.board;turn=r.turn;winner=r.winner;
    }
    assert.deepEqual(board,g.finalBoard);assert.equal(turn,g.finalTurn);assert.equal(winner,g.winner);
    assert.equal(g.outcome,winner?(winner===g.aColor?'a':'b'):'unresolved');
    if(winner)assert.equal(g.reason,'line');
    else{assert.equal(g.reason,'move-limit');assert.equal(g.moves.length,report.config.maxPlies);}
    if(g.outcome==='a')a++;else if(g.outcome==='b')b++;else u++;
  }
  assert.equal(pairs.size,report.config.pairs);for(const v of pairs.values())assert.equal(v.size,2);
  assert.deepEqual([a,b,u],[report.summary.aWins,report.summary.bWins,report.summary.unresolved]);
  return {aWins:a,bWins:b,unresolved:u,completedPairs:pairs.size,playedMoves:report.games.reduce((n,g)=>n+g.moves.length,0)};
}
function tournaments(){
  const result=[];let openingDigest=null;
  for(const opponent of ['bitboard','no-table','no-symmetry','no-pvs','no-ordering']){
    const report=T.run({a:'advanced',b:opponent,mode:'nodes',pairs:4,seed:0x514c0201,openingPlies:14,maxPlies:48,depth:4,budget:600});
    const digest=sha(report.openings);
    if(openingDigest===null)openingDigest=digest;
    assert.equal(digest,openingDigest,'Unpaired opening corpus');
    result.push({opponent,openingDigest:digest,verified:replay(report),report});
  }
  return result;
}
function summarize(rows){
  const by={};
  for(const row of rows){
    const k=row.engine+'|'+row.depth+'|'+row.budget;
    if(!by[k])by[k]={engine:row.engine,depth:row.depth,budget:row.budget,count:0,nodes:0,depthSum:0,elapsedMs:0};
    const s=by[k];s.count++;s.nodes+=row.nodes;s.depthSum+=row.completedDepth;s.elapsedMs+=row.elapsedMs;
  }
  return Object.values(by).map(s=>({...s,meanCompletedDepth:s.depthSum/s.count}));
}
function main(){
  assert.equal(process.argv.length,3,'Usage: node lab/baseline.js OUTPUT.json');
  const sources=checkSources(),positions=generate(),exact=fixedDepth(positions),limits=bounded(positions),matches=tournaments();
  const result={
    schema:'quixo-engine-lab-01',
    scope:'finite fixed-depth agreement, deterministic node-budget ablation and exploratory paired matches; not a strength or speed claim',
    referenceCommit:'34224f474668bcf723eab2c9258fb63c2d0d6720',
    executionCommit:process.env.GITHUB_SHA??null,
    environment:{node:process.version,platform:process.platform,arch:process.arch,cpu:os.cpus()[0]?.model??null},
    sources,positions,positionDigest:sha(positions),
    fixedDepth:exact,bounded:limits,tournaments:matches,
    summary:{fixedDepth:summarize(exact.rows),bounded:summarize(limits),matches:matches.map(x=>({opponent:x.opponent,...x.verified}))},
    limitations:['Node counters do not include identical work across implementations','Shared-runner elapsed timings are descriptive only','Unresolved games are not proven draws','Four opening pairs per comparison are exploratory, not statistically decisive','Reference minimax shares the established rules/evaluator; it independently checks search, not game rules'],
  };
  const output=path.resolve(process.argv[2]);fs.mkdirSync(path.dirname(output),{recursive:true});
  fs.writeFileSync(output,JSON.stringify(result,null,2)+'\n');
  console.log(JSON.stringify({positions:positions.length,positionDigest:result.positionDigest,oracleCases:exact.oracle.length,fixedDepthChecks:exact.rows.length,deterministicBudgetChecks:limits.length,tournamentGames:matches.reduce((n,x)=>n+x.report.games.length,0),summary:result.summary},null,2));
}
if(require.main===module)main();
module.exports={checkSources,generate,exactRoots,checkedSearch,fixedDepth,bounded,replay,tournaments};
