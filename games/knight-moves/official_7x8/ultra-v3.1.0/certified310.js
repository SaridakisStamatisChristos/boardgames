/* Exact endgame wins only; all unresolved/loss/draw contexts use native search. */
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory(require('./ultra'),require('./tablebase29'),require('./evidence/tablebase29/board-table-deep.json'));else root.KnightCertified=factory(root.KnightEngine,root.KnightTablebase,root.KnightCertifiedData);})(globalThis,function(E,T,table){
'use strict';
let index;
function initialize(){if(!index)index=T.openTable(table);return index;}
function proof(s,history){
 s=E.state(s.blocks,s.balls,s.turn,s.geometry);
 if(E.outcome(s)||table.entries[E.key(s)]?.value!=='win')return null;
 const base=initialize().probe(s);
 if(base.value!=='win'||!base.move||!Number.isSafeInteger(base.rank)||base.rank<1)return null;
 if(history!=null){const live=initialize().live({state:s,history});if(live.value!=='win'||!live.move)return null;}
 return {move:E.normalize(s,base.move),rank:base.rank};
}
function search(s,o={}){
 const t=performance.now();E.validateSearchOptions(o); // preserve native limits below
 const p=proof(s,o.history);
 if(p){const elapsed=performance.now()-t;return {move:p.move,score:E.MATE-p.rank,depth:0,nodes:0,hits:0,cutoffs:0,pv:[p.move],elapsed,stopped:false,backend:'Certified tablebase win (distance upper bound)',certificateRank:p.rank};}
 const remaining=Math.max(1,Math.floor((o.ms??1000)-(performance.now()-t)));
 // Do not change fixed-depth budget or cache semantics; account for lookup time on fallback.
 const q=E.search(s,{...o,engine:'native',nativeMode:0,ms:remaining});return {...q,elapsed:performance.now()-t};
}
return Object.freeze({initialize,proof,search});
});
