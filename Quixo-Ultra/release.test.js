const {test}=require('node:test'),a=require('node:assert/strict'),vm=require('node:vm');
const Q=require('./engine'),B=require('./bitboard'),A=require('./advanced'),T=require('./tactical'),S=require('./studio'),R=require('./tournament'),P=require('./puzzles');
const empty=()=>Array(25).fill(0);
test('public option boundaries and terminal rejection across backends',()=>{
 for(const E of [Q,B,A])for(const options of [{depth:0},{depth:1.5},{depth:9},{budget:0},{budget:NaN}])a.throws(()=>E.bestMove(empty(),1,options));
 for(const options of [{plies:0},{plies:2},{plies:11},{budget:0},{budget:2000001},{budget:NaN}])a.throws(()=>S.verify(empty(),1,options));
 for(const raw of [null,undefined,123,{},'x'.repeat(4097)])a.throws(()=>S.importPuzzle(raw));
 const b=empty();b.fill(1,0,5);for(const E of [Q,B,A])a.equal(E.bestMove(b,2),null);a.throws(()=>B.apply(b,2,{from:5,to:9}),/ended/);
});
test('exact optimal attack and delay actions agree with exhaustive root records',()=>{
 for(const p of P.filter(p=>p.plies>1)){
 const proof=T.analyze(p.board,p.turn,p.turn,{plies:p.plies});a.deepEqual(T.optimal(proof),[p.solution]);
 const r=Q.apply(p.board,p.turn,p.solution),d=T.analyze(r.board,r.turn,p.turn,{plies:p.plies-1});a.equal(d.status,'proven');a.deepEqual(T.optimal(d,false),d.moves.filter(m=>m.distance===d.distance).map(m=>m.move));a.ok(T.optimal(d,false).length>0);
 }
});
test('tournament browser worker export, zero seed, short and terminal time searches',()=>{
 const c=vm.createContext({performance:{now:()=>0}});vm.runInContext(R.workerSource(),c);const opts={pairs:1,seed:0,depth:2,maxPlies:3,budget:128,openingPlies:6};
 a.deepEqual(JSON.parse(vm.runInContext(`JSON.stringify(QuixoTournament.openings(${JSON.stringify(opts)}))`,c)),R.openings(opts));
 const op=R.openings(opts)[0];const r=R.search('advanced',op.board,op.turn,R.config({...opts,mode:'time',ms:1,budget:512,depth:8}),(()=>{let n=0;const ticks=[0,0,.6,.6,.6,.6];return ()=>ticks[Math.min(n++,5)]})());a.equal(r.attempts,1);a.ok(r.elapsed>=0);
 const b=empty();b.fill(1,0,5);a.throws(()=>R.search('advanced',b,2,R.config({...opts,mode:'time'}),()=>0),/no move/);
 a.throws(()=>R.search('bitboard',b,2,R.config(opts),()=>0),/no move/);
 const immediate=P.find(p=>p.plies===1);for(const assignment of [immediate.turn,3-immediate.turn]){const g=R.game({id:1,board:immediate.board,turn:immediate.turn},assignment,R.config(opts));a.equal(g.reason,'line');a.equal(g.winner,immediate.turn);a.equal(g.outcome,assignment===immediate.turn?'a':'b');a.equal(g.moves.length,1);}
});
test('opening generator survives rejected and duplicate openings with a deep seed',()=>{
 const c={pairs:24,openingPlies:36,seed:0};const os=R.openings(c);a.equal(os.length,c.pairs);for(const o of os){a.equal(o.history.length,c.openingPlies);a.equal(Q.winner(o.board,o.turn),0);}
});
test('terminal child scoring and time-control stopping conditions',()=>{
 const p=P.find(p=>p.plies===1 && Q.legalMoves(p.board,p.turn).some(m=>Q.apply(p.board,p.turn,m).winner===3-p.turn)) || P.find(p=>p.plies===1);
 for(const E of [Q,B,A]){const r=E.bestMove(p.board,p.turn,{depth:8,budget:1});a.equal(r.score,1000000);a.equal(r.depth,1);a.equal(r.nodes,0);}
 const r=S.rank(p.board,p.turn,{depth:2,budget:200000});for(const m of r.moves){const child=Q.apply(p.board,p.turn,m.move);if(child.winner)a.equal(m.score,child.winner===p.turn?1000000:-1000000);}
 const opts=R.config({mode:'time',depth:8,budget:512,ms:1000});const s=R.search('advanced',p.board,p.turn,opts,()=>0);a.equal(s.attempts,1);a.equal(s.score,1000000);
 const op=R.openings({pairs:1,openingPlies:4})[0];const single=R.search('advanced',op.board,op.turn,R.config({...opts,budget:1}),()=>0);a.equal(single.attempts,1);a.ok(single.nodes<=1);
 a.throws(()=>S.rank(empty(),1,{budget:2000001}));a.throws(()=>S.rank(empty(),1,{budget:1.2}));a.throws(()=>S.rank(empty(),1,{depth:1.5}));
});
test('exhausted opening space refuses to publish a partial catalog',()=>{
 a.throws(()=>R.openings({pairs:100,openingPlies:2,seed:1}),/generation exhausted/);
});
