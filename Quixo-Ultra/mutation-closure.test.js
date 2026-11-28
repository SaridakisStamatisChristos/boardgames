/* Regression contracts for the fixed 128-mutant campaign. Work counters are deterministic
 * algorithm-policy contracts, not timings or claims of optimal playing strength. */
const {test}=require('node:test'), a=require('node:assert/strict');
const Q=require('./engine'),B=require('./bitboard'),A=require('./advanced'),T=require('./tactical'),TR=require('./tactical-reference'),S=require('./studio'),R=require('./tournament'),P=require('./puzzles');
const positions=['2021210000100000000210012','1200210001000011000120022',''];
const board=i=>[...positions[i]].map(Number);
test('deep search preserves reference score, selected action and deterministic cache/ordering work',()=>{
 const expected=[{nodes:12658,stats:{hits:507,cutoffs:437,researches:43,entries:1438}},{nodes:12352,stats:{hits:455,cutoffs:378,researches:33,entries:1593}}];
 for(let i=0;i<2;i++){
  const b=board(i),opts={depth:5,budget:80000};const r=A.bestMove(b,1,opts),ref=Q.bestMove(b,1,opts);
  a.equal(r.depth,5);a.equal(r.score,ref.score);a.deepEqual(r.move,ref.move);a.deepEqual({nodes:r.nodes,stats:r.stats},expected[i]);
 }
});
test('forced-in-three proof distances for both attacker identities agree with array oracle',()=>{
 const p=P.find(p=>p.plies===5),opts={plies:5,budget:300000};for(const attacker of [1,2])a.deepEqual(T.analyze(p.board,p.turn,attacker,opts),TR.analyze(p.board,p.turn,attacker,opts));
});
test('studio terminal-first ordering fits a fixed node envelope and all ranked scores match independent minimax',()=>{
 const b=board(0),opts={depth:4,budget:26000},r=S.rank(b,1,opts);a.equal(r.status,'complete');a.equal(r.depth,4);a.ok(r.nodes<=opts.budget);a.equal(r.nodes,25037);
 // Array-only memoized minimax, not the optimized studio implementation.
 const cache=new Map();function value(b,p,d,ply){if(!d)return Q.evaluate(b,p);const k=b.join('')+':'+p+':'+d+':'+ply;if(cache.has(k))return cache.get(k);let best=-Infinity;for(const m of Q.legalMoves(b,p)){const z=Q.apply(b,p,m);const s=z.winner?(z.winner===p?1000000-ply:-1000000+ply):-value(z.board,z.turn,d-1,ply+1);best=Math.max(best,s);}const v=best===-Infinity?0:best;cache.set(k,v);return v;}
 for(const row of r.moves){const z=Q.apply(b,1,row.move);a.equal(row.score,z.winner?(z.winner===1?1000000:-1000000):-value(z.board,z.turn,3,1)||0);}
});
test('tournament uses most recent equal-depth attempt and actually disables symmetry in ablation',()=>{
 const b=board(0),c=R.config({mode:'time',depth:6,budget:1024,ms:1000}),r=R.search('advanced',b,1,c,()=>0);const last=A.bestMove(b,1,{depth:6,budget:1024});a.equal(r.attempts,4);a.deepEqual(r.stats,last.stats);a.equal(r.score,last.score);a.equal(r.depth,last.depth);
 const os=R.openings({pairs:10,openingPlies:12,seed:0x9edb38c}),o=os[1],opts={depth:5,budget:5000},v=R.search('no-symmetry',o.board,o.turn,R.config({...opts,mode:'nodes'}),()=>0),ref=A.bestMove(o.board,o.turn,{...opts,symmetry:false});a.deepEqual(v.stats,ref.stats);a.equal(v.nodes,ref.nodes);a.equal(v.score,ref.score);
});
test('paired bootstrap matches independently reproduced fixed-seed percentile contract',()=>{
 const games=[];const seed=11;for(let i=1;i<=17;i++)for(let c=1;c<=2;c++)games.push({opening:i,aColor:c,outcome:['a','b','unresolved'][(i*i+c*seed+i*seed)%3],moves:[]});
 let state=(seed^0x841213)>>>0||0x9e3779b9;const means=Array.from({length:17},(_,i)=>games.slice(i*2,i*2+2).reduce((s,g)=>s+({a:1,b:0,unresolved:.5})[g.outcome],0)/2);
 const samples=[];for(let i=0;i<2000;i++){let sum=0;for(let j=0;j<17;j++){state^=state<<13;state^=state>>>17;state^=state<<5;sum+=means[Math.floor((state>>>0)*17/4294967296)];}samples.push(sum/17);}samples.sort((a,b)=>a-b);a.deepEqual(R.summarize(games,seed).pairedBootstrap95,[samples[50],samples[1949]]);
});
test('bitboard forced-loss branch retains array mate-distance tie breaking and pruning',()=>{
 const b=[1,1,1,1,2,1,1,0,0,1,0,1,2,0,1,1,2,0,2,1,1,1,1,0,1],p=2,opts={depth:3,budget:15000};
 a.equal(Q.winner(b,p),0);const r=Q.bestMove(b,p,opts);a.deepEqual(r,{move:{from:10,to:20},score:-999999,depth:3,nodes:58});a.deepEqual(B.bestMove(b,p,opts),r);
});
