'use strict';
// Exact one-round restricted guard preservation for ALL White occupancies
// with fixed Black formation/carrier and fixed White carrier.
// A pass is permitted as waiting only if the resulting barrier holds.
// White goals outside the barrier are deliberately not counted.
const E=require('./engine'),T=require('./anticipatory_threat40');
const LIMIT=300000, OPS=5000000, STOP=Symbol('BDD budget');
const row=x=>Math.floor(x/7),col=x=>x%7;
const KN=Array.from({length:56},(_,x)=>Array.from({length:56},(_,y)=>y).filter(y=>Math.abs(row(x)-row(y))*Math.abs(col(x)-col(y))===2));
function line(a,b){
 if(a===b||row(a)!==row(b)&&col(a)!==col(b))return null;
 const s=row(a)===row(b)?1:7,out=[];
 for(let x=Math.min(a,b)+s;x<Math.max(a,b);x+=s)out.push(x);
 return out;
}
function choose(n,k){if(k<0||k>n)return 0;let v=1;for(let i=1;i<=k;i++)v=v*(n-i+1)/i;return v;}
class BDD{
 constructor(limit=LIMIT,ops=OPS){
  this.limit=limit;this.ops=ops;this.calls=0;
  this.v=[56,56];this.lo=[0,1];this.hi=[0,1];this.unique=new Map();this.memo=new Map();this.rmemo=new Map();this.nmemo=new Map([[0,1],[1,0]]);
 }
 tick(){if(this.calls>=this.ops)throw STOP;this.calls++;}
 mk(v,l,h){
  if(l===h)return l;
  const k=v+':'+l+':'+h;
  if(this.unique.has(k))return this.unique.get(k);
  if(this.v.length-2>=this.limit)throw STOP;
  const i=this.v.length;this.unique.set(k,i);this.v.push(v);this.lo.push(l);this.hi.push(h);return i;
 }
 atom(v){return this.mk(v,0,1);}
 not(a){
  if(this.nmemo.has(a))return this.nmemo.get(a);
  this.tick();const z=this.mk(this.v[a],this.not(this.lo[a]),this.not(this.hi[a]));this.nmemo.set(a,z);this.nmemo.set(z,a);return z;
 }
 op(and,a,b){
  this.tick();if(a===b)return a;
  if(a>b)[a,b]=[b,a];
  if(a===0)return and?0:b;
  if(a===1)return and?b:1;
  const k=(and?'a':'o')+a+':'+b;
  if(this.memo.has(k))return this.memo.get(k);
  const v=Math.min(this.v[a],this.v[b]);
  const l=this.op(and,this.v[a]===v?this.lo[a]:a,this.v[b]===v?this.lo[b]:b);
  const h=this.op(and,this.v[a]===v?this.hi[a]:a,this.v[b]===v?this.hi[b]:b);
  const z=this.mk(v,l,h);this.memo.set(k,z);return z;
 }
 and(a,b){return this.op(true,a,b);}
 or(a,b){return this.op(false,a,b);}
 restrict(a,x,value){
  this.tick();if(this.v[a]>x)return a;
  if(this.v[a]===x)return value?this.hi[a]:this.lo[a];
  const k=a+':'+x+':'+Number(value);
  if(this.rmemo.has(k))return this.rmemo.get(k);
  const z=this.mk(this.v[a],this.restrict(this.lo[a],x,value),this.restrict(this.hi[a],x,value));this.rmemo.set(k,z);return z;
 }
 eval(a,W){while(a>1)a=W.has(this.v[a])?this.hi[a]:this.lo[a];return !!a;}
 count(a,fixed,k){
  const prefix=[0];for(let x=0;x<56;x++)prefix.push(prefix.at(-1)+Number(!fixed.has(x)));
  const memo=new Map();
  const visit=(a,x,k)=>{
   if(k<0||k>prefix[56]-prefix[x]||a===0)return 0;
   if(a===1)return choose(prefix[56]-prefix[x],k);
   const id=a+':'+x+':'+k;if(memo.has(id))return memo.get(id);
   const v=this.v[a],skip=prefix[v]-prefix[x];let n=0;
   for(let j=0;j<=Math.min(k,skip);j++){
    const c=choose(skip,j);
    if(fixed.has(v))n+=c*visit(fixed.get(v)?this.hi[a]:this.lo[a],v+1,k-j);
    else n+=c*(visit(this.lo[a],v+1,k-j)+visit(this.hi[a],v+1,k-j-1));
   }
   memo.set(id,n);return n;
  };return visit(a,0,k);
 }
}
function buildInternal(B,c,w,{nodes=LIMIT,ops=OPS}={},anticipatory=false){
 if(!Array.isArray(B)||B.length!==5||new Set(B).size!==5||B.some(x=>!Number.isInteger(x)||x<0||x>=56)||!B.includes(c)||c<28||!Number.isInteger(w)||w<0||w>=49||B.includes(w))throw Error('Invalid fixed formation');
 if(!Number.isInteger(nodes)||nodes<1||nodes>LIMIT||!Number.isInteger(ops)||ops<1||ops>OPS)throw Error('Invalid BDD budget');
 B=B.slice().sort((a,b)=>a-b);
 const D=new BDD(nodes,ops),fixed=new Map(B.map(x=>[x,false]));fixed.set(w,true);
 const simplify=a=>{for(const [x,v] of fixed)a=D.restrict(a,x,v);return a;};
 const barrier=(b,c)=>{
  if(c<28)return 0;
  const edges=[];
  for(let i=0;i<5;i++)for(let j=i+1;j<5;j++){
   const p=line(b[i],b[j]);if(p===null)continue;
   let blocked=0;for(const x of p)if(!b.includes(x))blocked=D.or(blocked,D.atom(x));
   edges.push([i,j,blocked]);
  }
  const home=b.reduce((s,x,i)=>s|(x>=28?1<<i:0),0),root=1<<b.indexOf(c);
  let result=0;
  // Some set of home-half vertices containing c has all outgoing
  // edges blocked iff c cannot reach the opposite half.
  for(let s=1;s<32;s++)if((s&root)&&!(s&~home)){
   let cut=1;for(const [i,j,blocked] of edges)if(Boolean(s&(1<<i))!==Boolean(s&(1<<j)))cut=D.and(cut,blocked);
   result=D.or(result,cut);
  }
  return result;
 };
 const reachable=(b,c,t)=>{
  if(c===t)return 1;
  const adj=Array.from({length:5},(_,i)=>Array.from({length:5},(_,j)=>Number(i===j)));
  for(let i=0;i<5;i++)for(let j=i+1;j<5;j++){
   const p=line(b[i],b[j]);if(p===null)continue;
   let open=1;for(const x of p)if(!b.includes(x))open=D.and(open,D.not(D.atom(x)));
   adj[i][j]=adj[j][i]=open;
  }
  for(let k=0;k<5;k++)for(let i=0;i<5;i++)for(let j=0;j<5;j++)adj[i][j]=D.or(adj[i][j],D.and(adj[i][k],adj[k][j]));
  return adj[b.indexOf(c)][b.indexOf(t)];
 };
 const guarded=(b,c,safe)=>{
  if(!anticipatory||anticipatory==='compatible'||!safe)return safe;
  for(const m of T.threats(b,c))safe=D.and(safe,D.atom(m.to));
  return safe;
 };
 // Exact scoring exit in the current occupancy. Root necessary targets
 // may be assumed true because every use is under initial eligibility.
 const compatible=anticipatory==='compatible';
 const exactExit=anticipatory==='exact-exit';
 const mustWhite=exactExit?new Set([w,...T.threats(B,c).map(m=>m.to)]):new Set([w]);
 const goalMemo=new Map();
 const score=(b,c)=>{
  const key=b.join(',')+':'+c;
  if(goalMemo.has(key))return goalMemo.get(key);
  if(mustWhite.size>5||b.some(x=>mustWhite.has(x))){goalMemo.set(key,0);return 0;}
  const free=Array.from({length:56},(_,i)=>i).filter(x=>!B.includes(x)&&!b.includes(x)&&!mustWhite.has(x));
  let out=0;
  if(mustWhite.size>=4){
   // Under the root necessary cube, at most one occupied variable is
   // free. Exact cofactor calculation, not the former goal-rank proxy.
   const candidates=mustWhite.size===5?[null]:free;
   for(const x of candidates){
    const W=[...mustWhite,...(x===null?[]:[x])];
    const q=E.state([W,b],[w,c],0,'straight');
    if(E.routes(q,0).some(p=>E.goal(0,p.at(-1))))out=D.or(out,x===null?1:D.atom(x));
   }
  }else{
   // Any scoring route has a simple path of at most four edges
   // through five White blocks. A bounded walk implies a simple path.
   const squares=[...mustWhite,...free].sort((a,b)=>a-b);
   const adjacent=new Map();
   for(const x of squares)adjacent.set(x,squares.filter(y=>{
    const p=line(x,y);return p!==null&&!p.some(z=>b.includes(z));
   }));
   const atom=x=>mustWhite.has(x)?1:D.atom(x);
   const memo=new Map();
   function goal(v,h){
    if(v>=49)return 1;
    if(h===0)return 0;
    const k=v+':'+h;if(memo.has(k))return memo.get(k);
    let z=0;
    for(const y of adjacent.get(v)){
     z=D.or(z,D.and(atom(y),goal(y,h-1)));
     if(z===1)break;
    }
    memo.set(k,z);return z;
   }
   out=goal(w,4);
  }
  goalMemo.set(key,out);return out;
 };
 const response=(b,c)=>{
  if(c<28||b.includes(w))return 0;
  const base=barrier(b,c);if(!base&&!compatible)return 0;
  const safe=guarded(b,c,base);
  let pass=0;
  for(let y=0;y<56;y++)if(!b.includes(y)&&y!==w){
   const p=line(w,y);if(p!==null&&!p.some(x=>b.includes(x)))pass=D.or(pass,D.atom(y));
  }
  // Necessary relaxation for a terminal White goal: actual scoring
  // implies both a legal pass and an occupied White goal square.
  // We intentionally do not require that the pass reaches that square.
  let passTarget=safe;
  if(compatible){passTarget=D.or(safe,score(b,c));}
  else if(anticipatory){
   let goal=0;for(let x=49;x<56;x++)if(!b.includes(x))goal=D.or(goal,D.atom(x));
   passTarget=D.or(safe,D.and(base,exactExit?score(b,c):goal));
  }
  let out=simplify(D.and(passTarget,pass));
  for(let x=0;x<56&&out!==1;x++)if(x!==w&&!b.includes(x)&&!fixed.has(x)){
   for(const y of KN[x])if(y!==w&&!b.includes(y)){
    let after=D.restrict(D.restrict(safe,x,false),y,true);
    after=simplify(D.and(D.and(D.atom(x),D.not(D.atom(y))),after));
    out=D.or(out,after);
    if(out===1)break;
   }
  }
  return out;
 };
 let initial=null,eligible=null,robust=null,obligations=0;
 const families=[];
 const occupancy=W=>{
  if(!Array.isArray(W)||W.length!==5||new Set(W).size!==5||!W.includes(w)||W.some(x=>!Number.isInteger(x)||x<0||x>=56||B.includes(x)))throw Error('Invalid White occupancy');
  return new Set(W);
 };
 function obligation(move,legal,responseFormula){
  const condition=D.or(D.not(legal),responseFormula),next=D.and(robust,condition);
  if(compatible){
   const before=D.count(robust,fixed,4),after=D.count(next,fixed,4);
   families.push({move,condition,refuted:before-after});
  }
  robust=next;obligations++;
 }
 function familyResult(complete){
  const baseCount=initial===null?null:D.count(initial,fixed,4);
  const remaining=robust===null?null:D.count(robust,fixed,4);
  return {value:complete?true:null,total:choose(50,4),staticCount:baseCount,
   robustCount:complete?remaining:null,prefixCount:remaining,
   refutedCount:remaining===null?null:baseCount-remaining,
   nodes:D.v.length-2,operations:D.calls,obligations,
   families:families.map(({move,refuted})=>({move:{...move},refuted})),
   classify:W=>{
    const occ=occupancy(W);
    if(initial===null)return {value:null,black:null};
    if(!D.eval(initial,occ))return {value:false,black:null};
    for(const f of families)if(!D.eval(f.condition,occ))return {value:false,black:{...f.move}};
    return {value:complete?true:null,black:null};
   }};
 }
 try{
  const base=barrier(B,c);
  initial=simplify(base);eligible=simplify(guarded(B,c,base));robust=eligible;
  for(const t of B)if(t!==c&&t>=28&&robust!==0){
   const legal=simplify(reachable(B,c,t));
   if(legal===0)continue;
   if(compatible)obligation({kind:'pass',from:c,to:t},legal,response(B,t));
   else{robust=D.and(robust,D.or(D.not(legal),response(B,t)));obligations++;}
  }
  for(const x of B)if(x!==c)for(const y of KN[x])if(y!==w&&!B.includes(y)&&robust!==0){
   const next=B.map(z=>z===x?y:z).sort((a,b)=>a-b);
   const legal=simplify(D.not(D.atom(y)));
   if(compatible)obligation({kind:'block',from:x,to:y},legal,response(next,c));
   else{robust=D.and(robust,D.or(D.not(legal),response(next,c)));obligations++;}
  }
  if(compatible)return familyResult(true);
  return {value:true,staticCount:D.count(initial,fixed,4),...(anticipatory?{necessaryCount:D.count(eligible,fixed,4),[exactExit?'exitCount':'upperCount']:D.count(robust,fixed,4)}:{robustCount:D.count(robust,fixed,4)}),
   total:choose(50,4),nodes:D.v.length-2,operations:D.calls,obligations,
   evaluate:W=>D.eval(robust,occupancy(W)),initial:W=>D.eval(initial,occupancy(W))};
 }catch(e){if(e!==STOP)throw e;if(compatible)return familyResult(false);return {value:null,staticCount:initial===null?null:D.count(initial,fixed,4),...(anticipatory?{necessaryCount:eligible===null?null:D.count(eligible,fixed,4),[exactExit?'exitCount':'upperCount']:null}:{robustCount:null}),total:choose(50,4),nodes:D.v.length-2,operations:D.calls,obligations};}
}
function reference(q){
 if(q.turn!==1||q.geometry!=='straight'||E.winner(q)!==null||q.balls[1]<28)return false;
 const safe=s=>s.balls[1]>=28&&!E.routes(s,1).some(p=>p.at(-1)<28);
 if(!safe(q))return false;
 for(const b of E.legal(q)){
  const z=E.fastApply(q,b);
  if(!E.legal(z).some(a=>safe(E.fastApply(z,a))))return false;
 }
 return true;
}
function build(B,c,w,options){return buildInternal(B,c,w,options,false);}
function buildAnticipatory(B,c,w,options){return buildInternal(B,c,w,options,true);}
// Exact preimage of the NECESSARY target region S, not exact P2.
// Unlike the relaxed API, a scoring escape must really reach a goal.
function buildExactExit(B,c,w,options){return buildInternal(B,c,w,options,'exact-exit');}
// Exact compatible P1 on completed slices; sound negative prefix at cutoff.
function buildCompatible(B,c,w,options){return buildInternal(B,c,w,options,'compatible');}
module.exports={buildCompatible,build,buildAnticipatory,buildExactExit,reference,LIMIT,OPS};
