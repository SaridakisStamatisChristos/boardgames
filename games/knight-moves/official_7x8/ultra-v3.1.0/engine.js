/* Knight Moves Studio — independent offline rules and search engine. */
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.KnightEngine=factory();})(typeof globalThis!=='undefined'?globalThis:this,function(){
'use strict';
const W=7,H=8,N=56,MATE=100000,INF=200000, WHITE=0,BLACK=1;
const row=x=>Math.floor(x/W),col=x=>x%W, sq=(c,r)=>r*W+c, valid=x=>Number.isInteger(x)&&x>=0&&x<N, name=x=>'ABCDEFG'[col(x)]+(row(x)+1), other=p=>1-p;
const goal=(p,x)=>row(x)===(p===WHITE?7:0), advance=(p,x)=>p===WHITE?row(x):7-row(x);
const gcd=(a,b)=>b?gcd(b,a%b):a;
const KN=Array.from({length:N},(_,x)=>[[1,2],[2,1],[-1,2],[-2,1],[1,-2],[2,-1],[-1,-2],[-2,-1]].map(([a,b])=>[col(x)+a,row(x)+b]).filter(([c,r])=>c>=0&&c<W&&r>=0&&r<H).map(([c,r])=>sq(c,r)));
const LINES=Array.from({length:N},(_,a)=>Array.from({length:N},(_,b)=>{let dx=col(b)-col(a),dy=row(b)-row(a),g=gcd(Math.abs(dx),Math.abs(dy));if(!g)return null;let cells=[];for(let i=1;i<g;i++)cells.push(sq(col(a)+dx*i/g,row(a)+dy*i/g));return {straight:!dx||!dy,queen:!dx||!dy||Math.abs(dx)===Math.abs(dy),cells};}));
function state(blocks,balls,turn=0,geometry='queen'){
 if(!Array.isArray(blocks)||blocks.length!==2||!Array.isArray(balls)||balls.length!==2||![0,1].includes(turn)||!['queen','straight'].includes(geometry))throw Error('Invalid position');
 const b=blocks.map(xs=>{if(!Array.isArray(xs)||xs.length!==5||!xs.every(valid)||new Set(xs).size!==5)throw Error('Each side needs five distinct blocks');return xs.slice().sort((a,b)=>a-b);});
 if(new Set(b.flat()).size!==10||!b.every((xs,p)=>xs.includes(balls[p]))||goal(0,balls[0])&&goal(1,balls[1]))throw Error('Invalid occupancy or spheres');
 return {blocks:b,balls:balls.slice(),turn,geometry};
}
function historyKeys(h){if(h==null)return null;if(!Array.isArray(h)||h.length>10001)throw Error('Invalid repetition history');for(let k of h){if(typeof k!=='string')throw Error('Invalid repetition key');let [g,t,b,a,c,...rest]=k.split(':');if(rest.length||!a||!b||!c||key(state([a.split(',').map(Number),c.split(',').map(Number)],b.split(',').map(Number),Number(t),g))!==k)throw Error('Non-canonical repetition key');}return h;}
function initial(geometry='queen',first=0){return state([[1,2,3,4,5],[50,51,52,53,54]],[3,52],first,geometry);}
function key(s){return s.geometry+':'+s.turn+':'+s.balls.join(',')+':'+s.blocks[0].join(',')+':'+s.blocks[1].join(',');}
function winner(s){return goal(0,s.balls[0])?0:goal(1,s.balls[1])?1:null;}
function canPass(s,p,a,b){if(a===b||!s.blocks[p].includes(a)||!s.blocks[p].includes(b))return false;let line=LINES[a][b];return !!line&&(s.geometry==='queen'?line.queen:s.geometry==='straight'?line.straight:false)&&!line.cells.some(x=>s.blocks[other(p)].includes(x));}
function passTargets(s,p,path){let a=path[path.length-1];if(goal(p,a))return [];return s.blocks[p].filter(b=>!path.includes(b)&&canPass(s,p,a,b));}
// All strategically distinct endpoints, with a shortest legal route to each. Winning nodes are terminal.
function routes(s,p){let start=s.balls[p],out=[],queue=[[start]],seen=new Set([start]);for(let i=0;i<queue.length;i++){let path=queue[i];for(let b of passTargets(s,p,path)){if(seen.has(b))continue;seen.add(b);let next=path.concat(b);out.push(next);if(!goal(p,b))queue.push(next);}}return out;}
function legal(s,p=s.turn){if(winner(s)!==null)return [];let out=routes(s,p).map(path=>({kind:'pass',from:path[0],to:path.at(-1),path}));let occ=s.blocks[0].concat(s.blocks[1]);for(let a of s.blocks[p])if(a!==s.balls[p])for(let b of KN[a])if(!occ.includes(b))out.push({kind:'block',from:a,to:b});return out;}
function normalize(s,m){if(!m||typeof m!=='object'||winner(s)!==null||!valid(m.from)||!valid(m.to))throw Error('Invalid move');let p=s.turn;
 if(m.kind==='block'){if(!s.blocks[p].includes(m.from)||m.from===s.balls[p]||!KN[m.from].includes(m.to)||s.blocks.some(b=>b.includes(m.to)))throw Error('Illegal knight move');return {kind:'block',from:m.from,to:m.to};}
 if(m.kind==='pass'){let path=m.path;if(path===undefined)path=routes(s,p).find(a=>a.at(-1)===m.to);else if(!Array.isArray(path))throw Error('Illegal pass route');if(!path||path.length<2||path.length>5||path[0]!==s.balls[p]||path[0]!==m.from||path.at(-1)!==m.to||new Set(path).size!==path.length||!path.every(valid))throw Error('Illegal pass route');for(let i=1;i<path.length;i++)if(!passTargets(s,p,path.slice(0,i)).includes(path[i]))throw Error('Blocked or invalid pass');return {kind:'pass',from:m.from,to:m.to,path:path.slice()};}throw Error('Unknown move');}
function fastApply(s,m){let p=s.turn,b=s.blocks.slice(),balls=s.balls.slice();if(m.kind==='pass')balls[p]=m.to;else b[p]=b[p].map(x=>x===m.from?m.to:x).sort((a,b)=>a-b);return {blocks:b,balls,turn:other(p),geometry:s.geometry};}
// Public transitions own their block arrays; internal fastApply shares immutable arrays.
function detachedTransition(s,m){let q=fastApply(s,m);q.blocks=q.blocks.map(a=>a.slice());return q;}
function apply(s,m){return detachedTransition(s,normalize(s,m));}
function outcome(s){let w=winner(s);if(w!==null)return {winner:w,reason:'goal'};if(!legal(s).length)return {winner:other(s.turn),reason:'no legal moves'};return null;}
function moveText(m){return m.kind==='block'?`${name(m.from)} → ${name(m.to)}`:m.path.map(name).join(' ↝ ');}
function evaluateSide(s,p){let b=s.blocks[p],ball=s.balls[p],opp=s.blocks[other(p)],occ=b.concat(opp),rs=routes(s,p),best=advance(p,ball),sum=0,mob=0,front=0,links=0;
 for(let x of b){let a=advance(p,x);sum+=a;front=Math.max(front,a);if(x!==ball)for(let y of KN[x])if(!occ.includes(y))mob++;for(let y of b)if(y>x&&canPass(s,p,x,y))links++;}
 for(let r of rs)best=Math.max(best,advance(p,r.at(-1)));let center=3-Math.abs(3-col(ball));
 return 40*advance(p,ball)+36*best+9*front+5*sum+2*mob+3*links+2*center+3*rs.length+(best===7?420:0);
}
function evaluate(s){return evaluateSide(s,s.turn)-evaluateSide(s,other(s.turn));}
const snapshotMove=m=>m&&({...m,...(m.path?{path:m.path.slice()}: {})});
function searchSnapshot(r){return {...r,move:snapshotMove(r.move),pv:r.pv.map(snapshotMove)};}
const same=(a,b)=>a&&b&&a.kind===b.kind&&a.from===b.from&&a.to===b.to;
function priority(s,m,ttMove){if(same(m,ttMove))return 1e6;let p=s.turn;if(m.kind==='pass')return (goal(p,m.to)?500000:100+35*(advance(p,m.to)-advance(p,m.from)));let n=fastApply(s,m);let rs=routes(n,p);let best=Math.max(advance(p,n.balls[p]),...rs.map(r=>advance(p,r.at(-1))));return 8*(advance(p,m.to)-advance(p,m.from))+12*best+(best===7?260:0);}
function validateSearchOptions(o,maxDepth=32,maxMs=600000,maxTable=1000000){
 if(o.depth!==undefined&&(!Number.isInteger(o.depth)||o.depth<1||o.depth>maxDepth))throw Error('Invalid search depth');
 if(o.ms!==undefined&&(!Number.isFinite(o.ms)||o.ms<1||o.ms>maxMs))throw Error('Invalid search deadline');
 if(o.nodes!==undefined&&(!Number.isSafeInteger(o.nodes)||o.nodes<1))throw Error('Invalid node budget');
 if(o.tableSize!==undefined&&(!Number.isSafeInteger(o.tableSize)||o.tableSize<100||o.tableSize>maxTable))throw Error('Invalid table size');
}
function search(s,opts={}){
 s=state(s.blocks,s.balls,s.turn,s.geometry);
 const maxDepth=opts.depth??5,ms=opts.ms??1000,limit=opts.tableSize??50000,nodeLimit=opts.nodes??Infinity;validateSearchOptions(opts,16,60000,250000);const clock=()=>typeof performance!=='undefined'?performance.now():Date.now(),start=clock(),deadline=start+ms,tt=new Map();let nodes=0,hits=0,cutoffs=0,depthDone=0,pv=[],score=0,stopped=false;
 const history=historyKeys(opts.history)?new Map():null;if(history){for(let k of opts.history)history.set(k,(history.get(k)||0)+1);if(opts.history.at(-1)!==key(s))history.set(key(s),(history.get(key(s))||0)+1);}
 const STOP=Symbol('stop'),check=()=>{if(nodes>=nodeLimit||clock()>=deadline)throw STOP;};let rootMoves=legal(s);if(history&&(history.get(key(s))||0)>=3&&rootMoves.length)return {move:null,score:0,depth:0,nodes:0,hits:0,cutoffs:0,elapsed:0,pv:[],stopped:false};if(!rootMoves.length||winner(s)!==null)return {move:null,score:winner(s)===s.turn?MATE:-MATE,depth:0,nodes:0,hits:0,cutoffs:0,elapsed:0,pv:[],stopped:false};
 rootMoves.sort((a,b)=>priority(s,b)-priority(s,a));let best=rootMoves[0];
 const encode=(v,ply)=>v> MATE-1000?v+ply:v< -MATE+1000?v-ply:v,decode=(v,ply)=>v>MATE-1000?v-ply:v< -MATE+1000?v+ply:v;
 function put(k,e){if(history)return;if(tt.size>=limit&&!tt.has(k))tt.delete(tt.keys().next().value);let old=tt.get(k);if(!old||e.depth>=old.depth)tt.set(k,e);}
 function child(s,d,a,b,ply){if(!history)return neg(s,d,a,b,ply);let k=key(s);history.set(k,(history.get(k)||0)+1);try{return neg(s,d,a,b,ply);}finally{let count=history.get(k)-1;if(count)history.set(k,count);else history.delete(k);}}
 function neg(s,d,a,b,ply){if(nodes>=nodeLimit)throw STOP;nodes++;if((nodes&63)===0&&clock()>=deadline)throw STOP;let w=winner(s);if(w!==null)return w===s.turn?MATE-ply:-MATE+ply;let k=key(s),e=tt.get(k),aa=a,bb=b;
 if(e&&e.depth===d){hits++;let v=decode(e.value,ply);if(e.flag==='exact')return v;if(e.flag==='lower'&&v>=b||e.flag==='upper'&&v<=a)return v;}
 let moves=legal(s);if(!moves.length)return -MATE+ply;if(history&&(history.get(k)||0)>=3)return 0;
 // Check an immediate scoring pass at the frontier before static evaluation.
 if(d===0){if(moves.some(m=>m.kind==='pass'&&goal(s.turn,m.to)))return MATE-ply-1;return evaluate(s);}
 moves=moves.map(m=>[m,priority(s,m,e?.move)]).sort((x,y)=>y[1]-x[1]).map(x=>x[0]);let v=-INF,bm=moves[0];for(let m of moves){let q=-child(fastApply(s,m),d-1,-b,-a,ply+1);if(q>v){v=q;bm=m;}a=Math.max(a,v);if(a>=b){cutoffs++;break;}}
 put(k,{depth:d,value:encode(v,ply),flag:v<=aa?'upper':v>=bb?'lower':'exact',move:bm});return v;
 }
 for(let d=1;d<=maxDepth;d++){try{check();let a=-INF,b=INF,v=-INF,bm=best;let order=rootMoves.map(m=>[m,priority(s,m,best)]).sort((x,y)=>y[1]-x[1]).map(x=>x[0]);for(let m of order){check();let q=-child(fastApply(s,m),d-1,-b,-a,1);if(q>v){v=q;bm=m;}a=Math.max(a,v);}best=bm;score=v;depthDone=d;pv=[best];let pos=fastApply(s,best);for(let i=1;i<d;i++){let e=tt.get(key(pos));if(!e||!e.move||winner(pos)!==null)break;pv.push(e.move);pos=fastApply(pos,e.move);}if(opts.onProgress)opts.onProgress(searchSnapshot({move:best,score,depth:d,nodes,hits,cutoffs,pv,elapsed:clock()-start}));if(Math.abs(score)>MATE-1000)break;}catch(err){if(err!==STOP)throw err;stopped=true;break;}}
 return {move:best,score,depth:depthDone,nodes,hits,cutoffs,elapsed:clock()-start,pv:pv.length?pv:[best],stopped};
}
function replay(record){if(!record||record.version!==1||!Array.isArray(record.moves)||record.moves.length>10000||!['queen','straight'].includes(record.geometry)||![0,1].includes(record.first))throw Error('Invalid match file or unsupported passing rules');let s=initial(record.geometry,record.first),positions=[s],moves=[],counts=record.settings?.drawRule===true?new Map([[key(s),1]]):null;for(let m of record.moves){if(outcome(s))throw Error('Move after game ended');if(counts&&(counts.get(key(s))||0)>=3)throw Error('Move after repetition draw');let n;try{n=normalize(s,m);}catch(err){throw Error(`Illegal move ${moves.length+1}: ${err.message}`);}s=detachedTransition(s,n);moves.push(n);positions.push(s);if(counts){let k=key(s);counts.set(k,(counts.get(k)||0)+1);}}return {positions,moves};}
return {searchSnapshot,validateSearchOptions,historyKeys,W,H,N,MATE,row,col,sq,name,goal,advance,state,initial,key,winner,canPass,passTargets,routes,legal,normalize,apply,fastApply,outcome,moveText,evaluate,search,replay};
});
