'use strict';
// Exact finite restricted barrier proofs. Separate schema from live proofs.
const E=require('./engine'),T=require('./anticipatory_threat40');
const LIMIT=250000,MAX_ROUNDS=5;
const RULE='restricted straight barrier; goal must preserve barrier; black then white; no repetition';
const compact=m=>({kind:m.kind,from:m.from,to:m.to});
function solve(input,rounds,budget=LIMIT){
 if(!Number.isInteger(rounds)||rounds<0||rounds>MAX_ROUNDS||!Number.isInteger(budget)||budget<1||budget>LIMIT)throw Error('Invalid proof budget');
 const s=E.state(input.blocks,input.balls,input.turn,input.geometry);
 if(s.turn!==1||s.geometry!=='straight'||E.winner(s)!==null||s.balls[1]<28)throw Error('Invalid proof root');
 const memo=new Map(),threatCache=new Map();let visited=0;
 function leaf(q,h){
  if(!T.barrier(q))return false;
  if(E.winner(q)===0||h===0)return true;
  const k=q.blocks[1].join(',')+':'+q.balls[1];
  if(!threatCache.has(k))threatCache.set(k,T.threats(q.blocks[1],q.balls[1]).map(m=>m.to));
  if(!threatCache.get(k).every(x=>q.blocks[0].includes(x)))return false;
  return null;
 }
 const key=(q,h)=>h+'|'+E.key(q);
 function visit(q,h){
  if(visited===budget)return null;
  visited++;
  const l=leaf(q,h);if(l!==null)return l;
  const k=key(q,h);if(memo.has(k))return memo.get(k).value;
  let unknown=false;const answers=[];
  for(const b of E.legal(q)){
   const z=E.fastApply(q,b);let found=null,u=false;
   for(const a of E.legal(z)){
    const v=visit(E.fastApply(z,a),h-1);
    if(v===true){found=compact(a);break;}
    if(v===null){u=true;break;}
   }
   if(!found&&!u){memo.set(k,{value:false,black:compact(b)});return false;}
   if(found)answers.push({black:compact(b),white:found});else unknown=true;
   if(unknown&&visited===budget)return null;
  }
  if(unknown)return null;
  memo.set(k,{value:true,answers});return true;
 }
 const value=visit(s,rounds),entries=[],seen=new Set();
 function emit(q,h){
  const l=leaf(q,h);if(l!==null){if(l!==value)throw Error('Wrong leaf polarity');return;}
  const k=key(q,h);if(seen.has(k))return;seen.add(k);
  const x=memo.get(k);if(!x||x.value!==value)throw Error('Missing completed obligation');
  entries.push({key:E.key(q),remaining:h,...x});
  if(value){
   for(const a of x.answers)emit(E.apply(E.apply(q,a.black),a.white),h-1);
  }else{
   const z=E.apply(q,x.black);
   for(const a of E.legal(z))emit(E.apply(z,a),h-1);
  }
 }
 if(value!==null)emit(s,rounds);
 return {version:1,method:'exact-restricted-barrier',rule:RULE,state:s,rounds,budget,visited,value,entries};
}
module.exports={solve,RULE,LIMIT,MAX_ROUNDS};
