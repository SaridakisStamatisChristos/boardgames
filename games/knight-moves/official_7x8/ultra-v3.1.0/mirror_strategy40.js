'use strict';
// A horizon-free second-player non-loss strategy for straight passing ONLY.
// This module proposes a reply; live callers must adjudicate repetition
// and other terminals before executing it. No live outcome schema changes.
const E=require('./engine');
function reflect(x){
 if(!Number.isInteger(x)||x<0||x>=56)throw Error('Invalid square');
 return (7-E.row(x))*7+E.col(x);
}
function invariant(s,first){
 if(first!==0&&first!==1)return false;
 const q=E.state(s.blocks,s.balls,s.turn,s.geometry),p=1-first;
 return q.geometry==='straight'&&q.turn===first&&E.winner(q)===null
  &&E.advance(first,q.balls[first])<=3&&E.advance(p,q.balls[p])<=3
  &&reflect(q.balls[first])===q.balls[p]
  &&q.blocks[first].every(x=>q.blocks[p].includes(reflect(x)));
}
function mirrorMove(m){
 if(!m||!['block','pass'].includes(m.kind))throw Error('Invalid move');
 const q={kind:m.kind,from:reflect(m.from),to:reflect(m.to)};
 if(m.kind==='pass'&&m.path!==undefined){
  if(!Array.isArray(m.path))throw Error('Invalid route');
  q.path=m.path.map(reflect);
 }
 return q;
}
function round(s,m,first=s.turn){
 const q=E.state(s.blocks,s.balls,s.turn,s.geometry);
 if(!invariant(q,first))throw Error('Straight mirror invariant not satisfied');
 const move=E.normalize(q,m),afterFirst=E.apply(q,move);
 if(E.winner(afterFirst)!==null)throw Error('Mirror theorem violation: first scored');
 const reply=E.normalize(afterFirst,mirrorMove(move)),afterReply=E.apply(afterFirst,reply);
 if(!invariant(afterReply,first))throw Error('Mirror theorem violation: not closed');
 return {move,afterFirst,reply,afterReply};
}
module.exports={reflect,invariant,mirrorMove,round};
