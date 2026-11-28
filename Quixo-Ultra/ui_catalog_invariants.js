/* Exhaustive reachable Academy controller states under genuine tactical replies. */
'use strict';
const assert=require('node:assert/strict'),Q=require('./engine.js'),T=require('./tactical.js'),P=require('./puzzles.js');
const counts={puzzles:0,states:0,attackerActions:0,immediateTerminal:0,horizonExhausted:0,unknown:0,noReply:0,defenderReplies:0,defenderWins:0,attackerWins:0,nonterminalDisproofs:0,continuations:0};
const byHorizon={};
for(const puzzle of P){
  counts.puzzles++;const seen=new Set(), before={...counts};
  function visit(b,p,left){
    const k=`${b.join('')}:${p}:${left}`;if(seen.has(k))return;seen.add(k);
    assert.equal(p,puzzle.turn);assert(left>0&&left%2===1);assert.equal(Q.winner(b,3-p),0);counts.states++;
    for(const m of Q.legalMoves(b,p)){
      counts.attackerActions++;const r=Q.apply(b,p,m),afterAttack=left-1;
      if(r.winner){counts.immediateTerminal++;continue;}
      if(afterAttack<=0){counts.horizonExhausted++;continue;}
      const defense=T.analyze(r.board,r.turn,puzzle.turn,{plies:afterAttack});
      if(defense.status==='unknown'){counts.unknown++;continue;}
      const reply=T.optimal(defense,false)[0];if(!reply){counts.noReply++;continue;}
      const rr=Q.apply(r.board,r.turn,reply),remaining=afterAttack-1,win=rr.winner;
      counts.defenderReplies++;assert(remaining>0&&remaining%2===1);assert.equal(rr.turn,puzzle.turn);
      if(win===puzzle.turn){counts.attackerWins++;continue;}
      const disproven=defense.status==='disproven';
      // app-78 and app-211: exact guard substitutions, including JS precedence.
      const original=!!(disproven||win||remaining<=0);
      assert.equal(original,!!(disproven||win||remaining<0));
      assert.equal(original,!!(disproven||win&&remaining<=0));
      if(win){assert(disproven);counts.defenderWins++;}
      else if(disproven)counts.nonterminalDisproofs++;
      if(!original){counts.continuations++;visit(rr.board,rr.turn,remaining);}
    }
  }
  visit(puzzle.board,puzzle.turn,puzzle.plies);
  const h=byHorizon[puzzle.plies]??={};for(const k of Object.keys(counts))h[k]=(h[k]??0)+counts[k]-before[k];
  // puzzles incremented before snapshot; count explicitly per horizon.
  h.puzzles++;
}
assert.deepEqual(counts,{puzzles:132,states:223,attackerActions:6094,immediateTerminal:317,horizonExhausted:3475,unknown:0,noReply:0,defenderReplies:2302,defenderWins:54,attackerWins:0,nonterminalDisproofs:2156,continuations:92});
assert.equal(counts.attackerActions,counts.immediateTerminal+counts.horizonExhausted+counts.unknown+counts.noReply+counts.defenderReplies);
console.log(JSON.stringify({scope:'Reachable public Academy attack states; deterministic first optimal defense; memoized states per puzzle; unknown analysis stops as in UI; no injected services',counts,byHorizon},null,2));
