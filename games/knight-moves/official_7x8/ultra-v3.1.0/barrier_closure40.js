'use strict';
// On-demand AND/OR safety-game closure. Unlike a depth-limited tree,
// a finite closed cyclic policy is a horizon-independent certificate.
const E=require('./engine'),L=require('./first_nonloss_lab40'),C=require('./barrier_cut40'),N=require('./barrier_lemma40');
const RULE='straight black-turn carrier-barrier safety game; white goal or reversed rank mirror is safe; no history in graph';
const EXPANSIONS=4000,STATES=50000;
const compact=m=>({kind:m.kind,from:m.from,to:m.to});
const overlap=q=>q.blocks[0].filter(x=>q.blocks[1].includes((7-E.row(x))*7+E.col(x))).length;
function integer(n,lo,hi){if(!Number.isSafeInteger(n)||n<lo||n>hi)throw Error('Invalid closure budget');return n;}
function terminal(q){
 const w=E.winner(q);
 if(w!==null)return w===0;
 if(!L.region(q,'barrier'))return false;
 if(L.paired(q))return true;
 return null;
}
function solve(input,{expansions=EXPANSIONS,states=STATES,lemmaRounds=0,lemmaVisits=N.LIMIT,lemmaPressure=false}={}){
 integer(expansions,0,EXPANSIONS);integer(states,1,STATES);
 integer(lemmaRounds,0,N.MAX_ROUNDS);integer(lemmaVisits,1,N.LIMIT);
 if(typeof lemmaPressure!=='boolean')throw Error('Invalid lemma pressure order');
 const refuter=lemmaRounds?N.create(terminal,{rounds:lemmaRounds,visits:lemmaVisits,pressureOrder:lemmaPressure}):null;
 const evidence=new Map();let imported=0,skippedImports=0;
 const start=E.state(input.blocks,input.balls,input.turn,input.geometry);
 if(start.turn!==1||start.geometry!=='straight')throw Error('Expected straight black-turn state');
 const map=new Map(),deaths=[];
 const stats={expanded:0,registered:0,invalidated:0,selected:0,switches:0,skippedDead:0,
              symbolicGroups:0,knightTargets:0,classifications:0,legalReplies:0,safeReplies:0};
 const STOP=Symbol('state budget');
 function get(q){
  const k=E.key(q);if(map.has(k))return map.get(k);
  if(map.size===states)throw STOP;
  const n={q,k,status:'pending',groups:[],parents:new Set()};
  map.set(k,n);stats.registered++;return n;
 }
 function kill(n,g){
  if(n.status==='dead')return;
  n.status='dead';n.failure=g.black;n.rank=stats.invalidated++;
  deaths.push(n);
 }
 function choose(g){
  while(g.index<g.options.length){
   const a=g.options[g.index++],q=E.fastApply(g.z,a),l=terminal(q);
   if(l===false)throw Error('Unsafe symbolic option');
   if(l===true){g.white=compact(a);g.target=null;stats.selected++;return;}
   const n=get(q);
   if(n.status==='dead'){stats.skippedDead++;continue;}
   g.white=compact(a);g.target=n;n.parents.add(g);stats.selected++;return;
  }
  kill(g.parent,g);
 }
 function drain(){
  for(let i=0;i<deaths.length;i++){
   const n=deaths[i];
   for(const g of n.parents){
    if(g.parent.status==='dead'||g.target!==n)continue;
    stats.switches++;choose(g);
   }
   n.parents.clear();
  }
  deaths.length=0;
 }
 function importLemma(n){
  if(!refuter)return false;
  const p=refuter.probe(n.q);
  if(p.value!==false)return false;
  let fresh=0,extra=0;
  for(const a of p.entries){
   const old=map.get(a.key);
   if(!old)fresh++;
   if(!old||old.status==='pending')extra++;
  }
  if(map.size+fresh>states||stats.expanded+extra>expansions){skippedImports++;return false;}
  // Proof entries are in dependency order. Existing dead nodes have
  // earlier closure ranks; any active nodes are already expanded.
  for(const a of p.entries){
   const x=get(a.q);
   if(x.status==='dead')continue;
   if(x.status==='pending')stats.expanded++;
   kill(x,{black:a.black});imported++;
  }
  // Record the complete independent lemma forest even for unknown roots.
  for(const a of p.entries)evidence.set(a.key,{key:a.key,rank:a.rank,black:a.black});
  if(n.status!=='dead')throw Error('Lemma root not eliminated');
  return true;
 }
 function expand(n){
  if(n.status!=='pending')return;
  if(importLemma(n))return;
  n.status='active';stats.expanded++;
  // Enumerate all BLACK moves unless a losing witness already suffices.
  // Local dead-end detection before registering speculative children.
  for(const b of E.legal(n.q)){
   const z=E.fastApply(n.q,b),options=C.classifyUnchecked(z,stats);
   const g={parent:n,black:compact(b),z,options,index:0,target:null,white:null};
   n.groups.push(g);
   if(!options.length){kill(n,g);return;}
   const score=a=>{
    const q=E.fastApply(z,a),l=terminal(q);
    if(l===true)return 100000;
    const old=map.get(E.key(q));
    return (old?.status==='active'?1000:old?.status==='pending'?100:0)+10*overlap(q);
   };
   g.options=options.map(a=>[a,score(a)]).sort((a,b)=>b[1]-a[1]).map(a=>a[0]);
  }
  if(!n.groups.length)throw Error('Mobility theorem violated');
  for(const g of n.groups){
   choose(g);if(n.status==='dead')return;
  }
 }
 function policy(root){
  const entries=[],pending=[],seen=new Set(),todo=[root];
  for(let i=0;i<todo.length;i++){
   const n=todo[i];if(seen.has(n.k))continue;seen.add(n.k);
   if(n.status==='pending'){pending.push(n);continue;}
   if(n.status!=='active')throw Error('Dead context in live policy');
   entries.push({key:n.k,answers:n.groups.map(g=>({black:g.black,white:g.white}))});
   for(const g of n.groups){if(!g.white)throw Error('Unselected policy edge');if(g.target)todo.push(g.target);}
  }
  return {entries,pending};
 }
 function negative(root){
  const entries=[],seen=new Set(),todo=[root];
  for(let i=0;i<todo.length;i++){
   const n=todo[i];if(seen.has(n.k))continue;seen.add(n.k);
   if(n.status!=='dead')throw Error('Invalid dead dependency');
   entries.push({key:n.k,rank:n.rank,black:n.failure});
   const z=E.apply(n.q,n.failure);
   for(const a of E.legal(z)){
    const q=E.apply(z,a),l=terminal(q);
    if(l===false)continue;
    if(l===true)throw Error('Safe response in losing region');
    const child=map.get(E.key(q));
    if(!child||child.status!=='dead'||child.rank>=n.rank)throw Error('Non-decreasing failure rank');
    todo.push(child);
   }
  }
  return entries;
 }
 const result=(value,entries,reason)=>({version:1,method:'symbolic-barrier-closure',rule:RULE,state:start,
  budget:{expansions,states},stats,value,reason,entries,
  ...(refuter?{lemma:{rounds:lemmaRounds,budget:lemmaVisits,pressureOrder:lemmaPressure,...refuter.stats,imported,skippedImports,
    entries:[...evidence.values()].sort((a,b)=>a.rank-b.rank)}}:{})});
 const l=terminal(start);if(l!==null)return result(l,[],'implicit');
 try{
  const root=get(start);
  // Explore only contexts selected by the current policy. Traversal order
  // is deterministic; stale pending nodes are skipped by fresh reachability.
  while(true){
   drain();
   if(root.status==='dead')return result(false,negative(root),'elimination');
   const p=policy(root);
   if(!p.pending.length)return result(true,p.entries,'closed-policy');
   if(stats.expanded===expansions)return result(null,[],'expansion-budget');
   // Batch is at most 32 contexts; after invalidation, restart reachability.
   for(const n of p.pending.slice(0,Math.min(32,expansions-stats.expanded))){
    expand(n);if(deaths.length){drain();break;}
   }
  }
 }catch(e){if(e!==STOP)throw e;return result(null,[],'state-budget');}
}
module.exports={solve,terminal,RULE,EXPANSIONS,STATES};
