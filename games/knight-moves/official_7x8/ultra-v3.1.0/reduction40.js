'use strict';
// Exact bounded history reduction: no heuristic state deletion.
const E=require('./engine'),T=require('./tablebase29'),Q=require('./quotient40');
const integer=(n,a,b)=>{if(!Number.isSafeInteger(n)||n<a||n>b)throw Error('Invalid reduction budget');return n;};
const groups=[0,1,2,3];
// Each block move can restore at most one absent target block, and a
// sphere change requires an additional pass. Alternation fixes ply parity.
function lowerBound(a,b){
 if(a.geometry!==b.geometry)return Infinity;
 const need=[0,1].map(p=>b.blocks[p].filter(x=>!a.blocks[p].includes(x)).length+(a.balls[p]!==b.balls[p]?1:0));
 const parity=a.turn===b.turn?0:1;
 return 2*Math.max(0,need[a.turn]-parity,need[1-a.turn])+parity;
}
function futureRepetition(a,b,count){
 if(!Number.isInteger(count)||count<1||count>3)throw Error('Invalid repetition count');
 // No legal move is a null move; returning to the same full position
 // requires each player to undo at least one move, hence >=4 plies.
 const first=E.key(a)===E.key(b)?4:lowerBound(a,b);
 return first+4*Math.max(0,2-count);
}
function terminal(s,counts){
 const o=E.outcome(s);
 return o?(o.winner===s.turn?'win':'loss'):(counts.get(E.key(s))||0)>=3?'draw':null;
}
function context(s,counts,d,{reduce=true,symmetry=true}={}){
 integer(d,0,12);
 const entries=[];
 for(const [k,n] of counts){
  if(n<=0)continue;
  const b=T.parse(k);
  // Current terminal is evaluated separately, and MUST be distinguished
  // even when a third visit could not occur again within the horizon.
  if(!reduce||(k===E.key(s)&&n>=3)||futureRepetition(s,b,n)<=d)entries.push([b,n]);
 }
 let best=null;
 const gs=symmetry?(s.turn===1?[2,3]:[0,1]):[0];
 for(const g of gs){
  const k=E.key(Q.transform(s,g));
  const history=entries.map(([b,n])=>[E.key(Q.transform(b,g)),n]).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0);
  const id=JSON.stringify([k,d,history]);
  if(best===null||id<best.id)best={id,g,retained:entries.length};
 }
 return best;
}
function prove(input,{depth=4,nodes=10000,reduce=true,symmetry=true}={}){
 integer(depth,0,12);integer(nodes,1,200000);
 if(typeof reduce!=='boolean'||typeof symmetry!=='boolean')throw Error('Invalid reduction options');
 const {s,ks,counts}=T.history(input);
 const opts={reduce,symmetry},memo=new Map();
 let visited=0,calls=0,hits=0,discarded=0,retained=0,full=0,cutoff=false;
 function visit(q,d){
  calls++;
  const ctx=context(q,counts,d,opts);
  full+=counts.size;retained+=ctx.retained;discarded+=counts.size-ctx.retained;
  if(memo.has(ctx.id)){hits++;return {record:memo.get(ctx.id),g:ctx.g};}
  if(visited===nodes){cutoff=true;return {record:null,g:ctx.g};}
  visited++;
  const t=terminal(q,counts);
  let record={key:E.key(Q.transform(q,ctx.g)),context:ctx.id,value:t,children:[]};
  if(t===null&&d>0){
   const moves=E.legal(q);
   // Immediate goal first is ordering, not deletion of universal moves.
   moves.sort((a,b)=>Number(b.kind==='pass'&&E.goal(q.turn,b.to))-Number(a.kind==='pass'&&E.goal(q.turn,a.to)));
   let unknown=false,draw=false;
   for(const m of moves){
    const c=E.fastApply(q,m),k=E.key(c),old=counts.get(k)||0;counts.set(k,old+1);
    let z;try{z=visit(c,d-1);}finally{if(old)counts.set(k,old);else counts.delete(k);}
    if(!z.record?.value){unknown=true;if(cutoff)break;continue;}
    const edge={move:Q.move(m,ctx.g),node:z.record};
    if(z.record.value==='loss'){record.value='win';record.children=[edge];break;}
    draw||=z.record.value==='draw';record.children.push(edge);
   }
   if(record.value===null&&!unknown)record.value=draw?'draw':'loss';
  }
  if(record.value===null)record.children=[];
  // Unknown caused by a global budget cutoff is not cached.
  if(record.value!==null||!cutoff)memo.set(ctx.id,record);
  return {record,g:ctx.g};
 }
 const root=visit(s,depth).record,entries=[],ids=new Map();
 function emit(n){
  if(ids.has(n))return ids.get(n);
  const id=entries.length;ids.set(n,id);entries.push(null);
  entries[id]={key:n.key,context:n.context,value:n.value,children:n.children.map(c=>({move:c.move,id:emit(c.node)}))};
  return id;
 }
 return {version:1,method:'reduced-history-dag',rule:T.LIVE_RULE,state:s,history:ks,depth,budget:nodes,reduce,symmetry,
  visited,calls,hits,discarded,retained,full,cutoff,result:root?.value??'unknown',root:root?.value?emit(root):null,entries};
}
function verify(c){
 if(c?.version!==1||c.method!=='reduced-history-dag'||c.rule!==T.LIVE_RULE||!['win','loss','draw','unknown'].includes(c.result)||!Array.isArray(c.entries)||typeof c.reduce!=='boolean'||typeof c.symmetry!=='boolean')throw Error('Invalid reduction certificate');
 integer(c.depth,0,12);integer(c.budget,1,200000);integer(c.visited,1,c.budget);
 if(c.entries.length>c.visited)throw Error('Invalid certificate size');
 const {s,counts}=T.history(c);
 if(c.result==='unknown'){if(c.root!==null||c.entries.length)throw Error('Unknown has no proof');return false;}
 const seen=new Map(),mid=m=>m.kind+':'+m.from+':'+m.to;
 function check(q,d,id){
  integer(id,0,c.entries.length-1);
  const ctx=context(q,counts,d,c),n=c.entries[id];
  if(!n||n.context!==ctx.id||n.key!==E.key(Q.transform(q,ctx.g))||!['win','loss','draw'].includes(n.value)||!Array.isArray(n.children))throw Error('Invalid reduced context');
  if(seen.has(id)){if(seen.get(id)!==ctx.id)throw Error('Reused proof context');return n.value;}
  seen.set(id,ctx.id);
  const t=terminal(q,counts);
  if(t!==null){if(n.value!==t||n.children.length)throw Error('Wrong terminal');return t;}
  if(!d)throw Error('Unproved frontier');
  const actual=n.children.map(e=>({move:Q.move(e.move,ctx.g),id:e.id}));
  const legal=E.legal(q),ids=new Set(actual.map(e=>mid(e.move)));
  if(n.value==='win'?actual.length!==1:actual.length!==legal.length||ids.size!==legal.length||legal.some(m=>!ids.has(mid(m))))throw Error('Missing legal obligations');
  const vs=actual.map(e=>{
   const child=E.apply(q,e.move),k=E.key(child),old=counts.get(k)||0;counts.set(k,old+1);
   try{return check(child,d-1,e.id);}finally{if(old)counts.set(k,old);else counts.delete(k);}
  });
  const result=vs.includes('loss')?'win':vs.includes('draw')?'draw':'loss';
  if(result!==n.value)throw Error('Wrong minimax proof');
  return result;
 }
 if(check(s,c.depth,c.root)!==c.result||seen.size!==c.entries.length)throw Error('Bad root or unused proof nodes');
 return true;
}
module.exports={lowerBound,futureRepetition,context,prove,verify};
