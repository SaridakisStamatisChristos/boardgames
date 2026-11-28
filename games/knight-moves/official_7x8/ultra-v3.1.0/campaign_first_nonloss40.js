'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),L=require('./first_nonloss_lab40');
function campaign(dir){
 fs.mkdirSync(dir,{recursive:true});const rows=[];
 const root=E.initial('straight');
 function run(name,rounds,move,expected,budget=L.LIMIT){
  const c=L.solve(E.apply(root,move),{name,rounds,nodes:budget});
  if(expected!==undefined)A.equal(c.value,expected);
  rows.push({move,proof:c});
  console.log(JSON.stringify({name,rounds,move,value:c.value,visited:c.visited,entries:c.entries.length,hits:c.hits,cutoffs:c.cutoffs}));
 }
 const orbits=L.openingOrbits();A.equal(orbits.length,9);
 for(const name of ['rank1','dual1'])for(const m of orbits)run(name,4,m,false);
 const pass={kind:'pass',from:3,to:1};
 for(let k=1;k<=4;k++)run('shadow'+k,k===4?3:2,pass,false);
 run('barrier',4,pass,true);run('barrier',5,pass,undefined);
 fs.writeFileSync(path.join(dir,'certificates.json'),JSON.stringify(rows));
}
if(require.main===module){if(!process.argv[2])throw Error('Usage: node campaign_first_nonloss40.js DIR');campaign(process.argv[2]);}
module.exports={campaign};
