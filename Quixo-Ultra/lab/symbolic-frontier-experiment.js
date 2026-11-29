'use strict';
// Lab 09: exact symbolic winning-line preimages, no production changes.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {performance}=require('node:perf_hooks');
const Q=require('../engine'),B=require('../bitboard'),A=require('../advanced'),T=require('../tournament'),E=require('./adaptive'),F=require('./fast-frontier'),S=require('./symbolic-frontier'),P=require('../puzzles'),Base=require('./baseline'),Deep=require('./deep-strength'),Cycle=require('./cycle-experiment'),Confirm=require('./cycle-confirmation'),Guard=require('./guarded-experiment'),Frontier=require('./frontier-experiment'),Prev=require('./fast-frontier-experiment');
const ROOT=path.resolve(__dirname,'..'),FULL=0x1ffffff,mk=m=>m.from+':'+m.to,canon=p=>A.canonical(...B.pack(p.board,p.turn),p.turn).key;
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function sources(){
 const original=Prev.sources();
 for(const [name,expected] of [['lab/fast-frontier.js','23171f5f79c0fa953b0f167b3c40a5f1025802d7'],['lab/fast-frontier-experiment.js','55285795d6e83a0c2fc06b9d5e5f0ccd2e84d1fc']]){
  const b=fs.readFileSync(path.join(ROOT,name)),blob=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
  assert.equal(blob,expected,'Reference drift '+name);original[name]={blob,sha256:crypto.createHash('sha256').update(b).digest('hex')};
 }
 return original;
}
function corpus(){
 const seen=new Set(Base.generate().map(canon));
 for(const seed of [0x514c0301,0x514c0401])for(const [i,openingPlies] of [8,20].entries())for(const p of T.openings({pairs:4,openingPlies,seed:seed+i}))seen.add(canon(p));
 const d=Deep.corpus(),c=Cycle.corpus(),g=Guard.corpus();
 for(const p of [...d.deep,...d.matches,...c.oracle,...c.games,...Confirm.openings(),...g.oracle,...g.games,...Frontier.corpus(),...Prev.corpus()])seen.add(canon(p));
 const rows=[];
 for(const [i,openingPlies] of [10,24].entries())for(const p of T.openings({pairs:3,openingPlies,seed:0x514c1201+i})){
  const k=canon(p);assert(!seen.has(k),'Canonical opening overlap');seen.add(k);
  let board=Array(25).fill(0),turn=1;
  for(const m of p.history){const r=Q.apply(board,turn,m);assert.equal(r.winner,0);board=r.board;turn=r.turn;}
  assert.deepEqual(board,p.board);assert.equal(turn,p.turn);rows.push({...p,id:'symbolic-'+(rows.length+1),openingPlies,seed:0x514c1201+i});
 }
 assert.equal(rows.length,6);return rows;
}
const rng=seed=>()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed>>>0;};
function geometryChecks(){
 const g=S.geometry(),referencePaths=Array.from(B.moves(0,0,1));
 assert.equal(g.paths.length,44);assert.equal(g.clauses.length,44*12);
 assert.deepEqual(g.paths,referencePaths.map(({from,to})=>({from,to})));
 const lines=[];
 for(let i=0;i<5;i++){let r=0,c=0;for(let j=0;j<5;j++){r|=1<<(5*i+j);c|=1<<(5*j+i);}lines.push(r,c);}
 let a=0,b=0;for(let i=0;i<5;i++){a|=1<<(6*i);b|=1<<(4+4*i);}lines.push(a,b);
 const unique=new Set();let clauseAssignments=0;
 for(const c of g.clauses){
  const m=g.paths[c.move];assert(lines.includes(c.line));
  const k=c.move+':'+c.line;assert(!unique.has(k));unique.add(k);
  // Independently model source labels by shifting an array along the move.
  const source=Array.from({length:25},(_,i)=>i);
  const step=Math.floor(m.from/5)===Math.floor(m.to/5)?Math.sign(m.to-m.from):5*Math.sign(m.to-m.from);
  for(let i=m.from;i!==m.to;i+=step)source[i]=i+step;
  source[m.to]=-1;let required=0;
  for(let j=0;j<25;j++)if((c.line&(1<<j))&&source[j]>=0)required|=1<<source[j];
  assert.equal(c.required,required,'Incorrect compiled preimage');
  // Enumerate all assignments to required source cells, with all unrelated
  // cells empty and occupied. This checks both inclusion and omission.
  for(let sub=required;;sub=(sub-1)&required){
   for(const own of [sub,sub|(FULL^required)]){
    let target=0;
    for(let j=0;j<25;j++)if(source[j]===-1||(own&(1<<source[j])))target|=1<<j;
    assert.equal((target&c.line)===c.line,(own&required)===required);
    const [u]=B.shift(own,0,1,referencePaths[c.move]);assert.equal(u,target);
    clauseAssignments++;
   }
   if(!sub)break;
  }
 }
 assert.equal(unique.size,528);
 assert.equal(g.groups,new Set(g.clauses.map(c=>c.required)).size);
 assert.equal(g.words,Math.ceil(g.groups/32));assert.equal(g.lookupBytes,5*32*g.words*4);
 // Verify complete candidate move bitsets for ALL own masks of popcount <=5,
 // plus dense arbitrary masks. This does not claim exhaustive two-color boards.
 let sparseMasks=0,denseMasks=0;
 function check(mask){
  let lo=0,hi=0;
  for(const [i,m] of referencePaths.entries()){
   const [u]=B.shift(mask,0,1,m);
   if(F.hasLine(u)){if(i<32)lo|=1<<i;else hi|=1<<(i-32);}
  }
  assert.deepEqual(S.candidateMasks(mask),[lo>>>0,hi>>>0],'Candidate bitset mismatch '+mask);
 }
 function enumerate(start,left,mask){if(!left){check(mask);sparseMasks++;return;}for(let i=start;i<=25-left;i++)enumerate(i+1,left-1,mask|(1<<i));}
 for(let k=0;k<=5;k++)enumerate(0,k,0);
 assert.equal(sparseMasks,68406);
 const random=rng(0x514c1301);
 for(let i=0;i<16384;i++){check(random()&FULL);denseMasks++;}
 check(FULL);check(0);
 return {paths:g.paths.length,clauses:g.clauses.length,groups:g.groups,words:g.words,lookupBytes:g.lookupBytes,clauseAssignments,sparseMasks,denseMasks,boundaryMasks:2};
}
function sampleChecks(positions){
 const rows=Prev.samplePositions(positions),seen=new Set(rows.map(p=>p.board.join('')+':'+p.turn)),random=rng(0x514c1401);
 // Additional disjoint, arbitrary two-color masks, excluding terminal boards.
 // These need not be reachable; the raw nonterminal tactical contract applies.
 let arbitrary=0;
 for(let attempt=0;attempt<50000&&arbitrary<4096;attempt++){
  const board=Array.from({length:25},()=>random()%3),turn=1+(random()&1);
  if(Q.winner(board,3-turn))continue;
  const k=board.join('')+':'+turn;if(seen.has(k))continue;seen.add(k);
  rows.push({board,turn,id:'arbitrary-'+arbitrary++});
 }
 assert.equal(arbitrary,4096);
 let directWork=0,symbolicWork=0,winChecks=0,frontierChecks=0,simultaneous=0;
 const direct=F.createProbe(0,()=>directWork++),symbolic=S.createProbe(0,()=>symbolicWork++);
 for(const p of rows){
  const [x,o]=B.pack(p.board,p.turn);
  for(const turn of [1,2]){
   const moves=Q.legalMoves(p.board,turn),expected=moves.some(m=>Q.apply(p.board,turn,m).winner===turn);
   assert.equal(direct.wins(x,o,turn),expected);assert.equal(symbolic.wins(x,o,turn),expected);
   winChecks+=2;
   for(const m of moves){
    const r=Q.apply(p.board,turn,m),[u,v]=B.pack(r.board,turn);
    if(F.hasLine(u)&&F.hasLine(v)){assert.equal(r.winner,3-turn);simultaneous++;}
   }
  }
  for(const mode of S.MODES){
   const expected=Frontier.leaf(p.board,p.turn,5,mode);
   assert.deepEqual(S.frontier(x,o,p.turn,5,mode),expected);frontierChecks++;
  }
 }
 assert(simultaneous>0,'Missing simultaneous-line precedence witness');
 // An interrupted symbolic scan must never publish a cached partial result.
 const eligible=rows.find(p=>p.board.filter(v=>v===p.turn).length>=4);
 assert(eligible);const [x,o]=B.pack(eligible.board,eligible.turn);
 let calls=0,stop=true;
 const cache=S.createProbe(1,()=>{if(stop&&++calls===2)throw Error('interrupt');});
 assert.throws(()=>cache.wins(x,o,eligible.turn),/interrupt/);assert.equal(cache.stats().entries,0);
 stop=false;assert.equal(cache.wins(x,o,eligible.turn),F.createProbe(0).wins(x,o,eligible.turn));assert.equal(cache.stats().entries,1);
 return {positions:rows.length,arbitrary,winChecks,frontierChecks,simultaneous,directWork,symbolicWork,interruptedCacheMiss:true,sampleDigest:hash(rows)};
}
function search(p,variant,mode,depth,budget){
 const b=p.board.slice(),start=performance.now();
 const r=variant==='shallow'?E.bestMove(b,p.turn,{depth,budget,policy:'shallow'}):variant==='direct'?F.bestMove(b,p.turn,{depth,budget,mode,cacheSize:0}):S.bestMove(b,p.turn,{depth,budget,mode,cacheSize:0});
 const elapsedMs=performance.now()-start;
 assert.deepEqual(b,p.board);assert(r&&Q.legalMoves(b,p.turn).some(m=>mk(m)===mk(r.move)));
 assert(Number.isSafeInteger(r.nodes)&&r.nodes>=0&&r.nodes<=budget);assert(Number.isInteger(r.depth)&&r.depth>=0&&r.depth<=depth);assert(Number.isFinite(r.score));
 if(variant!=='shallow')assert(r.stats.probes>=0&&r.stats.probes<=r.nodes);
 return {...r,elapsedMs};
}
const stable=({elapsedMs,...r})=>r;
function verify(positions){
 let exactChecks=0,deterministicChecks=0,staticControls=0,depthZeroFallbacks=0;const rows=[];
 for(const p of positions){
  const cache=new Map(),oracle=(mode,d)=>{const k=mode+':'+d;if(!cache.has(k))cache.set(k,Frontier.oracle(p,d,mode));return cache.get(k);};
  const check=(r,e)=>{assert.equal(r.score,e.best);assert.equal(e.scores.get(mk(r.move)),e.best);exactChecks++;};
  for(const d of [1,2,3])for(const mode of S.MODES){
   const a=search(p,'direct',mode,d,2000000),b=search(p,'symbolic',mode,d,2000000);
   assert.equal(a.depth,d);assert.equal(b.depth,d);const e=oracle(mode,d);check(a,e);check(b,e);
   if(mode==='static'){assert.deepEqual(stable(a),stable(b));staticControls++;}
   rows.push({position:p.id,mode,depth:d,direct:a,symbolic:b,oracle:{best:e.best,optimal:[...e.scores].filter(x=>x[1]===e.best).map(x=>x[0])}});
  }
  for(const mode of ['win','threat'])for(const budget of [1,128,2000,6000,10000]){
   const a=search(p,'symbolic',mode,3,budget),b=search(p,'symbolic',mode,3,budget);
   assert.deepEqual(stable(a),stable(b));deterministicChecks++;
   if(a.depth)check(a,oracle(mode,a.depth));else depthZeroFallbacks++;
   rows.push({position:p.id,mode,budget,symbolic:a});
  }
 }
 return {rows,exactChecks,deterministicChecks,staticControls,depthZeroFallbacks};
}
function catalog(){
 const rows=[];
 for(const [i,p] of P.entries())for(const budget of [10000,45000]){
  const configs=[['shallow','static'],['direct','win'],['symbolic','win'],['direct','threat'],['symbolic','threat']];
  const shift=(i+(budget===45000?1:0))%configs.length,order=configs.slice(shift).concat(configs.slice(0,shift));if(i%2)order.reverse();
  for(const [variant,mode] of order){
   const r=search(p,variant,mode,5,budget);
   if(p.plies===1)assert.equal(Q.apply(p.board,p.turn,r.move).winner,p.turn);
   rows.push({puzzleId:p.id,plies:p.plies,budget,variant,mode,correct:mk(r.move)===mk(p.solution),result:r});
  }
 }
 assert.equal(rows.length,1320);return rows;
}
function summarize(rows){
 const groups=[];
 for(const [variant,mode] of [['shallow','static'],['direct','win'],['symbolic','win'],['direct','threat'],['symbolic','threat']])for(const budget of [10000,45000]){
  const rs=rows.filter(x=>x.variant===variant&&x.mode===mode&&x.budget===budget);assert.equal(rs.length,P.length);
  const sum=f=>rs.reduce((n,x)=>n+f(x.result),0),hard=rs.filter(x=>x.plies===5);
  groups.push({variant,mode,budget,correct:rs.filter(x=>x.correct).length,total:rs.length,hardCorrect:hard.filter(x=>x.correct).length,hardTotal:hard.length,meanDepth:sum(x=>x.depth)/rs.length,work:sum(x=>x.nodes),probes:sum(x=>x.stats?.probes??0),elapsedMs:sum(x=>x.elapsedMs)});
 }
 return groups;
}
function main(){
 assert.equal(process.argv.length,3,'Usage: node lab/symbolic-frontier-experiment.js OUTPUT.json');
 const fingerprints=sources(),positions=corpus(),geometry=geometryChecks(),samples=sampleChecks(positions),verified=verify(positions),rows=catalog(),summary=summarize(rows);
 const report={schema:'quixo-engine-lab-09',scope:'exact symbolic preimage filtering, unchanged tactical horizon and separately charged operations',environment:{node:process.version,platform:process.platform,cpu:os.cpus()[0]?.model,commit:process.env.GITHUB_SHA??null},fingerprints,candidateSHA256:crypto.createHash('sha256').update(fs.readFileSync(require.resolve('./symbolic-frontier'))).digest('hex'),positions,positionDigest:hash(positions),geometry,samples,verified,catalog:rows,summary,limitations:['Only sparse single-color candidate masks exhaustively enumerated, not all boards','Symbolic word intersections, clause expansions and candidate tests are charged but differ from baseline scan units','Known catalog and shared runner timings are exploratory','No playing-strength or production promotion claim']};
 const out=path.resolve(process.argv[2]);fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 const {rows:ignored,...checks}=verified;console.log(JSON.stringify({geometry,samples,verification:checks,tacticalSearches:rows.length,summary},null,2));
}
if(require.main===module)main();
module.exports={sources,corpus,geometryChecks,sampleChecks,verify,catalog,summarize};
