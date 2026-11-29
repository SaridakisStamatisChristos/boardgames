/* Experimental deadline-controlled static/win search. Frozen lazy source 587051ec. */
(function installDeadlineFrontier(root){'use strict';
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
// Compile an exact preimage for each winning line and move. The inserted
// cell requires no prior mark; every other target has a unique source cell.
const lines=[];
for(let i=0;i<5;i++){
 let row=0,col=0;
 for(let j=0;j<5;j++){row|=1<<(5*i+j);col|=1<<(5*j+i);}
 lines.push(row,col);
}
lines.push(DIAGONAL_A,DIAGONAL_B);
const clauses=[],groups=new Map();
for(const [i,m] of paths.entries())for(const line of lines){
 let required=0;
 for(let j=0;j<25;j++)if((line&(1<<j))&&!(m.insert&(1<<j))){
  required|=1<<((m.keep&(1<<j))?j:j-m.delta);
 }
 clauses.push(Object.freeze({move:i,line,required}));
 let group=groups.get(required);
 if(!group){group={required,lo:0,hi:0};groups.set(required,group);}
 if(i<32)group.lo|=1<<i;else group.hi|=1<<(i-32);
}
const requirements=Array.from(groups.values()),WORDS=Math.ceil(requirements.length/32);
// One table per board row; a set clause bit means all required marks in
// that row are present. Intersect the five rows to obtain satisfied clauses.
const lookup=new Uint32Array(5*32*WORDS);
for(let row=0;row<5;row++)for(let pattern=0;pattern<32;pattern++)for(const [i,g] of requirements.entries()){
 const need=(g.required>>>(5*row))&31;
 if((pattern&need)===need)lookup[(row*32+pattern)*WORDS+(i>>>5)]|=1<<(i&31);
}
function candidateMasks(own,charge=()=>{}){
 let lo=0,hi=0;
 const a=(own&31)*WORDS,b=(32+((own>>>5)&31))*WORDS,c=(64+((own>>>10)&31))*WORDS,d=(96+((own>>>15)&31))*WORDS,e=(128+((own>>>20)&31))*WORDS;
 for(let word=0;word<WORDS;word++){
  charge(); // one five-row word intersection
  let matched=lookup[a+word]&lookup[b+word]&lookup[c+word]&lookup[d+word]&lookup[e+word];
  while(matched){
   charge(); // one satisfied-clause expansion
   const bit=31-Math.clz32(matched&-matched),g=requirements[32*word+bit];
   lo|=g.lo;hi|=g.hi;matched&=matched-1;
  }
 }
 return [lo>>>0,hi>>>0];
}
function unionScan(own,enemy,charge){
 const [lo,hi]=candidateMasks(own,charge);
 for(let half=0;half<2;half++){
  let bits=half?hi:lo;
  while(bits){
   charge(); // one candidate legality and opposing-line check
   const bit=31-Math.clz32(bits&-bits),m=paths[32*half+bit];
   bits&=bits-1;
   if(!(enemy&m.take)&&!hasLine(slide(enemy,m)))return true;
  }
 }
 return false;
}
// Two adjacent row intersections can be precomputed without changing clauses.
// Each 10-bit pattern indexes the intersection for its two constituent rows.
// Paired-row variant intentionally excluded from this candidate.
const KERNELS=Object.freeze(['union','lazy']);
function lazyScan(own,enemy,charge){
 let seenLo=0,seenHi=0;
 const a=(own&31)*WORDS,b=(32+((own>>>5)&31))*WORDS,c=(64+((own>>>10)&31))*WORDS,d=(96+((own>>>15)&31))*WORDS,e=(128+((own>>>20)&31))*WORDS;
 for(let word=0;word<WORDS;word++){
  charge();
  let matched=lookup[a+word]&lookup[b+word]&lookup[c+word]&lookup[d+word]&lookup[e+word];
  while(matched){
   charge();
   const bit=31-Math.clz32(matched&-matched),g=requirements[32*word+bit];matched&=matched-1;
   let lo=g.lo&~seenLo,hi=g.hi&~seenHi;seenLo|=g.lo;seenHi|=g.hi;
   // Only a new candidate needs checking. No union array is allocated.
   while(lo){
    charge();const m=paths[31-Math.clz32(lo&-lo)];lo&=lo-1;
    if(!(enemy&m.take)&&!hasLine(slide(enemy,m)))return true;
   }
   while(hi){
    charge();const m=paths[32+31-Math.clz32(hi&-hi)];hi&=hi-1;
    if(!(enemy&m.take)&&!hasLine(slide(enemy,m)))return true;
   }
  }
 }
 return false;
}
function geometry(){return {paths:paths.map(m=>({from:m.from,to:m.to})),clauses:clauses.slice(),groups:requirements.length,words:WORDS,lookupBytes:lookup.byteLength,pairBytes:0};}
// Fixed-capacity exact-key cache. A hash collision can evict but cannot alias.
// Keys are <2^50; Float64Array preserves the integer exactly.
// Every eligible cache lookup is charged; the symbolic scan charges each
// word intersection, clause expansion and candidate check. Cache only completed scans.
function createProbe(size=0,charge=()=>{},kernel='lazy'){
 if(!KERNELS.includes(kernel))throw Error('Invalid symbolic kernel');
 const scan=kernel==='union'?unionScan:(own,enemy,charge)=>lazyScan(own,enemy,charge);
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
function bestMove(board,p,{depth=5,budget=45000,tableSize=32768,policy='shallow',mode='win',cacheSize=0,kernel='lazy',timeMs=Infinity,clock=()=>performance.now()}={}){
 if(typeof clock!=='function'||typeof timeMs!=='number'||!(timeMs>=0))throw Error('Invalid deadline options');
 const timed=timeMs!==Infinity;
 let last=timed?clock():0;
 if(!Number.isFinite(last))throw Error('Invalid clock');
 const deadline=last+timeMs;
 if(timed&&!Number.isFinite(deadline))throw Error('Invalid deadline');
 const TIME=Symbol('deadline');
 let stopReason='depth',clockChecks=0,passes=[];
 function checkTime(){
   if(!timed)return;
   const now=clock();clockChecks++;
   if(!Number.isFinite(now)||now<last)throw Error('Invalid monotonic clock');
   last=now;if(now>=deadline)throw TIME;
 }
 if(!MODES.includes(mode))throw Error('Invalid frontier mode');
 if(!Object.hasOwn(POLICIES,policy))throw Error('Invalid adaptive policy');
 const thresholds=POLICIES[policy];
 const [x,o]=B.pack(board,p);if(!Number.isInteger(depth)||depth<1||depth>8||!Number.isSafeInteger(budget)||budget<1||!Number.isInteger(tableSize)||tableSize<0||tableSize>262144)throw Error('Invalid search options');if(B.win(x,o,p))return null;
 const tt=new Map(), killers=Array.from({length:depth+1},()=>[-1,-1]),hist=new Int32Array(2*625), STOP=Symbol('budget');let nodes=0,complete=0,hits=0,cutoffs=0,researches=0,probes=0,frontierWins=0,frontierLosses=0;
 function children(x,o,p,preferred=-1,ply=0,ordering=false){const seen=new Set(),out=[];for(const m of B.moves(x,o,p)){const [u,v]=B.shift(x,o,p,m),k=B.key(u,v);if(seen.has(k))continue;seen.add(k);const w=B.win(u,v,p),c=moveCode(m),score=w?(w===p?M:-M):B.evaluateMasks(u,v,p);let rank=score;if(!w&&ordering){if(c===preferred)rank+=100000;else if(c===killers[ply][0])rank+=3000;else if(c===killers[ply][1])rank+=2000;rank+=Math.min(1000,hist[(p-1)*625+c]);}out.push({m,x:u,o:v,w,score,rank});}return out.sort((a,b)=>b.rank-a.rank);}
 function put(k,e){if(!tableSize)return;const old=tt.get(k);if(old&&old.d>e.d)return;if(old&&old.d===e.d&&old.flag==='exact'&&e.flag!=='exact')return;if(!old&&tt.size>=tableSize)tt.delete(tt.keys().next().value);tt.set(k,e);}
 function chargeProbe(){checkTime();if(nodes>=budget)throw STOP;nodes++;probes++;}
 const probe=createProbe(cacheSize,chargeProbe,kernel);
 function search(x,o,p,d,alpha,beta,ply){checkTime();if(nodes>=budget)throw STOP;nodes++;if(!d){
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
 function result(){return {move:{from:chosen.m.from,to:chosen.m.to},score:score===0?0:score,depth:complete,nodes,stats:{hits,cutoffs,researches,entries:tt.size,probes,frontierWins,frontierLosses,probeCache:probe.stats()},stopReason,clockChecks,passes};}
 if(chosen.w===p){complete=1;stopReason='immediate-win';passes.push({depth:1,score:M,move:{from:chosen.m.from,to:chosen.m.to},nodes});return result();}
 for(let d=1;d<=depth;d++){try{
   checkTime();let best=-INF,pick=ordered[0];
   for(const c of ordered){checkTime();const v=c.w?(c.w===p?M:-M):-search(c.x,c.o,other(p),d-1,-INF,-best,1);if(v>best){best=v;pick=c;}}
   checkTime(); // do not publish an iteration completed after the deadline
   chosen=pick;score=best;complete=d;passes.push({depth:d,score:best===0?0:best,move:{from:pick.m.from,to:pick.m.to},nodes});
   ordered=[pick,...ordered.filter(c=>c!==pick)];
 }catch(e){if(e!==STOP&&e!==TIME)throw e;stopReason=e===TIME?'deadline':'budget';break;}}
 return result();
}
const api=Object.freeze({bestMove,frontier,hasLine,createProbe,candidateMasks,geometry,MODES,KERNELS});if(typeof module==='object'&&module.exports)module.exports=api;else root.QuixoDeadlineFrontierExperimental=api;
})(globalThis);
