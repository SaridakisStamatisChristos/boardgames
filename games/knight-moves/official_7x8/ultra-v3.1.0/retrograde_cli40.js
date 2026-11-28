'use strict';
const {spawnSync}=require('node:child_process'),path=require('node:path'),{Retrograde}=require('./retrograde40');
const [file,units,pages='524288']=process.argv.slice(2);
if(!file||!/^\d+$/.test(units??'')||!/^\d+$/.test(pages))throw Error('Usage: node retrograde_cli40.js GRAPH_DB MAX_UNITS [MAX_PAGES]');
const target=path.resolve(file),opts={maxPages:Number(pages)};
function audit(){
 const p=spawnSync(process.env.PYTHON||'python',['audit_retrograde40.py',target],{cwd:__dirname,encoding:'utf8'});
 if(p.status!==0)throw Error(p.stderr||'Independent audit failed');return JSON.parse(p.stdout);
}
let r=new Retrograde(target,opts);r.close();audit();
r=new Retrograde(target,opts);try{r.run({maxUnits:Number(units)});}finally{r.close();}
console.log(JSON.stringify(audit()));
