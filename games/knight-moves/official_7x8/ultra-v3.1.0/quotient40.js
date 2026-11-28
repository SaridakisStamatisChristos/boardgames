'use strict';
// v4 research milestone: exact board symmetry quotient, not a full-game solution.
const E=require('./engine'), T=require('./tablebase29');
const GROUP=[0,1,2,3];
function square(x,g){
 if(!Number.isInteger(g)||g<0||g>3||!Number.isInteger(x)||x<0||x>=56)throw Error('Invalid symmetry or square');
 return E.sq(g&1?6-E.col(x):E.col(x),g&2?7-E.row(x):E.row(x));
}
// Vertical reflection requires swapping players and side to move.
function transform(s,g){
 s=E.state(s.blocks,s.balls,s.turn,s.geometry);
 const b=s.blocks.map(a=>a.map(x=>square(x,g))), balls=s.balls.map(x=>square(x,g));
 if(g&2){b.reverse();balls.reverse();}
 return E.state(b,balls,s.turn^(g>>1),s.geometry);
}
function move(m,g){return {...m,from:square(m.from,g),to:square(m.to,g),...(m.path?{path:m.path.map(x=>square(x,g))}:{})};}
function canonical(s){
 // Fix side to move to white, then choose lexicographically smallest horizontal reflection.
 const g=s.turn===1?2:0,a=transform(s,g),b=transform(s,g^1),ka=E.key(a),kb=E.key(b);
 return ka<=kb?{s:a,k:ka,g}:{s:b,k:kb,g:g^1};
}
function orbit(s){return [...new Set(GROUP.map(g=>E.key(transform(s,g))))];}
function budget(x,min,max){if(!Number.isSafeInteger(x)||x<min||x>max)throw Error('Invalid quotient budget');return x;}
function build(roots,{depth=3,limit=50000}={}){
 budget(depth,0,12);budget(limit,1,200000);
 if(!Array.isArray(roots)||!roots.length||roots.length>limit)throw Error('Invalid roots');
 const states=[],index=new Map(),queue=[];let edges=0,missing=0;
 function add(c,d){if(index.has(c.k))return index.get(c.k);if(states.length>=limit)return -1;
 const i=states.length;index.set(c.k,i);states.push({s:c.s,k:c.k,d,parents:[],remaining:0,rank:null,value:null,max:0});return i;}
 const original=roots.map(r=>E.state((r.state??r).blocks,(r.state??r).balls,(r.state??r).turn,(r.state??r).geometry));
 for(const s of original)add(canonical(s),0);
 for(let i=0;i<states.length;i++){
  const n=states[i],o=E.outcome(n.s);
  if(o){n.value=o.winner===n.s.turn?'win':'loss';n.rank=0;queue.push(i);continue;}
  // Distinct successor orbits suffice for universal and existential obligations.
  const children=new Map();
  for(const m of E.legal(n.s)){const c=canonical(E.fastApply(n.s,m));children.set(c.k,c);}
  for(const c of children.values()){
   const j=index.has(c.k)?index.get(c.k):n.d<depth?add(c,n.d+1):-1;
   edges++;n.remaining++;
   if(j<0)missing++;else states[j].parents.push(i);
  }
 }
 for(let i=0;i<queue.length;i++){
  const n=states[queue[i]];
  for(const j of n.parents){const p=states[j];if(p.value)continue;
   if(n.value==='loss'){p.value='win';p.rank=n.rank+1;queue.push(j);}
   else{p.max=Math.max(p.max,n.rank);if(--p.remaining===0){p.value='loss';p.rank=p.max+1;queue.push(j);}}
  }
 }
 const closed=missing===0,entries=Object.create(null),counts={win:0,loss:0,draw:0,unknown:0};
 for(const n of states){const value=n.value??(closed?'draw':'unknown');counts[value]++;if(value!=='unknown')entries[n.k]={value,rank:n.rank};}
 return {version:4,rule:T.BOARD_RULE,depth,limit,closed,states:states.length,edges,missing,counts,roots:original.map(E.key),entries};
}
// Export ordinary certificates so the existing JS and independent Python verifiers
// need not trust canonicalization or quotient-graph construction.
function expand(q){
 if(q?.version!==4||q.rule!==T.BOARD_RULE||typeof q.closed!=='boolean'||!q.entries||Array.isArray(q.entries)||typeof q.entries!=='object'||!Array.isArray(q.roots)||!q.roots.length)throw Error('Invalid quotient');
 const entries=Object.create(null);
 for(const [k,e] of Object.entries(q.entries)){
  const s=T.parse(k);if(canonical(s).k!==k)throw Error('Noncanonical orbit representative');
  for(const a of orbit(s))entries[a]={...e};
 }
 for(const k of q.roots)T.parse(k);
 const t={version:1,rule:T.BOARD_RULE,closed:q.closed,roots:q.roots.slice(),entries};
 T.certify(t);return t;
}
// Transform the entire validated history with ONE group element, never separately.
// Convert the resulting proof back to the original orientation for ordinary replay.
function prove(input,options={}){
 const h=T.history(input),{s,g}=canonical(h.s);
 const p=T.prove({state:s,history:h.ks.map(k=>E.key(transform(T.parse(k),g)))},options);
 const out={...p,state:h.s,history:h.ks,entries:p.entries.map(n=>({...n,key:E.key(transform(T.parse(n.key),g)),children:n.children.map(c=>({...c,move:move(c.move,g)}))}))};
 T.verifyProof(out);return out;
}
module.exports={square,transform,move,canonical,orbit,build,expand,prove};
