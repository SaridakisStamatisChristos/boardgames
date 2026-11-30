'use strict';
const E=require('./engine'),L=require('./first_nonloss_lab40'),C=require('./barrier_cut40');
const LIMIT=250000,MAX_ROUNDS=4;
const RULE='straight compatible barrier until White goal; black then white; no repetition';
const compact=m=>({kind:m.kind,from:m.from,to:m.to});
function scoringProof(input,rounds,budget=LIMIT){
 if(!Number.isInteger(rounds)||rounds<1||rounds>MAX_ROUNDS||!Number.isInteger(budget)||budget<1||budget>LIMIT)throw Error('Invalid scoring proof budget');
 const root=E.state(input.blocks,input.balls,input.turn,input.geometry);
 if(root.geometry!=='straight'||root.turn!==1||E.winner(root)!==null||!L.region(root,'barrier'))throw Error('Invalid scoring proof root');
 const memo=new Map();let visited=0;
 const key=(q,h)=>h+'|'+E.key(q);
 function leaf(q,h){
  const w=E.winner(q);if(w!==null)return w===0;
  if(!L.region(q,'barrier')||h===0)return false;
  return null;
 }
 function visit(q,h){
  if(visited===budget)return null;
  visited++;
  const l=leaf(q,h);if(l!==null)return l;
  const k=key(q,h);if(memo.has(k))return memo.get(k).value;
  const answers=[];let unknown=false;
  for(const b of E.legal(q)){
   const z=E.fastApply(q,b),options=C.classifyUnchecked(z);
   options.sort((a,b)=>Number(E.winner(E.fastApply(z,b))===0)-Number(E.winner(E.fastApply(z,a))===0));
   let chosen=null,u=false;
   for(const a of options){
    const v=visit(E.fastApply(z,a),h-1);
    if(v===true){chosen=compact(a);break;}
    if(v===null){u=true;break;}
   }
   if(!chosen&&!u){memo.set(k,{value:false});return false;}
   if(chosen)answers.push({black:compact(b),white:chosen});else unknown=true;
   if(unknown&&visited===budget)return null;
  }
  if(unknown)return null;
  memo.set(k,{value:true,answers});return true;
 }
 const value=visit(root,rounds),entries=[],seen=new Set();
 function emit(q,h){
  const l=leaf(q,h);if(l!==null){if(!l)throw Error('Non-scoring leaf');return;}
  const k=key(q,h);if(seen.has(k))return;seen.add(k);
  const a=memo.get(k);if(!a||!a.value)throw Error('Missing scoring witness');
  entries.push({key:E.key(q),remaining:h,answers:a.answers});
  for(const m of a.answers)emit(E.apply(E.apply(q,m.black),m.white),h-1);
 }
 if(value===true)emit(root,rounds);
 return {version:1,method:'compatible-scoring-policy',rule:RULE,state:root,rounds,budget,visited,value,entries};
}
module.exports={scoringProof,RULE,LIMIT,MAX_ROUNDS};
