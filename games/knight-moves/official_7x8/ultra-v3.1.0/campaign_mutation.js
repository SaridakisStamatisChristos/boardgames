'use strict';
// Usage: node --expose-internals campaign_mutation.js [mutants/module] [concurrency]
const fs=require('fs'),path=require('path'),os=require('os'),cp=require('child_process'),crypto=require('crypto'),acorn=require('internal/deps/acorn/acorn/dist/acorn');
const root=__dirname,limit=+(process.argv[2]||12),concurrency=+(process.argv[3]||2),out=path.join(root,process.env.KM_MUTATION_OUT||'evidence/campaign13/repair/mutations');fs.mkdirSync(out,{recursive:true});
const map={
 'engine.js':['test_campaign13.js','randomized exact engine'],
 'advanced.js':['test_campaign13.js','randomized exact engine'],
 'ultra.js':['test_ultra.js','Native legal endpoints|NNUE|MCTS|policy|native'],
 'solve.js':['test_forge.js','bounded certificate|retrograde|tablebase'],
 'proof_number.js':['test_campaign13.js','randomized exact engine'],
 'lab.js':['test_repair4.js','legacy research|legacy trainers|tuning schedules'],
 'league.js':['test_repair6.js','fabricated tournament|reserved openings|real complete replay'],
 'research.js':['test_repair10.js','deterministic self-play|fractional native'],
 'parallel.js':['test_repair11.js','real parallel worker|parallel cleanup'],
 'native_parallel.js':['test_repair11.js','real parallel worker|parallel cleanup'],
 'io_guard.js':['test_repair8.js','CLI output alias'],
 'cli.js':['test_repair11.js','malformed match markers'],
 'ultra_cli.js':['test_repair9.js','Ultra CLI accepts'],
 'benchmark.js':['test_repair12.js','benchmark rejects a bad'],
 'benchmark_ultra.js':['test_repair12.js','benchmark rejects malformed native'],
 'build.js':['test_campaign_build.js','standalone build'],
 'benchmark_check.js':['test_campaign13.js','move-value checker'],
};
// UI handled by browser-specific tests, not in this Node mutation population.
const ops={'===':'!==','!==':'===','==':'!=','!=':'==','<':'>=','>':'<=','<=':'>','>=':'<','&&':'||','||':'&&','+':'-','-':'+','*':'/'};
function candidates(src){const ast=acorn.parse(src,{ecmaVersion:'latest',allowHashBang:true});let a=[];function add(n,start,end,text,operator){if(start<end&&src.slice(start,end)!==text)a.push({start,end,text,operator,original:src.slice(start,end)});}function walk(n){if(!n||typeof n!=='object')return;if(['BinaryExpression','LogicalExpression'].includes(n.type)&&ops[n.operator]){let mid=src.slice(n.left.end,n.right.start),i=mid.indexOf(n.operator);if(i>=0)add(n,n.left.end+i,n.left.end+i+n.operator.length,ops[n.operator],n.operator);}
 if(n.type==='UnaryExpression'&&n.operator==='!')add(n,n.start,n.argument.start,' ','!');if(n.type==='Literal'&&typeof n.value==='boolean')add(n,n.start,n.end,String(!n.value),'boolean');
 if(n.type==='IfStatement'||n.type==='ConditionalExpression'){add(n,n.test.start,n.test.end,'true','force-true');add(n,n.test.start,n.test.end,'false','force-false');}
 for(const [k,v] of Object.entries(n))if(k!=='start'&&k!=='end'){if(Array.isArray(v))v.forEach(walk);else if(v&&typeof v==='object')walk(v);}}walk(ast);return a;}
let jobs=[],population={};for(const [file,suite] of Object.entries(map)){let src=fs.readFileSync(path.join(root,file),'utf8'),all=candidates(src);population[file]=all.length;all.sort((a,b)=>crypto.createHash('sha256').update('campaign13:'+file+':'+a.start+':'+a.operator).digest('hex').localeCompare(crypto.createHash('sha256').update('campaign13:'+file+':'+b.start+':'+b.operator).digest('hex')));for(let x of all.slice(0,limit))jobs.push({file,suite,...x});}
const rows=[];fs.writeFileSync(path.join(out,'mutation-plan.json'),JSON.stringify({population,jobs},null,2));
function execute(cwd,args,timeout){return new Promise(resolve=>{let p=cp.spawn(process.execPath,args,{cwd,stdio:['ignore','pipe','pipe'],detached:true}),log='',timed=false;const timer=setTimeout(()=>{timed=true;try{process.kill(-p.pid,'SIGKILL')}catch{}},timeout);p.stdout.on('data',d=>{log=(log+d).slice(-6000)});p.stderr.on('data',d=>{log=(log+d).slice(-6000)});p.on('error',e=>{clearTimeout(timer);resolve({status:null,log:String(e),timed})});p.on('close',(status,signal)=>{clearTimeout(timer);resolve({status,signal,log,timed})});});}
let index=0;async function worker(){const dir=fs.mkdtempSync(path.join(os.tmpdir(),'km-mut-'));try{for(const entry of fs.readdirSync(root)){if(entry.startsWith('independent')||entry==='__pycache__')continue;if(entry==='evidence'){fs.mkdirSync(path.join(dir,entry));for(const f of fs.readdirSync(path.join(root,entry))){if(f==='campaign13')continue;const p=path.join(root,entry,f);fs.cpSync(p,path.join(dir,entry,f),{recursive:true});}continue;}fs.cpSync(path.join(root,entry),path.join(dir,entry),{recursive:true});}
 // Baseline for each test scope; classify infrastructure failures separately.
 const base={};while(index<jobs.length){const j=jobs[index++],f=path.join(dir,j.file),original=fs.readFileSync(path.join(root,j.file),'utf8');const args=['--test','--test-name-pattern='+j.suite[1],j.suite[0]];const key=j.suite.join(':');if(!base[key])base[key]=await execute(dir,args,30000);if(base[key].status!==0||!/# pass [1-9]/.test(base[key].log)){rows.push({...j,result:'baseline-failure',log:base[key].log});fs.appendFileSync(path.join(out,'mutation-results.jsonl'),JSON.stringify(rows.at(-1))+'\n');continue;}
 fs.writeFileSync(f,original.slice(0,j.start)+j.text+original.slice(j.end));const syntax=await execute(dir,['--check',j.file],5000);let run;if(syntax.status!==0)run={result:'invalid-mutant',log:syntax.log};else{let r=await execute(dir,args,20000);run={result:r.timed?'timeout':r.status===0?'survived':r.status!==null?'killed':'infrastructure',log:r.log};}fs.writeFileSync(f,original);if(j.file==='build.js')fs.copyFileSync(path.join(root,'KnightMoves.html'),path.join(dir,'KnightMoves.html'));rows.push({...j,...run});fs.appendFileSync(path.join(out,'mutation-results.jsonl'),JSON.stringify(rows.at(-1))+'\n');if(rows.length%16===0)console.log(rows.length,'/',jobs.length);}}
 finally{fs.rmSync(dir,{recursive:true,force:true});}}
(async()=>{fs.writeFileSync(path.join(out,'mutation-results.jsonl'),'');await Promise.all(Array.from({length:concurrency},worker));let counts={};for(const r of rows)counts[r.result]=(counts[r.result]||0)+1;let summary={population,jobs:jobs.length,counts,rows:rows.map(({log,...r})=>r)};fs.writeFileSync(path.join(out,'mutation-summary.json'),JSON.stringify(summary,null,2));console.log(counts)})().catch(e=>{console.error(e);process.exitCode=1});
