'use strict';
// A packed sparse graph: IDs are exact JS integers; dense arrays are indexed by
// local discovery index, never by the nominal global position rank.
const E=require('./engine'),Q=require('./quotient40'),P=require('./packed40'),T=require('./tablebase29');
function build(roots,{depth=3,limit=50000}={}){
 if(!Number.isSafeInteger(depth)||depth<0||depth>12||!Number.isSafeInteger(limit)||limit<1||limit>200000||!Array.isArray(roots)||!roots.length||roots.length>limit)throw Error('Invalid graph budget');
 const ids=new Float64Array(limit),level=new Uint8Array(limit),remaining=new Uint32Array(limit),rank=new Uint32Array(limit),labels=new Uint8Array(limit);
 const parents=[],index=new Map(),queue=[];let size=0,edges=0,missing=0;
 function add(id,d){if(index.has(id))return index.get(id);if(size===limit)return -1;
 const i=size++;ids[i]=id;level[i]=d;parents[i]=[];index.set(id,i);return i;}
 const original=roots.map(r=>E.state((r.state??r).blocks,(r.state??r).balls,(r.state??r).turn,(r.state??r).geometry));
 for(const s of original)add(P.canonicalId(s),0);
 for(let i=0;i<size;i++){
  const s=P.decode(ids[i]),o=E.outcome(s);
  if(o){labels[i]=o.winner===s.turn?1:2;queue.push(i);continue;}
  const children=new Set(E.legal(s).map(m=>P.canonicalId(E.fastApply(s,m))));
  for(const id of children){
   const j=index.has(id)?index.get(id):level[i]<depth?add(id,level[i]+1):-1;
   edges++;remaining[i]++;if(j<0)missing++;else parents[j].push(i);
  }
 }
 for(let k=0;k<queue.length;k++){
  const i=queue[k];
  for(const j of parents[i]){
   if(labels[j])continue;
   if(labels[i]===2){labels[j]=1;rank[j]=rank[i]+1;queue.push(j);}
   else{rank[j]=Math.max(rank[j],rank[i]+1);if(--remaining[j]===0){labels[j]=2;queue.push(j);}}
  }
 }
 const closed=missing===0,entries=Object.create(null),counts={win:0,loss:0,draw:0,unknown:0};
 for(let i=0;i<size;i++){
  const value=labels[i]===1?'win':labels[i]===2?'loss':closed?'draw':'unknown';counts[value]++;
  if(value!=='unknown')entries[E.key(P.decode(ids[i]))]={value,rank:value==='draw'?null:rank[i]};
 }
 return {version:4,rule:T.BOARD_RULE,depth,limit,closed,states:size,edges,missing,counts,roots:original.map(E.key),entries};
}
module.exports={build};
