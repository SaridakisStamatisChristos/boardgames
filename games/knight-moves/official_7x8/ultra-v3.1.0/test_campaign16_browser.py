"""Additional behavioral checks: keyboard, review, hints, and worker failures."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_coverage import attach,capture
P=Path(__file__).resolve().parent
HTML=(P/'KnightMoves.html').read_text()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(reduced_motion="reduce");page=ctx.new_page();page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));attach(page)
 page.evaluate("Object.defineProperty(window,'localStorage',{value:{getItem:()=>null,setItem:()=>{}}})");page.set_content(HTML);ctx.set_offline(True)
 page.select_option('#mode','hotseat');page.click('#new')
 # Finish a real provisional sphere route by keyboard while focus is on body.
 page.locator('[data-square="3"]').focus();page.keyboard.press('Enter');page.locator('[data-square="2"]').focus();page.keyboard.press('Space');page.evaluate('document.activeElement.blur()');page.keyboard.press('Enter');assert page.evaluate('moves.length===1 && moves[0].to===2');assert page.locator('[data-square="2"]').get_attribute('class').find('last')>=0
 page.click('#prev');assert page.evaluate('review===0');page.click('#next');assert page.evaluate('review===null');page.click('#undo');assert page.evaluate('moves.length===0');page.locator('[data-square="1"]').click();page.keyboard.press('Escape');assert page.evaluate('selected===null && path===null')
 # Worker startup and dispatch fault injection on live AI turn.
 page.evaluate('()=>{window.Worker=class{constructor(){throw Error("start failure")}}}');page.select_option('#mode','auto');page.click('#new');assert page.evaluate('paused && !worker');assert 'AI could not start' in page.locator('#substatus').inner_text()
 page.evaluate('()=>{window.Worker=class{postMessage(){throw Error("dispatch failure")}terminate(){}}}');page.click('#resume');assert page.evaluate('paused && !worker');assert 'AI request failed' in page.locator('#substatus').inner_text()
 page.evaluate('()=>{window.Worker=class{postMessage(m){this.sent=m;}terminate(){}}}');page.click('#resume');assert page.evaluate('!!worker');page.evaluate('window.late=worker.onmessage;window.lateError=worker.onerror;window.lateDecode=worker.onmessageerror;window.lateId=serial');page.click('#new');page.evaluate('late({data:{requestId:lateId,type:"error",data:"late"}});lateError({message:"late"});lateDecode({})');assert page.evaluate('!paused && worker && moves.length===0')
 # Variations beginning with a different move are rejected even when both moves are legal.
 page.evaluate('''()=>{let [m,n]=E.legal(pos());worker.onmessage({data:{requestId:serial,type:'done',data:{move:m,pv:[n],score:0,depth:1,nodes:1,elapsed:0}}});}''');assert page.evaluate('paused && !worker && moves.length===0');assert 'Variation does not start' in page.locator('#substatus').inner_text()
 # Real hint through the worker transport: block route uses endpoint highlights.
 page.select_option('#mode','human');page.select_option('#human','0');page.click('#new');page.click('#hint');page.evaluate('''()=>{let m=E.legal(pos()).find(x=>x.kind==='block');worker.onmessage({data:{requestId:serial,type:'done',data:{move:m,pv:[m],score:12,depth:1,nodes:1,elapsed:0}}});}''');assert page.evaluate('hint.kind==="block" && moves.length===0');assert page.locator('.square.hint').count()==2
 # Explicit file import too large, malformed, then valid. Stale imports cannot change state.
 page.evaluate('''async()=>await $('file').onchange({target:{files:[{size:2000001,text:async()=>''}],value:'x'}})''');assert 'too large' in page.locator('#substatus').inner_text()
 page.evaluate('''async()=>await $('file').onchange({target:{files:[{size:2,text:async()=>'{x'}],value:'x'}})''');assert 'Import rejected' in page.locator('#substatus').inner_text()
 page.evaluate('''async()=>await $('file').onchange({target:{files:[{size:100,text:async()=>JSON.stringify({version:1,first:1,geometry:'straight',moves:[],settings:{human:1,mode:'hotseat'}})}],value:'x'}})''');assert page.evaluate('geometry==="straight" && first===1 && human===1 && paused');assert 'Match imported' in page.locator('#substatus').inner_text()
 # Export produces a complete JSON record via browser download.
 with page.expect_download() as dl:page.click('#export')
 import json
 assert json.loads(Path(dl.value.path()).read_text())['geometry']=='straight'
 assert not errors,errors;capture(page,'test_campaign16_browser');b.close();print('PASS: keyboard route, review, worker start/dispatch and stale callbacks, PV mismatch, block hint, import bounds and export')
