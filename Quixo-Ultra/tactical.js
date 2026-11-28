/* Exact, bounded, fixed-attacker proof search using 25-bit masks. */
(function installTactics(root){'use strict';
const B=typeof module==='object'&&module.exports?require('./bitboard.js'):root.QuixoBits;
const moveKey=m=>`${m.from}:${m.to}`;
function analyze(board,turn,attacker,{plies=3,budget=150000}={}){
 const [x,o]=B.pack(board,turn);if(![1,2].includes(attacker)||!Number.isInteger(plies)||plies<0||plies>9||!Number.isSafeInteger(budget)||budget<1)throw Error('Invalid tactical options');
 const memo=Array.from({length:plies+1},()=>[null,new Map(),new Map()]);let nodes=0;const STOP=Symbol('budget');
 function visit(x,o,p,left){const cache=memo[left][p],key=B.key(x,o);if(cache.has(key))return cache.get(key);if(nodes>=budget)throw STOP;nodes++;
 const w=B.win(x,o,3-p);if(w)return w===attacker?0:null;if(!left)return null;
 let best=null;const attack=p===attacker,seen=new Set();for(const m of B.moves(x,o,p)){const [u,v]=B.shift(x,o,p,m),k=B.key(u,v);if(seen.has(k))continue;seen.add(k);const w=B.win(u,v,p),d=w?(w===attacker?0:null):visit(u,v,3-p,left-1);
 if(attack){if(d!==null)best=best===null?d+1:Math.min(best,d+1);if(best===1)break;}else{if(d===null){cache.set(key,null);return null;}best=best===null?d+1:Math.max(best,d+1);}}
 cache.set(key,best);return best;}
 const terminal=B.win(x,o,3-turn);if(terminal||plies===0)return {status:terminal===attacker?'proven':'disproven',distance:terminal===attacker?0:null,moves:[],nodes:0};
 const result=[];try{for(const m of B.moves(x,o,turn)){const [u,v]=B.shift(x,o,turn,m),w=B.win(u,v,turn),d=w?(w===attacker?0:null):visit(u,v,3-turn,plies-1);result.push({move:{from:m.from,to:m.to},distance:d===null?null:d+1});}}catch(e){if(e!==STOP)throw e;return {status:'unknown',distance:null,moves:[],nodes};}
 const values=result.filter(x=>x.distance!==null).map(x=>x.distance),attack=turn===attacker,proven=result.length>0&&(attack?values.length>0:values.length===result.length);
 return {status:proven?'proven':'disproven',distance:proven?(attack?Math.min(...values):Math.max(...values)):null,moves:result,nodes};
}
function optimal(result,attack=true){if(result.status==='unknown')return [];if(!attack&&result.status==='disproven')return result.moves.filter(x=>x.distance===null).map(x=>x.move);if(result.status!=='proven')return [];return result.moves.filter(x=>x.distance===result.distance).map(x=>x.move);}
const api={analyze,optimal,moveKey,workerSource:()=>`(${installTactics.toString()})(globalThis);`};if(typeof module==='object'&&module.exports)module.exports=api;else root.QuixoTactics=api;
})(globalThis);
