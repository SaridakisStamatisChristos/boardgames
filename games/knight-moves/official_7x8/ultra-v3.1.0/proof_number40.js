'use strict';
// Exact bounded history-aware dual-threshold proof-number search.
// W = current player can force a win; N = current player can avoid a loss.
const E=require('./engine'),T=require('./tablebase29');
const INF=Infinity;
const integer=(x,a,b)=>{if(!Number.isSafeInteger(x)||x<a||x>b)throw Error('Invalid PNS budget');return x;};
const pair=t=>t===null?{p:1,d:1}:{p:t?0:INF,d:t?INF:0};
function value(s,counts){
 const o=E.outcome(s);
 if(o)return o.winner===s.turn?'win':'loss';
 return (counts.get(E.key(s))||0)>=3?'draw':null;
}
function make(s,parent,move,remaining,base){
 const k=E.key(s);
 let count=base.get(k)||0;
 // The validated base includes the root. Count only visits strictly below it.
 if(parent){count++;for(let a=parent;a.parent;a=a.parent)if(a.key===k)count++;}
 const o=E.outcome(s),v=o?(o.winner===s.turn?'win':'loss'):count>=3?'draw':null;
 return {s,key:k,parent,move,remaining,v,children:null,blocked:false,
   pairs:[pair(v===null?null:v==='win'),pair(v===null?null:v!=='loss')],
   active:[v===null&&remaining>0,v===null&&remaining>0]};
}
function refresh(n){
 if(!n.children){n.active=n.pairs.map(x=>!n.blocked&&n.remaining>0&&n.v===null&&x.p>0&&x.d>0);return;}
 for(let g=0;g<2;g++){
  const p=Math.min(...n.children.map(c=>c.pairs[1-g].d));
  const d=n.children.reduce((sum,c)=>sum+c.pairs[1-g].p,0);
  n.pairs[g]={p,d};
  n.active[g]=p>0&&d>0&&n.children.some(c=>c.active[1-g]);
 }
}
function select(n,g){
 while(n.children){
  let best=null,score=INF;
  for(const c of n.children)if(c.active[1-g]&&(best===null||c.pairs[1-g].d<score)){
   best=c;score=c.pairs[1-g].d;
  }
  if(!best)throw Error('Invalid active proof-number frontier');
  n=best;g=1-g;
 }
 return n;
}
function exportGoal(root,g,truth){
 const entries=[];
 function visit(n,k,t){
  const pair=n.pairs[k];
  if((t?pair.p:pair.d)!==0)throw Error('Unproved certificate node');
  const id=entries.length;entries.push(null);
  let children=[];
  if(n.v===null){
   if(!n.children)throw Error('Unexpanded certificate node');
   const choices=t?[n.children.find(c=>c.pairs[1-k].d===0)]:n.children;
   children=choices.map(c=>({move:c.move,id:visit(c,1-k,!t)}));
  }
  entries[id]={key:n.key,goal:k===0?'win':'nonloss',truth:t,children};
  return id;
 }
 return {goal:g===0?'win':'nonloss',truth,root:visit(root,g,truth),entries};
}
function prove(input,{depth=4,nodes=10000}={}){
 integer(depth,0,12);integer(nodes,1,200000);
 const {s,ks,counts}=T.history(input);
 const root=make(s,null,null,depth,counts);
 let visited=1,expanded=0,budgetBlocked=0;
 function result(){
  if(root.pairs[0].p===0)return 'win';
  if(root.pairs[1].d===0)return 'loss';
  if(root.pairs[0].d===0&&root.pairs[1].p===0)return 'draw';
  return 'unknown';
 }
 while(result()==='unknown'){
  const goal=root.active[0]?0:root.active[1]?1:-1;
  if(goal<0)break;
  const leaf=select(root,goal),moves=E.legal(leaf.s);
  if(!moves.length)throw Error('Nonterminal leaf has no moves');
  if(moves.length>nodes-visited){leaf.blocked=true;budgetBlocked++;}
  else{
   leaf.children=moves.map(m=>make(E.fastApply(leaf.s,m),leaf,m,leaf.remaining-1,counts));
   visited+=moves.length;expanded++;
  }
  for(let n=leaf;n;n=n.parent)refresh(n);
 }
 const v=result();
 const certificates=v==='win'?[exportGoal(root,0,true)]:v==='loss'?[exportGoal(root,1,false)]:v==='draw'?[exportGoal(root,0,false),exportGoal(root,1,true)]:[];
 return {version:1,rule:T.LIVE_RULE,method:'dual-threshold-pns',state:s,history:ks,depth,budget:nodes,visited,expanded,budgetBlocked,
  result:v,numbers:root.pairs.map(x=>({proof:Number.isFinite(x.p)?x.p:null,disproof:Number.isFinite(x.d)?x.d:null})),certificates};
}
function verify(c){
 if(c?.version!==1||c.rule!==T.LIVE_RULE||c.method!=='dual-threshold-pns'||!['win','loss','draw','unknown'].includes(c.result)||!Array.isArray(c.certificates))throw Error('Invalid PNS certificate');
 integer(c.depth,0,12);integer(c.budget,1,200000);integer(c.visited,1,c.budget);
 integer(c.expanded,0,c.visited-1);integer(c.budgetBlocked,0,c.visited);
 const {s,counts}=T.history(c);
 const goals=c.result==='win'?[['win',true]]:c.result==='loss'?[['nonloss',false]]:c.result==='draw'?[['win',false],['nonloss',true]]:[];
 if(c.certificates.length!==goals.length)throw Error('Missing threshold certificate');
 const moveId=m=>m.kind+':'+m.from+':'+m.to;
 for(let j=0;j<goals.length;j++){
  const cert=c.certificates[j],[g,t]=goals[j];
  if(cert.goal!==g||cert.truth!==t||!Array.isArray(cert.entries)||cert.entries.length>c.visited)throw Error('Invalid threshold certificate');
  const seen=new Set();
  function visit(q,d,id,k,truth){
   integer(id,0,cert.entries.length-1);
   if(seen.has(id))throw Error('Duplicate proof node or cycle');
   seen.add(id);
   const n=cert.entries[id];
   if(!n||n.key!==E.key(q)||n.goal!==k||n.truth!==truth||!Array.isArray(n.children))throw Error('Invalid threshold node');
   const v=value(q,counts);
   if(v!==null){
    if(n.children.length||(k==='win'?v==='win':v!=='loss')!==truth)throw Error('Invalid terminal threshold');
    return;
   }
   if(d===0)throw Error('Unproved frontier');
   const legal=E.legal(q),ids=new Set(n.children.map(e=>moveId(e.move)));
   if(truth?n.children.length!==1:n.children.length!==legal.length||ids.size!==legal.length||legal.some(m=>!ids.has(moveId(m))))throw Error('Incomplete threshold obligations');
   for(const e of n.children){
    const child=E.apply(q,e.move),key=E.key(child),old=counts.get(key)||0;
    counts.set(key,old+1);
    try{visit(child,d-1,e.id,k==='win'?'nonloss':'win',!truth);}
    finally{if(old)counts.set(key,old);else counts.delete(key);}
   }
  }
  visit(s,c.depth,cert.root,g,t);
  if(seen.size!==cert.entries.length)throw Error('Unused certificate nodes');
 }
 return c.result!=='unknown';
}
module.exports={prove,verify};
if(require.main===module){
 const fs=require('node:fs'),{atomicWrite,assertDistinctOutput}=require('./io_guard');
 try{
  const [cmd,input,output,depth='4',budget='10000']=process.argv.slice(2);
  const c=JSON.parse(fs.readFileSync(input,'utf8'));
  if(cmd==='verify')console.log(JSON.stringify({verified:verify(c),result:c.result}));
  else if(cmd==='prove'){
   const result=prove(c,{depth:Number(depth),nodes:Number(budget)});
   verify(result);
   atomicWrite(assertDistinctOutput(output,input),JSON.stringify(result));
   console.log(JSON.stringify({result:result.result,visited:result.visited,expanded:result.expanded}));
  }else throw Error('Usage: proof_number40.js prove INPUT OUTPUT [DEPTH] [BUDGET] | verify FILE');
 }catch(e){console.error(e.message);process.exitCode=1;}
}
