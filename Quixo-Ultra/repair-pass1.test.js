const {test}=require('node:test'),a=require('node:assert/strict');
const Q=require('./engine'),B=require('./bitboard'),A=require('./advanced'),T=require('./tournament');
const empty=()=>Array(25).fill(0);
test('terminal starting positions are adjudicated by previous mover, not reported unresolved',()=>{
 for(const both of [false,true]){const board=empty();board.fill(1,0,5);if(both)board.fill(2,20,25);
 for(const turn of [1,2])for(const color of [1,2]){const w=Q.winner(board,3-turn);const r=T.game({id:1,board,turn},color,T.config({maxPlies:1}));a.equal(r.winner,w);a.equal(r.reason,'line');a.equal(r.outcome,w===color?'a':'b');a.deepEqual(r.moves,[]);a.deepEqual(r.finalBoard,board);}}
});
test('summary rejects duplicate colors, missing colors and invalid outcomes instead of fabricating pairs',()=>{
 const g=(opening,aColor,outcome)=>({opening,aColor,outcome,moves:[]});
 for(const invalid of [[g(1,1,'a'),g(1,1,'b')],[g(1,undefined,'a')],[g(1,2,'bogus')],[g(0,1,'a')]])a.throws(()=>T.summarize(invalid),/Invalid|Duplicate/);
 const s=T.summarize([g(1,1,'a'),g(1,2,'b'),g(2,1,'a'),g(2,2,'unresolved')]);a.equal(s.completePairs,2);a.deepEqual(s.pairedBootstrap95,[.5,.75]);
 const partial=T.summarize([g(1,1,'unresolved'),g(1,2,'unresolved'),g(2,1,'unresolved'),g(2,2,'unresolved'),g(3,1,'a')]);a.equal(partial.completePairs,2);a.equal(partial.pairedBootstrap95,null);
});
test('all public AI search backends reject unsafe integer budgets',()=>{for(const E of [Q,B,A])a.throws(()=>E.bestMove(empty(),1,{depth:1,budget:Number.MAX_SAFE_INTEGER+1}),/Invalid search options/);});
