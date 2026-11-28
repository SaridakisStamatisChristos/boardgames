'use strict';
// Finite preservation of a candidate defensive region, not live outcome.
// White is first player; swap colors/ranks for the other first identity.
const E=require('./engine');
const R=x=>(7-E.row(x))*7+E.col(x),T=x=>55-x,H=x=>E.row(x)*7+6-E.col(x);
const REGIONS=['rank1','dual1','barrier','shadow1','shadow2','shadow3','shadow4'];
const RULE='finite white defensive-region preservation; no repetition; one round is black then white';
const LIMIT=250000,MAX_ROUNDS=5;
const mid=m=>m.kind+':'+m.from+':'+m.to;
const compact=m=>({kind:m.kind,from:m.from,to:m.to});
const integer=(x,a,b)=>{if(!Number.isSafeInteger(x)||x<a||x>b)throw Error('Invalid parameter');return x;};
function paired(q){
 return q.turn===1&&q.geometry==='straight'&&E.winner(q)===null&&E.row(q.balls[0])<4
  &&q.balls[0]===R(q.balls[1])&&q.blocks[0].every(x=>q.blocks[1].includes(R(x)));
}
function virtual(q,f){
 const b=q.blocks[1].map(f);let s;
 try{s=E.state([b,q.blocks[1]],[f(q.balls[1]),q.balls[1]],0,'straight');}catch{return false;}
 const missing=b.filter(x=>!q.blocks[0].includes(x)),extra=q.blocks[0].filter(x=>!b.includes(x));
 if(!missing.length)return q.balls[0]===s.balls[0]||E.routes(s,0).some(a=>a.at(-1)===q.balls[0]);
 if(missing.length!==1||extra.length!==1||q.balls[0]!==s.balls[0])return false;
 try{return E.key(E.apply(s,{kind:'block',from:missing[0],to:extra[0]}))===E.key(q);}catch{return false;}
}
function region(q,name){
 if(!REGIONS.includes(name))throw Error('Unknown defensive region');
 if(q.turn!==1||q.geometry!=='straight'||E.winner(q)!==null||E.row(q.balls[1])<4)return false;
 if(name==='rank1'||name==='dual1'){
  return (virtual(q,R)||(name==='dual1'&&virtual(q,T)))&&!E.routes(q,1).some(a=>E.goal(1,a.at(-1)));
 }
 if(name.startsWith('shadow')){
  const k=Number(name.at(-1));
  if(!q.blocks[1].every(x=>E.advance(1,x)<k||q.blocks[0].includes(R(x))))return false;
 }
 return !E.routes(q,1).some(a=>E.row(a.at(-1))<4);
}
function solve(input,{name='barrier',rounds=4,nodes=LIMIT}={}){
 integer(rounds,0,MAX_ROUNDS);integer(nodes,1,LIMIT);
 if(!REGIONS.includes(name))throw Error('Unknown defensive region');
 const s=E.state(input.blocks,input.balls,input.turn,input.geometry);
 if(s.geometry!=='straight'||s.turn!==1)throw Error('Expected straight black-turn state');
 const cache=new Map(),safeCache=new Set();
 let visited=0,hits=0,cutoffs=0;
 const key=(q,h)=>h+'|'+E.key(q);
 function safe(q){
  const k=E.key(q);if(safeCache.has(k))return true;
  if(region(q,name)){safeCache.add(k);return true;}return false;
 }
 function leaf(q,h){
  const w=E.winner(q);if(w!==null)return w===0;
  if(!safe(q))return false;
  // Known horizon-free theorem, with roles reversed.
  if(paired(q)||h===0)return true;
  return null;
 }
 function visit(q,h){
  if(visited===nodes){cutoffs++;return null;}
  visited++;
  const l=leaf(q,h);if(l!==null)return l;
  const k=key(q,h);if(cache.has(k)){hits++;return cache.get(k).value;}
  const answers=[];let unknown=false;
  for(const b of E.legal(q)){
   const z=E.fastApply(q,b);
   if(E.winner(z)===1){cache.set(k,{value:false,black:compact(b)});return false;}
   let answer=null,u=false;
   const opts=E.legal(z).map(a=>({a,y:E.fastApply(z,a)})).filter(({y})=>E.winner(y)===0||safe(y));
   opts.sort((a,b)=>Number(paired(b.y))-Number(paired(a.y))||
    b.y.blocks[0].filter(x=>b.y.blocks[1].includes(R(x))).length-a.y.blocks[0].filter(x=>a.y.blocks[1].includes(R(x))).length);
   for(const {a,y} of opts){
    const v=visit(y,h-1);
    if(v===true){answer=compact(a);break;}if(v===null){u=true;if(visited===nodes)break;}
   }
   if(!answer&&!u){cache.set(k,{value:false,black:compact(b)});return false;}
   if(answer)answers.push({black:compact(b),white:answer});else unknown=true;
   if(visited===nodes&&unknown)return null;
  }
  if(unknown)return null;
  cache.set(k,{value:true,answers});return true;
 }
 const value=visit(s,rounds),entries=[],seen=new Set();
 function emit(q,h){
  const l=leaf(q,h);if(l!==null){if(l!==value)throw Error('Wrong leaf');return;}
  const k=key(q,h);if(seen.has(k))return;seen.add(k);
  const x=cache.get(k);if(!x||x.value!==value)throw Error('Missing completed obligation');
  entries.push({key:E.key(q),remaining:h,...x});
  if(value){
   for(const a of x.answers)emit(E.apply(E.apply(q,a.black),a.white),h-1);
  }else{
   const z=E.apply(q,x.black);
   if(E.winner(z)!==1)for(const a of E.legal(z))emit(E.apply(z,a),h-1);
  }
 }
 if(value!==null)emit(s,rounds);
 return {version:1,method:'defensive-region-lab',rule:RULE,name,state:s,rounds,budget:nodes,visited,hits,cutoffs,value,entries};
}
function openingOrbits(){
 const s=E.initial('straight'),seen=new Set(),out=[];
 for(const a of E.legal(s)){
  const reflected={kind:a.kind,from:H(a.from),to:H(a.to)};
  const k=[mid(a),mid(reflected)].sort()[0];
  if(seen.has(k))continue;seen.add(k);out.push(compact(a));
 }
 return out;
}
module.exports={region,paired,virtual,solve,openingOrbits,RULE,REGIONS,LIMIT,MAX_ROUNDS};
