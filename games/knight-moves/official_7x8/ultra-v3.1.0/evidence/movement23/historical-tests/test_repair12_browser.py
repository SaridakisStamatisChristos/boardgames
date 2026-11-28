"""Import races across staged match controls, live user interactions, and worker errors."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_coverage import attach,capture
P=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_default_timeout(3000);attach(page);page.set_content((P/'KnightMoves.html').read_text());page.context.set_offline(True)
 page.select_option('#mode','hotseat');page.click('#new')
 def pending(new_move=False):
  page.evaluate('''newMove=>{let rec=record();if(newMove)rec.moves=[E.legal(pos())[0]];window.raw=JSON.stringify(rec);window.waiting=$('file').onchange({target:{files:[{size:100,text:()=>new Promise((r,j)=>{window.resolveRead=r;window.rejectRead=j})}],value:'x'}});}''',new_move)
 def settle(reject=False):
  page.evaluate('''async reject=>{if(reject)rejectRead(Error('late read failure'));else resolveRead(raw);await waiting;}''',reject)
 for control,value in [('geometry','straight'),('first','1'),('human','1'),('mode','auto')]:
  pending();page.select_option('#'+control,value);settle();assert page.locator('#'+control).input_value()==value,control
 pending();page.check('#draw');settle();assert page.is_checked('#draw');assert page.evaluate("geometry==='queen' && first===0 && human===0 && mode==='hotseat' && !drawRule")
 # The controls are staged, and their new values take effect only at New match.
 page.select_option('#mode','hotseat');page.click('#new');assert page.evaluate("geometry==='straight' && first===1 && human===1 && mode==='hotseat' && drawRule && pos().turn===1")
 page.select_option('#first','0');page.click('#new');pending(True);page.check('#manualRoute');page.locator('[data-square="3"]').click();page.locator('[data-square="2"]').click();settle();assert page.evaluate('path.join(",")==="3,2" && moves.length===0');
 pending(True);page.click('#cancelRoute');settle();assert page.evaluate('!path && moves.length===0')
 page.locator('[data-square="3"]').click();pending(True);page.keyboard.press('Escape');settle();assert page.evaluate('!path && moves.length===0')
 pending(True);page.click('#pause');settle();assert page.evaluate('paused && moves.length===0');page.click('#resume')
 # A rejected superseded read cannot replace the current status.
 pending();page.select_option('#geometry','queen');settle(True);assert 'late read failure' not in page.locator('#substatus').inner_text()
 # Empty input and normal imports.
 page.evaluate("$('file').onchange({target:{files:[],value:'x'}})");assert page.evaluate('moves.length===0')
 pending(True);settle();assert page.evaluate('moves.length===1 && paused')
 # Enter from body completes a real pass; history next / live navigation.
 page.select_option('#first','0');page.click('#new');page.locator('[data-square="3"]').click();page.locator('[data-square="2"]').click();page.evaluate("document.activeElement.blur(); document.body.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}))");assert page.evaluate('moves.length===1');page.click('#prev');page.click('#next');assert page.evaluate('review===null');
 # File chooser opens via the actual import button; cancelling does not change board.
 with page.expect_file_chooser() as f:page.click('#import')
 f.value.set_files([]);assert page.evaluate('moves.length===1')
 # Fault injection at the real UI protocol boundary: malformed telemetry and stale callbacks.
 page.evaluate('''()=>{window.Worker=class{postMessage(m){this.sent=m;}terminate(){}};}''');page.select_option('#mode','auto');page.click('#new')
 for fragment in [{'nodes':1.5},{'elapsed':-1},{'elapsed':float('nan')},{'score':100001},{'depth':1.5},{'pv':None},{'pv':[{}]*33}]:
  # Transport NaN via JS, not Playwright JSON.
  if isinstance(fragment.get('elapsed'),float):page.evaluate("worker.onmessage({data:{requestId:serial,type:'progress',data:{nodes:1,elapsed:NaN,score:0,depth:1,pv:[]}}})")
  else:page.evaluate("fragment=>worker.onmessage({data:{requestId:serial,type:'progress',data:{nodes:1,elapsed:0,score:0,depth:1,pv:[],...fragment}}})",fragment)
  assert page.evaluate('paused && !worker && moves.length===0');page.click('#resume')
 # User pause invalidates a delayed reply and a later import; failed worker is recoverable.
 page.evaluate('()=>{window.lateError=worker.onerror;window.lateDecode=worker.onmessageerror;}');page.click('#pause');page.evaluate('lateError({message:"stale"});lateDecode({})');assert page.evaluate('paused && !worker && moves.length===0');page.click('#resume');assert page.evaluate('!!worker')
 page.click('#pause');assert not errors,errors;capture(page,'test_repair12_browser');b.close();print('PASS: five staged controls, route/selection/escape/pause race, cancelled and normal import, keyboard pass, history, malformed telemetry and stale worker callbacks.')
