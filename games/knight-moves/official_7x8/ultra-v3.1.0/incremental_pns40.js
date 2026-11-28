'use strict';
// Persistent exact-history tree PNS. Checkpoints contain topology, not proof labels.
// W = current player can force a win; N = current player can avoid a loss.
const E=require('./engine'),T=require('./tablebase29');
const INF=Infinity;
const P=require('./proof_number40');
const integer=(x,a,b)=>{if(!Number.isSafeInteger(x)||x<a||x>b)throw Error('Invalid PNS budget');return x;};
const pair=t=>t===null?{p:1,d:1}:{p:t?0:INF,d:t?INF:0};
function value(s,counts){
 const o=E.outcome(s);
 if(o)return o.winner===s.turn?'win':'loss';
 return (counts.get(E.key(s))||0)>=3?'draw':null;
}
function make(s,parent,move,remaining,base,mode){
 const k=E.key(s);
 let count=base.get(k)||0;
 // The validated base includes the root. Count only visits strictly below it.
 if(parent){count++;for(let a=parent;a.parent;a=a.parent)if(a.key===k)count++;}
 const o=E.outcome(s),v=o?(o.winner===s.turn?'win':'loss'):count>=3?'draw':null;
 const advance=p=>Math.max(...s.blocks[p].map(x=>E.advance(p,x)))*2+E.advance(p,s.balls[p]);
 const score=mode==='guided'?advance(s.turn)-advance(1-s.turn):0;
 const weights=mode==='guided'&&v===null?{p:1+Math.max(0,Math.min(3,Math.floor(-score/3))),d:1+Math.max(0,Math.min(3,Math.floor(score/3)))}:null;
 return {s,key:k,parent,move,remaining,v,score,children:null,blocked:false,
   pairs:[weights?{...weights}:pair(v===null?null:v==='win'),weights?{...weights}:pair(v===null?null:v!=='loss')],
   active:[v===null&&remaining>0,v===null&&remaining>0]};
}
function refresh(n){
 if(!n.children){n.active=n.pairs.map(x=>!n.blocked&&n.remaining>0&&n.v===null&&x.p>0&&x.d>0);return;}
 for(let g=0;g<2;g++){
  const p=Math.min(...n.children.map(c=>c.pairs[1-g].d));
  const d=n.children.reduce((sum,c)=>sum+c.pairs[1-g].p,0);
  n.pairs[g]={p,d};
  n.active[g]=p>0&&d>0&&n.children.some(c=>c.active[1-g]);
 }
}
function select(n,g,mode){
 while(n.children){
  let best=null,score=INF;
  for(const c of n.children)if(c.active[1-g]&&(best===null||(c.pairs[1-g].d<score||(mode==='guided'&&c.pairs[1-g].d===score&&c.score<best.score)))){
   best=c;score=c.pairs[1-g].d;
  }
  if(!best)throw Error('Invalid active proof-number frontier');
  n=best;g=1-g;
 }
 return n;
}
function exportGoal(root,g,truth){
 const entries=[];
 function visit(n,k,t){
  const pair=n.pairs[k];
  if((t?pair.p:pair.d)!==0)throw Error('Unproved certificate node');
  const id=entries.length;entries.push(null);
  let children=[];
  if(n.v===null){
   if(!n.children)throw Error('Unexpanded certificate node');
   const choices=t?[n.children.find(c=>c.pairs[1-k].d===0)]:n.children;
   children=choices.map(c=>({move:c.move,id:visit(c,1-k,!t)}));
  }
  entries[id]={key:n.key,goal:k===0?'win':'nonloss',truth:t,children};
  return id;
 }
 return {goal:g===0?'win':'nonloss',truth,root:visit(root,g,truth),entries};
}

