'use strict';
// Exact symbolic one-response preimage for the straight carrier barrier.
// Bits index legal knight destinations of ONE white source (at most eight).
const E=require('./engine'),L=require('./first_nonloss_lab40');
const ROW=x=>Math.floor(x/7),COL=x=>x%7;
const LINE=Array.from({length:56},(_,a)=>Array.from({length:56},(_,b)=>{
 if(a===b||ROW(a)!==ROW(b)&&COL(a)!==COL(b))return null;
 const step=ROW(a)===ROW(b)?1:7,interior=[];
 for(let x=Math.min(a,b)+step;x<Math.max(a,b);x+=step)interior.push(x);
 return interior;
}));
function compact(m){return {kind:m.kind,from:m.from,to:m.to};}
function validate(q){
 const s=E.state(q.blocks,q.balls,q.turn,q.geometry);
 if(s.geometry!=='straight'||s.turn!==0)throw Error('Expected straight white-turn position');
 return s;
}
// A blocked edge may be reopened by removing the source; then each
// target bit is independently cleared if placing the block there obstructs it.
function groupMask(s,source,targets){
 if(targets.length<1||targets.length>8)throw Error('Invalid target group');
 const B=s.blocks[1],carrier=B.indexOf(s.balls[1]),all=(1<<targets.length)-1;
 const fixed=s.blocks[0].filter(x=>x!==source);
 const adj=Array.from({length:5},()=>Array(5).fill(0));
 for(let i=0;i<5;i++)for(let j=i+1;j<5;j++){
  const path=LINE[B[i]][B[j]];
  if(path===null||fixed.some(x=>path.includes(x)))continue;
  let mask=all;
  for(let k=0;k<targets.length;k++)if(path.includes(targets[k]))mask&=~(1<<k);
  adj[i][j]=adj[j][i]=mask;
 }
 let reach=Array(5).fill(0);reach[carrier]=all;
 // Every reachable vertex has a simple path of length <=4. Synchronous
 // relaxation preserves each destination's independent graph semantics.
 for(let round=0;round<4;round++){
  const next=reach.slice();
  for(let i=0;i<5;i++)for(let j=0;j<5;j++)next[j]|=reach[i]&adj[i][j];
  if(next.every((v,i)=>v===reach[i]))break;reach=next;
 }
 let bad=0;for(let i=0;i<5;i++)if(ROW(B[i])<4)bad|=reach[i];
 return all&~bad;
}
function classifyUnchecked(s,stats){
 if(E.winner(s)!==null)return [];
 const moves=E.legal(s),groups=new Map(),safe=new Set();
 const passSafe=ROW(s.balls[1])>=4&&!E.routes(s,1).some(p=>ROW(p.at(-1))<4);
 for(const m of moves){
  if(m.kind==='pass'){if(E.goal(0,m.to)||passSafe)safe.add(m);continue;}
  if(!groups.has(m.from))groups.set(m.from,[]);groups.get(m.from).push(m);
 }
 if(ROW(s.balls[1])>=4)for(const [x,ms] of groups){
  const mask=groupMask(s,x,ms.map(m=>m.to));
  if(stats){stats.symbolicGroups++;stats.knightTargets+=ms.length;}
  for(let k=0;k<ms.length;k++)if(mask&(1<<k))safe.add(ms[k]);
 }
 if(stats){stats.classifications++;stats.legalReplies+=moves.length;stats.safeReplies+=safe.size;}
 return moves.filter(m=>safe.has(m));
}
function safeReplies(q){return classifyUnchecked(validate(q));}
// Exact local necessary condition for closure of any subset of the
// barrier. Black move certificate only when ALL legal replies fail.
function predecessor(q){
 const s=E.state(q.blocks,q.balls,q.turn,q.geometry);
 if(s.geometry!=='straight'||s.turn!==1)throw Error('Expected straight black-turn position');
 if(!L.region(s,'barrier'))return {value:false,reason:'outside-barrier'};
 const responses=[];
 for(const m of E.legal(s)){
  const z=E.fastApply(s,m),a=classifyUnchecked(z);
  if(!a.length)return {value:false,reason:'no-safe-reply',black:compact(m)};
  responses.push({black:compact(m),white:compact(a[0])});
 }
 return {value:true,responses};
}
function adjacencyCross(s){
 const B=s.blocks[1],queue=[s.balls[1]],seen=new Set(queue);
 for(let i=0;i<queue.length;i++){
  const a=queue[i];if(ROW(a)<4)return true;
  for(const z of B)if(!seen.has(z)&&Math.abs(ROW(a)-ROW(z))+Math.abs(COL(a)-COL(z))===1){
   seen.add(z);queue.push(z);
  }
 }
 return false;
}
module.exports={safeReplies,classifyUnchecked,predecessor,adjacencyCross};
