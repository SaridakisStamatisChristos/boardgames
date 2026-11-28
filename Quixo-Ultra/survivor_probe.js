/* Deterministic behavior fingerprint for survivor triage; differences in performance or tie breaking are NOT automatically correctness failures. */
'use strict';const Q=require('./engine'),B=require('./bitboard'),A=require('./advanced'),T=require('./tactical'),S=require('./studio'),C=require('./academy'),R=require('./tournament'),P=require('./puzzles');
const file=process.argv[2];const out=[];const empty=()=>Array(25).fill(0);const openings=()=>R.openings({pairs:10,openingPlies:12,seed:0x9edb38c});
if(['advanced.js','bitboard.js','engine.js'].includes(file)){
 const E=file==='advanced.js'?A:file==='bitboard.js'?B:Q;
 for(const p of [...openings(),...P.filter(p=>p.plies===5).slice(0,6)])for(const opts of [{depth:5,budget:80000},{depth:5,budget:900},{depth:4,budget:8000,tableSize:1},{depth:4,budget:8000,tableSize:0}])out.push(E.bestMove(p.board,p.turn,opts));
}else if(file==='studio.js'){
 for(const p of [...openings().slice(0,5),...P.filter(p=>p.plies===5).slice(0,4)])for(const budget of [500,3000,120000]){const r=S.rank(p.board,p.turn,{depth:4,budget});out.push(r);}
}else if(file==='tactical.js'){
 for(const p of P.filter(p=>p.plies===5))for(const attacker of [1,2])out.push(T.analyze(p.board,p.turn,attacker,{plies:5,budget:300000}));
}else if(file==='academy.js'){
 for(const p of P)out.push(C.key(p.board,p.turn));
}else if(file==='tournament.js'){
 for(const p of openings().slice(0,5))for(const id of ['advanced','no-table','no-pvs','no-symmetry']){for(const opts of [{mode:'nodes',depth:5,budget:5000},{mode:'time',depth:6,budget:1024,ms:1000}])out.push(R.search(id,p.board,p.turn,R.config(opts),()=>0));}
 for(let k=1;k<16;k++){const g=[];for(let i=1;i<=17;i++)for(let c=1;c<=2;c++)g.push({opening:i,aColor:c,outcome:['a','b','unresolved'][(i*i+c*k+i*k)%3],moves:[]});out.push(R.summarize(g,k));}
}
console.log(JSON.stringify(out));
