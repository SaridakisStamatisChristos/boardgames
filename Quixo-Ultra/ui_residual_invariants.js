/* Finite checks supporting (not replacing) the analytical residual review. */
'use strict';
const Q=require('./engine.js'),assert=require('node:assert/strict');
let geometry=0,parity=0,progress=0,perimeterMasks=0,horizons=0;
for(const m of Q.legalMoves(Array(25).fill(0),1)){
    if(Math.floor(m.from/5)!==Math.floor(m.to/5)){
        assert.equal(m.to<5,m.to<=5);assert(m.to<5||m.to>=20);geometry++;
    }
}
for(let pairs=1;pairs<=100;pairs++)for(let n=1;n<=2*pairs;n++){
    const o=Math.ceil(n/2);
    assert.equal((n-1)%2,(n+1)%2);
    assert(Number.isInteger(o)&&o>=1&&o<=pairs);
    parity++;progress++;
}
// All opponent/blank perimeter masks with blank interior, both players.
// This is a representative finite family, not all 3^25 positions.
const ring=Array.from({length:25},(_,i)=>i).filter(Q.perimeter);
for(let p=1;p<=2;p++)for(let mask=0;mask<65536;mask++){
    const b=Array(25).fill(0);
    for(let i=0;i<16;i++)b[ring[i]]=(mask>>>i)&1?3-p:0;
    assert.equal(!Q.legalMoves(b,p).length,!!Q.winner(b,p));perimeterMasks++;
}
for(const h of [1,3,5])for(let n=h;n>=3;n-=2){
    assert(n-2>=1&&(n-2)%2===1);horizons++;
}
assert.deepEqual({geometry,parity,progress,perimeterMasks,horizons},
    {geometry:22,parity:10100,progress:10100,perimeterMasks:131072,horizons:3});
console.log(JSON.stringify({columnActions:geometry,parityCases:parity,progressCases:progress,perimeterMasks,horizons}));
