'use strict';
// Finite-horizon adversarial scoring, deliberately NOT a live-game outcome.
// Repetition is removed. False refutes forcing a live win by this horizon;
// true is only a relaxed strategy, and null is budget exhaustion.
const E=require('./engine');
const RULE='finite horizon; no repetition; fixed owner must score by horizon';
const LIMIT=6000000,MAX_DEPTH=20;
const integer=(n,a,b)=>{if(!Number.isSafeInteger(n)||n<a||n>b)throw Error('Invalid bounded scoring parameter');return n;};
const front=(q,p)=>Math.max(...q.blocks[p].map(x=>E.advance(p,x)));
const id=(q,d)=>d+'|'+E.key(q);
function lower(q,p){
 if(E.goal(p,q.balls[p]))return 0;
 return Math.min(...q.blocks[p].map(x=>1+Math.ceil((7-E.advance(p,x))/2)+(x===q.balls[p]?1:0)));
}
// KM4-12 mobility census excludes no-move terminals. The independent
// auditor reruns that census before accepting these pruning rules.
function leaf(q,d,p){
 const w=E.winner(q);
 if(w!==null)return w===p;
 if(lower(q,p)>Math.floor((d+Number(q.turn===p))/2))return false;
 if(q.turn===p&&d<=2)return E.routes(q,p).some(a=>E.goal(p,a.at(-1)));
 return null;
}
function solve(input,{owner=input.turn,depth=15,nodes=2200000}={}){
 integer(owner,0,1);integer(depth,0,MAX_DEPTH);integer(nodes,1,LIMIT);
 const s=E.state(input.blocks,input.balls,input.turn,input.geometry);
 const cache=new Map();let visited=0,hits=0,leaves=0,cutoffs=0;
 function visit(q,d){
  if(visited===nodes){cutoffs++;return null;}
  visited++;
  const v=leaf(q,d,owner);
  if(v!==null){leaves++;return v;}
  const k=id(q,d),old=cache.get(k);
  if(old){hits++;return old.value;}
  const own=q.turn===owner;
  const children=E.legal(q).map(move=>({move,state:E.fastApply(q,move)}));
  if(!children.length)throw Error('Mobility contract violation');
  children.sort((a,b)=>front(b.state,q.turn)-front(a.state,q.turn));
  let unknown=false;
  for(const z of children){
   const x=visit(z.state,d-1);
   if(x===own){cache.set(k,{value:own,move:z.move});return own;}
   if(x===null){unknown=true;if(visited===nodes)break;}
  }
  if(unknown)return null;
  cache.set(k,{value:!own,move:null});return !own;
 }
 const value=visit(s,depth),entries=[],seen=new Set();
 function emit(q,d){
  const v=leaf(q,d,owner);
  if(v!==null){if(v!==value)throw Error('Inconsistent leaf');return;}
  const k=id(q,d);if(seen.has(k))return;seen.add(k);
  const x=cache.get(k);
  if(!x||x.value!==value)throw Error('Unproved branch');
  entries.push({key:E.key(q),remaining:d,move:x.move});
  for(const a of x.move?[x.move]:E.legal(q))emit(E.apply(q,a),d-1);
 }
 if(value!==null)emit(s,depth);
 return {version:1,method:'bounded-adversarial-scoring',rule:RULE,state:s,owner,depth,budget:nodes,visited,hits,leaves,cutoffs,cacheEntries:cache.size,value,entries};
}
module.exports={solve,lower,leaf,RULE,LIMIT,MAX_DEPTH};
