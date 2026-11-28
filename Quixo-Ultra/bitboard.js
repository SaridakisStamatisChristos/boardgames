/* Quixo Ultra: two unsigned 25-bit masks; no 25-cell board allocations in move/search kernels. */
(function installBits(root){'use strict';
const FULL=0x1ffffff, BASE=0x2000000, M=1000000, other=p=>3-p;
const bits=Array.from({length:25},(_,i)=>1<<i), lines=[];
for(let r=0;r<5;r++){let row=0,col=0;for(let c=0;c<5;c++){row|=bits[5*r+c];col|=bits[5*c+r];}lines.push(row,col);}lines.push(0x1041041,0x111110);
const paths=[],byFrom=Array.from({length:25},()=>[]);
for(let i=0;i<25;i++){const r=i/5|0,c=i%5;if(r!==0&&r!==4&&c!==0&&c!==4)continue;for(const to of [5*r,5*r+4,c,20+c]){if(to===i)continue;const step=(to/5|0)===r?Math.sign(to-i):5*Math.sign(to-i);let source=0,affected=bits[i],path=[i];for(let j=i+step;;j+=step){source|=bits[j];affected|=bits[j];path.push(j);if(j===to)break;}const m={from:i,to,source,keep:FULL^affected,delta:-step,insert:bits[to],take:bits[i],path};paths.push(m);byFrom[i].push(m);}}
function pack(b,p){if(!Array.isArray(b)||b.length!==25||!(p===1||p===2))throw Error('Invalid board or player');let x=0,o=0;for(let i=0;i<25;i++){const v=b[i];if(v===1)x|=bits[i];else if(v===2)o|=bits[i];else if(v!==0)throw Error('Invalid board or player');}return [x,o];}
function unpack(x,o){return bits.map(b=>x&b?1:o&b?2:0);}
function key(x,o){return x+o*BASE;}
function has(mask){for(const l of lines)if((mask&l)===l)return true;return false;}
function win(x,o,p){return p===1?(has(o)?2:has(x)?1:0):(has(x)?1:has(o)?2:0);}
function* moves(x,o,p){const enemy=p===1?o:x;for(const m of paths)if(!(enemy&m.take))yield m;}
function slide(mask,m){const a=mask&m.source;return (mask&m.keep)|(m.delta>0?a<<m.delta:a>>>-m.delta);}
function shift(x,o,p,m){return [slide(x,m)|(p===1?m.insert:0),slide(o,m)|(p===2?m.insert:0)];}
function pop(v){v-= (v>>>1)&0x55555555;v=(v&0x33333333)+((v>>>2)&0x33333333);return Math.imul((v+(v>>>4))&0x0f0f0f0f,0x01010101)>>>24;}
const weights=[0,2,12,70,420,100000];
function evaluateMasks(x,o,p){let a=0;for(const l of lines){const u=x&l,v=o&l;if(!v)a+=weights[pop(u)];if(!u)a-=weights[pop(v)];}return p===1||a===0?a:-a;}
function legalMoves(b,p){const [x,o]=pack(b,p);return win(x,o,p)?[]:Array.from(moves(x,o,p),({from,to})=>({from,to}));}
function apply(b,p,m){const [x,o]=pack(b,p);if(win(x,o,p))throw Error('Game already ended');if(!m||!Number.isInteger(m.from)||m.from<0||m.from>=25||((p===1?o:x)&bits[m.from]))throw Error('Illegal selection');const path=byFrom[m.from].find(v=>v.to===m.to);if(!path)throw Error('Illegal insertion');const [u,v]=shift(x,o,p,path);return {board:unpack(u,v),winner:win(u,v,p),turn:other(p),path:path.path.slice()};}
function winner(b,p){return win(...pack(b,p),p);}
function evaluate(b,p){return evaluateMasks(...pack(b,p),p);}
function bestMove(b,p,{depth=3,budget=18000}={}){const [x,o]=pack(b,p);if(win(x,o,p))return null;if(!Number.isInteger(depth)||depth<1||depth>8||!Number.isSafeInteger(budget)||budget<1)throw Error('Invalid search options');let nodes=0,complete=0;const STOP=Symbol('budget');
function children(x,o,p){let seen=new Set(),out=[];for(const m of moves(x,o,p)){const [u,v]=shift(x,o,p,m),k=key(u,v);if(seen.has(k))continue;seen.add(k);const w=win(u,v,p);out.push({m,x:u,o:v,win:w,score:w?(w===p?M:-M):evaluateMasks(u,v,p)});}return out.sort((a,b)=>b.score-a.score);}
function search(x,o,p,d,alpha,beta,ply){if(++nodes>budget)throw STOP;if(!d)return evaluateMasks(x,o,p);let best=-Infinity;for(const c of children(x,o,p)){let s=c.win?(c.win===p?M-ply:-M+ply):-search(c.x,c.o,other(p),d-1,-beta,-alpha,ply+1);best=Math.max(best,s);alpha=Math.max(alpha,s);if(alpha>=beta)break;}return best===-Infinity?0:best;}
let ordered=children(x,o,p);if(!ordered.length)return null;let chosen=ordered[0],value=chosen.score;if(chosen.win===p)return {move:{from:chosen.m.from,to:chosen.m.to},score:M,depth:1,nodes};
for(let d=1;d<=depth;d++){try{let best=-Infinity,pick=ordered[0];for(const c of ordered){let s=c.win?(c.win===p?M:-M):-search(c.x,c.o,other(p),d-1,-Infinity,-best,1);if(s>best){best=s;pick=c;}}chosen=pick;value=best;complete=d;ordered=[pick,...ordered.filter(c=>c!==pick)];}catch(e){if(e!==STOP)throw e;break;}}
return {move:{from:chosen.m.from,to:chosen.m.to},score:value,depth:complete,nodes:Math.min(nodes,budget)};}
// Raw kernels accept only valid disjoint masks from pack/shift. Freeze paths so callers cannot mutate engine geometry.
for(const m of paths){Object.freeze(m.path);Object.freeze(m);}const api=Object.freeze({pack,unpack,key,win,moves,shift,evaluateMasks,legalMoves,apply,winner,evaluate,bestMove,workerSource:()=>`(${installBits.toString()})(globalThis);`});if(typeof module==='object'&&module.exports)module.exports=api;else root.QuixoBits=api;
})(globalThis);
