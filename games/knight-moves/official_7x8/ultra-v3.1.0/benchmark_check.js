'use strict';
// Correctness validation is deliberately outside timed measurements. Verify the
// score of every distinct chosen endpoint using a separate exact child search.
const E=require('./engine');
function moveValue(s,m,depth,search){
 if(!Number.isInteger(depth)||depth<2)throw Error('Benchmark validation requires depth >= 2');
 const q=E.apply(s,m),terminal=E.outcome(q);
 if(terminal)return terminal.winner===s.turn?E.MATE-1:-E.MATE+1;
 const r=search(q,{depth:depth-1,ms:60000});
 if(!Number.isSafeInteger(r.score)||Math.abs(r.score)>E.MATE||r.stopped||r.depth!==depth-1&&Math.abs(r.score)<99000)throw Error('Incomplete benchmark move-value validation');
 const v=-r.score;return v>99000?v-1:v< -99000?v+1:v;
}
function verifyTrials(s,trials,depth,expected,search){
 if(!Array.isArray(trials)||!trials.length||!Number.isSafeInteger(expected)||Math.abs(expected)>E.MATE||!Number.isInteger(depth)||depth<2)throw Error('Invalid benchmark trial set');
 const cache=new Map();let valid=true;
 for(const t of trials){
  const m=E.normalize(s,t.move),k=`${m.kind}:${m.from}:${m.to}`;
  if(!cache.has(k))cache.set(k,moveValue(s,m,depth,search));
  t.moveValue=cache.get(k);
  if(t.score!==expected||t.depth!==depth||t.stopped||t.moveValue!==expected)valid=false;
 }
 return valid;
}
module.exports={moveValue,verifyTrials};
