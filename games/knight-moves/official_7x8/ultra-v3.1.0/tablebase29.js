'use strict';
// Sparse endgame graph + exact finite history-aware proofs. No unresolved node is a draw.
const E=require('./engine'),fs=require('node:fs');
const {atomicWrite,assertDistinctOutput}=require('./io_guard');
const BOARD_RULE='unlimited play; infinite play is draw; no repetition adjudication';
const LIVE_RULE='goal/no-moves before threefold repetition';
const state=s=>E.state(s.blocks,s.balls,s.turn,s.geometry);
const terminal=s=>{const o=E.outcome(s);return o?o.winner===s.turn?'win':'loss':null;};
const opposite=v=>v==='win'?'loss':v==='loss'?'win':v;
function parse(k){if(typeof k!=='string')throw Error('Invalid position key');let [g,t,b,a,c,...rest]=k.split(':');if(rest.length||!b||!a||!c)throw Error('Invalid position key');let s=E.state([a.split(',').map(Number),c.split(',').map(Number)],b.split(',').map(Number),Number(t),g);if(E.key(s)!==k)throw Error('Noncanonical position key');return s;}
function integer(x,min,max){if(!Number.isSafeInteger(x)||x<min||x>max)throw Error('Invalid tablebase budget');return x;}
function build(roots,{limit=50000,depth=3}={}){
 integer(limit,1,200000);integer(depth,0,12);if(!Array.isArray(roots)||!roots.length||roots.length>limit)throw Error('Invalid roots');
 const map=new Map(),nodes=[],work=[];let closed=true,edges=0,missing=0;
 function add(s,d){let k=E.key(s),id=map.get(k);if(id!==undefined)return id;if(nodes.length===limit)return -1;id=nodes.length;map.set(k,id);nodes.push({k,s,d,parents:[],remaining:0,value:null,rank:null,max:0});return id;}
 const ids=roots.map(r=>add(state(r.state??r),0));
 for(let id=0;id<nodes.length;id++){
  const n=nodes[id],t=terminal(n.s);if(t){n.value=t;n.rank=0;work.push(id);continue;}
  for(const m of E.legal(n.s)){
   const q=E.fastApply(n.s,m),k=E.key(q);let child=map.get(k);
   if(child===undefined)child=n.d<depth?add(q,n.d+1):-1;
   n.remaining++;edges++;
   if(child<0){closed=false;missing++;}else nodes[child].parents.push(id);
  }
 }
 // Breadth cutoff edges can refer to a state added later only if not all shallower nodes
 // were processed first; BFS guarantees all depth-limit nodes were already discovered.
 for(let i=0;i<work.length;i++){
  const n=nodes[work[i]];
  for(const id of n.parents){const p=nodes[id];if(p.value)continue;
   if(n.value==='loss'){p.value='win';p.rank=n.rank+1;work.push(id);}
   else{p.max=Math.max(p.max,n.rank);if(--p.remaining===0){p.value='loss';p.rank=p.max+1;work.push(id);}}
  }
 }
 const entries=Object.create(null),counts={win:0,loss:0,draw:0,unknown:0};
 for(const n of nodes){let v=n.value??(closed?'draw':'unknown');counts[v]++;if(v!=='unknown')entries[n.k]={value:v,rank:n.rank};}
 return {version:1,rule:BOARD_RULE,depth,limit,closed,states:nodes.length,edges,missing,counts,roots:ids.map(i=>nodes[i].k),entries};
}
// Check the complete W/L strategy by a strictly decreasing rank, not circular Bellman labels.
// A draw must have a drawing successor, all successors represented, and no losing successor.
function certify(table){
 if(table?.version!==1||table.rule!==BOARD_RULE||typeof table.closed!=='boolean'||!table.entries||typeof table.entries!=='object'||Array.isArray(table.entries))throw Error('Invalid board table');
 const entries=new Map();for(const [k,e] of Object.entries(table.entries)){
  const s=parse(k);if(!e||!['win','loss','draw'].includes(e.value)|| (e.value==='draw'?(e.rank!==null||!table.closed):!Number.isSafeInteger(e.rank)||e.rank<0))throw Error('Invalid rank or value');entries.set(k,{s,value:e.value,rank:e.rank});
 }
 for(const n of entries.values()){
  const t=terminal(n.s);if(t){if(n.value!==t||n.rank!==0)throw Error('Invalid terminal label');continue;}
  const children=E.legal(n.s).map(m=>entries.get(E.key(E.fastApply(n.s,m))));
  if(table.closed&&children.some(c=>!c))throw Error('False closure');
  if(n.value==='win'&&!children.some(c=>c?.value==='loss'&&c.rank<n.rank))throw Error('Missing decreasing win witness');
  if(n.value==='loss'&&!children.every(c=>c?.value==='win'&&c.rank<n.rank))throw Error('Incomplete loss proof');
  if(n.value==='draw'&&(!children.some(c=>c?.value==='draw')||children.some(c=>!c||c.value==='loss')))throw Error('Invalid draw strategy');
 }
 if(table.closed&&(!Array.isArray(table.roots)||!table.roots.length||table.roots.some(k=>!entries.has(k))))throw Error('Missing closed root');
 return entries;
}
function history(input){
 const s=state(input.state),ks=input.history??[E.key(s)];if(!Array.isArray(ks)||!ks.length||ks.length>10001||ks.at(-1)!==E.key(s))throw Error('History must end at query position');
 const counts=new Map();let previous=null;
 for(const k of ks){const q=parse(k);if(previous){const pk=E.key(previous);if(terminal(previous)||(counts.get(pk)||0)>=3||!E.legal(previous).some(m=>E.key(E.fastApply(previous,m))===k))throw Error('Invalid history transition');}counts.set(k,(counts.get(k)||0)+1);previous=q;}
 return {s,ks:ks.slice(),counts};
}
function liveTerminal(s,counts){return terminal(s)??((counts.get(E.key(s))||0)>=3?'draw':null);}
// The validated base history is constant within one proof. Only the multiset of
// additional path visits is needed in the memo/verification identity (at most depth keys).
function context(s,path,d){return JSON.stringify([E.key(s),d,path.slice().sort()]);}
function prove(input,{depth=4,nodes=10000,table=null}={}){
 integer(depth,0,12);integer(nodes,1,200000);const {s,ks,counts}=history(input);const hints=table?certify(table):null;
 let visited=0,cutoff=false;const memo=new Map(),path=[];
 function visit(q,d){
  const ctx=context(q,path,d);if(memo.has(ctx))return memo.get(ctx);
  if(visited===nodes){cutoff=true;return null;}visited++;
  const t=liveTerminal(q,counts);if(t){const r={key:E.key(q),value:t,children:[]};memo.set(ctx,r);return r;}
  if(!d)return null;
  let moves=E.legal(q).map(m=>({m,q:E.fastApply(q,m)}));
  const priority=x=>{const w=E.winner(x.q),h=hints?.get(E.key(x.q));return w!==null&&w!==x.q.turn?1000000:h?.value==='loss'?10000-h.rank:h?.value==='win'?-10000+h.rank:0;};
  for(const x of moves)x.priority=priority(x);moves.sort((a,b)=>b.priority-a.priority);let children=[],unknown=false,draw=false;
  for(const x of moves){let k=E.key(x.q),old=counts.get(k)||0;counts.set(k,old+1);path.push(k);let child;
   try{child=visit(x.q,d-1);}finally{path.pop();if(old)counts.set(k,old);else counts.delete(k);}
   if(!child){unknown=true;continue;}const e={move:x.m,node:child};
   if(child.value==='loss'){const r={key:E.key(q),value:'win',children:[e]};memo.set(ctx,r);return r;}
   draw||=child.value==='draw';children.push(e);
  }
  if(unknown)return null;const r={key:E.key(q),value:draw?'draw':'loss',children};memo.set(ctx,r);return r;
 }
 const root=visit(s,depth),entries=[],ids=new Map();
 function exportNode(n){if(ids.has(n))return ids.get(n);let id=entries.length;ids.set(n,id);entries.push(null);entries[id]={key:n.key,value:n.value,children:n.children.map(c=>({move:c.move,id:exportNode(c.node)}))};return id;}
 return {version:1,rule:LIVE_RULE,state:s,history:ks,depth,budget:nodes,visited,cutoff,result:root?.value??'unknown',root:root?exportNode(root):null,entries};
}
function verifyProof(c){
 if(c?.version!==1||c.rule!==LIVE_RULE||!['win','loss','draw','unknown'].includes(c.result)||!Array.isArray(c.entries))throw Error('Invalid live proof');
 integer(c.depth,0,12);integer(c.budget,1,200000);integer(c.visited,1,c.budget);if(c.entries.length>c.visited)throw Error('Invalid proof size');
 const {s,counts}=history(c);if(c.result==='unknown'){if(c.root!==null||c.entries.length)throw Error('Unknown cannot contain proof');return false;}
 const seen=new Map(),path=[];const moveId=m=>`${m.kind}:${m.from}:${m.to}`;
 function check(q,d,id){
  integer(id,0,c.entries.length-1);const n=c.entries[id],ctx=context(q,path,d);
  if(!n||n.key!==E.key(q)||!['win','loss','draw'].includes(n.value)||!Array.isArray(n.children))throw Error('Invalid proof node');
  if(seen.has(id)){if(seen.get(id)!==ctx)throw Error('Proof context mismatch');return n.value;}
  seen.set(id,ctx);const t=liveTerminal(q,counts);
  if(t){if(n.value!==t||n.children.length)throw Error('Wrong terminal proof');return t;}
  if(!d)throw Error('Unproved frontier');const legal=E.legal(q),ids=new Set(n.children.map(e=>moveId(e.move)));
  if(n.value==='win'?n.children.length!==1:n.children.length!==legal.length||ids.size!==legal.length||legal.some(m=>!ids.has(moveId(m))))throw Error('Incomplete proof moves');
  const vs=n.children.map(e=>{let child=E.apply(q,e.move),k=E.key(child),old=counts.get(k)||0;counts.set(k,old+1);path.push(k);try{return check(child,d-1,e.id);}finally{path.pop();if(old)counts.set(k,old);else counts.delete(k);}});
  const v=vs.includes('loss')?'win':vs.includes('draw')?'draw':'loss';if(v!==n.value)throw Error('Wrong proof minimax');return v;
 }
 if(check(s,c.depth,c.root)!==c.result||seen.size!==c.entries.length)throw Error('Invalid proof root or unused entries');return true;
}
// The certified map is private: verify once, then do constant-time position lookup.
// Move selection requires only the (bounded) legal move list of the requested position.
function openTable(table){
 const map=certify(table);
 function lookup(s){const n=map.get(E.key(s));return {rule:BOARD_RULE,value:n?.value??'unknown',rank:n?.rank??null,move:n?E.legal(s).find(m=>{const c=map.get(E.key(E.fastApply(s,m)));return n.value==='draw'?c?.value==='draw':c?.value===opposite(n.value)&&c.rank<n.rank;})??null:null};}
 function live(input){
  const {s,counts}=history(input),t=liveTerminal(s,counts);
  if(t)return {rule:LIVE_RULE,value:t,source:'terminal',move:null};
  const r=lookup(s);if(r.value==='unknown')return {rule:LIVE_RULE,value:'unknown',source:'outside certified domain',move:null};
  // In a board draw, each player can independently avoid loss. An earlier draw cannot invalidate that guarantee.
  // For W/L, the winner follows the decreasing-rank strategy. Every visited state has lower rank,
  // hence is visited at most once in the future. Only previously twice-visited lower-rank states
  // in the proof table could trigger premature repetition. We conservatively reject all such contexts.
  if(r.value!=='draw')for(const [k,count] of counts){const h=map.get(k);if(count>=2&&h&&h.rank!==null&&h.rank<r.rank)return {rule:LIVE_RULE,value:'unknown',source:'repetition risk; run history proof',move:null};}
  return {rule:LIVE_RULE,value:r.value,source:'certified rank strategy',move:r.move};
 }
 return Object.freeze({probe:input=>lookup(state(input.state??input)),live});
}
function probe(input,table){return openTable(table).probe(input);}
module.exports={build,certify,prove,verifyProof,probe,openTable,parse,history,BOARD_RULE,LIVE_RULE};
if(require.main===module){try{const [cmd,input,output,depth='3',budget='50000',tableFile]=process.argv.slice(2),read=p=>JSON.parse(fs.readFileSync(p,'utf8'));let result;
 if(cmd==='build'){result=build(read(input),{depth:Number(depth),limit:Number(budget)});certify(result);}
 else if(cmd==='prove'){result=prove(read(input),{depth:Number(depth),nodes:Number(budget),table:tableFile?read(tableFile):null});verifyProof(result);}
 else if(cmd==='verify'){const t=read(input);console.log(JSON.stringify(t.rule===BOARD_RULE?{certified:certify(t).size}:{verified:verifyProof(t)}));process.exit(0);}
 else if(cmd==='probe'||cmd==='live'){const index=openTable(read(output));console.log(JSON.stringify(cmd==='live'?index.live(read(input)):index.probe(read(input)),null,2));process.exit(0);}
 else throw Error('Usage: tablebase29.js build|prove INPUT OUTPUT [DEPTH] [BUDGET] [TABLE]; verify FILE; probe|live QUERY TABLE');
 atomicWrite(assertDistinctOutput(output,input,tableFile),JSON.stringify(result));console.log(JSON.stringify(cmd==='build'?{states:result.states,counts:result.counts,closed:result.closed}:{result:result.result,visited:result.visited,proofNodes:result.entries.length}));
 }catch(e){console.error(e.message);process.exitCode=1;}}
