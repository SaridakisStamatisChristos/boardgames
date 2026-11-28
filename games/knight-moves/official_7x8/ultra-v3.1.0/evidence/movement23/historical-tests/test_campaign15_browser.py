"""Exercise previously unobserved UI recovery and startup paths on the real HTML."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_coverage import attach,capture
P=Path(__file__).resolve().parent
HTML=(P/'KnightMoves.html').read_text()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page();page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));attach(page)
 page.evaluate('''()=>{let value=JSON.stringify({version:1,geometry:'queen',first:0,moves:[],settings:{mode:'hotseat',human:1}});Object.defineProperty(window,'localStorage',{value:{getItem:()=>value,setItem:()=>{throw Error('quota')}}});}''');page.set_content(HTML);page.context.set_offline(True)
 assert 'Saved match restored' in page.locator('#substatus').inner_text();assert page.evaluate('paused && mode==="hotseat" && human===1');page.click('#resume')
 # Route conflict, provisional sphere rendering and completion through the route endpoint.
 page.check('#manualRoute');page.locator('[data-square="3"]').click();page.locator('[data-square="2"]').click();page.locator('[data-square="55"]').click();assert 'Pass not yet committed' in page.locator('#substatus').inner_text();assert page.evaluate('path.join(",")==="3,2"');page.click('#finish');assert page.evaluate('moves.length===1');page.click('#prev');page.click('#next');assert page.evaluate('review===null');page.click('#new')
 # Failed import on the current revision, then recovery.
 page.evaluate('''async()=>await $('file').onchange({target:{files:[{size:10,text:async()=>'{bad'}],value:'x'}})''');assert 'Import rejected' in page.locator('#substatus').inner_text()
 page.evaluate('''()=>{window.Worker=class{postMessage(m){this.sent=m;}terminate(){}};}''');page.select_option('#mode','auto');page.click('#new')
 def fail(code,expected):
  page.evaluate(code);assert page.evaluate('paused && !worker && moves.length===0');assert expected in page.locator('#substatus').inner_text();page.click('#resume');assert page.evaluate('!!worker')
 fail('worker.onerror({message:"fault injection"})','AI worker failed')
 fail('worker.onmessageerror({})','could not be decoded')
 fail('worker.onmessage({data:{requestId:serial,type:"error",data:{}}})','invalid error message')
 fail('worker.onmessage({data:{requestId:serial,type:"error",data:"worker error"}})','worker error')
 fail('worker.onmessage({data:{requestId:serial,type:"done",data:{score:0,depth:1,nodes:1,elapsed:0,pv:[{}]}}})','Invalid AI variation')
 fail('worker.onmessage({data:{requestId:serial,type:"done",data:{score:0,depth:1,nodes:1,elapsed:0,pv:[]}}})','returned no move')
 fail('worker.onmessage({data:{requestId:serial,type:"done",data:{score:0,depth:1,nodes:1,elapsed:0,pv:[],move:{kind:"bad",from:3,to:2}}}})','Invalid AI move')
 # Every engine's score contract is integral, including the MCTS rounded value.
 fail('worker.onmessage({data:{requestId:serial,type:"progress",data:{score:0.5,depth:1,nodes:1,elapsed:0,pv:[]}}})','Invalid AI response')
 # Ponder completion caches worker without playing; actual completed two-ply undo.
 page.select_option('#mode','human');page.select_option('#human','0');page.check('#ponder');page.click('#new');assert page.evaluate('workerKind==="ponder"')
 page.evaluate('''()=>{let m=E.legal(pos())[0];worker.onmessage({data:{requestId:serial,type:'done',data:{score:0,depth:1,nodes:1,elapsed:0,pv:[m],move:m}}});}''');assert page.evaluate('!worker && !!idleWorker && moves.length===0');page.uncheck('#ponder');page.locator('[data-square="1"]').click();page.locator('[data-square="16"]').click();assert page.evaluate('workerKind==="move"')
 page.evaluate('''()=>{let m=E.legal(pos())[0];worker.onmessage({data:{requestId:serial,type:'done',data:{score:0,depth:1,nodes:1,elapsed:0,pv:[m],move:m}}});}''');assert page.evaluate('moves.length===2');page.click('#undo');assert page.evaluate('moves.length===0');assert not errors,errors;capture(page,'test_campaign15_browser');b.close();print('PASS: startup restore, quota error, route conflict, import rejection, worker error/decode/malformed messages, fractional score rejection, ponder completion and two-ply undo')
