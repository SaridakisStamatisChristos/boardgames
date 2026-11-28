const {test}=require('node:test'),a=require('node:assert/strict'),Q=require('./engine'),B=require('./bitboard'),A=require('./advanced'),T=require('./tactical'),S=require('./studio'),R=require('./tournament'),P=require('./puzzles');
const empty=()=>Array(25).fill(0);
// Regression tests for public report interface. Non-finite/negative counters must not poison exported statistics.
test('tournament summary rejects malformed per-move metrics instead of publishing negative or nonfinite aggregates',()=>{
 const row={lane:'a',nodes:12,elapsed:1,depth:2,overrun:0};const g=m=>[{opening:1,aColor:1,outcome:'unresolved',moves:[m]}];
 const good=R.summarize(g(row));a.equal(good.stats.a.nodes,12);
 for(const patch of [{lane:'c'},{nodes:-1},{nodes:1.5},{nodes:Infinity},{elapsed:-1},{elapsed:NaN},{depth:-1},{depth:9},{depth:1.5},{overrun:-1},{overrun:Infinity},{overrun:2}])a.throws(()=>R.summarize(g({...row,...patch})),/Invalid tournament move/);
 a.throws(()=>R.summarize(g(null)),/Invalid tournament move/);
});
