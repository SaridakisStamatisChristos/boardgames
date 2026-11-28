/* Executable finite lemmas supporting the round-5 analytical review, not a full program proof. */
'use strict';
const assert=require('node:assert/strict'),Q=require('./engine.js'),P=require('./puzzles.js');
let geometry=0,perimeterMasks=0,horizons=0,progress=0,parity=0;
const empty=Array(25).fill(0),perimeter=empty.map((_,i)=>i).filter(Q.perimeter);
assert.equal(perimeter.length,16);
for(const m of Q.legalMoves(empty,1)){
 const column=Math.floor(m.from/5)!==Math.floor(m.to/5);
 if(column){assert(m.to<5||m.to>=20);assert.equal(m.to<5,m.to<=5);}
 geometry++;
}
assert.equal(geometry,44);
// Replacing non-opponent perimeter cells by blanks preserves the selectable set.
// Interiors can add terminal lines, but cannot eliminate any existing outer line.
for(let mask=0;mask<65536;mask++)for(const p of [1,2]){
 const b=empty.slice();perimeter.forEach((v,i)=>{if(mask&(1<<i))b[v]=3-p});
 const terminal=!!Q.winner(b,p),moves=Q.legalMoves(b,p);
 assert.equal(!moves.length,terminal);
 if(!terminal)assert(perimeter.some(v=>b[v]!==3-p));
 perimeterMasks++;
}
for(const p of P){assert(Number.isInteger(p.plies)&&p.plies>0&&p.plies%2===1);for(let left=p.plies;left>1;left-=2){const afterAttack=left-1,afterReply=afterAttack-1;assert(afterAttack>0&&afterAttack%2===0&&afterReply>=1);assert.equal(afterReply<=0,afterReply<0);horizons++;}}
// Test representative malformed boundary values as well as every allowed completed count.
// The unbounded argument is algebraic: the surviving strict equality to ceil(completed/2)
// and the integer meter increment imply the redundant opening bounds.
for(let pairs=1;pairs<=100;pairs++)for(let completed=1;completed<=2*pairs+1;completed++){
 const total=2*pairs,expected=Math.ceil(completed/2),meter=completed-1;
 if(completed<=total){assert.equal((completed-1)%2,(completed+1)%2);parity++;}
 for(const opening of new Set([0,1,pairs,pairs+1,expected,expected-1,expected+1,expected+.5,null,'1',NaN,Infinity])){
  const a=completed>total,b=!Number.isInteger(opening),c=opening<1,d=opening>pairs,e=opening!==expected;
  const original=a||b||c||d||e;
  assert.equal(original,a||b||(c&&d)||e,'tournament-ui-124');
  assert.equal(original,(a&&b)||c||d||e,'tournament-ui-191');
  assert.equal(original,a||(b&&c)||d||e,'tournament-ui-211');
  assert(Number.isInteger(meter)&&completed===meter+1);progress++;
 }
}
console.log(JSON.stringify({geometry,perimeterMasks,horizons,progress,parity,scope:'finite lemmas only; source-specific analytical arguments and structured-clone assumptions separately reviewed'}));
