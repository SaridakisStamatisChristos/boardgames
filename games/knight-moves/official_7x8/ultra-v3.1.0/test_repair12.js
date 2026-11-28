'use strict';
const test=require('node:test'),A=require('node:assert/strict'),cp=require('node:child_process');
function execute(script){return cp.spawnSync(process.execPath,['-e',script],{cwd:__dirname,encoding:'utf8',timeout:45000,maxBuffer:4e6});}
test('benchmark rejects a bad nonmedian score and an incomplete nonmedian depth',()=>{
 for(const [mod,expr,script,countField] of [['ultra','E.nativeSearch','benchmark_ultra','matched'],['advanced','E.reference.search','benchmark','equalScores']]){
  for(const injection of ['r.score+=1234','r.depth--']){
   const result=execute(`const E=require('./${mod}');let n=0,old=${expr};${expr}=(...a)=>{const r=old(...a);if(++n===2){${injection};r.elapsed=1e6;}return r;};process.argv.push('--smoke');require('./${script}');`);
   A.equal(result.error,undefined);A.equal(result.status,1,result.stderr);const data=JSON.parse(result.stdout);A.equal(data[countField],data.rows.length-1);A.equal(data.rows[0].sameScore,false);A.equal(data.rows[0].allTrials[mod==='ultra'?'wasm':'classic'][0].ms,1e6);
  }
 }
});
test('benchmark rejects malformed native records and illegal native move encodings',()=>{
 for(const transform of ['a[1]=0','a[10]=33','a[4]=-1','a[11]=a[1]+1','a.pop()']){
  const result=execute(`const cp=require('node:child_process'),old=cp.spawnSync;cp.spawnSync=(...args)=>{const r=old(...args);let rows=r.stdout.trim().split('\\n').map(JSON.parse),a=rows[0];${transform};r.stdout=rows.map(JSON.stringify).join('\\n')+'\\n';return r;};process.argv.push('--smoke');require('./benchmark_ultra');`);
  A.equal(result.error,undefined);A.equal(result.status,1,result.stderr);A.match(result.stderr,/Invalid native benchmark move encoding|Native benchmark returned invalid records|Native benchmark variation mismatch/);
 }
});
