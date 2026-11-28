"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),E=require("./engine.js");
const cards=JSON.parse(fs.readFileSync(process.argv[2]||path.join(__dirname,"dist/catalog.json"),"utf8"));
assert.equal(cards.length,28000);
const seen=new Set(),ids=new Set(),tiers={};
let captures=0;
for(const c of cards){
 const b=E.parse(c.fen),mirror=b.match(/.{4}/g).map(r=>[...r].reverse().join("")).join(""),key=b<mirror?b:mirror;
 assert(!seen.has(key),c.id+" duplicate");seen.add(key);assert(!ids.has(c.id));ids.add(c.id);
 assert.equal(E.count(b),c.n,c.id);tiers[c.n]=(tiers[c.n]||0)+1;
 assert.equal(E.moves(b).length,c.first,c.id+" initial moves");
 const end=E.replay(b,c.solution,true);
 assert.equal(end[E.index(c.square)],c.winner,c.id);
 if(b.includes("K"))assert.equal(c.winner,"K");
 captures+=c.solution.split(";").length;
}
for(let n=4;n<=10;n++)assert.equal(tiers[n],4000);
assert.equal(captures,168000);
const b=E.parse(".Q../..N./..../.KP.");
assert.equal(E.solve(b,true).length,3);
assert.throws(()=>E.apply(b,0,1));assert.throws(()=>E.apply(b,-1,1));assert.throws(()=>E.parse("bad"));
assert.throws(()=>E.parse("KK../..../..../...."));assert.throws(()=>E.parse("..../..../..../...."));
const pawn=E.parse("..../..../.R../P...");
assert(E.legal(pawn,E.index("a1"),E.index("b2")));
const backwards=E.parse("..../..../P.../.R..");
assert(!E.legal(backwards,E.index("a2"),E.index("b1")));
const blocked=E.parse("R.../P.../..../Q...");
assert(!E.legal(blocked,E.index("a4"),E.index("a1")));
const king=E.parse("..../..../..../RK..");
assert(E.legal(king,0,1));assert(!E.legal(king,0,1,true));
const stuck=E.parse("...P/..../..../P...");
assert.equal(E.state(stuck),"stuck");assert.equal(E.solve(stuck),null);
const single=E.parse("..../..../..../K...");
assert.deepEqual(E.solve(single),[]);assert.equal(E.state(single),"won");
for(const c of cards)for(const keep of [false,true]){
 let s=E.parse(c.fen);const start=s,line=E.solve(s,keep,100000);assert(line,c.id);assert.equal(line.length,c.n-1);
 for(const [a,t] of line)s=E.apply(s,a,t,keep);
 assert.equal(E.count(s),1);if(keep&&start.includes("K"))assert(s.includes("K"));
}
console.log("PASS: 28,000 boards, 168,000 archived captures, all tiers, 56,000 budgeted interactive solver searches, and adversarial engine cases.");

