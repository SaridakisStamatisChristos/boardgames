'use strict';
const test=require('node:test'),A=require('node:assert/strict'),cp=require('node:child_process'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const E=require('./engine'),U=require('./ultra'),P=require('./proof_number'),S=require('./solve'),L=require('./lab');
const run=(script,args,opts={})=>cp.spawnSync(process.execPath,[path.join(__dirname,script),...args],{cwd:opts.cwd||__dirname,encoding:'utf8',timeout:90000,maxBuffer:8e6});
function good(r){A.equal(r.error,undefined);A.equal(r.status,0,r.stderr);return r.stdout;}
function bad(r,rx){A.equal(r.error,undefined);A.equal(r.status,1,r.stderr);if(rx)A.match(r.stderr,rx);}
test('CLI branches: empty command, invalid and omitted controls, optional match history, raw and wrapped weights',()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'km13-cli-'));try{const write=(name,x)=>{const f=path.join(dir,name);fs.writeFileSync(f,JSON.stringify(x));return f;};const match=write('match.json',{version:1,geometry:'queen',first:0,moves:[]});const history=write('history.json',{version:1,geometry:'queen',first:0,moves:[],settings:{drawRule:true}});const nil=write('null.json',null);const book=write('book.json',require('./opening-book.json'));const w=write('weights.json',require('./advanced').weights||[40,36,9,5,2,3,2,3,420]);const wrapped=write('wrapped.json',{weights:JSON.parse(fs.readFileSync(w))});
  for(const cli of ['cli.js','ultra_cli.js']){A.match(good(run(cli,[],{cwd:dir})),/search/i);for(const n of ['0','1.5','NaN','9999999'])bad(run(cli,cli==='cli.js'?['search',n,'100']:['search','native',n,'100']),/Invalid numeric/);const args=cli==='cli.js'?['search','1','10000']:['search','native','1','10000'];A(JSON.parse(good(run(cli,[...args,match]))).move);bad(run(cli,[...args,nil]));}
  A.equal(JSON.parse(good(run('cli.js',['book-move',book,history]))),null);
  // Use real model weight format from existing tune fixture if available.
  const valid=Array.isArray(JSON.parse(fs.readFileSync(w)))&&JSON.parse(fs.readFileSync(w)).length===9;
  if(valid){for(const f of [w,wrapped]){const r=run('cli.js',['search-weights',f,'1','10000']);if(r.status===0)A(JSON.parse(r.stdout).move);else A.match(r.stderr,/weights/i);}}
  const no=write('empty-games.json',[]);bad(run('cli.js',['train',no,path.join(dir,'model.json'),'1']),/multiple games|games/i);
  bad(run('ultra_cli.js',['search','no-such-profile','1','100']),/Unknown engine/);bad(run('ultra_cli.js',['parallel','1','1000','1',match,'2']),/Invalid parallel/);
  A(JSON.parse(good(run('ultra_cli.js',['parallel','1','1000','1',history,'0']))).move);
  const proof=path.join(dir,'proof.json');A.equal(JSON.parse(good(run('ultra_cli.js',['pns','0','1',match,proof]))).result,'unknown');bad(run('ultra_cli.js',['verify',proof]));
  A(JSON.parse(good(run('ultra_cli.js',['timed-duel','native','native','1','1','393011']))).results.length===2);
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
});
test('proof verifier failure propagates; bounded proof never claims unknown is a loss',()=>{
 const s=E.state([[3,8,17,31,52],[0,2,4,50,54]],[31,54],0,'queen');A.equal(P.proofNumber(s,{depth:2,nodes:1000}).result,'win');const old=S.verify;try{S.verify=()=>false;A.throws(()=>P.proofNumber(s,{depth:2,nodes:1000}),/certificate failed independent replay/);}finally{S.verify=old;}
 for(const v of [null,undefined,{},[],true,1.1,'01','+1','-1',P.SPACE])A.throws(()=>P.indexPosition(v));A.equal(P.indexPosition(0).geometry,'straight');A.equal(P.indexPosition('1').geometry,'queen');A.equal(P.indexPosition(2n).turn,1);
 for(const geometry of ['queen','straight']){let q=E.initial(geometry);A.equal(P.proofNumber(q,{depth:4,nodes:1}).result,'unknown');A.equal(P.proofNumber(q,{depth:0,nodes:1}).result,'unknown');}
});
test('benchmark full-depth execution validates all trials; empty move-list corpus branch is safe',()=>{
 for(const file of ['benchmark.js','benchmark_ultra.js']){const r=run(file,[]);const data=JSON.parse(good(r));A(data.rows.every(x=>x.sameScore));A.equal(data.options.depth,5);A(!data.method.startsWith("Smoke;"));}
 for(const [mod,expr,file] of [['ultra','E.legal','benchmark_ultra'],['advanced','E.reference.legal','benchmark']]){const r=cp.spawnSync(process.execPath,['-e',`const E=require('./${mod}'),old=${expr};let n=0;${expr}=(...a)=>++n===1?[]:old(...a);process.argv.push('--smoke');require('./${file}');`],{cwd:__dirname,encoding:'utf8',timeout:90000,maxBuffer:8e6});A(JSON.parse(good(r)).rows.every(x=>x.sameScore));}
});
