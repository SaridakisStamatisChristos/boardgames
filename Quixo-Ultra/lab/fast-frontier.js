/* Experimental cached tactical frontier. Derived from frozen tactical-frontier.js 1b178536. */
(function installFastFrontier(root){'use strict';
const B=typeof module==='object'&&module.exports?require('../bitboard.js'):root.QuixoBits;
const M=1000000, INF=2000000, other=p=>3-p;
const transforms=Array.from({length:8},(_,s)=>Array.from({length:25},(_,i)=>{let r=i/5|0,c=i%5;if(s>=4)c=4-c;for(let j=0;j<s%4;j++)[r,c]=[c,4-r];return r*5+c;}));
const inverses=transforms.map(t=>{const a=[];t.forEach((v,i)=>a[v]=i);return a;});
const rows=transforms.map(t=>Array.from({length:5},(_,r)=>Array.from({length:32},(_,v)=>{let m=0;for(let c=0;c<5;c++)if(v&(1<<c))m|=1<<t[5*r+c];return m;})));
function transform(mask,s){const t=rows[s];return t[0][mask&31]|t[1][mask>>>5&31]|t[2][mask>>>10&31]|t[3][mask>>>15&31]|t[4][mask>>>20&31];}
function canonical(x,o,p,symmetry=true){if(p===2)[x,o]=[o,x];let key=B.key(x,o),s=0;if(symmetry)for(let i=1;i<8;i++){const k=B.key(transform(x,i),transform(o,i));if(k<key){key=k;s=i;}}return {key,s};}
const code=(f,t)=>25*f+t, moveCode=m=>code(m.from,m.to), mapCode=(m,t)=>code(t[m/25|0],t[m%25]);
const encodeMate=(v,ply)=>v>M-100?v+ply:v< -M+100?v-ply:v;
const decodeMate=(v,ply)=>v>M-100?v-ply:v< -M+100?v+ply:v;
const POLICIES=Object.freeze({
  all:Object.freeze({table:1,symmetry:1,pvs:1,ordering:1}),
  shallow:Object.freeze({table:1,symmetry:2,pvs:2,ordering:2}),
  selective:Object.freeze({table:2,symmetry:3,pvs:3,ordering:2}),
  conservative:Object.freeze({table:2,symmetry:4,pvs:4,ordering:3}),
  none:Object.freeze({table:9,symmetry:9,pvs:9,ordering:9}),
});
// A key namespace prevents mixing a noncanonical orientation and canonical orientation.
const NAMESPACE=2**50;
const MODES=Object.freeze(['static','win','threat']);
function four(mask){for(let i=0;i<3;i++){if(!mask)return false;mask&=mask-1;}return mask!==0;}
// All five consecutive bits must start at a valid row/column boundary.
const ROW_STARTS=0x108421, DIAGONAL_A=0x1041041, DIAGONAL_B=0x111110;
function hasLine(m){
 return Boolean((m&(m>>>1)&(m>>>2)&(m>>>3)&(m>>>4)&ROW_STARTS)||
   (m&(m>>>5)&(m>>>10)&(m>>>15)&(m>>>20)&31)||
   (m&DIAGONAL_A)===DIAGONAL_A||(m&DIAGONAL_B)===DIAGONAL_B);
}
const paths=Object.freeze(Array.from(B.moves(0,0,1)));
function slide(mask,m){const a=mask&m.source;return (mask&m.keep)|(m.delta>0?a<<m.delta:a>>>-m.delta);}
function scan(own,enemy,charge){
 for(const m of paths){
   if(enemy&m.take)continue;
   charge();
   if(hasLine(slide(own,m)|m.insert)&&!hasLine(slide(enemy,m)))return true;
 }
 return false;
}
// Fixed-capacity exact-key cache. A hash collision can evict but cannot alias.
// Keys are <2^50; Float64Array preserves the integer exactly.
// Every eligible lookup costs one work unit; each actual scan costs one unit
// per inspected legal move. Store only completed scans, never a partial answer.
function createProbe(size=32768,charge=()=>{}){
 if(!Number.isInteger(size)||size<0||size>262144||(size&&(size&(size-1))))throw Error('Invalid probe cache size');
 const keys=new Float64Array(size),values=new Uint8Array(size);
 let hits=0,misses=0,evictions=0,entries=0,scans=0,lookups=0;
 function wins(x,o,p){
   const own=p===1?x:o,enemy=p===1?o:x;
   if(!four(own))return false;
   if(!size){scans++;return scan(own,enemy,charge);}
   charge();lookups++;
   const k=B.key(own,enemy),i=(Math.imul(own,0x9e3779b1)^Math.imul(enemy,0x85ebca6b))&(size-1);
   if(values[i]&&keys[i]===k){hits++;return values[i]===2;}
   misses++;scans++;
   const result=scan(own,enemy,charge);
   if(values[i])evictions++;else entries++;
   keys[i]=k;values[i]=result?2:1;
   return result;
 }
 return {wins,stats:()=>({hits,misses,evictions,entries,scans,lookups,capacity:size})};
}
// Return a proven terminal distance only, never infer safety from a heuristic.
function frontier(x,o,p,ply,mode,charge=()=>{},probe=null){
 const staticValue=()=>B.evaluateMasks(x,o,p);
 if(mode==='static')return {value:staticValue(),kind:'static'};
 const wins=(probe||createProbe(0,charge)).wins;
 if(wins(x,o,p))return {value:M-ply,kind:'win'};
 if(mode!=='threat'||!wins(x,o,other(p)))return {value:staticValue(),kind:'static'};
 let any=false,delayed=false;
 for(const m of B.moves(x,o,p)){
   charge();const [u,v]=B.shift(x,o,p,m),w=B.win(u,v,p);any=true;
   if(w===p)throw Error('Immediate win scan inconsistency');
   if(w===other(p))continue;
   if(!wins(u,v,other(p)))return {value:staticValue(),kind:'static'};
   delayed=true;
 }
 if(!any)return {value:staticValue(),kind:'static'};
 return {value:-M+ply+Number(delayed),kind:'loss'};
}
function bestMove(board,p,{depth=5,budget=45000,tableSize=32768,policy='shallow',mode='threat',cacheSize=32768}={}){
 if(!MODES.includes(mode))throw Error('Invalid frontier mode');
 if(!Object.hasOwn(POLICIES,policy))throw Error('Invalid adaptive policy');
 const thresholds=POLICIES[policy];
 const [x,o]=B.pack(board,p);if(!Number.isInteger(depth)||depth<1||depth>8||!Number.isSafeInteger(budget)||budget<1||!Number.isInteger(tableSize)||tableSize<0||tableSize>262144)throw Error('Invalid search options');if(B.win(x,o,p))return null;
 const tt=new Map(), killers=Array.from({length:depth+1},()=>[-1,-1]),hist=new Int32Array(2*625), STOP=Symbol('budget');let nodes=0,complete=0,hits=0,cutoffs=0,researches=0,probes=0,frontierWins=0,frontierLosses=0;
 function children(x,o,p,preferred=-1,ply=0,ordering=false){const seen=new Set(),out=[];for(const m of B.moves(x,o,p)){const [u,v]=B.shift(x,o,p,m),k=B.key(u,v);if(seen.has(k))continue;seen.add(k);const w=B.win(u,v,p),c=moveCode(m),score=w?(w===p?M:-M):B.evaluateMasks(u,v,p);let rank=score;if(!w&&ordering){if(c===preferred)rank+=100000;else if(c===killers[ply][0])rank+=3000;else if(c===killers[ply][1])rank+=2000;rank+=Math.min(1000,hist[(p-1)*625+c]);}out.push({m,x:u,o:v,w,score,rank});}return out.sort((a,b)=>b.rank-a.rank);}
 function put(k,e){if(!tableSize)return;const old=tt.get(k);if(old&&old.d>e.d)return;if(old&&old.d===e.d&&old.flag==='exact'&&e.flag!=='exact')return;if(!old&&tt.size>=tableSize)tt.delete(tt.keys().next().value);tt.set(k,e);}
 function chargeProbe(){if(nodes>=budget)throw STOP;nodes++;probes++;}
 const probe=createProbe(cacheSize,chargeProbe);
 function search(x,o,p,d,alpha,beta,ply){if(nodes>=budget)throw STOP;nodes++;if(!d){
   const f=frontier(x,o,p,ply,mode,chargeProbe,probe);
   if(f.kind==='win')frontierWins++;else if(f.kind==='loss')frontierLosses++;
   return f.value;
 }
   const useTable=tableSize>0&&d>=thresholds.table;
   const symmetry=d>=thresholds.symmetry, pvs=d>=thresholds.pvs, ordering=d>=thresholds.ordering;
   let key=0,s=0,e;
   if(useTable){const c=canonical(x,o,p,symmetry);key=c.key+(symmetry?NAMESPACE:0);s=c.s;e=tt.get(key);}
   let preferred=-1;
   if(e){preferred=e.move<0?-1:mapCode(e.move,inverses[s]);if(e.d===d){hits++;const val=decodeMate(e.value,ply);if(e.flag==='exact'||(e.flag==='lower'&&val>=beta)||(e.flag==='upper'&&val<=alpha)){cutoffs++;return val;}}}
   const a0=alpha,b0=beta;let best=-INF,pick=-1,first=true;
   for(const c of children(x,o,p,preferred,ply,ordering)){let v;if(c.w)v=c.w===p?M-ply:-M+ply;else if(pvs&&!first){v=-search(c.x,c.o,other(p),d-1,-alpha-1,-alpha,ply+1);if(v>alpha&&v<beta){researches++;v=-search(c.x,c.o,other(p),d-1,-beta,-alpha,ply+1);}}else v=-search(c.x,c.o,other(p),d-1,-beta,-alpha,ply+1);
     first=false;if(v>best){best=v;pick=moveCode(c.m);}if(v>alpha)alpha=v;if(alpha>=beta){if(ordering&&!c.w){const mc=moveCode(c.m),ks=killers[ply];if(ks[0]!==mc){ks[1]=ks[0];ks[0]=mc;}const i=(p-1)*625+mc;hist[i]=Math.min(1000,hist[i]+d*d);}break;}if(best===M-ply)break;
   }
   if(best===-INF)best=0;
   if(useTable)put(key,{d,value:encodeMate(best,ply),flag:best<=a0?'upper':best>=b0?'lower':'exact',move:pick<0?-1:mapCode(pick,transforms[s])});return best;
 }
 let ordered=children(x,o,p),chosen=ordered[0];if(!chosen)return null;let score=chosen.score;
 function result(){return {move:{from:chosen.m.from,to:chosen.m.to},score:score===0?0:score,depth:complete,nodes,stats:{hits,cutoffs,researches,entries:tt.size,probes,frontierWins,frontierLosses,probeCache:probe.stats()}};}
 if(chosen.w===p){complete=1;return result();}
 for(let d=1;d<=depth;d++){try{let best=-INF,pick=ordered[0];for(const c of ordered){const v=c.w?(c.w===p?M:-M):-search(c.x,c.o,other(p),d-1,-INF,-best,1);if(v>best){best=v;pick=c;}}chosen=pick;score=best;complete=d;ordered=[pick,...ordered.filter(c=>c!==pick)];}catch(e){if(e!==STOP)throw e;break;}}
 return result();
}
const api=Object.freeze({bestMove,frontier,hasLine,createProbe,MODES});if(typeof module==='object'&&module.exports)module.exports=api;else root.QuixoFastFrontierExperimental=api;
})(globalThis);
