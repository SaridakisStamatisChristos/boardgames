'use strict';
// Admissible terminal-distance bounds for the fixed 7x8, five-block rules.
const E=require('./engine'),T=require('./tablebase29'),R=require('./reduction40');
const KN=Array.from({length:56},(_,i)=>Array.from({length:56},(_,j)=>j)
 .filter(j=>Math.abs(i%7-j%7)*Math.abs(Math.floor(i/7)-Math.floor(j/7))===2));
function distances(p){
 const d=Array(56).fill(Infinity),q=[];
 for(let i=0;i<56;i++)if(E.goal(p,i)){d[i]=0;q.push(i);}
 for(let i=0;i<q.length;i++)for(const j of KN[q[i]])if(d[j]===Infinity){d[j]=d[q[i]]+1;q.push(j);}
 return d;
}
const DIST=[distances(0),distances(1)];
function goalLower(s){
 if(E.winner(s)!==null)return 0;
 // Any scoring block must reach the goal row by knight moves, followed
 // by at least one pass. Ignore blockers and carrier restrictions.
 const own=[0,1].map(p=>1+Math.min(...s.blocks[p].map(x=>DIST[p][x])));
 return Math.min(2*own[s.turn]-1,2*own[1-s.turn]);
}
function repetitionLower(s,counts){
 let min=9; // New positions first occur after >=1 ply, then two >=4-ply returns.
 for(const [k,n] of counts){
  if(n<=0)continue;
  if(k===E.key(s)&&n>=3)return 0;
  if(n>=3)throw Error('History after repetition terminal');
  min=Math.min(min,R.futureRepetition(s,T.parse(k),n));
 }
 return min;
}
function terminalLower(s,counts){
 // The exhaustive knight-neighborhood lemma excludes all no-move losses.
 return Math.min(goalLower(s),repetitionLower(s,counts));
}
function census(){
 const bits=KN.map(xs=>xs.reduce((v,j)=>v|(1n<<BigInt(j)),0n));
 const histogram=Object.create(null);let minimum=56,witness=null,placements=0;
 function pop(v){let n=0;while(v){v&=v-1n;n++;}return n;}
 for(let a=0;a<53;a++)for(let b=a+1;b<54;b++)for(let c=b+1;c<55;c++)for(let d=c+1;d<56;d++){
  const occupied=(1n<<BigInt(a))|(1n<<BigInt(b))|(1n<<BigInt(c))|(1n<<BigInt(d));
  const n=pop((bits[a]|bits[b]|bits[c]|bits[d])&~occupied);
  histogram[n]=(histogram[n]??0)+1;placements++;
  if(n<minimum){minimum=n;witness=[a,b,c,d];}
 }
 return {placements,minimum,witness,histogram};
}
module.exports={goalLower,repetitionLower,terminalLower,census};
if(require.main===module)console.log(JSON.stringify(census()));
