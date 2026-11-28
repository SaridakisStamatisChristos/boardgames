/* Exact, bounded, fixed-attacker proof search. No heuristic cutoffs. */
(function(root){'use strict';
const Q=typeof module==='object'&&module.exports?require('./engine.js'):root.Quixo;
const moveKey=m=>`${m.from}:${m.to}`;
function analyze(board,turn,attacker,{plies=3,budget=150000}={}){
  Q.legalMoves(board,turn);if(![1,2].includes(attacker)||!Number.isInteger(plies)||plies<0||plies>9||!Number.isSafeInteger(budget)||budget<1)throw Error('Invalid tactical options');
  const memo=new Map();let nodes=0;const STOP=Symbol('budget');
  // distance is exact minimum worst-case time to victory within the horizon, null = disproved.
  function visit(b,p,left){const key=b.join('')+p+':'+left;if(memo.has(key))return memo.get(key);if(nodes>=budget)throw STOP;nodes++;
    const w=Q.winner(b,Q.other(p));if(w)return w===attacker?0:null;if(!left)return null;
    let best=null;const isAttack=p===attacker,seen=new Set();
    for(const m of Q.legalMoves(b,p)){const r=Q.apply(b,p,m),k=r.board.join('');if(seen.has(k))continue;seen.add(k);
      const d=r.winner?(r.winner===attacker?0:null):visit(r.board,r.turn,left-1);
      if(isAttack){if(d!==null)best=best===null?d+1:Math.min(best,d+1);if(best===1)break;}
      else{if(d===null){memo.set(key,null);return null;}best=best===null?d+1:Math.max(best,d+1);}}
    memo.set(key,best);return best;
  }
  const terminal=Q.winner(board,Q.other(turn));if(terminal||plies===0)return {status:terminal===attacker?'proven':'disproven',distance:terminal===attacker?0:null,moves:[],nodes:0};
  const result=[];try{for(const m of Q.legalMoves(board,turn)){const r=Q.apply(board,turn,m);const d=r.winner?(r.winner===attacker?0:null):visit(r.board,r.turn,plies-1);result.push({move:m,distance:d===null?null:d+1});}}
  catch(e){if(e!==STOP)throw e;return {status:'unknown',distance:null,moves:[],nodes};}
  const values=result.filter(x=>x.distance!==null).map(x=>x.distance),attack=turn===attacker;
  const proven=result.length>0&&(attack?values.length>0:values.length===result.length);
  return {status:proven?'proven':'disproven',distance:proven?(attack?Math.min(...values):Math.max(...values)):null,moves:result,nodes};
}
function optimal(result,attack=true){if(result.status==='unknown')return [];if(!attack&&result.status==='disproven')return result.moves.filter(x=>x.distance===null).map(x=>x.move);if(result.status!=='proven')return [];return result.moves.filter(x=>x.distance===result.distance).map(x=>x.move);}
const api={analyze,optimal,moveKey};if(typeof module==='object'&&module.exports)module.exports=api;else root.QuixoTactics=api;
})(globalThis);
