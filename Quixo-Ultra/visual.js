(function(root){'use strict';
// Geometry is derived from the validated engine path; the renderer never changes state.
function motion(path){if(!Array.isArray(path)||path.length<2)throw Error('Invalid visual path');const first=path[0],end=path.at(-1),step=path[1]-first;return {removed:first,inserted:end,step,shifts:path.slice(1).map((from,i)=>({from,to:path[i]}))};}
function controller(grid){let current=null,preview=null,audio=null;
 const cell=i=>grid.querySelector(`[data-key="cube-${i}"]`);
 function clearPreview(){if(preview){preview.remove();preview=null;}}
 function ghost(i,mark,layer){const el=cell(i),rect=el.getBoundingClientRect(),base=grid.getBoundingClientRect(),g=document.createElement('span');g.className='cube visual-ghost '+(mark===1?'x':mark===2?'o':'');g.textContent=mark===1?'×':mark===2?'○':'';Object.assign(g.style,{left:`${rect.left-base.left-grid.clientLeft}px`,top:`${rect.top-base.top-grid.clientTop}px`,width:`${rect.width}px`,height:`${rect.height}px`});layer.append(g);return g;}
 function layer(cls){const l=document.createElement('div');l.className=cls;l.setAttribute('aria-hidden','true');grid.append(l);return l;}
 function delta(a,b){const x=cell(a).getBoundingClientRect(),y=cell(b).getBoundingClientRect();return [y.left-x.left,y.top-x.top];}
 function showPreview(before,result){clearPreview();if(current||!grid.getClientRects().length)return;const l=layer('visual-preview');preview=l;for(const i of result.path){const g=ghost(i,result.board[i],l);g.classList.add('preview-face');} }
 function stop(notify=false){clearPreview();const j=current;if(!j)return;current=null;clearTimeout(j.timer);for(const a of j.animations)a.cancel();j.layer.remove();grid.querySelectorAll('.visual-covered').forEach(e=>e.classList.remove('visual-covered'));grid.classList.remove('moving');if(notify)j.done();}
 function play(before,player,result,ms,done){stop();if(!ms||!grid.getClientRects().length||typeof Element.prototype.animate!=='function'){done();return;}const p=motion(result.path),l=layer('visual-layer'),j={layer:l,animations:[],timer:null,done};current=j;grid.classList.add('moving');for(const i of result.path)cell(i).classList.add('visual-covered');
  const animate=(g,frames)=>{j.animations.push(g.animate(frames,{duration:ms,easing:'ease-in-out',fill:'both'}));};
  try{const [dx,dy]=delta(p.shifts[0].to,p.shifts[0].from);const removed=ghost(p.removed,before[p.removed],l);animate(removed,[{transform:'translate(0,0)',opacity:1,offset:0},{transform:'translateY(-13px) scale(1.09)',opacity:0,offset:.34},{opacity:0,offset:1}]);
   for(const s of p.shifts){const g=ghost(s.to,before[s.from],l);const [x,y]=delta(s.to,s.from);animate(g,[{transform:`translate(${x}px,${y}px)`,offset:0},{transform:`translate(${x}px,${y}px)`,offset:.3},{transform:'translate(0,0)',offset:1}]);}
   const inserted=ghost(p.inserted,player,l);animate(inserted,[{transform:`translate(${dx}px,${dy}px)`,opacity:0,offset:0},{transform:`translate(${dx}px,${dy}px)`,opacity:1,offset:.3},{transform:'translate(0,0)',opacity:1,offset:1}]);
   j.timer=setTimeout(()=>{if(current===j)stop(true);},ms+80);Promise.all(j.animations.map(a=>a.finished)).then(()=>{if(current===j)stop(true);},()=>{if(current===j)stop(true);});
  }catch{stop(true);}}
 function unlockSound(){try{const AC=root.AudioContext||root.webkitAudioContext;if(!AC)return;if(!audio)audio=new AC();if(audio.state==='suspended')audio.resume().catch(()=>{});}catch{}}
 function sound(){if(!audio||audio.state!=='running')return;try{const o=audio.createOscillator(),g=audio.createGain(),t=audio.currentTime;o.type='triangle';o.frequency.setValueAtTime(175,t);o.frequency.exponentialRampToValueAtTime(78,t+.09);g.gain.setValueAtTime(.055,t);g.gain.exponentialRampToValueAtTime(.001,t+.11);o.connect(g);g.connect(audio.destination);o.onended=()=>{o.disconnect();g.disconnect();};o.start(t);o.stop(t+.12);}catch{}}
 return {play,stop,showPreview,clearPreview,unlockSound,sound};}
 const api={motion,controller};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.QuixoVisual=api;
})(globalThis);
