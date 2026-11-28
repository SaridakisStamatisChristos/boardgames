'use strict';
// Proof-number search over an exact bounded context DAG. Numbers guide search;
// only independently replayable Boolean threshold proofs establish bounds.
const E=require('./engine'),T=require('./tablebase29'),R=require('./reduction40');
const INF=Infinity,MAX=Number.MAX_SAFE_INTEGER;
const integer=(n,a,b)=>{if(!Number.isSafeInteger(n)||n<a||n>b)throw Error('Invalid DAG budget');return n;};
const pair=t=>t===null?[1,1]:t?[0,INF]:[INF,0];
const sum=(a,b)=>a===INF||b===INF?INF:Math.min(MAX,a+b);
function normalize(s,counts,d){
 const ctx=R.context(s,counts,d);
 const [key,depth,hist]=JSON.parse(ctx.id);
 return {id:ctx.id,s:T.parse(key),d:depth,counts:new Map(hist)};
}
function terminal(s,counts){
 const o=E.outcome(s);
 return o?(o.winner===s.turn?'win':'loss'):(counts.get(E.key(s))||0)>=3?'draw':null;
}
function make(c){
 const v=terminal(c.s,c.counts);
 // Static tie breaker only; it has no influence on certificate truth.
 const progress=p=>E.advance(p,c.s.balls[p])+Math.max(...c.s.blocks[p].map(x=>E.advance(p,x)));
 const score=progress(c.s.turn)-progress(1-c.s.turn);
 return {...c,v,score,parents:new Set(),edges:null,blocked:false,
   pairs:[pair(v===null?null:v==='win'),pair(v===null?null:v!=='loss')],
   active:[v===null&&c.d>0,v===null&&c.d>0]};
}
function refresh(n){
 const before=JSON.stringify([n.pairs,n.active]);
 if(!n.edges)n.active=n.pairs.map(([p,d])=>!n.blocked&&n.d>0&&n.v===null&&p>0&&d>0);
 else for(let g=0;g<2;g++){
  let p=INF,d=0,active=false;
  for(const {node:c} of n.edges){
   p=Math.min(p,c.pairs[1-g][1]);d=sum(d,c.pairs[1-g][0]);active||=c.active[1-g];
  }
  n.pairs[g]=[p,d];n.active[g]=p>0&&d>0&&active;
 }
 return before!==JSON.stringify([n.pairs,n.active]);
}
function select(n,g,order){
 while(n.edges){
  let best=null,score=INF;
  for(const {node:c} of n.edges){
   if(!c.active[1-g])continue;
   const cost=c.pairs[1-g][1];
   if(best===null||cost<score||(order==='progress'&&cost===score&&c.score<best.score)){
    best=c;score=cost;
   }
  }
  if(!best)throw Error('Invalid active frontier');
  n=best;g=1-g;
 }
 return n;
}
function propagate(leaf,depth){
 const dirty=Array.from({length:depth+1},()=>new Set());
 dirty[leaf.d].add(leaf);
 let count=0;
 for(let d=leaf.d;d<=depth;d++)for(const n of dirty[d]){
  count++;
  if(refresh(n))for(const p of n.parents)dirty[p.d].add(p);
 }
 return count;
}
function exportGoal(root,g,t){
 const entries=[],ids=new Map();
 function visit(n,k,truth){
  if(n.pairs[k][truth?0:1]!==0)throw Error('Unproved threshold');
  const identity=JSON.stringify([n.id,k,truth]);
  if(ids.has(identity))return ids.get(identity);
  const id=entries.length;ids.set(identity,id);entries.push(null);
  let children=[];
  if(n.v===null){
   if(!n.edges)throw Error('Unexpanded proof');
   const choices=truth?[n.edges.find(e=>e.node.pairs[1-k][1]===0)]:n.edges;
   children=choices.map(e=>({move:e.move,id:visit(e.node,1-k,!truth)}));
  }
  entries[id]={context:n.id,goal:k===0?'win':'nonloss',truth,children};
  return id;
 }
 return {goal:g===0?'win':'nonloss',truth:t,root:visit(root,g,t),entries};
}
function outcomeBounds(certificates){
 let lo=-1,hi=1;
 for(const c of certificates){
  if(c.goal==='win'){if(c.truth)lo=1;else hi=Math.min(hi,0);}
  else if(c.goal==='nonloss'){if(c.truth)lo=Math.max(lo,0);else hi=-1;}
  else throw Error('Invalid threshold');
 }
 if(lo>hi)throw Error('Contradictory thresholds');
 return [lo,hi];
}
const resultOf=([lo,hi])=>lo===hi?['loss','draw','win'][lo+1]:'unknown';
function prove(input,{depth=4,nodes=10000,order='progress'}={}){
 integer(depth,0,12);integer(nodes,1,200000);
 if(!['progress','natural'].includes(order))throw Error('Invalid ordering');
 const {s,ks,counts}=T.history(input);
 const root=make(normalize(s,counts,depth)),map=new Map([[root.id,root]]);
 let expanded=0,blocked=0,edges=0,reused=0,updates=0,iterations=0;
 function solved(){return root.pairs[0][0]===0||root.pairs[1][1]===0||(root.pairs[0][1]===0&&root.pairs[1][0]===0);}
 while(!solved()){
  const preferred=iterations%2;
  const g=root.active[preferred]?preferred:root.active[1-preferred]?1-preferred:-1;
  if(g<0)break;
  iterations++;
  const n=select(root,g,order),moves=E.legal(n.s);
  if(!moves.length)throw Error('Nonterminal leaf without moves');
  const fresh=new Map(),children=[];
  for(const m of moves){
   const q=E.fastApply(n.s,m),k=E.key(q),cs=new Map(n.counts);
   cs.set(k,(cs.get(k)||0)+1);
   const c=normalize(q,cs,n.d-1);
   let child=map.get(c.id)??fresh.get(c.id);
   if(!child){child=make(c);fresh.set(c.id,child);}
   children.push({move:m,node:child});
  }
  if(map.size+fresh.size>nodes){n.blocked=true;blocked++;}
  else{
   for(const [k,c] of fresh)map.set(k,c);
   n.edges=children;
   for(const {node:c} of children)c.parents.add(n);
   expanded++;edges+=children.length;reused+=children.length-fresh.size;
  }
  updates+=propagate(n,depth);
 }
 const certificates=[];
 for(let g=0;g<2;g++){
  if(root.pairs[g][0]===0)certificates.push(exportGoal(root,g,true));
  else if(root.pairs[g][1]===0)certificates.push(exportGoal(root,g,false));
 }
 const bounds=outcomeBounds(certificates);
 return {version:1,method:'dual-threshold-dag-pns',rule:T.LIVE_RULE,state:s,history:ks,depth,budget:nodes,order,
  visited:map.size,expanded,blocked,edges,reused,updates,iterations,bounds,result:resultOf(bounds),certificates};
}
function verify(c){
 if(c?.version!==1||c.method!=='dual-threshold-dag-pns'||c.rule!==T.LIVE_RULE||!Array.isArray(c.certificates)||!['progress','natural'].includes(c.order))throw Error('Invalid DAG proof header');
 integer(c.depth,0,12);integer(c.budget,1,200000);integer(c.visited,1,c.budget);
 const {s,counts}=T.history(c),root=normalize(s,counts,c.depth),goals=new Set();
 const mid=m=>m.kind+':'+m.from+':'+m.to;
 for(const cert of c.certificates){
  if(!['win','nonloss'].includes(cert.goal)||typeof cert.truth!=='boolean'||goals.has(cert.goal)||!Array.isArray(cert.entries)||cert.entries.length>c.visited)throw Error('Invalid threshold certificate');
  goals.add(cert.goal);
  const seen=new Map();
  function visit(q,k,truth,id){
   integer(id,0,cert.entries.length-1);
   const n=cert.entries[id],ident=JSON.stringify([q.id,k,truth]);
   if(!n||n.context!==q.id||n.goal!==k||n.truth!==truth||!Array.isArray(n.children))throw Error('Invalid DAG context');
   if(seen.has(id)){if(seen.get(id)!==ident)throw Error('Aliased DAG context');return;}
   seen.set(id,ident);
   const v=terminal(q.s,q.counts);
   if(v!==null){if(n.children.length||(k==='win'?v==='win':v!=='loss')!==truth)throw Error('Wrong terminal threshold');return;}
   if(q.d===0)throw Error('Unproved frontier');
   const legal=E.legal(q.s),ids=new Set(n.children.map(e=>mid(e.move)));
   if(truth?n.children.length!==1:n.children.length!==legal.length||ids.size!==legal.length||legal.some(m=>!ids.has(mid(m))))throw Error('Incomplete DAG obligations');
   for(const e of n.children){
    const child=E.apply(q.s,e.move),key=E.key(child),cs=new Map(q.counts);
    cs.set(key,(cs.get(key)||0)+1);
    visit(normalize(child,cs,q.d-1),k==='win'?'nonloss':'win',!truth,e.id);
   }
  }
  visit(root,cert.goal,cert.truth,cert.root);
  if(seen.size!==cert.entries.length)throw Error('Unused DAG proof nodes');
 }
 const bounds=outcomeBounds(c.certificates);
 if(JSON.stringify(bounds)!==JSON.stringify(c.bounds)||resultOf(bounds)!==c.result)throw Error('Incorrect certified bounds');
 return c.certificates.length>0;
}
module.exports={prove,verify,outcomeBounds,normalize};
