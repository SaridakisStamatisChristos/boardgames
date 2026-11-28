/* Knight Moves Forge: exact split-bitboards, PVS, bounded TT and configurable evaluation. */
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory(require('./engine'),require('./model.json'));else root.KnightEngine=factory(root.KnightEngine,root.KnightModel);})(globalThis,function(R,defaultModel){
'use strict';
const {N,MATE,row,col,advance,goal}=R,INF=200000, W=7, MASK=0xfffffff;
const bits=Array.from({length:N},(_,x)=>1<<(x%28)),lane=x=>x>=28?1:0;
const masks=xs=>{let a=[0,0];for(let x of xs)a[lane(x)]|=bits[x];return a;};
const has=(a,x)=>(a[lane(x)]&bits[x])!==0;
const overlaps=(a,b)=>((a[0]&b[0])|(a[1]&b[1]))!==0;
const KN=Array.from({length:N},(_,x)=>Array.from({length:N},(_,i)=>i).filter(y=>Math.abs(row(x)-row(y))*Math.abs(col(x)-col(y))===2));
const L=Array.from({length:N},(_,a)=>Array.from({length:N},(_,b)=>{let x=col(b)-col(a),y=row(b)-row(a);if(a===b||x&&y&&Math.abs(x)!==Math.abs(y))return null;let cells=[];for(let i=1;i<Math.max(Math.abs(x),Math.abs(y));i++)cells.push(a+i*(Math.sign(x)+W*Math.sign(y)));return {mask:masks(cells),diag:!!(x&&y)};}));
const pack=s=>({blocks:s.blocks,balls:s.balls,turn:s.turn,geometry:s.geometry,bb:s.blocks.map(masks)});
const exact=s=>`${s.bb[0][0]},${s.bb[0][1]},${s.bb[1][0]},${s.bb[1][1]},${s.balls[0]},${s.balls[1]},${s.turn},${s.geometry}`;
const can=(s,p,a,b)=>{let l=L[a][b];return !!l&&(!l.diag||s.geometry==='queen')&&!overlaps(l.mask,s.bb[1-p]);};
const pathMoves=(s,p)=>{let ball=s.balls[p],a=s.blocks[p],q=[{x:ball,path:[ball]}],seen=1<<a.indexOf(ball),out=[];for(let i=0;i<q.length;i++){let {x,path}=q[i];if(goal(p,x))continue;for(let j=0;j<5;j++){let y=a[j];if(seen&(1<<j)||!can(s,p,x,y))continue;seen|=1<<j;let np=path.concat(y);out.push({kind:'pass',from:ball,to:y,path:np});q.push({x:y,path:np});}}return out;};
function moves(s,p=s.turn){if(R.winner(s)!==null)return [];let out=pathMoves(s,p),occ=[s.bb[0][0]|s.bb[1][0],s.bb[0][1]|s.bb[1][1]];for(let a of s.blocks[p])if(a!==s.balls[p])for(let b of KN[a])if(!has(occ,b))out.push({kind:'block',from:a,to:b});return out;}
function step(s,m){let p=s.turn,b=s.blocks.slice(),balls=s.balls.slice(),bb=s.bb.slice();if(m.kind==='pass')balls[p]=m.to;else{b[p]=b[p].map(x=>x===m.from?m.to:x).sort((a,b)=>a-b);bb[p]=bb[p].slice();bb[p][lane(m.from)]^=bits[m.from];bb[p][lane(m.to)]|=bits[m.to];}return {blocks:b,balls,bb,turn:1-p,geometry:s.geometry};}
const featureNames=['sphereProgress','reachableProgress','frontPiece','totalProgress','mobility','links','centrality','receivers','immediateThreat','isolatedPieces','goalRankPieces','backwardReceivers'];
const WEIGHTS=[40,36,9,5,2,3,2,3,420,0,0,0],SCALES=[7,7,7,35,32,10,3,4,1,5,5,4];
function featuresSide(s,p){let a=s.blocks[p],ball=s.balls[p],rs=pathMoves(s,p),occ=[s.bb[0][0]|s.bb[1][0],s.bb[0][1]|s.bb[1][1]],best=advance(p,ball),sum=0,front=0,mob=0,links=0,deg=[0,0,0,0,0],gr=0,back=0;for(let i=0;i<5;i++){let x=a[i],v=advance(p,x);sum+=v;front=Math.max(front,v);if(v===7)gr++;if(x!==ball)for(let y of KN[x])if(!has(occ,y))mob++;for(let j=i+1;j<5;j++)if(can(s,p,x,a[j])){links++;deg[i]++;deg[j]++;}}for(let m of rs){let v=advance(p,m.to);best=Math.max(best,v);if(v<advance(p,ball))back++;}return [advance(p,ball),best,front,sum,mob,links,3-Math.abs(3-col(ball)),rs.length,+(best===7),deg.filter(x=>!x).length,gr,back];}
function features(s){let q=s.bb?s:pack(s),a=featuresSide(q,q.turn),b=featuresSide(q,1-q.turn);return a.map((v,i)=>v-b[i]);}
function validateWeights(w){if(!Array.isArray(w)||w.length!==WEIGHTS.length||[...w].some(x=>!Number.isFinite(x)||Math.abs(x)>1000))throw Error('Invalid evaluation weights');return w;}
function validateModel(m){if(!m||m.version!==1||!Array.isArray(m.hidden)||m.hidden.length<1||m.hidden.length>128||!Array.isArray(m.output)||m.output.length!==m.hidden.length||[...m.hidden].some(h=>!Array.isArray(h)||h.length!==13||[...h].some(x=>!Number.isFinite(x)||Math.abs(x)>100))||[...m.output].some(x=>!Number.isFinite(x)||Math.abs(x)>100)||!Number.isFinite(m.bias)||Math.abs(m.bias)>100)throw Error('Invalid neural model');return m;}
function raw(m,x,sign){let z=m.bias;for(let j=0;j<m.hidden.length;j++){let h=m.hidden[j],v=h[12];for(let i=0;i<12;i++)v+=h[i]*x[i]*sign;z+=m.output[j]*Math.tanh(v);}return Math.tanh(z);}
function neural(m,f){let x=f.map((v,i)=>v/SCALES[i]);return (raw(m,x,1)-raw(m,x,-1))/2;}
function score(s,w=WEIGHTS,m=null,blend=.25){let f=features(s),v=f.reduce((a,x,i)=>a+x*w[i],0);return Math.max(-90000,Math.min(90000,Math.round(m?(1-blend)*v+blend*800*neural(m,f):v)));}
const mk=m=>m.kind+':'+m.from+':'+m.to;
function search(input,opts={}){
 const s=pack(R.state(input.blocks,input.balls,input.turn,input.geometry)),w=validateWeights(opts.weights??WEIGHTS).slice(),sourceModel=opts.model?validateModel(opts.model):opts.hybrid?validateModel(defaultModel):null,m=sourceModel?{version:sourceModel.version,hidden:sourceModel.hidden.map(h=>h.slice()),output:sourceModel.output.slice(),bias:sourceModel.bias}:null,blend=opts.blend??.25,pvs=opts.pvs!==false;
 if(!Number.isFinite(blend)||blend<0||blend>1)throw Error('Invalid blend');R.validateSearchOptions(opts);
 const depthMax=opts.depth??5,ms=opts.ms??1000,nodeLimit=opts.nodes??Infinity,limit=opts.tableSize??100000,start=performance.now(),tt=new Map(),history=R.historyKeys(opts.history)?new Map():null,STOP=Symbol(),killers=[],hist=new Map();let nodes=0,hits=0,cutoffs=0,researches=0,depth=0,value=0,pv=[],stopped=false;
 if(history){for(let k of opts.history)history.set(k,(history.get(k)||0)+1);if(opts.history.at(-1)!==R.key(s))history.set(R.key(s),(history.get(R.key(s))||0)+1);}
 const expired=()=>performance.now()-start>=ms;const check=()=>{if(nodes>=nodeLimit||expired())throw STOP;};
 const terminal=(q,ply)=>{let v=R.winner(q);return v===null?null:v===q.turn?MATE-ply:-MATE+ply;};
 const encode=(v,ply)=>v>MATE-1000?v+ply:v< -MATE+1000?v-ply:v,decode=(v,ply)=>v>MATE-1000?v-ply:v< -MATE+1000?v+ply:v;
 let root=moves(s);const t=terminal(s,0),draw=history&&(history.get(R.key(s))||0)>=3;
 const result=(move,sc=value)=>({move,score:sc,depth,nodes,hits,cutoffs,researches,elapsed:performance.now()-start,pv:pv.length?pv:move?[move]:[],stopped});
 if(t!==null||!root.length)return result(null,t??-MATE);if(draw)return result(null,0);
 const order=(q,ms,ttm,ply)=>ms.map(m=>{let id=mk(m),p=q.turn,v=m.kind==='pass'?(goal(p,m.to)?500000:100+35*(advance(p,m.to)-advance(p,m.from))):8*(advance(p,m.to)-advance(p,m.from))+12*advance(p,m.to);return [m,(id===ttm?1e8:0)+v+(killers[ply]===id?80:0)+Math.min(500,hist.get(p+id)||0)];}).sort((a,b)=>b[1]-a[1]).map(a=>a[0]);
 root=order(s,root,null,0);let best=root[0];
 function put(k,e){if(history)return;let old=tt.get(k);if(old&&old.depth>e.depth)return;if(tt.size>=limit&&!old)tt.delete(tt.keys().next().value);tt.set(k,e);}
 function child(q,d,a,b,ply){if(!history)return neg(q,d,a,b,ply);let k=R.key(q);history.set(k,(history.get(k)||0)+1);try{return neg(q,d,a,b,ply);}finally{let n=history.get(k)-1;if(n)history.set(k,n);else history.delete(k);}}
 function neg(q,d,a,b,ply){if(nodes>=nodeLimit)throw STOP;nodes++;if((nodes&63)===0&&expired())throw STOP;let t=terminal(q,ply);if(t!==null)return t;let k=history?R.key(q):exact(q),e=tt.get(k),aa=a,bb=b;if(e&&e.depth===d){let v=decode(e.value,ply);if(e.flag===0||e.flag===1&&v>=b||e.flag===-1&&v<=a){hits++;return v;}}
 let ms=moves(q);if(!ms.length)return -MATE+ply;if(history&&(history.get(k)||0)>=3)return 0;if(d===0){if(ms.some(m=>m.kind==='pass'&&goal(q.turn,m.to)))return MATE-ply-1;return score(q,w,m,blend);}
 let v=-INF,bm=null;for(let move of order(q,ms,e?.move&&mk(e.move),ply)){let next=step(q,move),z;if(v===-INF||!pvs)z=-child(next,d-1,-b,-a,ply+1);else{z=-child(next,d-1,-a-1,-a,ply+1);if(z>a&&z<b){researches++;z=-child(next,d-1,-b,-a,ply+1);}}if(z>v){v=z;bm=move;}a=Math.max(a,v);if(a>=b){cutoffs++;let id=mk(move);killers[ply]=id;hist.set(q.turn+id,(hist.get(q.turn+id)||0)+d*d);break;}}
 put(k,{depth:d,value:encode(v,ply),flag:v<=aa?-1:v>=bb?1:0,move:bm});return v;
 }
 for(let d=1;d<=depthMax;d++){try{check();let v=-INF,bm=best;for(let move of order(s,root,mk(best),0)){check();let z=-child(step(s,move),d-1,-INF,-v,1);if(z>v){v=z;bm=move;}}best=bm;value=v;depth=d;pv=[best];let q=step(s,best);for(let i=1;i<d;i++){let e=tt.get(exact(q));if(!e||!e.move||e.depth!==d-i||R.winner(q)!==null)break;pv.push(e.move);q=step(q,e.move);}if(opts.onProgress)opts.onProgress(R.searchSnapshot(result(best)));if(Math.abs(value)>MATE-1000)break;}catch(e){if(e!==STOP)throw e;stopped=true;break;}}
 return result(best);
}
return {...R,reference:R,search,fastLegal:s=>moves(pack(s)),fastFeatures:features,featureNames,WEIGHTS:WEIGHTS.slice(),SCALES:SCALES.slice(),validateWeights,validateModel,neural,score,defaultModel,pack,exact,step};
});