const census=fs.readFileSync(path.join(__dirname,"dist/census.txt"),"ascii");
if(census.length){
 assert.equal(census.length,380390*16);
 const censusSeen=new Set();let overlap=0;
 for(let i=0;i<census.length;i+=16){
  const b=census.slice(i,i+16),mirror=b.match(/.{4}/g).map(r=>[...r].reverse().join("")).join("");
  assert(b<=mirror&&!censusSeen.has(b));censusSeen.add(b);assert.equal(E.count(b),4);
  const witness=E.solve(b,true);assert(witness&&witness.length===3,"Census "+(i/16+1));
  let end=b;for(const m of witness)end=E.apply(end,...m,true);
  assert.equal(E.count(end),1);if(b.includes("K"))assert(end.includes("K"));
  if(seen.has(b))overlap++;
 }
 assert.equal(overlap,4000,"All original four-piece cards should occur in census");
 console.log("PASS: 380,390 independent census solutions, 4,000 overlapping originals, 404,390 unique mirror classes total.");
}
// Independent un-memoized sequence enumeration for small positions.
function brute(b,keep){if(E.count(b)===1)return {wins:1n,leaves:1n,p:1};const ms=E.moves(b,keep);if(!ms.length)return {wins:0n,leaves:1n,p:0};let wins=0n,leaves=0n,p=0;for(const m of ms){const c=brute(E.apply(b,...m,keep),keep);wins+=c.wins;leaves+=c.leaves;p+=c.p/ms.length;}return {wins,leaves,p};}
let seed=123456;const rng=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
for(const keep of [false,true])for(let n=2;n<=10;n++)for(let i=0;i<20;i++){
 const g=E.generate(n,keep,rng);assert(g);assert.equal(E.count(g.board),n);assert.equal(g.line.length,n-1);
 let end=g.board;for(const m of g.line)end=E.apply(end,...m,keep);assert.equal(E.count(end),1);
 if(keep&&g.board.includes("K"))assert(end.includes("K"));
 if(n<=5){const x=brute(g.board,keep),a=E.analyze(g.board,keep);assert(a.complete);assert.equal(a.solutions,x.wins.toString());assert.equal(a.terminalPaths,x.leaves.toString());assert(Math.abs(a.randomWinProbability-x.p)<1e-12);}
}
assert.equal(E.analyze(b,true,1).complete,false);assert.equal(E.analyze(stuck).solutions,"0");assert.equal(E.analyze(single).solutions,"1");
assert.throws(()=>E.generate(11));assert.throws(()=>E.analyze(b,true,0));assert.equal(E.parse(E.fen(b)),b);
console.log("PASS: 360 generated puzzles and 160 differential count/probability checks, budget and invalid input tests.");

// Independent coordinate-walking move oracle: every occupied target and ray obstruction.
function oracle(board,keep){
 const out=[];const rays={Q:[[-1,-1],[-1,0],[-1,1],[0,-1],[0,1],[1,-1],[1,0],[1,1]],R:[[-1,0],[0,-1],[0,1],[1,0]],B:[[-1,-1],[-1,1],[1,-1],[1,1]]};
 const jumps={K:rays.Q,N:[[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]],P:[[-1,1],[1,1]]};
 for(let a=0;a<16;a++){const p=board[a];if(p===".")continue;for(const [dx,dy] of rays[p]||jumps[p]){
  for(let x=a%4+dx,y=(a>>2)+dy;x>=0&&x<4&&y>=0&&y<4;x+=dx,y+=dy){
   const t=y*4+x;if(board[t]!=="."){if(!keep||board[t]!=="K")out.push(a+":"+t);break;}if(!rays[p])break;
  }
 }}
 return out.sort();
}
let geometry=0;
for(const c of cards)for(const keep of [false,true]){
 const b=E.parse(c.fen);assert.deepEqual(E.moves(b,keep).map(m=>m.join(":")).sort(),oracle(b,keep),c.id);geometry++;
}
for(const bad of [null,undefined,"R","R...............\n","ZZ..............","RRR.............",[]])assert.equal(E.legal(bad,0,1),false);
assert.throws(()=>E.parse("..../..../..../K...\n"));
assert.equal(E.replay(single,""),single);assert.throws(()=>E.replay(single,null));
for(const bad of [()=>1,()=>-1,()=>NaN,()=>Infinity,null])assert.throws(()=>E.generate(2,false,bad,1));
assert.throws(()=>E.solve(b,true,1),/budget/);
const P=require("./progress.js"),p=P.create(),q=P.create();
for(let i=1;i<=28000;i++)assert(p.add("CA-"+String(i).padStart(4,"0")));
for(let i=1;i<=380390;i++)assert(p.add("4-"+String(i).padStart(6,"0")));
assert.equal(p.count("atlas"),28000);assert.equal(p.count("census"),380390);assert(!p.add("4-380390"));
assert.equal(p.encode().length,102098);assert(q.merge(p.encode()));assert.equal(q.count("atlas"),28000);assert.equal(q.count("census"),380390);
assert(!q.merge(p.encode()));assert(!q.merge("bad"));assert(!q.add("4-380391"));assert(!q.has("CA-0000"));
const a=P.create(),z=P.create();a.add("CA-0001");z.add("4-000001");a.merge(z.encode());z.merge(a.encode());assert.equal(a.encode(),z.encode());
console.log("PASS: "+geometry+" independent geometry comparisons, malformed API inputs, solver budget and full-capacity compact progress roundtrip.");
