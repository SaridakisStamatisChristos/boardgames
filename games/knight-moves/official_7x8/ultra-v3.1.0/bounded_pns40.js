'use strict';
// Terminal-distance bounded tree PNS; pruned leaves remain UNKNOWN.
// W = current player can force a win; N = current player can avoid a loss.
const E=require('./engine'),T=require('./tablebase29');
const INF=Infinity;
const P=require('./proof_number40'),B=require('./terminal_bounds40');
const integer=(x,a,b)=>{if(!Number.isSafeInteger(x)||x<a||x>b)throw Error('Invalid PNS budget');return x;};
const pair=t=>t===null?{p:1,d:1}:{p:t?0:INF,d:t?INF:0};
function value(s,counts){
 const o=E.outcome(s);
 if(o)return o.winner===s.turn?'win':'loss';
 return (counts.get(E.key(s))||0)>=3?'draw':null;
}
function make(s,parent,move,remaining,base,mode,bounded){
 const k=E.key(s);
 let count=base.get(k)||0;
 // The validated base includes the root. Count only visits strictly below it.
 if(parent){count++;for(let a=parent;a.parent;a=a.parent)if(a.key===k)count++;}
 const o=E.outcome(s),v=o?(o.winner===s.turn?'win':'loss'):count>=3?'draw':null;
 let dead=false;
 if(bounded&&v===null&&remaining>0&&remaining<9&&remaining<B.goalLower(s)){
  const history=new Map(base);
  if(parent){
   history.set(k,(history.get(k)||0)+1);
   for(let a=parent;a.parent;a=a.parent)history.set(a.key,(history.get(a.key)||0)+1);
  }
  dead=remaining<B.repetitionLower(s,history);
 }
 const advance=p=>Math.max(...s.blocks[p].map(x=>E.advance(p,x)))*2+E.advance(p,s.balls[p]);
 const score=mode==='guided'?advance(s.turn)-advance(1-s.turn):0;
 const weights=mode==='guided'&&v===null?{p:1+Math.max(0,Math.min(3,Math.floor(-score/3))),d:1+Math.max(0,Math.min(3,Math.floor(score/3)))}:null;
 return {s,key:k,parent,move,remaining,v,score,dead,children:null,blocked:false,
   pairs:[weights?{...weights}:pair(v===null?null:v==='win'),weights?{...weights}:pair(v===null?null:v!=='loss')],
   active:[v===null&&remaining>0&&!dead,v===null&&remaining>0&&!dead]};
}
function refresh(n){
 if(!n.children){n.active=n.pairs.map(x=>!n.blocked&&!n.dead&&n.remaining>0&&n.v===null&&x.p>0&&x.d>0);return;}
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
function prove(input,{depth=4,nodes=10000,mode='guided',bounded=true}={}){
 integer(depth,0,12);integer(nodes,1,200000);
 if(typeof bounded!=='boolean')throw Error('Invalid bound flag');
 if(!['shortcut','guided'].includes(mode))throw Error('Invalid tactical mode');
 const {s,ks,counts}=T.history(input);
 const root=make(s,null,null,depth,counts,mode,bounded);
 let visited=1,expanded=0,budgetBlocked=0,shortcutWins=0,eagerReplies=0,iterations=0,pruned=Number(root.dead);
 function result(){
  if(root.pairs[0].p===0)return 'win';
  if(root.pairs[1].d===0)return 'loss';
  if(root.pairs[0].d===0&&root.pairs[1].p===0)return 'draw';
  return 'unknown';
 }
 // A legal goal pass is an existential witness for BOTH thresholds.
 // It is safe to omit alternatives only because the explicit terminal child
 // proves W=true and N=true; no false threshold can use this reduced edge set.
 function goalMove(n,moves){
  if(n.v!==null||n.dead||n.remaining===0||!n.s.blocks[n.s.turn].some(x=>E.goal(n.s.turn,x)))return null;
  return (moves??E.legal(n.s)).find(m=>m.kind==='pass'&&E.goal(n.s.turn,m.to))??null;
 }
 function closeWin(n,m){
  if(nodes===visited)return false;
  const c=make(E.fastApply(n.s,m),n,m,n.remaining-1,counts,mode,bounded);
  if(c.v!=='loss')throw Error('Goal witness is not terminal loss');
  n.children=[c];visited++;expanded++;shortcutWins++;
  refresh(n);return true;
 }
 while(result()==='unknown'){
  const preferred=mode==='guided'?iterations%2:0;
  const goal=root.active[preferred]?preferred:root.active[1-preferred]?1-preferred:-1;
  if(goal<0)break;
  iterations++;
  const leaf=select(root,goal,mode),moves=E.legal(leaf.s);
  if(!moves.length)throw Error('Nonterminal leaf has no moves');
  const win=goalMove(leaf,moves);
  if(win&&closeWin(leaf,win)){}
  else if(moves.length>nodes-visited){leaf.blocked=true;budgetBlocked++;}
  else{
   leaf.children=moves.map(m=>make(E.fastApply(leaf.s,m),leaf,m,leaf.remaining-1,counts,mode,bounded));
   visited+=moves.length;expanded++;pruned+=leaf.children.filter(c=>c.dead).length;
   // Eagerly prove immediate opponent wins. Every reply remains represented,
   // including repetition draws and horizon leaves.
   for(const child of leaf.children){
    if(visited===nodes)break;
    const reply=goalMove(child);
    if(reply&&closeWin(child,reply))eagerReplies++;
   }
  }
  for(let n=leaf;n;n=n.parent)refresh(n);
 }
 const v=result();
 const certificates=v==='win'?[exportGoal(root,0,true)]:v==='loss'?[exportGoal(root,1,false)]:v==='draw'?[exportGoal(root,0,false),exportGoal(root,1,true)]:[];
 return {version:1,rule:T.LIVE_RULE,method:'dual-threshold-pns',state:s,history:ks,depth,budget:nodes,visited,expanded,budgetBlocked,
  result:v,mode,bounded,pruned,shortcutWins,eagerReplies,iterations,numbers:root.pairs.map(x=>({proof:Number.isFinite(x.p)?x.p:null,disproof:Number.isFinite(x.d)?x.d:null})),certificates};
}

module.exports={prove,verify:P.verify};
