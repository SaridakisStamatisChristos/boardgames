"use strict";
// Enumerate every inventory-valid four-piece mirror class, including losses.
const assert=require("node:assert/strict"),E=require("../engine.js"),B=require("./bitboard.cjs")(E);
const types="KQRBNP",limits=[1,1,2,2,2,2],counts=new Int8Array(6),board=Array(16).fill(".");
let canonical=0,solvable=0,classic=0,comparisons=0;
function visit(pos,depth){
 if(depth===4){
  const b=board.join(""),mirror=b.match(/.{4}/g).map(r=>[...r].reverse().join("")).join("");
  if(b>mirror)return;
  canonical++;
  for(const keep of [false,true]){
   const x=E.solve(b,keep,100000),y=B.solve(b,keep,100000);
   assert.deepEqual(y,x,b+" rule "+keep);comparisons++;
   if(y!==null){if(keep)solvable++;else classic++;}
  }return;
 }
 for(let p=0;p<6;p++){
  if(counts[p]===limits[p])continue;
  counts[p]++;board[pos[depth]]=types[p];visit(pos,depth+1);counts[p]--;board[pos[depth]]=".";
 }
}
for(let a=0;a<13;a++)for(let b=a+1;b<14;b++)for(let c=b+1;c<15;c++)for(let d=c+1;d<16;d++)visit([a,b,c,d],0);
assert.equal(canonical,797328);assert.equal(solvable,380390);assert.equal(classic,491074);assert.equal(comparisons,1594656);
console.log("PASS exhaustive four-piece differential",JSON.stringify({canonical,solvable,classic,comparisons}));
