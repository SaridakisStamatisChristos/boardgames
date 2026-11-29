'use strict';
// Mandatory destinations of Black knight moves that produce an
// orthogonal-adjacency crossing. Only necessary for restricted barrier
// preservation (a White goal abandoning the barrier is not counted).
const E=require('./engine');
const row=x=>Math.floor(x/7),col=x=>x%7;
const KN=Array.from({length:56},(_,x)=>Array.from({length:56},(_,y)=>y).filter(y=>Math.abs(row(x)-row(y))*Math.abs(col(x)-col(y))===2));
function adjacencyCross(B,c){
 const seen=new Set([c]),todo=[c];
 for(let i=0;i<todo.length;i++){
  const x=todo[i];if(x<28)return true;
  for(const y of B)if(!seen.has(y)&&Math.abs(row(x)-row(y))+Math.abs(col(x)-col(y))===1){
   seen.add(y);todo.push(y);
  }
 }
 return false;
}
function threats(B,c){
 if(!Array.isArray(B)||B.length!==5||new Set(B).size!==5||B.some(x=>!Number.isInteger(x)||x<0||x>=56)||!B.includes(c)||c<28)throw Error('Invalid threat formation');
 const witnesses=new Map();
 for(const x of B)if(x!==c)for(const y of KN[x])if(!B.includes(y)&&!witnesses.has(y)){
  if(adjacencyCross(B.map(z=>z===x?y:z),c))witnesses.set(y,{kind:'block',from:x,to:y});
 }
 return Array.from(witnesses.values()).sort((a,b)=>a.to-b.to);
}
function barrier(q){return q.balls[1]>=28&&!E.routes(q,1).some(a=>a.at(-1)<28);}
function eligible(q){return barrier(q)&&threats(q.blocks[1],q.balls[1]).every(m=>q.blocks[0].includes(m.to));}
function upperReference(q){
 if(q.turn!==1||q.geometry!=='straight'||E.winner(q)!==null||!eligible(q))return false;
 for(const b of E.legal(q)){
  const z=E.fastApply(q,b);
  if(!E.legal(z).some(a=>{
   const y=E.fastApply(z,a);
   return barrier(y)&&(eligible(y)||a.kind==='pass'&&y.blocks[0].some(x=>E.goal(0,x)));
  }))return false;
 }
 return true;
}
module.exports={threats,adjacencyCross,barrier,eligible,upperReference};
