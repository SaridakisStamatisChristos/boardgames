'use strict';
// Exact one-side cooperative reachability, an optimistic abstraction of real play.
const E=require('./engine'),T=require('./tablebase29'),B=require('./terminal_bounds40'),X=require('./targeted_pns40');
const KN=Array.from({length:56},(_,i)=>Array.from({length:56},(_,j)=>j).filter(j=>Math.abs(i%7-j%7)*Math.abs((i/7|0)-(j/7|0))===2));
const check=(v,m)=>{if(!v)throw Error(m);};
const integer=(n,a,b)=>{check(Number.isSafeInteger(n)&&n>=a&&n<=b,'Invalid relaxation budget');return n;};
const row=x=>Math.floor(x/7),goal=x=>row(x)===7;
const mid=m=>m.kind+':'+m.from+':'+m.to;
function position(s,p){
 check(p===0||p===1,'Invalid player');
 const f=x=>p===0?x:(7-row(x))*7+x%7;
 return {blocks:s.blocks[p].map(f).sort((a,b)=>a-b),ball:f(s.balls[p]),geometry:s.geometry};
}
function valid(q){
 check(q&&['queen','straight'].includes(q.geometry)&&Array.isArray(q.blocks)&&q.blocks.length===5&&q.blocks.every(x=>Number.isInteger(x)&&x>=0&&x<56)&&new Set(q.blocks).size===5&&q.blocks.includes(q.ball),'Invalid relaxed position');
 return {blocks:q.blocks.slice().sort((a,b)=>a-b),ball:q.ball,geometry:q.geometry};
}
function moves(q){
 if(goal(q.ball))return [];
 const reachable=new Set([q.ball]),queue=[q.ball];
 for(const a of queue){
  if(goal(a))continue;
  for(const z of q.blocks){
   const dx=Math.abs(a%7-z%7),dy=Math.abs(row(a)-row(z));
   if(!reachable.has(z)&&(!dx||!dy||q.geometry==='queen'&&dx===dy)){reachable.add(z);queue.push(z);}
  }
 }
 const out=[...reachable].filter(z=>z!==q.ball).map(z=>({kind:'pass',from:q.ball,to:z}));
 for(const a of q.blocks)if(a!==q.ball)for(const z of KN[a])if(!q.blocks.includes(z))out.push({kind:'block',from:a,to:z});
 return out.sort((a,b)=>Number(b.kind==='pass'&&goal(b.to))-Number(a.kind==='pass'&&goal(a.to))||row(b.to)-row(a.to)||mid(a).localeCompare(mid(b),'en'));
}
function apply(q,m){
 if(m.kind==='pass')return {...q,ball:m.to};
 return {...q,blocks:q.blocks.map(x=>x===m.from?m.to:x).sort((a,b)=>a-b)};
}
function lower(q){
 return goal(q.ball)?0:1+Math.min(...q.blocks.map(x=>Math.ceil((7-row(x))/2)));
}
function solve(input,{turns=5,nodes=100000}={}){
 integer(turns,0,6);integer(nodes,1,200000);
 const q=valid(input),memo=new Map(),CUT=Symbol('cut');
 let visited=0,hits=0,pruned=0;
 function visit(s,d){
  if(visited===nodes)return CUT;
  visited++;
  const k=JSON.stringify([s.blocks,s.ball,d]);
  if(memo.has(k)){hits++;return memo.get(k);}
  const save=v=>{if(v!==CUT)memo.set(k,v);return v;};
  if(goal(s.ball))return save([]);
  if(lower(s)>d){pruned++;return save(null);}
  for(const m of moves(s)){
   const v=visit(apply(s,m),d-1);
   if(v===CUT)return CUT;
   if(v!==null)return save([m,...v]);
  }
  return save(null);
 }
 const result=visit(q,turns);
 return {version:1,position:q,turns,budget:nodes,visited,hits,pruned,status:result===CUT?'unknown':result===null?'unreachable':'reachable',witness:Array.isArray(result)?result:null};
}
function verifyWitness(c){
 check(c.status==='reachable'&&Array.isArray(c.witness)&&c.witness.length<=c.turns,'Invalid relaxed witness');
 let q=valid(c.position);
 for(const m of c.witness){
  const legal=moves(q).find(x=>mid(x)===mid(m));check(legal,'Illegal relaxed move');
  q=apply(q,legal);
 }
 check(goal(q.ball),'Witness does not score');return true;
}
function analyze(input,{depth=12,nodes=100000}={}){
 integer(depth,0,12);integer(nodes,1,200000);
 const {s,ks,counts}=T.history(input);
 const terminal=E.outcome(s)!==null||(counts.get(E.key(s))||0)>=3;
 const sides=[0,1].map(p=>{
  const turns=Math.floor((depth+(s.turn===p?1:0))/2);
  const c=solve(position(s,p),{turns,nodes});
  if(c.status==='reachable')verifyWitness(c);
  return {player:p,rowLower:lower(c.position),...c};
 });
 const rep=B.repetitionLower(s,counts);
 return {version:1,state:s,history:ks,depth,nodes,terminal,repetitionLower:rep,sides,
  terminalFree:!terminal&&rep>depth&&sides.every(x=>x.status==='unreachable')};
}
// Gate only terminal-free queries. All other queries use the unchanged solver.
function gated(input,opts={}){
 const race=analyze(input,{depth:opts.depth??8,nodes:opts.raceNodes??100000});
 if(race.terminalFree)return {race,skipped:true,proof:null,result:'unknown',bounds:[-1,1]};
 const proof=X.prove(input,opts);X.verify(proof);
 return {race,skipped:false,proof,result:proof.result,bounds:proof.bounds};
}
module.exports={position,moves,apply,lower,solve,verifyWitness,analyze,gated};