const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {atomicWrite,assertDistinctOutput}=require('./io_guard');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const SOURCE=hash(JSON.stringify(['engine.js','tablebase29.js','proof_number40.js','incremental_pns40.js','io_guard.js'].map(f=>[f,hash(fs.readFileSync(path.join(__dirname,f)))])));
const MAX_BYTES=128*1024*1024;
const mid=m=>m.kind+':'+m.from+':'+m.to;
const requireOK=(b,msg)=>{if(!b)throw Error(msg);};
class Search{
 constructor(input,{depth=4,mode='guided'}={}){
  integer(depth,0,12);
  requireOK(['shortcut','guided'].includes(mode),'Invalid tactical mode');
  const {s,ks,counts}=T.history(input);
  this.input={state:s,history:ks};this.depth=depth;this.mode=mode;this.counts=counts;
  this.root=make(s,null,null,depth,counts,mode);
  this.visited=1;this.budget=1;this.iterations=0;
 }
 result(){
  const root=this.root;
  if(root.pairs[0].p===0)return 'win';
  if(root.pairs[1].d===0)return 'loss';
  if(root.pairs[0].d===0&&root.pairs[1].p===0)return 'draw';
  return 'unknown';
 }
 nodes(){
  const out=[this.root];
  for(let i=0;i<out.length;i++)if(out[i].children)out.push(...out[i].children);
  return out;
 }
 goalMove(n,moves){
  if(n.v!==null||n.remaining===0||!n.s.blocks[n.s.turn].some(x=>E.goal(n.s.turn,x)))return null;
  return (moves??E.legal(n.s)).find(m=>m.kind==='pass'&&E.goal(n.s.turn,m.to))??null;
 }
 closeWin(n,m){
  if(this.visited===this.budget)return false;
  const c=make(E.fastApply(n.s,m),n,m,n.remaining-1,this.counts,this.mode);
  requireOK(c.v==='loss','Invalid goal witness');
  n.children=[c];n.shortcut=true;this.visited++;
  refresh(n);return true;
 }
 run({nodes=this.budget,maxIterations=1000000}={}){
  integer(nodes,1,200000);integer(maxIterations,0,1000000);
  requireOK(nodes>=this.budget,'Cannot shrink checkpoint budget');
  if(nodes>this.budget){
   const all=this.nodes();
   for(let i=all.length-1;i>=0;i--){all[i].blocked=false;refresh(all[i]);}
   this.budget=nodes;
  }
  for(let i=0;i<maxIterations&&this.result()==='unknown';i++){
   const preferred=this.mode==='guided'?this.iterations%2:0;
   const goal=this.root.active[preferred]?preferred:this.root.active[1-preferred]?1-preferred:-1;
   if(goal<0)break;
   this.iterations++;
   const leaf=select(this.root,goal,this.mode),moves=E.legal(leaf.s);
   requireOK(moves.length>0,'Nonterminal leaf has no moves');
   const win=this.goalMove(leaf,moves);
   if(win&&this.closeWin(leaf,win)){}
   else if(moves.length>this.budget-this.visited)leaf.blocked=true;
   else{
    leaf.children=moves.map(m=>make(E.fastApply(leaf.s,m),leaf,m,leaf.remaining-1,this.counts,this.mode));
    this.visited+=moves.length;
    for(const child of leaf.children){
     if(this.visited===this.budget)break;
     const reply=this.goalMove(child);
     if(reply)this.closeWin(child,reply);
    }
   }
   for(let n=leaf;n;n=n.parent)refresh(n);
  }
  return this.proof();
 }
 proof(){
  const root=this.root,v=this.result(),all=this.nodes();
  requireOK(all.length===this.visited,'Invalid allocation counter');
  const certificates=v==='win'?[exportGoal(root,0,true)]:v==='loss'?[exportGoal(root,1,false)]:v==='draw'?[exportGoal(root,0,false),exportGoal(root,1,true)]:[];
  const result={version:1,method:'dual-threshold-pns',rule:T.LIVE_RULE,...this.input,
   depth:this.depth,budget:this.budget,mode:this.mode,visited:this.visited,
   expanded:all.filter(n=>n.children!==null).length,budgetBlocked:all.filter(n=>n.blocked).length,
   shortcutWins:all.filter(n=>n.shortcut).length,iterations:this.iterations,result:v,certificates,
   numbers:root.pairs.map(x=>({proof:Number.isFinite(x.p)?x.p:null,disproof:Number.isFinite(x.d)?x.d:null}))};
  P.verify(result);return result;
 }
 snapshot(){
  const all=this.nodes(),ids=new Map(all.map((n,i)=>[n,i]));
  const payload={version:1,source:SOURCE,input:this.input,depth:this.depth,mode:this.mode,
   budget:this.budget,iterations:this.iterations,tree:all.map(n=>({blocked:n.blocked,shortcut:!!n.shortcut,
    children:n.children?n.children.map(c=>({id:ids.get(c),move:c.move})):null}))};
  return {payload,sha256:hash(JSON.stringify(payload))};
 }
 save(file){
  const serialized=JSON.stringify(this.snapshot());
  requireOK(Buffer.byteLength(serialized)<=MAX_BYTES,'Checkpoint byte limit exceeded');
  atomicWrite(file,serialized);
 }
 static restore(doc){
  const p=doc?.payload;
  requireOK(p&&doc.sha256===hash(JSON.stringify(p)),'Checkpoint digest mismatch');
  requireOK(p.version===1&&p.source===SOURCE,'Checkpoint source mismatch');
  integer(p.depth,0,12);integer(p.budget,1,200000);integer(p.iterations,0,1000000000);
  requireOK(Array.isArray(p.tree)&&p.tree.length>=1&&p.tree.length<=p.budget,'Invalid checkpoint allocation');
  const x=new Search(p.input,{depth:p.depth,mode:p.mode});
  x.budget=p.budget;x.iterations=p.iterations;
  const all=[x.root];
  for(let i=0;i<all.length;i++){
   const n=all[i],row=p.tree[i];
   requireOK(row&&typeof row.blocked==='boolean'&&typeof row.shortcut==='boolean','Invalid checkpoint row');
   const legal=n.v===null&&n.remaining>0?E.legal(n.s):[];
   if(row.children===null){
    requireOK(!row.shortcut&&(!row.blocked||legal.length>0),'Invalid blocked or shortcut leaf');
    if(row.blocked){
     const need=x.goalMove(n,legal)?1:legal.length;
     requireOK(need>p.budget-p.tree.length,'Spurious budget block');
    }
    n.blocked=row.blocked;continue;
   }
   requireOK(Array.isArray(row.children)&&!row.blocked&&legal.length>0,'Invalid expanded node');
   if(row.shortcut){
    requireOK(row.children.length===1&&row.children[0].move.kind==='pass'&&E.goal(n.s.turn,row.children[0].move.to),'Invalid shortcut witness');
   }else{
    requireOK(row.children.length===legal.length&&row.children.every((e,j)=>mid(e.move)===mid(legal[j])),'Incomplete or reordered legal children');
   }
   n.shortcut=row.shortcut;n.children=[];
   for(const e of row.children){
    requireOK(e.id===all.length&&e.id<p.tree.length,'Invalid checkpoint tree reference');
    const move=E.normalize(n.s,e.move),c=make(E.fastApply(n.s,move),n,move,n.remaining-1,x.counts,x.mode);
    requireOK(!row.shortcut||c.v==='loss','Nonterminal shortcut');
    n.children.push(c);all.push(c);
   }
  }
  requireOK(all.length===p.tree.length,'Unused checkpoint rows');
  x.visited=all.length;
  for(let i=all.length-1;i>=0;i--)refresh(all[i]);
  x.proof();return x;
 }
 static load(file){
  const st=fs.lstatSync(file);
  requireOK(st.isFile()&&st.size<=MAX_BYTES,'Invalid checkpoint file or byte limit');
  return Search.restore(JSON.parse(fs.readFileSync(file,'utf8')));
 }
}
module.exports={Search,verify:P.verify};
if(require.main===module){
 try{
  const [cmd,file,arg,depth='4',budget='10000',mode='guided']=process.argv.slice(2);
  if(cmd==='start'){
   requireOK(!fs.existsSync(file),'Checkpoint already exists');
   const input=JSON.parse(fs.readFileSync(arg,'utf8')),x=new Search(input,{depth:Number(depth),mode});
   assertDistinctOutput(file,arg);const proof=x.run({nodes:Number(budget)});x.save(file);console.log(JSON.stringify(proof));
  }else if(cmd==='resume'){
   const x=Search.load(file),proof=x.run({nodes:Number(arg)});x.save(file);console.log(JSON.stringify(proof));
  }else if(cmd==='inspect')console.log(JSON.stringify(Search.load(file).proof()));
  else throw Error('Usage: incremental_pns40.js start CHECKPOINT INPUT DEPTH BUDGET [MODE] | resume CHECKPOINT BUDGET | inspect CHECKPOINT');
 }catch(e){console.error(e.message);process.exitCode=1;}
}
