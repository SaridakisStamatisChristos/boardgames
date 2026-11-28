"""Animation is not a game state: verify route keyframes, input and cancellation in real Chromium."""
from pathlib import Path
import shutil, os, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
HTML=(ROOT/'KnightMoves.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':1280,'height':1000},reduced_motion='no-preference');errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(HTML)
 def js(s,arg=None):return p.evaluate(s,arg)
 def start(mode='hotseat'):
  p.select_option('#mode',mode);p.select_option('#level','casual');p.click('#new')
 def move(a,z):return js('([a,z])=>{choose(a);choose(z);return {n:moves.length,turn:pos().turn,travel:!!travel}}',[a,z])
 def clean():assert js('!travel && !document.querySelector(".move-ghost,.travelling-destination")')
 start();assert p.locator('#manualRoute,#finish').count()==0
 assert move(3,2)=={'n':1,'turn':1,'travel':True};assert js('moves[0].to===2 && path===null && selected===null && travel.animation.effect.getKeyframes().length===2')
 js('choose(2);choose(2)');assert js('moves.length===1 && pos().turn===1');p.wait_for_function('!travel');clean()
 assert move(52,51)['n']==2;assert move(2,3)['n']==3;p.wait_for_function('!travel');clean()
 games=json.loads((ROOT/'evidence/ultra-games.json').read_text());fixture=None
 for g in games:
  for i,m in enumerate(g['moves']):
   if len(m.get('path',[]))>2:
    rec={'version':1,'geometry':g['geometry'],'first':g['first'],'moves':g['moves'][:i],'settings':{'mode':'hotseat'}}
    fixture=js('([r,m])=>{load(r);return E.legal(pos()).find(x=>x.kind==="pass"&&x.to===m.to)}',[rec,m])
    if fixture and len(fixture['path'])>2:break
  if fixture and len(fixture['path'])>2:break
 assert fixture and len(fixture['path'])>2
 r=js('m=>{choose(m.from);let legal=[...document.querySelectorAll(".target")].map(x=>+x.dataset.square);choose(m.to);const t=travel,frames=t.animation.effect.getKeyframes();let rects=m.path.map(x=>document.querySelector(`[data-square="${x}"]`).getBoundingClientRect());return {legal,frames:frames.map(x=>x.transform),expected:rects.map(q=>`translate(${q.left-rects[0].left}px, ${q.top-rects[0].top}px)`),actual:moves.at(-1),hidden:!!document.querySelector(".travelling-destination"),turn:pos().turn}}',fixture)
 assert fixture['to'] in r['legal'] and r['actual']==fixture and len(r['frames'])==len(fixture['path']) and r['hidden'];assert r['frames']==r['expected'],r
 p.wait_for_function('!travel');clean()
 print('PASS: direct pass, rapid input, complete indirect route keyframes and cleanup',flush=True)
 for action in ('undo()','start()','goReview(0)','load(record())',"$('flip').click()","window.dispatchEvent(new Event('resize'))","window.dispatchEvent(new Event('scroll'))"):
  start();move(3,2);js(action);clean();p.wait_for_timeout(260);clean()
 start('human');js('()=>{window.savedAnimate=Element.prototype.animate;Element.prototype.animate=()=>{throw Error("injected animation fault")}}');assert move(3,2)['n']==1;p.wait_for_function('moves.length===2 && !worker',timeout=15000);clean();js('()=>{Element.prototype.animate=savedAnimate}')
 p.emulate_media(reduced_motion='reduce');start();assert move(3,2)=={'n':1,'turn':1,'travel':False};clean()
 p.emulate_media(reduced_motion='no-preference');start();assert move(1,16)['travel'];assert js('travel.kind==="block" && travel.ghost.querySelector(".piece") && travel.animation.effect.getKeyframes().length===2');p.wait_for_function('!travel');clean()
 assert not errors,errors;print('PASS: undo/new/review/import/flip/resize/scroll, animation failure, reduced motion, block animation, zero page errors',flush=True);b.close()
