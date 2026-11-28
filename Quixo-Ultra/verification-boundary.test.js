const {test}=require('node:test'),a=require('node:assert/strict'),Q=require('./engine'),B=require('./bitboard'),A=require('./advanced'),T=require('./tactical'),S=require('./studio'),R=require('./tournament'),P=require('./puzzles');
const empty=()=>Array(25).fill(0);
test('safe edge options, zero-horizon terminal semantics and strict import validation',()=>{
 for(const E of [Q,B,A]){a.throws(()=>E.bestMove(empty(),1,{depth:1,budget:0}));a.throws(()=>E.bestMove(empty(),1,{depth:1,budget:-1}));a.throws(()=>E.bestMove(empty(),1,{depth:1,budget:1.2}));}
 for(const o of [{tableSize:-1},{tableSize:262145},{tableSize:1.2},{symmetry:1},{pvs:0},{ordering:'false'}])a.throws(()=>A.bestMove(empty(),1,o));
 for(const o of [{depth:0},{depth:1.1},{depth:6},{budget:0},{budget:1.2},{budget:2000001}])a.throws(()=>S.rank(empty(),1,o));
 for(const o of [{plies:0},{plies:2},{plies:11},{budget:0},{budget:1.2},{budget:2000001}])a.throws(()=>S.verify(empty(),1,o));
 for(const raw of [null,{},'x'.repeat(4097),'null','{"format":"quixo-custom-v1","plies":1,"position":null}','{"format":"quixo-custom-v1","plies":4}'])a.throws(()=>S.importPuzzle(raw));
 const b=empty();b.fill(1,0,5);a.equal(T.analyze(b,2,1,{plies:0}).distance,0);a.equal(T.analyze(b,2,2,{plies:0}).distance,null);a.equal(T.analyze(empty(),2,2,{plies:0}).distance,null);
 const p=P.find(p=>p.plies===1&&Q.legalMoves(p.board,p.turn).some(m=>Q.apply(p.board,p.turn,m).winner===3-p.turn));a.ok(p);const r=S.rank(p.board,p.turn,{depth:2,budget:120000});a.ok(r.moves.some(m=>m.score===-1000000));a.ok(r.moves.some(m=>m.score===1000000));
});
test('tournament clock boundaries, per-attempt cap, terminal and completed pair accounting',()=>{
 const o=R.openings({pairs:1,openingPlies:4})[0],base=R.config({mode:'time',depth:8,budget:256,ms:1000});const r=R.search('advanced',o.board,o.turn,base,()=>0);a.equal(r.attempts,2);a.ok(r.nodes<=384);a.equal(r.overrun,0);
 const tick=(()=>{let n=0;return ()=>++n*1000;})();const slow=R.search('advanced',o.board,o.turn,base,tick);a.equal(slow.attempts,1);a.ok(slow.overrun>0);
 const c=R.config({pairs:1,depth:2,budget:50,maxPlies:2});let notifications=[];const g=R.game(o,1,c,x=>notifications.push(x));a.equal(g.reason,'move-limit');a.deepEqual(notifications,[{ply:1},{ply:2}]);
 for(const color of [1,2]){const p=P.find(p=>p.plies===1);const game=R.game({id:1,board:p.board,turn:p.turn},color,c);a.equal(game.winner,p.turn);a.equal(game.outcome,p.turn===color?'a':'b');}
 const g0=(opening,aColor,outcome)=>({opening,aColor,outcome,moves:[]});a.equal(R.summarize([g0(1,1,'b'),g0(1,2,'b')]).elo,null);a.equal(R.summarize([g0(1,1,'a'),g0(1,2,'a')]).elo,null);a.equal(R.summarize([g0(1,1,'a'),g0(1,2,'b')]).elo,0);
});
test('expanded mutation edges: perimeter, exact budget limits, strict codecs and storage',()=>{
 for(let i=-1;i<=26;i++){const expected=i>=0&&i<25&&(i<5||i>=20||i%5===0||i%5===4);a.equal(Q.perimeter(i),expected);}
 const b=empty();a.doesNotThrow(()=>A.bestMove(b,1,{depth:8,budget:1}));a.doesNotThrow(()=>S.rank(b,1,{depth:1,budget:2000000}));
 for(const o of [{plies:-1},{plies:10},{plies:1.2},{budget:0},{budget:1.2}])a.throws(()=>T.analyze(b,1,1,o));
 for(const n of [1,2,7,23]){const r=T.analyze(b,1,1,{plies:9,budget:n});a.equal(r.status,'unknown');a.equal(r.nodes,n);}
 const p=P.find(p=>p.plies===3);const proof=T.analyze(p.board,p.turn,p.turn,{plies:3});a.deepEqual(T.optimal(proof),[p.solution]);
 const d=T.analyze(b,1,2,{plies:1});a.ok(T.optimal(d,false).length>0);a.deepEqual(T.optimal(d),[]);
 const terminal=b.slice();terminal.fill(1,0,5);terminal.fill(2,20,25);for(const turn of [1,2])a.equal(S.rank(terminal,turn).winner,turn);
 const payload=JSON.stringify({format:'quixo-custom-v1',position:S.encode(b,2),plies:1});a.equal(S.importPuzzle(payload).turn,2);a.equal(S.importPuzzle(payload+' '.repeat(4096-payload.length)).turn,2);a.throws(()=>S.importPuzzle(payload+' '.repeat(4097-payload.length)));
 const C=require('./academy');const bad=['3'.repeat(25),'0'.repeat(24),'0'.repeat(26),'x',''];for(const k of bad){a.throws(()=>C.open({getItem:()=>null,setItem(){}}).mark(k));a.equal(C.decode(JSON.stringify({version:1,solved:[k]})).size,0);}
 const raw=JSON.stringify({version:1,solved:[P[0].key]});a.equal(C.decode(raw+' '.repeat(1000001-raw.length)).size,0);a.equal(C.decode(raw+' '.repeat(1000000-raw.length)).size,1);a.equal(C.open({getItem(){throw Error()},setItem(){}}).persistent,false);
 const vm=require('node:vm'),ctx=vm.createContext({});vm.runInContext(S.workerSource(),ctx);ctx.b=b;const ref=S.rank(b,1,{depth:1});a.deepEqual(JSON.parse(vm.runInContext('JSON.stringify(QuixoStudio.rank(b,1,{depth:1}))',ctx)),ref);
});
test('advanced cache, ablations and mate score properties on nontrivial search depths',()=>{
 const p=R.openings({pairs:3,openingPlies:12,seed:791});let hit=0,entries=0,research=0;
 for(const o of [...p,...P.filter(p=>p.plies===3).slice(0,3)]){const opts={depth:4,budget:200000};const ref=B.bestMove(o.board,o.turn,opts);for(const t of [0,1,7,32768]){const r=A.bestMove(o.board,o.turn,{...opts,tableSize:t});a.equal(r.score,ref.score||0);a.equal(r.depth,ref.depth);a.ok(r.stats.entries<=t);if(t){hit+=r.stats.hits;entries+=r.stats.entries;research+=r.stats.researches;}}
 const q=A.bestMove(o.board,o.turn,opts),explicit=A.bestMove(o.board,o.turn,{...opts,pvs:true,symmetry:true,ordering:true});a.deepEqual(q,explicit);}
 a.ok(hit>0&&entries>0&&research>0,{hit,entries,research});
 const o=p[0],opts={depth:4,budget:200000},c=R.config({...opts,mode:'nodes'});for(const [id,override] of [['no-table',{tableSize:0}],['no-symmetry',{symmetry:false}],['no-pvs',{pvs:false}],['no-ordering',{ordering:false}]]){const actual=R.search(id,o.board,o.turn,c,()=>0),expected=A.bestMove(o.board,o.turn,{...opts,...override});a.deepEqual(actual.stats,expected.stats);a.equal(actual.nodes,expected.nodes);a.equal(actual.score,expected.score);}
});
test('tournament unresolved scoring, seeded bootstrap, tactic labels and time accounting',()=>{
 const g=(opening,aColor,outcome)=>({opening,aColor,outcome,moves:[]});const games=[g(1,1,'a'),g(1,2,'a'),g(2,1,'b'),g(2,2,'b'),g(3,1,'unresolved'),g(3,2,'a'),g(4,1,'b'),g(4,2,'unresolved')];const s=R.summarize(games,13);a.equal(s.score,.5);a.equal(s.elo,0);a.equal(s.resolvedScore,.5);a.equal(R.summarize([g(1,1,'unresolved')]).score,.5);
 const o=R.openings({pairs:1,openingPlies:4})[0];let t=0;const r=R.search('advanced',o.board,o.turn,R.config({mode:'time',ms:1,budget:128,depth:8}),()=>t+=10);a.ok(r.overrun>0);let n=0;const z=R.search('advanced',o.board,o.turn,R.config({mode:'nodes',ms:1,budget:128,depth:8}),()=>n+=10);a.equal(z.overrun,0);
 const result=R.tactics('advanced',{depth:1,budget:100});for(const [i,x] of result.items.entries())a.equal(x.correct,x.move.from===P[i].solution.from&&x.move.to===P[i].solution.to);
});
test('terminal-priority fallback and mate distance match independent array reference',()=>{
 for(const p of P.filter(p=>p.plies===1).slice(0,8))for(const E of [Q,B,A]){const r=E.bestMove(p.board,p.turn,{depth:8,budget:1});a.equal(r.score,1000000);a.equal(r.depth,1);a.equal(r.nodes,0);a.deepEqual(r.move,p.solution);}
 for(const p of P.filter(p=>p.plies===3).slice(0,8)){const r=Q.apply(p.board,p.turn,p.solution);const opts={depth:3,budget:100000},ref=Q.bestMove(r.board,r.turn,opts);a.equal(ref.score,-999999);a.deepEqual(B.bestMove(r.board,r.turn,opts),ref);a.equal(A.bestMove(r.board,r.turn,opts).score,ref.score);}
 for(const p of P.filter(p=>p.plies===5).slice(0,3)){const opts={plies:5,budget:1000000};const r=T.analyze(p.board,p.turn,p.turn,opts),ref=require('./tactical-reference').analyze(p.board,p.turn,p.turn,opts);a.deepEqual(r.moves,ref.moves);a.equal(r.distance,5);a.deepEqual(T.optimal(r),[p.solution]);}
 const raw={format:'bogus',position:S.encode(empty(),1),plies:1};a.throws(()=>S.importPuzzle(JSON.stringify(raw)),/Invalid custom puzzle/);a.throws(()=>S.verify(empty(),1,{budget:1.2}),/Invalid puzzle options/);
});
