'use strict';
// Exact symbolic occupancy count, NOT a turn-by-turn strategy.
// A formation is five distinct black blocks. White blocker count 0..5
// includes its carrier when instantiated as a real five-block position.
const E=require('./engine');
function choose(n,k){
 if(k<0||k>n)return 0;
 let x=1;for(let i=1;i<=k;i++)x=x*(n-i+1)/i;return x;
}
function validate(blocks){
 if(!Array.isArray(blocks)||blocks.length!==5||new Set(blocks).size!==5||
  blocks.some(x=>!Number.isInteger(x)||x<0||x>=56))throw Error('Invalid black formation');
 return blocks.slice().sort((a,b)=>a-b);
}
function analyze(blocks){
 const B=validate(blocks),black=new Set(B),edges=[],signature=Array(56).fill(0);
 for(let i=0;i<5;i++)for(let j=i+1;j<5;j++){
  const a=B[i],b=B[j],dx=b%7-a%7,dy=Math.floor(b/7)-Math.floor(a/7);
  if(dx&&dy)continue;
  const stride=dx?1:7,interior=[];
  for(let x=a+stride;x<b;x+=stride)if(!black.has(x))interior.push(x);
  const bit=1<<edges.length;
  edges.push({i,j,interior});
  for(const x of interior)signature[x]|=bit;
 }
 const M=1<<edges.length,groups=new Map();
 for(let x=0;x<56;x++)if(!black.has(x)){
  const s=signature[x];groups.set(s,(groups.get(s)||0)+1);
 }
 // dp[k][mask] counts k-subsets with exactly this union of blocked edges.
 let dp=Array.from({length:6},()=>new Float64Array(M));dp[0][0]=1;
 for(const [sig,n] of groups){
  const next=Array.from({length:6},()=>new Float64Array(M));
  for(let k=0;k<=5;k++)for(let m=0;m<M;m++)if(dp[k][m])
   for(let j=0;j<=Math.min(n,5-k);j++)
    next[k+j][j?m|sig:m]+=dp[k][m]*choose(n,j);
  dp=next;
 }
 const carrier=B.map(x=>({square:x,safe:Array(6).fill(0)})),allHome=Array(6).fill(0);
 const home=B.reduce((m,x,i)=>m|(x>=28?1<<i:0),0),lower=31^home;
 for(let mask=0;mask<M;mask++){
  if(!dp.some(a=>a[mask]))continue;
  let adj=Array.from({length:5},(_,i)=>1<<i);
  for(let i=0;i<edges.length;i++)if(!(mask&(1<<i))){
   const {i:a,j:b}=edges[i];adj[a]|=1<<b;adj[b]|=1<<a;
  }
  for(let k=0;k<5;k++)for(let i=0;i<5;i++)if(adj[i]&(1<<k))adj[i]|=adj[k];
  let good=0;
  for(let i=0;i<5;i++)if((home&(1<<i))&&!(adj[i]&lower))good|=1<<i;
  for(let k=0;k<=5;k++){
   const n=dp[k][mask];if(!n)continue;
   for(let i=0;i<5;i++)if(good&(1<<i))carrier[i].safe[k]+=n;
   if(good===home)allHome[k]+=n;
  }
 }
 for(let k=0;k<=5;k++){
  const total=dp[k].reduce((a,b)=>a+b,0);
  if(total!==choose(51,k))throw Error('Occupancy count mismatch');
 }
 // Theorem: each mixed column needs only one guard between its closest
 // opposing-half black endpoints, provided those endpoints are not adjacent.
 const cuts=[];
 for(let c=0;c<7;c++){
  const lo=B.filter(x=>x%7===c&&x<28),hi=B.filter(x=>x%7===c&&x>=28);
  if(lo.length&&hi.length){
   const a=Math.max(...lo),b=Math.min(...hi);
   cuts.push({column:c,lower:a,upper:b,guard:b-a===7?null:a+7});
  }
 }
 if(cuts.length>2)throw Error('Five-block mixed-column bound');
 const universalWitness=cuts.some(c=>c.guard===null)?null:cuts.map(c=>c.guard);
 return {blocks:B,edges:edges.length,signatureGroups:groups.size,
  carrier,allHome,cuts,universalWitness};
}
function classify(blocks,white,carrier){
 const B=validate(blocks);
 if(!Array.isArray(white)||white.length>5||new Set(white).size!==white.length||
  white.some(x=>!Number.isInteger(x)||x<0||x>=56||B.includes(x))||!B.includes(carrier))
  throw Error('Invalid occupancy or carrier');
 if(carrier<28)return false;
 const seen=new Set([carrier]),todo=[carrier],W=new Set(white);
 for(let i=0;i<todo.length;i++){
  const a=todo[i];
  for(const b of B){
   if(seen.has(b)||a%7!==b%7&&Math.floor(a/7)!==Math.floor(b/7))continue;
   const stride=Math.floor(a/7)===Math.floor(b/7)?1:7;
   let blocked=false;
   for(let x=Math.min(a,b)+stride;x<Math.max(a,b);x+=stride)if(W.has(x)){blocked=true;break;}
   if(!blocked){if(b<28)return false;seen.add(b);todo.push(b);}
  }
 }
 return true;
}
module.exports={analyze,classify,choose};
