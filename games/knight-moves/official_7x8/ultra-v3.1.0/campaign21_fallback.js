'use strict';
// Directly test compatibility fallbacks and two deliberately defensive internal contracts.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const root=__dirname,out=path.resolve(process.env.KM_RESOLUTION_OUT??path.join(root,'evidence/campaign21')),jobs=JSON.parse(fs.readFileSync(path.join(root,'evidence/campaign20/unresolved-mutations.json'),'utf8'));
const historic=fs.readFileSync(path.join(root,'evidence/campaign19/baseline-core/engine.js'),'utf8'),current=fs.readFileSync(path.join(root,'engine.js'),'utf8');
const groups={0:'global',1:'global',2:'global',16:'queue',41:'clock',86:'pv'};
function test(src,group){let phase='setup';try{
 if(group==='global'){
  // In a classic script with no globalThis binding, use the script receiver.
  const a=vm.createContext({globalThis:undefined});phase='test';vm.runInContext(src,a,{timeout:1000});if(a.KnightEngine.initial().balls.join(',')!=='3,52')throw Error('contract: legacy global fallback');
  // A strict module-like wrapper has undefined `this`; the modern global binding must win.
  const b=vm.createContext({});vm.runInContext('(function(){"use strict";\n'+src+'\n}).call(undefined)',b,{timeout:1000});if(b.KnightEngine.initial().balls.join(',')!=='3,52')throw Error('contract: globalThis precedence');
 }else{
  if(group==='queue'){
   const anchor='queue.push(next);';if(src.split(anchor).length!==2)throw Error('queue anchor drift');src=src.replace(anchor,'{if(goal(p,b))throw Error("contract: terminal pass endpoint must not be queued");queue.push(next);}');
  }
  if(group==='pv'){
   const anchor='let e=tt.get(key(pos));if(';if(src.split(anchor).length!==2)throw Error('PV anchor drift');src=src.replace(anchor,'let e=tt.get(key(pos));if(globalThis.__fault&&e&&d===3&&i===1)e={...e,move:null};if(');
  }
  const c=vm.createContext({module:{exports:{}},__fault:false});phase='test';vm.runInContext(src,c,{timeout:1000});
  const script=group==='queue'?`let E=module.exports,s=E.state([[0,8,16,49,51],[1,2,3,4,55]],[0,55],0);if(!E.routes(s,0).some(p=>E.goal(0,p.at(-1))))throw Error('contract: missing scoring route');`:group==='clock'?`Date.now=()=>100;let E=module.exports,r=E.search(E.initial(),{depth:1,ms:1000,nodes:10000});if(!r.move||r.depth!==1||r.elapsed!==0)throw Error('contract: missing performance fallback');`:`let E=module.exports,s=E.initial(),o={depth:3,nodes:100000,ms:60000};Date.now=()=>100;let a=E.search(s,o);if(a.pv.length!==3)throw Error('fixture: full PV');globalThis.__fault=true;let b=E.search(s,o);if(b.score!==a.score||b.pv.length!==1)throw Error('contract: missing-move cache entry must not extend PV');`;
  vm.runInContext(script,c,{timeout:10000});
 }
 return {result:'survived'};
 }catch(e){return {result:e.code==='ERR_SCRIPT_EXECUTION_TIMEOUT'?'timeout':phase==='setup'?'harness-error':'killed',phase,error:String(e.message||e)};}}
const cal={};for(const g of new Set(Object.values(groups))){cal[g]={historical:test(historic,g),current:test(current,g)};console.log(g,cal[g]);}fs.writeFileSync(path.join(out,'fallback-calibration.json'),JSON.stringify(cal,null,2));
let results=[];for(const [i,g] of Object.entries(groups)){let m=jobs[Number(i)].mutation;if(m.file!=='engine.js'||crypto.createHash('sha256').update(historic).digest('hex')!==m.source_sha256||historic.slice(m.start,m.end)!==m.original)throw Error('source drift');let result=cal[g].historical.result==='survived'&&cal[g].current.result==='survived'?test(historic.slice(0,m.start)+m.text+historic.slice(m.end),g):{result:'uncalibrated'};results.push({index:Number(i),group:g,...m,...result});}fs.writeFileSync(path.join(out,'fallback-results.jsonl'),results.map(x=>JSON.stringify(x)).join('\n')+'\n');console.log(results.map(x=>[x.index,x.result,x.error]));
