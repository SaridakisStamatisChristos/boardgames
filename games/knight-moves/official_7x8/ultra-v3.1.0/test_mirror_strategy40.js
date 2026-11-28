'use strict';
const test=require('node:test'),A=require('node:assert/strict');
const E=require('./engine'),M=require('./mirror_strategy40');
const queenMoves=[
 ['block',1,16],['block',50,37],['block',16,31],['block',37,24],
 ['block',31,46],['block',24,11],['block',46,55],['block',11,6],
 ['block',2,15],['block',51,36],['pass',3,55]
].map(([kind,from,to])=>({kind,from,to}));
function generator(seed){
 let x=seed>>>0;
 return n=>{x=(Math.imul(x,1664525)+1013904223)>>>0;return Math.floor(x/4294967296*n);};
}
test('mirror automorphism and arbitrary symmetric straight positions',()=>{
 const rng=generator(170401);
 let tested=0;
 for(const first of [0,1]){
  for(let i=0;i<512;i++){
   const pool=Array.from({length:28},(_,x)=>x),a=[];
   for(let j=0;j<5;j++)a.push(pool.splice(rng(pool.length),1)[0]);
   // First chosen orbit carries the first player's sphere in its home half.
   a[0]=first?M.reflect(a[0]):a[0];
   for(let j=1;j<5;j++)if(rng(2))a[j]=M.reflect(a[j]);
   const b=[[],[]],balls=[0,0];b[first]=a;b[1-first]=a.map(M.reflect);
   balls[first]=a[0];balls[1-first]=M.reflect(a[0]);
   const s=E.state(b,balls,first,'straight');
   A.ok(M.invariant(s,first));
   for(const m of E.legal(s)){
    const q=M.round(s,m,first);
    A.equal(E.winner(q.afterFirst),null);
    A.equal(E.winner(q.afterReply),null);
    A.ok(M.invariant(q.afterReply,first));tested++;
   }
  }
 }
 A.ok(tested>=1024);
});
test('first-player identities, exact live repetition, and caller boundary',()=>{
 for(const first of [0,1]){
  let s=E.initial('straight',first),moves=[];
  const home=first?52:3,neighbor=first?51:2;
  for(let i=0;i<4;i++){
   const z=M.round(s,{kind:'pass',from:i%2?neighbor:home,to:i%2?home:neighbor},first);
   moves.push(z.move,z.reply);s=z.afterReply;
  }
  const record={version:1,geometry:'straight',first,settings:{drawRule:true},moves};
  const replay=E.replay(record),k=E.key(replay.positions[0]);
  A.equal(replay.positions.filter(q=>E.key(q)===k).length,3);
  A.throws(()=>E.replay({...record,moves:moves.concat(moves[0])}),/repetition draw/);
 }
});
test('queen mirror policy has a legal eleven-ply counterexample',()=>{
 const record={version:1,geometry:'queen',first:0,settings:{drawRule:true},moves:queenMoves};
 const {positions,moves}=E.replay(record);
 for(let i=1;i<moves.length;i+=2){
  const mirrored=M.mirrorMove(moves[i-1]);
  A.deepEqual([mirrored.kind,mirrored.from,mirrored.to],[moves[i].kind,moves[i].from,moves[i].to]);
 }
 A.equal(E.winner(positions.at(-1)),0);
 A.equal(positions.length,12);
 A.throws(()=>M.round(E.initial('queen'),queenMoves[0]),/invariant/);
});
test('rejects invalid symmetry, turn, carrier and attempted illegal move',()=>{
 const s=E.initial('straight');
 A.throws(()=>M.round(s,{kind:'block',from:3,to:18}),/Illegal/);
 A.throws(()=>M.round({...s,balls:[2,52]},{kind:'pass',from:2,to:3}),/invariant/);
 A.throws(()=>M.round({...s,turn:1},{kind:'pass',from:52,to:51},0),/invariant/);
 A.throws(()=>M.round({...s,blocks:[[1,2,3,4,5],[49,51,52,53,54]]},{kind:'pass',from:3,to:2}),/invariant/);
 const cross=E.state([[1,2,3,4,42],[7,50,51,52,53]],[42,7],0,'straight');
 A.equal(M.invariant(cross,0),false);
 A.throws(()=>M.reflect(56));
});
