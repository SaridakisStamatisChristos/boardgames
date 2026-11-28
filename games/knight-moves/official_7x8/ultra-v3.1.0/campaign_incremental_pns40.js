'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const E=require('./engine'),P=require('./proof_number40'),{Search}=require('./incremental_pns40');
const ce=require('./evidence/tablebase29/repetition-counterexample.json');
function inputs(){
 const result=[{id:'fresh',input:{state:ce.fresh.state,history:ce.fresh.history},depth:2,ladder:[1,10,40,100]},
 {id:'repeated',input:{state:ce.repeated.state,history:ce.repeated.history},depth:2,ladder:[1,10,40,100]}];
 for(const g of ['queen','straight']){
  const s=E.initial(g),q=E.fastApply(s,E.legal(s).find(m=>m.kind==='block'));
  result.push({id:g+'-opening',input:{state:s},depth:12,ladder:[5000,20000,60000]},
   {id:g+'-first-block',input:{state:q,history:[E.key(s),E.key(q)]},depth:11,ladder:[5000,20000,60000]});
 }
 return result;
}
function campaign(dir){
 fs.mkdirSync(dir,{recursive:true});
 const rows=[],proofs=[];
 for(const q of inputs())for(const mode of ['shortcut','guided']){
  const file=path.join(dir,q.id+'-'+mode+'.json'),opts={depth:q.depth,mode};
  let x=new Search(q.input,opts),previous=0,totalFresh=0,incrementalMs=0,freshMs=0,ioMs=0;
  let outcome='unknown';
  for(const nodes of q.ladder){
   const start=performance.now(),p=x.run({nodes}),searchMs=performance.now()-start;
   const io=performance.now();x.save(file);x=Search.load(file);const checkpointMs=performance.now()-io;
   A.deepEqual(x.proof(),p);A.ok(p.visited>=previous&&p.visited<=nodes);
   const t=performance.now(),fresh=new Search(q.input,opts).run({nodes}),restartMs=performance.now()-t;
   for(const z of [p,fresh]){
    A.equal(P.verify(z),z.result!=='unknown');
    if(z.result!=='unknown'){A.ok(outcome==='unknown'||outcome===z.result);outcome=z.result;}
   }
   totalFresh+=fresh.visited;incrementalMs+=searchMs;freshMs+=restartMs;ioMs+=checkpointMs;
   rows.push({id:q.id,mode,depth:q.depth,nodes,incremental:p.result,fresh:fresh.result,visited:p.visited,
    newNodes:p.visited-previous,priorNodes:previous,freshVisited:fresh.visited,searchMs,restartMs,checkpointMs,checkpointBytes:fs.statSync(file).size});
   proofs.push({id:q.id,mode,kind:'incremental',result:p.result,proof:p},{id:q.id,mode,kind:'fresh',result:fresh.result,proof:fresh});
   previous=p.visited;
  }
  console.log(JSON.stringify({id:q.id,mode,depth:q.depth,visited:previous,restartVisited:totalFresh,savedAllocations:totalFresh-previous,incrementalMs,freshMs,ioMs,outcome,checkpointBytes:fs.statSync(file).size}));
 }
 fs.writeFileSync(path.join(dir,'summary.json'),JSON.stringify(rows,null,2));
 fs.writeFileSync(path.join(dir,'proofs.json'),JSON.stringify(proofs));
}
if(!process.argv[2])throw Error('Usage: node campaign_incremental_pns40.js OUTPUT');
campaign(process.argv[2]);
