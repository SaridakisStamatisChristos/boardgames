/* Quixo Ultra — independent two-player rules engine. */
(function installQuixo(root){'use strict';
const N=5, EMPTY=0,X=1,O=2, other=p=>3-p;
const LINES=[];for(let i=0;i<N;i++){LINES.push(Array.from({length:N},(_,j)=>i*N+j));LINES.push(Array.from({length:N},(_,j)=>j*N+i));}LINES.push([0,6,12,18,24],[4,8,12,16,20]);
const perimeter=i=>Number.isInteger(i)&&i>=0&&i<25&&(i<5||i>=20||i%5===0||i%5===4);
const PATHS=Array.from({length:25},(_,i)=>{if(!perimeter(i))return [];let r=Math.floor(i/5),c=i%5;return [r*5,r*5+4,c,20+c].filter(j=>j!==i).map(to=>{let step= Math.floor(to/5)===r?Math.sign(to-i):5*Math.sign(to-i);let path=[i];while(path.at(-1)!==to)path.push(path.at(-1)+step);return {from:i,to,path};});});
function valid(b,p){if(!Array.isArray(b)||b.length!==25||Array.from(b).some(v=>v!==0&&v!==1&&v!==2)||!(p===1||p===2))throw Error('Invalid board or player');}
function winner(b,mover){let a=false,z=false;for(const l of LINES){if(l.every(i=>b[i]===mover))a=true;if(l.every(i=>b[i]===other(mover)))z=true;}return z?other(mover):a?mover:0;}
function legalMoves(b,p){valid(b,p);if(winner(b,p))return [];return moves(b,p).map(({from,to})=>({from,to}));}
function moves(b,p){let out=[];for(let i=0;i<25;i++)if(b[i]!==other(p))out.push(...PATHS[i]);return out;}
function shift(b,p,m){let v=b.slice(),a=m.path;for(let i=0;i<a.length-1;i++)v[a[i]]=b[a[i+1]];v[m.to]=p;return v;}
function apply(b,p,m){valid(b,p);if(winner(b,p))throw Error('Game already ended');if(!m||!perimeter(m.from)||b[m.from]===other(p))throw Error('Illegal selection');let path=PATHS[m.from].find(x=>x.to===m.to);if(!path)throw Error('Illegal insertion');let board=shift(b,p,path);return {board,winner:winner(board,p),turn:other(p),path:path.path.slice()};}
function winningLines(b,p){return LINES.filter(l=>l.every(i=>b[i]===p)).map(l=>l.slice());}
function evaluate(b,p){const w=[0,2,12,70,420,100000];let v=0;for(const l of LINES){let a=0,z=0;for(const i of l){a+=b[i]===p;z+=b[i]===other(p);}if(!z)v+=w[a];if(!a)v-=w[z];}return v;}
function bestMove(b,p,{depth=3,budget=18000}={}){valid(b,p);if(winner(b,p))return null;if(!Number.isInteger(depth)||depth<1||depth>8||!Number.isSafeInteger(budget)||budget<1)throw Error('Invalid search options');let candidates=moves(b,p),nodes=0,complete=0;if(!candidates.length)return null;const M=1000000, STOP=Symbol('budget');
function children(b,p){let seen=new Set(),out=[];for(const m of moves(b,p)){let v=shift(b,p,m),key=v.join('');if(seen.has(key))continue;seen.add(key);let win=winner(v,p);out.push({m,v,win,score:win?(win===p?M:-M):evaluate(v,p)});}return out.sort((a,b)=>b.score-a.score);}
function search(b,p,d,alpha,beta,ply){if(++nodes>budget)throw STOP;if(!d)return evaluate(b,p);let best=-Infinity;for(const c of children(b,p)){let s=c.win?(c.win===p?M-ply:-M+ply):-search(c.v,other(p),d-1,-beta,-alpha,ply+1);best=Math.max(best,s);alpha=Math.max(alpha,s);if(alpha>=beta)break;}return best===-Infinity?0:best;}
let ordered=children(b,p),chosen=ordered[0],value=chosen.score;if(chosen.win===p)return {move:{from:chosen.m.from,to:chosen.m.to},score:M,depth:1,nodes};
for(let d=1;d<=depth;d++){try{let best=-Infinity,pick=ordered[0];for(const c of ordered){let s=c.win?(c.win===p?M:-M):-search(c.v,other(p),d-1,-Infinity,-best,1);if(s>best){best=s;pick=c;}}chosen=pick;value=best;complete=d;ordered=[pick,...ordered.filter(c=>c!==pick)];}catch(e){if(e!==STOP)throw e;break;}}
return {move:{from:chosen.m.from,to:chosen.m.to},score:value,depth:complete,nodes:Math.min(nodes,budget)};}
const api={workerSource:()=>`(${installQuixo.toString()})(globalThis);`,N,EMPTY,X,O,other,perimeter,legalMoves,apply,winner,winningLines,bestMove,evaluate};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.Quixo=api;
})(globalThis);
