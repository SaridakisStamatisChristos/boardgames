'use strict';
// Finite negative lemmas for the ORIGINAL closure contract:
// any White goal and reversed rank mirror are safe terminals.
const E=require('./engine'),C=require('./barrier_cut40');
const LIMIT=250000,MAX_ROUNDS=4,MAX_LEMMAS=4000;
const compact=m=>({kind:m.kind,from:m.from,to:m.to});
function create(terminal,{visits=LIMIT,rounds=2,lemmas=MAX_LEMMAS,pressureOrder=false}={}){
 if(typeof terminal!=='function'||typeof pressureOrder!=='boolean'||!Number.isInteger(visits)||visits<1||visits>LIMIT||
 !Number.isInteger(rounds)||rounds<1||rounds>MAX_ROUNDS||!Number.isInteger(lemmas)||lemmas<1||lemmas>MAX_LEMMAS)throw Error('Invalid lemma budget');
 const dead=new Map(),positive=new Set();
 const stats={visits:0,probes:0,hits:0,proved:0,cutoffs:0};
 function visit(q,h){
  const t=terminal(q);
  if(t!==null)return t;
  const k=E.key(q);
  if(dead.has(k)){stats.hits++;return false;}
  if(h===0)return true;
  if(stats.visits===visits||dead.size===lemmas){stats.cutoffs++;return null;}
  stats.visits++;
  const hk=h+'|'+k;
  if(positive.has(hk)){stats.hits++;return true;}
  let unknown=false;
  function* groups(){
   for(const b of E.legal(q)){
    const z=E.fastApply(q,b),options=C.classifyUnchecked(z);
    yield {b,z,options};
    if(!options.length)return;
   }
  }
  // Sorting changes only obligation order, not the quantified predicate.
  const ordered=pressureOrder?[...groups()].sort((a,b)=>a.options.length-b.options.length):groups();
  for(const {b,z,options} of ordered){
   let found=false,u=false;
   for(const a of options){
    const y=E.fastApply(z,a),v=visit(y,h-1);
    if(v===true){found=true;break;}
    if(v===null){u=true;break;}
   }
   if(!found&&!u){
    if(dead.has(k))return false;
    if(dead.size===lemmas){stats.cutoffs++;return null;}
    dead.set(k,{q,key:k,rank:dead.size,black:compact(b)});stats.proved++;return false;
   }
   if(!found)unknown=true;
   if(unknown&&(stats.visits===visits||dead.size===lemmas))return null;
  }
  if(dead.has(k))return false;
  if(unknown)return null;
  positive.add(hk);return true;
 }
 function proof(q){
  const todo=[q],seen=new Set(),entries=[];
  while(todo.length){
   const s=todo.pop(),t=terminal(s);
   if(t===false)continue;
   if(t===true)throw Error('Safe terminal in negative lemma');
   const k=E.key(s);
   if(seen.has(k))continue;seen.add(k);
   const p=dead.get(k);if(!p)throw Error('Missing lemma dependency');
   entries.push(p);
   const z=E.apply(s,p.black);
   for(const a of E.legal(z)){
    const y=E.apply(z,a),l=terminal(y);
    if(l===true)throw Error('Safe White escape in negative lemma');
    if(l===false)continue;
    const d=dead.get(E.key(y));
    if(!d||d.rank>=p.rank)throw Error('Non-decreasing lemma rank');
    todo.push(y);
   }
  }
  return entries.sort((a,b)=>a.rank-b.rank);
 }
 function probe(q){
  stats.probes++;
  const v=visit(q,rounds);
  return {value:v,entries:v===false?proof(q):[]};
 }
 return {probe,stats};
}
module.exports={create,LIMIT,MAX_ROUNDS,MAX_LEMMAS};
