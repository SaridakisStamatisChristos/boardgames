'use strict';
const {test}=require('node:test'),A=require('node:assert/strict'),E=require('./engine'),T=require('./tablebase29');
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),{spawnSync}=require('node:child_process');
const fixture=()=>E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,'queen');
function cycle(){const s=fixture(),m={kind:'block',from:6,to:19},n={kind:'block',from:2,to:17};const q=E.apply(s,m),a=E.apply(q,n),b=E.apply(a,{...m,from:19,to:6}),c=E.apply(b,{...n,from:17,to:2});A.equal(E.key(c),E.key(s));return {s,q,h:[q,a,b,c,q,a,b,c].map(E.key)};}
const clone=structuredClone;
test('terminal closure and open frontier never becomes draw',()=>{
 const s=fixture(),q=E.apply(s,E.legal(s)[0]),goal=E.apply(q,E.legal(q).find(m=>m.kind==='pass'&&E.goal(q.turn,m.to)));let t=T.build([goal],{depth:0,limit:1});A.equal(t.closed,true);A.equal(T.probe(goal,t).value,'loss');A.equal(T.openTable(t).live({state:goal}).source,'terminal');A.equal(T.openTable(t).live({state:goal}).value,'loss');A.equal(T.prove({state:goal},{depth:0,nodes:1}).result,'loss');
 let f=T.build([s],{depth:0,limit:1});A.equal(f.closed,false);A.equal(f.counts.unknown,1);A.equal(T.probe(s,f).value,'unknown');A.equal(T.openTable(f).live({state:s}).source,'outside certified domain');A.equal(T.prove({state:s},{depth:0,nodes:1}).result,'unknown');A.equal(T.verifyProof(T.prove({state:s},{depth:0,nodes:1})),false);
});
test('rank proofs: complete universal loss, existential win, no global distance claim',()=>{
 const s=fixture(),t=T.build([s],{depth:2,limit:3000});A.equal(t.entries[E.key(s)].value,'loss');A.equal(t.entries[E.key(s)].rank,2);const idx=T.openTable(t);A.equal(idx.live({state:s}).value,'loss');for(const m of E.legal(s)){const q=E.apply(s,m),r=idx.probe(q);A.equal(r.value,'win');A.equal(r.rank,1);A(E.goal(q.turn,r.move.to));}
 // The validated index owns data, not mutable JSON labels.
 t.entries[E.key(s)].value='draw';A.equal(idx.probe(s).value,'loss');A.throws(()=>T.certify(t));
});
test('real repeated history changes forced loss into draw',()=>{
 const {s,q,h}=cycle(),t=T.build([s],{depth:2,limit:3000}),idx=T.openTable(t);A.equal(idx.live({state:s,history:h}).value,'unknown');A.match(idx.live({state:s,history:h}).source,/repetition risk/);
 const fresh=T.prove({state:s},{depth:2,nodes:3000,table:t});const repeated=T.prove({state:s,history:h},{depth:2,nodes:3000,table:t});A.equal(fresh.result,'loss');A.equal(repeated.result,'draw');A(T.verifyProof(fresh));A(T.verifyProof(repeated));
 const end={state:q,history:[...h,E.key(q)]};A.equal(idx.live(end).value,'draw');let p=T.prove(end,{depth:0,nodes:1});A.equal(p.result,'draw');A(T.verifyProof(p));A.throws(()=>T.prove({state:s,history:[...end.history,E.key(s)]}));
 A.equal(idx.probe(E.initial()).value,'unknown');
});
test('reject forged tables, circular proofs, false closure and malformed keys',()=>{
 const s=fixture(),k=E.key(s),t=T.build([s],{depth:2,limit:3000});let x=clone(t);delete x.entries[E.key(E.apply(s,E.legal(s)[0]))];A.throws(()=>T.certify(x),/Incomplete loss/);
 x=clone(t);x.entries[k].rank=0;A.throws(()=>T.certify(x));x=clone(t);x.closed=true;A.throws(()=>T.certify(x));
 x=clone(t);x.entries[k]={value:'draw',rank:null};A.throws(()=>T.certify(x));x=clone(t);x.entries[k].value='unknown';A.throws(()=>T.certify(x));
 x=clone(t);x.entries[k+' ']=x.entries[k];A.throws(()=>T.certify(x));A.throws(()=>T.parse(1));A.throws(()=>T.parse('queen:0'));A.throws(()=>T.parse(k+':x'));
 for(const a of [null,{},[],{version:1,rule:T.BOARD_RULE,closed:false,entries:[]}])A.throws(()=>T.certify(a));
 const terminalKey=Object.keys(t.entries).find(k=>t.entries[k].rank===0);x=clone(t);x.entries[terminalKey].rank=1;A.throws(()=>T.certify(x));
 // One side-to-move state alone cannot establish a circular W/L claim.
 x={version:1,rule:T.BOARD_RULE,closed:false,entries:{[k]:{value:'win',rank:2}}};A.throws(()=>T.certify(x),/witness/);
});
test('reject malformed or incomplete live certificates and histories',()=>{
 const {s,h}=cycle(),p=T.prove({state:s,history:h},{depth:2,nodes:3000});A(T.verifyProof(p));
 const corrupt=fn=>{let q=clone(p);fn(q);A.throws(()=>T.verifyProof(q));};
 corrupt(q=>q.entries[q.root].children.pop());corrupt(q=>q.entries[q.root].value='win');corrupt(q=>q.entries[q.root].key='garbage');corrupt(q=>q.entries[q.root].children[0].id=q.root);corrupt(q=>q.entries[q.root].children[0].id=99999);corrupt(q=>q.entries[q.root].children[0].move.to=99);corrupt(q=>q.entries.push(q.entries.at(-1)));corrupt(q=>q.history=[E.key(s)]);corrupt(q=>q.depth=0);corrupt(q=>q.result='win');corrupt(q=>q.visited=0);corrupt(q=>q.result='unknown');corrupt(q=>q.entries=null);corrupt(q=>q.entries[q.root].children[0].move=q.entries[q.root].children[1].move);
 A.throws(()=>T.history({state:s,history:[]}));A.throws(()=>T.history({state:s,history:[E.key(s),E.key(s)]}));A.throws(()=>T.history({state:s,history:[E.key(E.initial())]}));A.throws(()=>T.history({state:s,history:'x'}));
});
test('budgets, repeated queries and input ownership',()=>{
 const s=fixture(),orig=clone(s),q={state:s};let x=T.prove(q,{depth:2,nodes:1});A.equal(x.visited,1);A.equal(x.cutoff,true);A.equal(x.result,'unknown');A.equal(T.verifyProof(x),false);
 for(const opts of [{depth:-1},{depth:13},{nodes:0},{nodes:200001},{nodes:1.5}])A.throws(()=>T.prove(q,opts));
 for(const opts of [{depth:-1},{depth:13},{limit:0},{limit:200001}])A.throws(()=>T.build([s],opts));
 A.throws(()=>T.build([]));A.throws(()=>T.build([s,s],{limit:1}));let t=T.build([s],{limit:2,depth:2});A.equal(t.states,2);A.equal(t.closed,false);A.equal(t.counts.draw,0);A.equal(T.build([s,s],{limit:2,depth:0}).states,1);
 A.deepEqual(s,orig);A.equal(T.prove(q,{depth:2,nodes:3000}).result,'loss');A.deepEqual(s,orig);
});
test('differential bounded minimax across both geometries and real positions',()=>{
 const queries=require('./evidence/tablebase29/queries.json');let checked=0;
 function oracle(s,counts,d){const t=E.outcome(s);if(t)return t.winner===s.turn?'win':'loss';if((counts.get(E.key(s))||0)>=3)return 'draw';if(!d)return 'unknown';let values=[];for(const m of E.legal(s)){let c=E.apply(s,m),k=E.key(c),n=new Map(counts);n.set(k,(n.get(k)||0)+1);values.push(oracle(c,n,d-1));}return values.includes('loss')?'win':values.includes('unknown')?'unknown':values.includes('draw')?'draw':'loss';}
 for(const q of queries)for(const d of [0,1,2]){const {s,counts}=T.history(q);let p=T.prove(q,{depth:d,nodes:5000});A.equal(p.result,oracle(s,counts,d));A.equal(T.verifyProof(p),p.result!=='unknown');checked++;}A.equal(checked,192);
});
test('CLI build, verify, lookup, live proof and safe output',()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'km29-test-')),s=fixture(),r=path.join(dir,'roots.json'),q=path.join(dir,'q.json'),t=path.join(dir,'t.json'),p=path.join(dir,'p.json');fs.writeFileSync(r,JSON.stringify([s]));fs.writeFileSync(q,JSON.stringify({state:s}));
 const cli=(...args)=>spawnSync(process.execPath,[path.join(__dirname,'tablebase29.js'),...args],{encoding:'utf8'});
 try{A.equal(cli('build',r,t,'2','3000').status,0);A.equal(cli('verify',t).status,0);A.equal(JSON.parse(cli('probe',q,t).stdout).value,'loss');A.equal(JSON.parse(cli('live',q,t).stdout).value,'loss');A.equal(cli('prove',q,p,'2','3000',t).status,0);A.equal(JSON.parse(cli('verify',p).stdout).verified,true);A.equal(cli('prove',q,q,'2','3000').status,1);A.equal(cli('bad').status,1);A.equal(cli('verify',path.join(dir,'missing')).status,1);}finally{fs.rmSync(dir,{recursive:true,force:true});}
});
test('terminal side-to-move win, bad terminal claims and rank hint branch',()=>{
 const s=fixture(),t=T.build([s],{depth:2,limit:3000});const losingGoal=T.parse(Object.keys(t.entries).find(k=>t.entries[k].rank===0));const winningGoal=E.state(losingGoal.blocks,losingGoal.balls,1-losingGoal.turn,losingGoal.geometry),w=T.build([winningGoal],{depth:0});A.equal(T.probe(winningGoal,w).value,'win');A.equal(T.prove({state:winningGoal},{depth:0}).result,'win');A.equal(T.openTable(w).live({state:winningGoal}).value,'win');let bad=clone(w);bad.entries[E.key(winningGoal)].value='loss';A.throws(()=>T.certify(bad),/terminal/);bad=clone(w);bad.roots=[];A.throws(()=>T.certify(bad),/root/);
 const cert=T.prove({state:s},{depth:2,nodes:3000,table:t});let x=clone(cert);x.entries[x.root].value='draw';x.result='draw';A.throws(()=>T.verifyProof(x),/minimax/);x=clone(cert);let terminal=x.entries.find(n=>n.children.length===0);terminal.value='win';A.throws(()=>T.verifyProof(x),/terminal/);
 const d=require('./evidence/tablebase29/board-table-deep.json');const k=Object.keys(d.entries).find(k=>d.entries[k].value==='win'&&d.entries[k].rank>=3);if(k){let pos=T.parse(k),p=T.prove({state:pos},{depth:3,nodes:5000,table:d});A.equal(p.result,'win');A(T.verifyProof(p));}
});
