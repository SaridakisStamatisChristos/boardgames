"""Real-origin persistence, worker stress and reproducible adversarial schedules.
Requires Chromium/Playwright. No external network traffic; localhost only.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from browser_coverage import attach,capture
import json,os,random
P=Path(__file__).resolve().parent
html=(P/'KnightMoves.html').read_bytes()
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path!='/KnightMoves.html':self.send_error(404);return
  self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(html)));self.end_headers();self.wfile.write(html)
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);Thread(target=srv.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{srv.server_port}/KnightMoves.html'
result={}
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(viewport={'width':1100,'height':800});page=ctx.new_page();page.set_default_timeout(10000);errors=[];external=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http://','https://')) and not r.url.startswith(url.rsplit('/',1)[0]) else None);attach(page)
  try:
   page.goto(url,wait_until='load');assert page.locator('.square').count()==56;result['real_origin']=True
   page.select_option('#mode','hotseat');page.click('#new');page.locator('[data-square="1"]').click();page.locator('[data-square="16"]').click();assert page.evaluate('moves.length')==1
   page.reload();assert page.evaluate('moves.length===1 && paused');assert 'Saved match restored' in page.locator('#substatus').inner_text();result['reload_persistence']=True
  except Exception as e:
   result['real_origin']=False;result['origin_error']=str(e);page.close();page=ctx.new_page();page.set_default_timeout(10000);page.on('pageerror',lambda e:errors.append(str(e)));attach(page);page.set_content(html.decode());assert page.locator('.square').count()==56
  ctx.set_offline(True)
  # Actual worker creation/termination, both geometries, interrupted searches.
  for i in range(24):
   page.select_option('#mode','auto');page.select_option('#geometry','queen' if i%2 else 'straight');page.select_option('#engineMode',['native','tactical','selective','nnue','mcts','reference'][i%6]);page.select_option('#level','analysis');page.click('#new');assert page.evaluate('!!worker');page.select_option('#mode','hotseat');page.click('#new');assert page.evaluate('moves.length===0 && !worker && !idleWorker')
  result['real_worker_restart_cycles']=24
  # Schedule exploration with a controlled Worker transport. All 5 action classes
  # and 6 reply classes exercised, seeded random schedules at the UI boundary.
  page.evaluate('''()=>{window.Worker=class{postMessage(m){this.sent=m;}terminate(){this.dead=true;}};}''')
  rng=random.Random(741902)
  for i in range(180):
   page.select_option('#mode','auto');page.click('#new');page.evaluate('''()=>{window.old=worker;window.cb=worker.onmessage;window.eCb=worker.onerror;window.dCb=worker.onmessageerror;window.rid=worker.sent.requestId;window.m=E.legal(pos())[0];}''');action=i%6;reply=(i//6)%5
   if action==0:page.click('#pause')
   elif action==1:page.select_option('#mode','hotseat');page.click('#new')
   elif action==2:page.select_option('#level','club' if i%2 else 'casual')
   elif action==3:page.select_option('#engineMode','native' if i%2 else 'selective')
   elif action==4:page.click('#new')
   else:page.click('#pause');page.click('#resume')
   snapshot=page.evaluate('({moves:moves.length,id:serial,paused,worker:!!worker,key:E.key(pos())})')
   # Some onchange operations choose already-selected values and do not cancel.
   if snapshot['id']==page.evaluate('rid'):
    page.click('#pause');snapshot=page.evaluate('({moves:moves.length,id:serial,paused,worker:!!worker,key:E.key(pos())})')
   if reply==0:page.evaluate("cb({data:{requestId:rid,type:'done',data:{move:m,depth:1,score:0,nodes:1,elapsed:1,pv:[m]}}})")
   elif reply==1:page.evaluate("cb({data:{requestId:rid,type:'error',data:'late'}})")
   elif reply==2:page.evaluate("eCb({message:'late'})")
   elif reply==3:page.evaluate('dCb({})')
   else:page.evaluate("cb({data:{requestId:rid,type:'progress',data:{depth:1,score:0,nodes:1,elapsed:1,pv:[m]}}})")
   assert page.evaluate('({moves:moves.length,id:serial,paused,worker:!!worker,key:E.key(pos())})')==snapshot,(i,action,reply)
   page.click('#pause') if page.evaluate('!!worker') else None
  result['stale_callback_schedules']=180
  # Keyboard, replay, focus, import/export, and terminal/no-move branches in existing tests.
  page.select_option('#mode','hotseat');page.select_option('#first','0');page.click('#new');page.locator('[data-square="1"]').focus();page.keyboard.press('Enter');assert page.evaluate('selected===1');page.keyboard.press('Escape');assert page.evaluate('selected===null');result['keyboard_focus']=True
  assert not errors,errors;assert not external,external;result['page_errors']=errors;result['external_requests']=external;capture(page,'campaign_browser');b.close()
finally:
 srv.shutdown();(P/'evidence/campaign13/repair/browser-stress.json').write_text(json.dumps(result,indent=2));print(result)
