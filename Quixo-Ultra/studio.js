/* Independent analysis service. All root actions ranked at a common completed depth. */
(function installStudio(root){'use strict';
const node=typeof module==='object'&&module.exports,Q=node?require('./engine.js'):root.Quixo,B=node?require('./bitboard.js'):root.QuixoBits,T=node?require('./tactical.js'):root.QuixoTactics;
const M=1000000, INF=2000000;
function position(board,turn){B.pack(board,turn);return {board:board.slice(),turn};}
function encode(board,turn){position(board,turn);return `QX1:${turn}:${board.join('')}`;}
function decode(raw){if(typeof raw!=='string'||raw.length>4096)throw Error('Invalid position text');const m=/^QX1:([12]):([012]{25})$/.exec(raw.trim());if(!m)throw Error('Expected QX1:turn:25 digits (0 blank, 1 X, 2 O)');return position([...m[2]].map(Number),Number(m[1]));}
function terminal(board,turn){return Q.winner(board,3-turn);}
function rank(board,turn,{depth=3,budget=120000}={}){
 const [x,o]=B.pack(board,turn);if(!Number.isInteger(depth)||depth<1||depth>5||!Number.isSafeInteger(budget)||budget<1||budget>2000000)throw Error('Invalid analysis options');
 const winner=B.win(x,o,3-turn);if(winner)return {status:'terminal',winner,depth:0,nodes:0,moves:[]};
 let nodes=0;const STOP=Symbol('budget'), rootMoves=[...B.moves(x,o,turn)];
 const action=m=>({from:m.from,to:m.to});
 function child(x,o,p,m){const [u,v]=B.shift(x,o,p,m),w=B.win(u,v,p);return {m,x:u,o:v,w,order:w?(w===p?M:-M):B.evaluateMasks(u,v,p)};}
 function visit(x,o,p,d,a,b,ply){if(nodes>=budget)throw STOP;nodes++;if(!d)return {score:B.evaluateMasks(x,o,p),pv:[]};let best=-INF,pv=[];const seen=new Set(),children=[];
 for(const m of B.moves(x,o,p)){const c=child(x,o,p,m),k=B.key(c.x,c.o);if(seen.has(k))continue;seen.add(k);children.push(c);}children.sort((u,v)=>v.order-u.order);
 for(const c of children){const r=c.w?{score:c.w===p?M-ply:-M+ply,pv:[]}:visit(c.x,c.o,3-p,d-1,-b,-a,ply+1);const score=c.w?r.score:-r.score;if(score>best){best=score;pv=[action(c.m),...r.pv];}a=Math.max(a,score);if(a>=b)break;}return {score:best===-INF?0:best,pv};}
 let completed=0, moves=[];if(!rootMoves.length)return {status:'no-moves',depth:0,nodes,moves};
 for(let d=1;d<=depth;d++){try{const next=[],cache=new Map();for(const m of rootMoves){const c=child(x,o,turn,m),k=B.key(c.x,c.o);let r=cache.get(k);if(!r){if(c.w)r={score:c.w===turn?M:-M,pv:[]};else {const v=visit(c.x,c.o,3-turn,d-1,-INF,INF,1);r={score:-v.score,pv:v.pv};}cache.set(k,r);}next.push({move:action(m),score:r.score===0?0:r.score,pv:[action(m),...r.pv]});}next.sort((a,b)=>b.score-a.score||a.move.from-b.move.from||a.move.to-b.move.to);moves=next;completed=d;}catch(e){if(e!==STOP)throw e;break;}}
 return {status:completed===depth?'complete':completed?'partial':'unknown',depth:completed,nodes,moves};
}
function verify(board,turn,{plies=3,budget=150000}={}){
 position(board,turn);if(![1,3,5,7,9].includes(plies)||!Number.isSafeInteger(budget)||budget<1||budget>2000000)throw Error('Invalid puzzle options');
 if(terminal(board,turn))return {status:'terminal',nodes:0};const r=T.analyze(board,turn,turn,{plies,budget});if(r.status==='unknown')return {status:'unknown',nodes:r.nodes};
 const wins=r.moves.filter(m=>m.distance!==null);if(!wins.length)return {status:'no-win',nodes:r.nodes};if(r.distance!==plies)return {status:'shorter',distance:r.distance,count:wins.length,nodes:r.nodes};if(wins.length!==1)return {status:'multiple',distance:r.distance,count:wins.length,nodes:r.nodes};
 return {status:'verified',distance:r.distance,count:1,move:wins[0].move,nodes:r.nodes,puzzle:{format:'quixo-custom-v1',position:encode(board,turn),plies,solution:wins[0].move,reachability:'unverified'}};
}
function importPuzzle(raw){if(typeof raw!=='string'||raw.length>4096)throw Error('Invalid puzzle text');const p=JSON.parse(raw);if(!p||p.format!=='quixo-custom-v1'||![1,3,5,7,9].includes(p.plies))throw Error('Invalid custom puzzle');return {...decode(p.position),plies:p.plies};}
const api={position,encode,decode,terminal,rank,verify,importPuzzle,workerSource:()=>Q.workerSource()+'\n'+B.workerSource()+'\n'+T.workerSource()+`\n(${installStudio.toString()})(globalThis);`};if(node)module.exports=api;else root.QuixoStudio=api;
})(globalThis);
