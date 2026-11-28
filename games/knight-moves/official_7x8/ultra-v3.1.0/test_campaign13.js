'use strict';
const test=require('node:test'),A=require('node:assert/strict'),cp=require('node:child_process'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const E=require('./engine'),U=require('./ultra'),F=require('./advanced'),P=require('./proof_number'),S=require('./solve'),L=require('./lab'),B=require('./benchmark_check');
const run=script=>cp.spawnSync(process.execPath,['-e',script],{cwd:__dirname,encoding:'utf8',timeout:45000,maxBuffer:8e6});
function failed(r,rx){A.equal(r.error,undefined);A.equal(r.status,1,r.stderr);A.match(r.stderr,rx);}
test('benchmark detects an inferior legal selected move despite correct reported position score',()=>{
 for(const [mod,expr,script,count] of [['ultra','E.nativeSearch','benchmark_ultra','matched'],['advanced','E.reference.search','benchmark','equalScores']]){
  const r=run(`const E=require('./${mod}'),old=${expr};let n=0;${expr}=(s,o)=>{let r=old(s,o);if(++n===2)r.move=E.legal(s).find(m=>m.from===3&&m.to===1);return r};process.argv.push('--smoke');require('./${script}');`);
  A.equal(r.error,undefined);A.equal(r.status,1,r.stderr);const q=JSON.parse(r.stdout);A.equal(q[count],q.rows.length-1);A.equal(q.rows[0].sameScore,false);A(Object.values(q.rows[0].allTrials).flat().some(x=>x.moveValue!==x.score));
 }
});
test('benchmark rejects malformed telemetry, corpus changes, process failures and record count mismatches',()=>{
 for(const [mod,expr,script,outcome] of [['ultra','E.nativeSearch','benchmark_ultra','E.outcome'],['advanced','E.reference.search','benchmark','E.reference.outcome']]){
  for(const injection of ['r.elapsed=NaN','r.elapsed=-1','r.nodes=1.5','r.nodes=-1','r.score=Infinity'])failed(run(`const E=require('./${mod}'),old=${expr};let n=0;${expr}=(s,o)=>{let r=old(s,o);if(++n===2){${injection}}return r};process.argv.push('--smoke');require('./${script}');`),/Invalid .* benchmark telemetry/);
  // Corpus must not silently shrink. Make all opening positions terminal for corpus construction only.
  failed(run(`const E=require('./${mod}');${outcome}=()=>({winner:0});process.argv.push('--smoke');require('./${script}');`),/benchmark corpus changed/);
 }
 for(const [inject,rx] of [['return {error:Error("launch failure")}',/launch failure/],['return {status:1,stderr:""}',/Native benchmark process failed/],['return {status:1,stderr:"test native failure"}',/test native failure/],['return {status:0,stdout:"[]\\n"}',/invalid record count/]])failed(run(`const cp=require('node:child_process');cp.spawnSync=()=>{${inject}};process.argv.push('--smoke');require('./benchmark_ultra');`),rx);
 for(const transform of ['a[1]=8192','a[1]=1.5','a[0]=-1','a[10]=-1','a[10]=0.5','a[3]=0.5','a[a.length-1]=-1','a[a.length-1]=null','rows[0]=null'])failed(run(`const cp=require('node:child_process'),old=cp.spawnSync;cp.spawnSync=(...args)=>{const r=old(...args),rows=r.stdout.trim().split('\\n').map(JSON.parse),a=rows[0];${transform};r.stdout=rows.map(JSON.stringify).join('\\n')+'\\n';return r;};process.argv.push('--smoke');require('./benchmark_ultra');`),/Invalid native benchmark move encoding|Native benchmark returned invalid records/);
});
test('move-value checker validates mate adjustment, rejects incomplete searches and deduplicates repeated move scoring',()=>{
 const s=E.initial(),m=E.legal(s)[0];A.throws(()=>B.moveValue(s,m,1,E.search));for(const q of [{score:NaN,depth:2},{score:100001,depth:2},{score:0,depth:2,stopped:true},{score:0,depth:1}])A.throws(()=>B.moveValue(s,m,3,()=>q),/Incomplete/);
 A.equal(B.moveValue(s,m,3,()=>({score:-99999,depth:1})),99998);A.equal(B.moveValue(s,m,3,()=>({score:99999,depth:1})),-99998);
 let calls=0;const trials=[0,1].map(()=>({move:m,depth:3,score:7,stopped:false}));A(B.verifyTrials(s,trials,3,7,()=>{calls++;return {score:-7,depth:2}}));A.equal(calls,1);A(trials.every(x=>x.moveValue===7));for(const bad of [{depth:2},{score:8},{stopped:true}])A(!B.verifyTrials(s,[{...trials[0],...bad}],3,7,()=>({score:-7,depth:2})));
 const win=E.state([[3,8,17,31,52],[0,2,4,50,54]],[31,54],0,'queen');const w=E.legal(win).find(x=>x.kind==='pass'&&E.goal(0,x.to));A(w);A.equal(B.moveValue(win,w,3,()=>{throw Error('must not search terminal');}),E.MATE-1);
});
test('randomized exact engine and proof properties cover previously surviving arithmetic and geometry mutants',()=>{
 let r=L.rng(319052);for(let i=0;i<100;i++){let s=E.initial(i%2?'straight':'queen',i%2);for(let j=0;j<i%18&&!E.outcome(s);j++){let m=E.legal(s);s=E.apply(s,m[Math.floor(r()*m.length)]);}A.equal(E.key(P.indexPosition(P.positionIndex(s))),E.key(s));const q=E.state(s.blocks.map(b=>b.map(x=>x-x%7+6-x%7)),s.balls.map(x=>x-x%7+6-x%7),s.turn,s.geometry);A.equal(P.symmetryIndex(s),P.symmetryIndex(q));if(E.outcome(s))continue;A.equal(E.evaluate(s),U.nativeEval(s));A.deepEqual(E.legal(s).map(x=>[x.kind,x.from,x.to]).sort(),U.nativeLegal(s).map(x=>[x.kind,x.from,x.to]).sort());if(i%5===0){const opts={depth:3,ms:10000};A.equal(E.search(s,opts).score,U.nativeSearch(s,opts).score);A.equal(F.search(s,opts).score,U.nativeSearch(s,opts).score);}}
 const choose=(n,k)=>{let v=1n;for(let i=1;i<=k;i++)v=v*BigInt(n+1-i)/BigInt(i);return v;};A.equal(P.SPACE,choose(56,5)*choose(51,5)*100n);
});
