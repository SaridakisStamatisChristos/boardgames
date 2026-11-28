'use strict';
const fs=require('node:fs'),{spawnSync}=require('node:child_process'),{Graph}=require('./external40');
function audit(file){
 const p=spawnSync(process.env.PYTHON||'python',['audit_external40.py',file],{cwd:__dirname,stdio:'inherit'});
 if(p.status!==0)throw Error('Independent graph audit failed');
}
const [file,roots,depth,limit,budget,pages]=process.argv.slice(2);
if(!file||!roots||[depth,limit,budget,pages].some(x=>!/^\d+$/.test(x??'')))throw Error('Usage: node external_cli40.js DB ROOTS_JSON DEPTH LIMIT EXPANSIONS MAX_PAGES');
const target=require('node:path').resolve(file),rs=JSON.parse(fs.readFileSync(roots,'utf8'));
if(fs.existsSync(target)){
 // Open/close first so SQLite can recover a hot rollback journal before a read-only audit.
 const g=new Graph(target,rs,{depth:Number(depth),limit:Number(limit),maxPages:Number(pages)});g.close();
 audit(target);
}
const g=new Graph(target,rs,{depth:Number(depth),limit:Number(limit),maxPages:Number(pages)});
let result;
try{result=g.run({maxExpansions:Number(budget)});}finally{g.close();}
audit(target);
console.log(JSON.stringify(result));
