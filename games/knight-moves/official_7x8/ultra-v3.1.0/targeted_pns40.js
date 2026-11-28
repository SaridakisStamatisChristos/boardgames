'use strict';
// Depth-first one-sided strategy search. Failure to find a proof is UNKNOWN.
const E=require('./engine'),T=require('./tablebase29'),B=require('./terminal_bounds40');
const integer=(n,a,b)=>{if(!Number.isSafeInteger(n)||n<a||n>b)throw Error('Invalid targeted search budget');return n;};
const check=(x,msg)=>{if(!x)throw Error(msg);};
const mid=m=>m.kind+':'+m.from+':'+m.to;
const goals=[['win',true],['nonloss',false],['nonloss',true],['win',false]];
function bounds(certs){
 let lo=-1,hi=1;
 for(const {goal,truth} of certs){
  if(goal==='win'){if(truth)lo=1;else hi=Math.min(hi,0);}
  else if(goal==='nonloss'){if(truth)lo=Math.max(lo,0);else hi=-1;}
  else throw Error('Bad threshold');
 }
 check(lo<=hi,'Contradictory thresholds');return [lo,hi];
}
const resultOf=([lo,hi])=>lo===hi?['loss','draw','win'][lo+1]:'unknown';
function terminal(s,counts){
 const o=E.outcome(s);
 if(o)return o.winner;
 return (counts.get(E.key(s))||0)>=3?'draw':null;
}
// Relax all occupancy, connectivity and carrier restrictions. A goal needs
// a block on the goal row and then a pass. At most two rows per knight move.
function winnerLower(s,p){
 if(E.winner(s)===p)return 0;
 const own=1+Math.min(...s.blocks[p].map(x=>Math.ceil((7-E.advance(p,x))/2)));
 return 2*own-(p===s.turn?1:0);
}
function priority(s,p){
 function score(t){
  const front=Math.max(...s.blocks[t].map(x=>E.advance(t,x)));
  const reachable=Math.max(E.advance(t,s.balls[t]),...E.routes(s,t).map(a=>E.advance(t,a.at(-1))));
  const sum=s.blocks[t].reduce((n,x)=>n+E.advance(t,x),0);
  return 20*front+32*reachable+3*sum+(reachable===7?250:0);
 }
 return score(p)-score(1-p);
}
function prove(input,{depth=8,nodes=60000,mode='guided'}={}){
 integer(depth,0,12);integer(nodes,1,200000);
 check(['natural','guided','balanced'].includes(mode),'Invalid targeted mode');
 const {s,ks,counts}=T.history(input);
 let visited=0,expanded=0,pruned=0,horizonLeaves=0,heuristicCalls=0,terminalLeaves=0,deepest=0;
 const attempts=[],certificates=[];
 function visit(q,d,cap,owner,allowDraw){
  if(visited>=cap)return null;
  visited++;deepest=Math.max(deepest,depth-d);
  const t=terminal(q,counts),truth=q.turn===owner;
  const goal=truth?(allowDraw?'nonloss':'win'):(allowDraw?'win':'nonloss');
  if(t!==null){
   terminalLeaves++;
   return t===owner||allowDraw&&t==='draw'?{key:E.key(q),goal,truth,children:[]}:null;
  }
  if(d===0){horizonLeaves++;return null;}
  if(winnerLower(q,owner)>d&&(!allowDraw||B.repetitionLower(q,counts)>d)){pruned++;return null;}
  const legal=E.legal(q);
  check(legal.length>0,'Missing legal moves');
  const children=legal.map(m=>({move:m,state:E.fastApply(q,m)}));
  if(mode!=='natural'){
   for(const c of children){c.score=priority(c.state,owner);heuristicCalls++;}
   children.sort((a,b)=>truth?b.score-a.score:a.score-b.score);
  }
  expanded++;
  const proof={key:E.key(q),goal,truth,children:[]};
  for(let i=0;i<children.length;i++){
   if(visited>=cap)return null;
   const c=children[i],k=E.key(c.state),old=counts.get(k)||0;
   // At existential nodes, balanced mode distributes remaining capacity
   // across candidates rather than exhausting it on the first failure.
   const childCap=mode==='balanced'&&truth?visited+Math.max(1,Math.floor((cap-visited)/(children.length-i))):cap;
   counts.set(k,old+1);
   let child;try{child=visit(c.state,d-1,childCap,owner,allowDraw);}
   finally{if(old)counts.set(k,old);else counts.delete(k);}
   if(truth){if(child){proof.children=[{move:c.move,child}];return proof;}}
   else{if(!child)return null;proof.children.push({move:c.move,child});}
  }
  return truth?null:proof;
 }
 function serialize(tree){
  const entries=[];
  function emit(n){
   const id=entries.length;entries.push(null);
   entries[id]={key:n.key,goal:n.goal,truth:n.truth,children:n.children.map(e=>({move:e.move,id:emit(e.child)}))};
   return id;
  }
  return {goal:tree.goal,truth:tree.truth,root:emit(tree),entries};
 }
 const t=terminal(s,counts);
 if(t!==null){
  visited=1;terminalLeaves=1;
  const v=t==='draw'?'draw':t===s.turn?'win':'loss';
  const gs=v==='win'?[goals[0]]:v==='loss'?[goals[1]]:[goals[2],goals[3]];
  for(const [goal,truth] of gs)certificates.push(serialize({key:E.key(s),goal,truth,children:[]}));
 }else for(let i=0;i<goals.length&&visited<nodes;i++){
  const [goal,truth]=goals[i],owner=truth?s.turn:1-s.turn,allowDraw=goal==='nonloss'&&truth||goal==='win'&&!truth;
  const before=visited,cap=visited+Math.max(1,Math.floor((nodes-visited)/(goals.length-i)));
  const tree=visit(s,depth,cap,owner,allowDraw);
  attempts.push({goal,truth,allocated:cap-before,visited:visited-before,proved:!!tree});
  if(tree)certificates.push(serialize(tree));
  if(resultOf(bounds(certificates))!=='unknown')break;
 }
 const interval=bounds(certificates);
 return {version:1,method:'targeted-threshold-tree',rule:T.LIVE_RULE,state:s,history:ks,depth,budget:nodes,mode,
  visited,expanded,pruned,horizonLeaves,heuristicCalls,terminalLeaves,deepest,attempts,bounds:interval,result:resultOf(interval),certificates};
}
function verify(c){
 check(c?.version===1&&c.method==='targeted-threshold-tree'&&c.rule===T.LIVE_RULE&&Array.isArray(c.certificates),'Invalid targeted proof');
 integer(c.depth,0,12);integer(c.budget,1,200000);integer(c.visited,1,c.budget);
 const {s,counts}=T.history(c),seenGoals=new Set();
 for(const cert of c.certificates){
  check(goals.some(([g,t])=>g===cert.goal&&t===cert.truth)&&!seenGoals.has(cert.goal)&&Array.isArray(cert.entries)&&cert.entries.length<=c.visited,'Invalid threshold');
  seenGoals.add(cert.goal);
  const seen=new Set();
  function visit(q,d,id,g,t){
   integer(id,0,cert.entries.length-1);check(!seen.has(id),'Duplicate proof node');seen.add(id);
   const n=cert.entries[id];check(n&&n.key===E.key(q)&&n.goal===g&&n.truth===t&&Array.isArray(n.children),'Invalid threshold node');
   const v=terminal(q,counts);
   if(v!==null){
    const value=g==='win'?v===q.turn:v===q.turn||v==='draw';
    check(value===t&&!n.children.length,'Wrong terminal threshold');return;
   }
   check(d>0,'Unproved frontier');
   const legal=E.legal(q),ids=new Set(n.children.map(e=>mid(e.move)));
   check(t?n.children.length===1:n.children.length===legal.length&&ids.size===legal.length&&legal.every(m=>ids.has(mid(m))),'Missing universal obligation');
   for(const e of n.children){
    const z=E.apply(q,e.move),k=E.key(z),old=counts.get(k)||0;
    counts.set(k,old+1);
    try{visit(z,d-1,e.id,g==='win'?'nonloss':'win',!t);}
    finally{if(old)counts.set(k,old);else counts.delete(k);}
   }
  }
  visit(s,c.depth,cert.root,cert.goal,cert.truth);check(seen.size===cert.entries.length,'Unused proof nodes');
 }
 const interval=bounds(c.certificates);check(JSON.stringify(c.bounds)===JSON.stringify(interval)&&c.result===resultOf(interval),'Incorrect bounds');
 return c.certificates.length>0;
}
module.exports={prove,verify,winnerLower,bounds};
