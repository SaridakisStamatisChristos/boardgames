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
for(const c of cards.filter((_,i)=>i%1000===0)){
 let s=E.parse(c.fen);const line=E.solve(s,true);assert(line,c.id);assert.equal(line.length,c.n-1);
 for(const [a,t] of line)s=E.apply(s,a,t,true);
 assert.equal(E.count(s),1);
}
console.log("PASS: 28,000 boards, 168,000 archived captures, all tiers, 28 independent searches, and adversarial engine cases.");
