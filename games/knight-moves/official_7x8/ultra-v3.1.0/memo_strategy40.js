'use strict';
// Depth-first exact-context strategy search with completed-obligation reuse.
// A failed bounded obligation is NOT a game loss and a cutoff is NOT a failure.
const E=require('./engine'),T=require('./tablebase29'),D=require('./dag_pns40'),B=require('./terminal_bounds40'),X=require('./targeted_pns40');
const FAIL=Symbol('exhausted'),CUT=Symbol('budget');
const integer=(n,a,b)=>{if(!Number.isSafeInteger(n)||n<a||n>b)throw Error('Invalid strategy budget');return n;};
const goals=[['win',true],['nonloss',false],['nonloss',true],['win',false]];
const resultOf=([lo,hi])=>lo===hi?['loss','draw','win'][lo+1]:'unknown';
function terminal(s,counts){
 const o=E.outcome(s);
 return o?o.winner:(counts.get(E.key(s))||0)>=3?'draw':null;
}
function priority(s,p){
 function score(t){
  const front=Math.max(...s.blocks[t].map(x=>E.advance(t,x)));
  const reachable=Math.max(E.advance(t,s.balls[t]),...E.routes(s,t).map(a=>E.advance(t,a.at(-1))));
  return 20*front+32*reachable+3*s.blocks[t].reduce((n,x)=>n+E.advance(t,x),0)+(reachable===7?250:0);
 }
 return score(p)-score(1-p);
}
function prove(input,{depth=8,nodes=60000,memo=true,order='progress'}={}){
 integer(depth,0,12);integer(nodes,1,200000);
 if(typeof memo!=='boolean'||!['natural','progress'].includes(order))throw Error('Invalid strategy options');
 const {s,ks,counts}=T.history(input);
 const root=D.normalize(s,counts,depth),cache=new Map();
 let visited=0,expanded=0,pruned=0,terminalLeaves=0,deepest=0,failedHits=0,provedHits=0,cutoffs=0,heuristicCalls=0;
 const certificates=[],attempts=[];
 function visit(q,g,t,cap){
  if(visited===cap){cutoffs++;return CUT;}
  visited++;deepest=Math.max(deepest,depth-q.d);
  const k=JSON.stringify([q.id,g,t]);
  if(memo&&cache.has(k)){
   const v=cache.get(k);
   if(v===FAIL)failedHits++;else provedHits++;
   return v;
  }
  const save=v=>{if(memo&&v!==CUT)cache.set(k,v);return v;};
  const owner=t?q.s.turn:1-q.s.turn,allowDraw=g==='nonloss'?t:!t;
  const v=terminal(q.s,q.counts);
  const record={context:q.id,goal:g,truth:t,children:[]};
  if(v!==null){terminalLeaves++;return save(v===owner||allowDraw&&v==='draw'?record:FAIL);}
  if(q.d===0)return save(FAIL);
  if(X.winnerLower(q.s,owner)>q.d&&(!allowDraw||B.repetitionLower(q.s,q.counts)>q.d)){
   pruned++;return save(FAIL);
  }
  const children=E.legal(q.s).map(move=>({move,state:E.fastApply(q.s,move)}));
  if(!children.length)throw Error('Nonterminal without legal move');
  if(order==='progress'){
   for(const c of children){c.score=priority(c.state,owner);heuristicCalls++;}
   children.sort((a,b)=>t?b.score-a.score:a.score-b.score);
  }
  expanded++;
  let interrupted=false;
  for(const c of children){
   if(visited===cap){cutoffs++;return CUT;}
   const h=new Map(q.counts),key=E.key(c.state);h.set(key,(h.get(key)||0)+1);
   const child=visit(D.normalize(c.state,h,q.d-1),g==='win'?'nonloss':'win',!t,cap);
   if(t){
    if(child===CUT){interrupted=true;continue;}
    if(child!==FAIL){record.children=[{move:c.move,node:child}];return save(record);}
   }else{
    if(child===FAIL)return save(FAIL);
    if(child===CUT)return CUT;
    record.children.push({move:c.move,node:child});
   }
  }
  return save(t?(interrupted?CUT:FAIL):record);
 }
 function serialize(n){
  const ids=new Map(),entries=[];
  function emit(z){
   if(ids.has(z))return ids.get(z);
   const id=entries.length;ids.set(z,id);entries.push(null);
   entries[id]={context:z.context,goal:z.goal,truth:z.truth,children:z.children.map(e=>({move:e.move,id:emit(e.node)}))};
   return id;
  }
  return {goal:n.goal,truth:n.truth,root:emit(n),entries};
 }
 // Root terminal can prove both drawing thresholds at a single allocation.
 const v=terminal(root.s,root.counts);
 if(v!==null){
  visited=1;terminalLeaves=1;
  const gs=v==='draw'?[goals[2],goals[3]]:v===root.s.turn?[goals[0]]:[goals[1]];
  for(const [goal,truth] of gs)certificates.push(serialize({context:root.id,goal,truth,children:[]}));
 }else for(let i=0;i<goals.length&&visited<nodes;i++){
  const [goal,truth]=goals[i],before=visited,cap=visited+Math.max(1,Math.floor((nodes-visited)/(goals.length-i)));
  const value=visit(root,goal,truth,cap);
  const proved=value!==FAIL&&value!==CUT;
  attempts.push({goal,truth,visited:visited-before,completed:value!==CUT,proved});
  if(proved)certificates.push(serialize(value));
  if(resultOf(X.bounds(certificates))!=='unknown')break;
 }
 const bounds=X.bounds(certificates);
 // Reuse the already audited exact-context threshold certificate format.
 return {version:1,method:'dual-threshold-dag-pns',algorithm:'memoized-targeted-strategy',rule:T.LIVE_RULE,state:s,history:ks,depth,budget:nodes,order,memo,visited,expanded,pruned,terminalLeaves,deepest,failedHits,provedHits,cutoffs,heuristicCalls,cacheEntries:cache.size,attempts,bounds,result:resultOf(bounds),certificates};
}
module.exports={prove,verify:D.verify};
