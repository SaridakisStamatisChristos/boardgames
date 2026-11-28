'use strict';
const A=require('node:assert/strict'),E=require('./engine'),F=require('./advanced'),U=require('./ultra'),P=require('./proof_number'),S=require('./solve'),L=require('./lab'),fs=require('fs');
const rng=L.rng(630219),pick=a=>a[Math.floor(rng()*a.length)],id=m=>`${m.kind}:${m.from}:${m.to}`,set=ms=>ms.map(id).sort();let counts={boards:0,transitions:0,transforms:0,invalid:0,searches:0,proofs:0};
function trans(s,f,swap){return E.state((swap?s.blocks.slice().reverse():s.blocks).map(b=>b.map(f)),(swap?s.balls.slice().reverse():s.balls).map(f),swap?1-s.turn:s.turn,s.geometry)}
for(let i=0;i<2400;i++){
 let s=E.initial(i%2?'straight':'queen',(i>>1)%2);for(let j=0,n=i%50;j<n&&!E.outcome(s);j++)s=E.apply(s,pick(E.legal(s)));
 const k=E.key(s),m=E.legal(s); A.deepEqual(set(m),set(F.fastLegal(s)));A.deepEqual(set(m),set(U.nativeLegal(s)));A.equal(E.key(P.indexPosition(P.positionIndex(s))),k);counts.boards++;
 if(!E.outcome(s)){A.equal(E.evaluate(s),U.nativeEval(s));for(const [f,swap] of [[x=>x-x%7+6-x%7,false],[x=>55-x,true]]){const t=trans(s,f,swap);A.deepEqual(set(m.map(x=>({...x,from:f(x.from),to:f(x.to)}))),set(E.legal(t)));A.equal(E.evaluate(s),E.evaluate(t));A.equal(P.symmetryIndex(s),P.symmetryIndex(t));counts.transforms++;}}
 for(const a of m.slice(0,4)){const t=E.apply(s,a);A.equal(E.key(s),k);A.equal(t.turn,1-s.turn);A.equal(new Set(t.blocks.flat()).size,10);A(t.blocks.every((b,i)=>b.includes(t.balls[i])));counts.transitions++;}
 if(m.length){for(const x of [null,{kind:'block',from:56,to:1},{...m[0],to:-1},{kind:'other',from:m[0].from,to:m[0].to}]){A.throws(()=>E.apply(s,x));counts.invalid++;}
 if(i%20===0){const opts={depth:2,ms:10000};const a=E.search(s,opts),b=F.search(s,opts),c=U.nativeSearch(s,opts);A.equal(a.score,b.score);A.equal(a.score,c.score);counts.searches+=3;}
 if(i%40===0){const a=S.solve(s,{depth:2,nodes:3000}),b=P.proofNumber(s,{depth:2,nodes:3000});if(a.result!=='unknown'&&b.result!=='unknown')A.equal(a.result,b.result);if(b.result!=='unknown')A(S.verify(b));counts.proofs++;}}
}
fs.writeFileSync('evidence/campaign13/properties.json',JSON.stringify(counts,null,2));console.log(counts);
