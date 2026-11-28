'use strict';
const test=require('node:test'),A=require('node:assert/strict'),E=require('./ultra'),R=E.reference,L=require('./lab'),S=require('./solve'),X=require('./research'),G=require('./league');
const t=entries=>({version:1,rule:'no repetition adjudication',entries,closed:false});
test('terminal-seeded tablebase certification rejects unsupported labels and certifies real witnesses',()=>{
 let s=E.initial(),m=E.legal(s)[0],q=E.apply(s,m),k=E.key(s),j=E.key(q);
 let result=S.probe(s,t({[k]:'win',[j]:'loss'}));A.equal(result.claimedValue,'win');A.equal(result.value,'unknown');A.equal(result.verified,false);A.equal(result.move,null);
 A.equal(S.probe(s,{...t({[k]:'draw'}),closed:true}).value,'unknown');
 let w=E.state([[0,8,16,49,51],[1,2,3,4,55]],[0,55],0),a=E.legal(w).find(m=>m.kind==='pass'&&E.goal(0,m.to)),z=E.apply(w,a);
 result=S.probe(w,t({[E.key(w)]:'win',[E.key(z)]:'loss'}));A.equal(result.value,'win');A(result.verified);A.equal(E.winner(E.apply(w,result.move)),0);
 A.throws(()=>S.probe(s,t({'bad-key':'win'})));A.throws(()=>S.probe(w,t({[E.key(w)]:'unknown',[E.key(z)]:'win'})));A.throws(()=>S.probe(w,{...t({}),closed:1}));
 let rt=S.retrograde(w,{limit:200,exportTable:true});A(S.probe(w,rt).verified);
});
test('paired gate rejects actual symmetry-equivalent opening collisions and forged opening metadata',()=>{
 const fixture=require('./test_openings').openingFixture,rows=Array.from({length:24},(_,i)=>({...fixture(i>>1),side:i%2,winner:i%2,reason:'goal'})),d={pairs:12,results:rows,wins:24,losses:0,draws:0,capped:0};A(G.promotionSummary(d).accepted);
 const a={seed:1,geometry:'queen',first:0,opening:X.openingKey(1,'queen',0)},b={...a,seed:29,opening:X.openingKey(29,'queen',0)};A.equal(a.opening,b.opening);
 let q=structuredClone(d);for(let i=0;i<4;i++)Object.assign(q.results[i],i<2?a:b);A(!G.promotionSummary(q).accepted);
 for(let mutate of [q=>q.results[0].opening='fake',q=>q.results[1].first^=1,q=>{delete q.results[0].opening;delete q.results[1].opening;}]){q=structuredClone(d);mutate(q);A(!G.promotionSummary(q).accepted);}
 let real=X.duel('native','native',{pairs:2,seed:1700000,depth:1,plies:5});for(let r of real.results)A.equal(r.opening,X.openingKey(r.seed,r.geometry,r.first));
});
test('legacy research uses canonical replay output rather than unchecked serialized block order',()=>{
 let g=require('./evidence/ultra-games.json').find(g=>g.reason!=='ply cap'),bad=structuredClone(g);for(let s of bad.positions)for(let side of s.blocks)side.reverse();for(let m of bad.moves)if(m.kind==='pass')delete m.path;
 A.deepEqual(L.auditGames([bad])[0].positions,g.positions);A.deepEqual(L.book([bad],1),L.book([g],1));A.equal(L.auditGames([g,bad]).length,1);
});
test('legacy train and mining splits deduplicate reflected and rotated color-swapped trajectories',()=>{
 let g=require('./evidence/ultra-games.json').find(g=>g.reason!=='ply cap'),mirror=x=>x-x%7+6-x%7;
 function transform(f,swap){let q=structuredClone(g);q.first^=swap;if(q.winner!==null)q.winner^=swap;for(let s of q.positions){s.blocks=s.blocks.map(side=>side.map(f));s.balls=s.balls.map(f);s.turn^=swap;if(swap){s.blocks.reverse();s.balls.reverse();}}for(let m of q.moves){m.from=f(m.from);m.to=f(m.to);if(m.path)m.path=m.path.map(f);}return q;}
 let a=transform(mirror,0),b=transform(x=>55-x,1);A.equal(L.auditGames([g,a,b]).length,3);A.equal(L.trainingGames([g,a,b]).length,1);A.deepEqual(L.samples([g,a,b]),L.samples([g]));
});
test('397 randomized nonterminal positions: exact engines, persistent cache and repetition vs independent minimax',()=>{
 const rng=L.rng(157413);let checked=0,bruteChecked=0;
 function brute(s,d,ply,counts){const o=R.outcome(s);if(o)return o.winner===s.turn?R.MATE-ply:-R.MATE+ply;if(counts&&(counts.get(R.key(s))||0)>=3)return 0;let moves=R.legal(s);if(moves.some(m=>m.kind==='pass'&&R.goal(s.turn,m.to)))return R.MATE-ply-1;if(!d)return R.evaluate(s);let v=-Infinity;for(let m of moves){let q=R.apply(s,m),k=R.key(q),n=counts?.get(k)||0;if(counts)counts.set(k,n+1);v=Math.max(v,-brute(q,d-1,ply+1,counts));if(counts){if(n)counts.set(k,n);else counts.delete(k);}}return v;}
 for(let i=0;i<500;i++){let xs=Array.from({length:56},(_,i)=>i);for(let j=55;j>0;j--){let k=Math.floor(rng()*(j+1));[xs[j],xs[k]]=[xs[k],xs[j]];}let s;try{s=E.state([xs.slice(0,5),xs.slice(5,10)],[xs[0],xs[5]],i%2,i%4<2?'queen':'straight');}catch{continue;}if(E.outcome(s))continue;let ms=E.legal(s),history=[E.key(s)];if(i%3===0){let q=E.apply(s,ms[Math.floor(rng()*ms.length)]);history.unshift(E.key(q),E.key(q));}let opts={depth:2,ms:10000,...(i%3===0?{history}:{})};let a=R.search(s,opts),b=E.forge.search(s,opts),c=E.nativeSearch(s,{...opts,keepCache:true});A.equal(a.score+0,b.score+0);A.equal(a.score+0,c.score+0);for(let r of [a,b,c]){A(r.depth===2||Math.abs(r.score)>99000);R.normalize(s,r.move);}if(checked%12===0){let counts=opts.history?new Map():null;if(counts)for(let k of history)counts.set(k,(counts.get(k)||0)+1);A.equal(c.score+0,brute(s,c.depth,0,counts)+0);let q=R.apply(s,c.move),k=R.key(q);if(counts)counts.set(k,(counts.get(k)||0)+1);A.equal(c.score+0,-brute(q,c.depth-1,1,counts)+0);bruteChecked++;}checked++;}A.equal(checked,397);A.equal(bruteChecked,34);
});
