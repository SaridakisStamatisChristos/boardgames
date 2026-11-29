'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),L=require('./first_nonloss_lab40'),C=require('./barrier_closure40'),
 N=require('./barrier_lemma40'),R=require('./exact_barrier_rank40'),T=require('./anticipatory_threat40');
const fixture=(W,B,balls)=>E.state([W,B],balls,1,'straight');
const first=()=>fixture([3,16,22,23,24],[28,29,30,31,32],[3,30]);
const second=()=>fixture([3,22,23,24,25],[7,29,30,31,32],[3,31]);
const escape=()=>fixture([24,25,39,44,52],[17,29,35,37,47],[39,29]);
function campaign(dir){
 fs.mkdirSync(dir,{recursive:true});
 const records=[],probes=[];
 function run(id,q,opts,expected){
  const c=C.solve(q,opts);A.equal(c.value,expected);
  records.push({id,proof:c});
  const {entries,...lemma}=c.lemma||{};
  console.log(JSON.stringify({id,value:c.value,reason:c.reason,...c.stats,lemma:c.lemma?{...lemma,entries:entries.length}:null}));
  return c;
 }
 const f=first(),s=second(),x=escape();
 const neg=run('compatible-first',f,{lemmaRounds:3},false);
 A.equal(neg.entries.length,495);A.equal(neg.lemma.imported,495);
 const small=run('fail-first-order',f,{lemmaRounds:3,lemmaPressure:true},false);
 A.equal(small.entries.length,47);A.equal(small.lemma.imported,47);
 function probe(id,q,opts,expected){
  const n=N.create(C.terminal,opts),p=n.probe(q);A.equal(p.value,expected);
  const rec={id,state:q,options:opts,value:p.value,stats:n.stats,
   entries:p.entries.map(({key,rank,black})=>({key,rank,black}))};
  probes.push(rec);console.log(JSON.stringify({...rec,entries:rec.entries.length}));return rec;
 }
 probe('second-round-three',s,{rounds:3},true);
 const u=probe('second-round-four',s,{rounds:4},null);
 A.equal(u.stats.proved,4000);
 probe('scoring-escape',x,{rounds:1},true);
 const restricted=R.solve(x,1);A.equal(restricted.value,false);
 const black={kind:'block',from:17,to:22},z=E.apply(x,black);
 const white={kind:'pass',from:39,to:52},y=E.apply(z,white);
 A.equal(E.winner(y),0);A.equal(T.barrier(y),false);
 A.equal(E.legal(z).every(a=>!T.barrier(E.apply(z,a))),true);
 const p=run('expansion-import-cap',f,{expansions:1,lemmaRounds:3},null);
 A.equal(p.lemma.skippedImports,1);A.equal(p.lemma.imported,0);
 const b=run('state-import-cap',f,{states:1,lemmaRounds:3},null);
 A.equal(b.reason,'state-budget');A.equal(b.lemma.skippedImports,1);
 const v=run('probe-visit-cap',f,{expansions:3,lemmaRounds:3,lemmaVisits:1},null);
 A.equal(v.lemma.visits,1);A.equal(v.lemma.imported,0);
 run('mirror-base',E.initial('straight',1),{lemmaRounds:2},true);
 const root=E.initial('straight'),orbits=L.openingOrbits(),q=E.apply(root,orbits[0]);
 A.equal(orbits.length,9);
 for(const rounds of [0,1,2]){
  const c=run('comparison-'+rounds,q,{expansions:400,lemmaRounds:rounds},null);
  A.equal(c.stats.invalidated,[168,168,320][rounds]);
 }
 const opening=[];
 for(const [i,m] of orbits.entries()){
  const c=run('opening-'+m.kind+':'+m.from+':'+m.to,E.apply(root,m),
   {expansions:i===0?4000:1000,lemmaRounds:2},null);
  opening.push(c);
 }
 const summary={openingQueries:opening.length,expansions:opening.reduce((n,x)=>n+x.stats.expanded,0),
  invalidated:opening.reduce((n,x)=>n+x.stats.invalidated,0),imported:opening.reduce((n,x)=>n+x.lemma.imported,0),
  registered:opening.reduce((n,x)=>n+x.stats.registered,0),unknown:opening.filter(x=>x.value===null).length};
 A.deepEqual(summary,{openingQueries:9,expansions:12000,invalidated:4544,imported:3336,registered:71988,unknown:9});
 fs.writeFileSync(path.join(dir,'lemma.json'),JSON.stringify({summary,records,probes,escape:{state:x,black,white,restricted}}));
 console.log(JSON.stringify(summary));
}
if(require.main===module){
 if(process.argv.length!==3)throw Error('Usage: node campaign_barrier_lemma40.js DIR');
 campaign(process.argv[2]);
}
module.exports={campaign};
