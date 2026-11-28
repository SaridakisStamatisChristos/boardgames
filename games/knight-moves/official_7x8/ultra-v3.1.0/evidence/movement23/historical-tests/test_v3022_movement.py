"""Independent rules oracle and real browser movement regression; KM_HTML allows baseline replay."""
from pathlib import Path
from collections import deque, Counter
from random import Random
import os, shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
HTML=Path(os.environ.get('KM_HTML',ROOT/'KnightMoves.html')).read_text()
def goal(p,x): return x//7==(7 if p==0 else 0)
def link(a,b,opp,g):
 dx,dy=b%7-a%7,b//7-a//7
 if a==b or (dx and dy and (g=='straight' or abs(dx)!=abs(dy))): return False
 n=max(abs(dx),abs(dy));sx=(dx>0)-(dx<0);sy=(dy>0)-(dy<0)
 return all(a+i*(sx+7*sy) not in opp for i in range(1,n))
def legal(s):
 p=s['turn'];own=s['blocks'][p];opp=s['blocks'][1-p];ball=s['balls'][p];g=s['geometry'];out={}
 if any(goal(i,x) for i,x in enumerate(s['balls'])):return out
 seen={ball};q=deque([[ball]])
 while q:
  route=q.popleft()
  for b in sorted(own):
   if b not in seen and link(route[-1],b,opp,g):
    seen.add(b);r=route+[b];out[ball,b]={'kind':'pass','from':ball,'to':b,'path':r}
    if not goal(p,b):q.append(r)
 for a in own:
  if a==ball:continue
  for b in range(56):
   if b not in own+opp and sorted((abs(a%7-b%7),abs(a//7-b//7)))==[1,2]:out[a,b]={'kind':'block','from':a,'to':b}
 return out
def transition(s,m):
 s=json.loads(json.dumps(s));p=s['turn']
 if m['kind']=='pass':s['balls'][p]=m['to']
 else:s['blocks'][p]=sorted(m['to'] if x==m['from'] else x for x in s['blocks'][p])
 s['turn']=1-p;return s
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);page=browser.new_page(viewport={'width':1280,'height':1000});page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate("Object.defineProperty(window,'localStorage',{value:{getItem:()=>null,setItem:(k,v)=>window.savedRecord=v}})");page.set_content(HTML);page.context.set_offline(True)
 def square(x):page.locator(f'[data-square="{x}"]').click()
 def start(g='queen',first=0,mode='hotseat',human=0):
  for k,v in [('geometry',g),('first',str(first)),('mode',mode),('human',str(human)),('level','casual')]:page.select_option('#'+k,v)
  page.uncheck('#draw');page.click('#new')
 def commit(m,s,n):
  assert page.evaluate('moves.length')==n+1,'receiver click must commit exactly one move'
  assert page.evaluate('pos()')==transition(s,m)
  assert page.evaluate('path===null && selected===null && hint===null')
  assert page.evaluate('moves.at(-1)')==m
  assert page.evaluate('JSON.parse(savedRecord).moves.length')==n+1
 for g in ('straight','queen'):
  for first in (0,1):
   start(g,first)
   for i in range(8):
    s=page.evaluate('pos()');a=s['balls'][s['turn']];b=(2 if a==3 else 3) if s['turn']==0 else (51 if a==52 else 52)
    square(a);square(b);commit(legal(s)[a,b],s,i);assert f'Player {2-s["turn"]}' in page.locator('#turn').inner_text()
   page.click('#undo');assert page.evaluate('moves.length===7');page.click('#prev');assert page.evaluate('review===6');square(3);assert page.evaluate('moves.length===7');page.click('#last');assert page.evaluate('review===null')
 print('PASS: 32 alternating single-click destinations, both starting sides/geometries, undo/review',flush=True)
 start();page.check('#manualRoute');square(3);square(2);square(1);assert page.evaluate('path.join(",")==="3,2,1" && moves.length===0');page.click('#finish');assert page.evaluate('moves.length===1 && pos().balls[0]===1 && pos().turn===1');page.click('#undo');square(3);square(2);page.click('#cancelRoute');assert page.evaluate('moves.length===0 && !path');square(3);square(2);page.uncheck('#manualRoute');assert page.evaluate('moves.length===0 && !path');square(3);square(2);assert page.evaluate('moves.length===1')
 print('PASS: manual multi-hop, cancellation, mode switching',flush=True)
 rng=Random(2217);count=Counter();fixture=None;winning=None
 for g in ('straight','queen'):
  for first in (0,1):
   start(g,first)
   for _ in range(90):
    s=page.evaluate('pos()');ms=legal(s);assert {(m['from'],m['to']):m for m in page.evaluate('E.legal(pos())')}==ms
    if not ms:break
    n=page.evaluate('moves.length');a=rng.choice(sorted({a for a,b in ms}));ball=s['balls'][s['turn']]
    if rng.random()<.45 and any(a==ball for a,b in ms):a=ball
    choices=[m for (aa,b),m in ms.items() if aa==a];multi=[m for m in choices if len(m.get('path',[]))>2];wins=[m for m in choices if m['kind']=='pass' and goal(s['turn'],m['to'])];m=rng.choice(wins or multi or choices)
    if multi and fixture is None:fixture=(page.evaluate('record()'),multi[0])
    if wins and winning is None:winning=(page.evaluate('record()'),wins[0])
    got=page.evaluate('a=>{document.querySelector(`[data-square="${a}"]`).click();return [...document.querySelectorAll(".target")].map(b=>+b.dataset.square).sort((a,b)=>a-b)}',a);assert got==sorted(b for aa,b in ms if aa==a)
    if rng.random()<.2:
     page.evaluate('document.querySelector("#cancelRoute").click()');assert page.evaluate('!path && selected===null');page.evaluate('a=>document.querySelector(`[data-square="${a}"]`).click()',a)
    page.evaluate('b=>document.querySelector(`[data-square="${b}"]`).click()',m['to']);commit(m,s,n);count[m['kind']]+=1;count['multi']+=len(m.get('path',[]))>2
    if page.evaluate('!!result()'):break
 assert count['pass'] and count['block'] and count['multi'] and fixture
 rec,m=fixture;page.evaluate('r=>load(r)',rec);page.click('#flip');s=page.evaluate('pos()');square(m['from']);square(m['to']);commit(m,s,len(rec['moves']));assert not page.evaluate('paused')
 start();square(52);assert page.evaluate('!path && selected===null');square(3);square(3);assert page.evaluate('!path && selected===null');square(1);square(1);assert page.evaluate('selected===null');square(1);square(52);assert page.evaluate('moves.length===0 && !path && selected===null');square(3);square(55);assert page.evaluate('moves.length===0 && !path')
 print('PASS: independent oracle / reachable games '+str(dict(count)),flush=True)
 start();page.check('#draw');page.click('#new')
 for a,b in [(3,2),(52,51),(2,3),(51,52)]*2:square(a);square(b)
 assert page.evaluate('result().reason')=='threefold repetition';square(3);square(2);assert page.evaluate('moves.length===8');page.click('#undo');assert page.evaluate('!result() && moves.length===7')
 if winning is None:
  games=json.loads((ROOT/'evidence/ultra-games.json').read_text());g=next(g for g in games if g['reason']=='goal' and g['moves'][-1]['kind']=='pass');winning=({'version':1,'geometry':g['geometry'],'first':g['first'],'moves':g['moves'][:-1],'settings':{'mode':'hotseat'}},g['moves'][-1])
 rec,m=winning;page.evaluate('r=>load(r)',rec);square(m['from']);square(m['to']);assert page.evaluate('result().reason')=='goal';assert page.evaluate('moves.length')==len(rec['moves'])+1;square(m['to']);assert page.evaluate('moves.length')==len(rec['moves'])+1
 print('PASS: terminal win, threefold draw, post-terminal protection, undo',flush=True)
 for g in ('straight','queen'):
  for h in (0,1):
   start(g,h,'human',h);rec=page.evaluate('record()');page.evaluate('r=>load(r)',rec);assert page.evaluate('paused');s=page.evaluate('pos()');m=next(m for m in legal(s).values() if m['kind']=='pass');square(m['from']);square(m['to']);page.wait_for_function('moves.length===2 && !worker',timeout=15000);assert page.evaluate('pos().turn')==h;assert not page.evaluate('paused');q=transition(s,m);reply=page.evaluate('moves[1]');assert legal(q)[reply['from'],reply['to']]['kind']==reply['kind'];assert page.evaluate('pos()')==transition(q,reply);page.click('#undo');assert page.evaluate('moves.length===0')
 print('PASS: real native AI handoff after import, both colors/geometries',flush=True)
 assert not errors,errors;browser.close();print('PASS: movement audit; zero page errors',flush=True)
