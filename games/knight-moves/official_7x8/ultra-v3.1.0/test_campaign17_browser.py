"""Targeted UI protocol/worker lifecycle regressions on exact standalone HTML."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_coverage import attach,capture
ROOT=Path(__file__).resolve().parent
HTML=(ROOT/'KnightMoves.html').read_text()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(reduced_motion="reduce");page=ctx.new_page();page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));attach(page)
 page.evaluate("Object.defineProperty(window,'localStorage',{value:{getItem:()=>null,setItem:()=>{}}})");page.set_content(HTML);ctx.set_offline(True)
 page.evaluate('''()=>{window.Worker=class{postMessage(m){this.sent=m;}terminate(){this.dead=true;}}}''');page.select_option('#mode','auto');page.click('#new')
 # Sparse arrays survive structured clone. Optional booleans must not be coerced into telemetry labels.
 for variant in ['{pv:Array(1)}','{book:"false"}','{selective:"false"}','{cacheReused:1}','{nodes:-1}','{elapsed:-1}','{elapsed:Infinity}','{score:100001}','{depth:1.5}']:
  page.evaluate('''()=>{let data={score:0,depth:1,nodes:1,elapsed:0,pv:[],...'''+variant+'''};worker.onmessage({data:{requestId:serial,type:'progress',data}})}''')
  assert page.evaluate('paused && !worker && moves.length===0'),variant
  assert 'Invalid AI response' in page.locator('#substatus').inner_text();page.click('#resume')
 # A settings change while paused must not schedule an automatic move.
 page.click('#pause');page.select_option('#level','casual');assert page.evaluate('paused && !worker');page.click('#resume')
 # Completion must commit a verified move even if caching the old worker fails.
 page.evaluate('''()=>{let w=worker,handler=w.onmessage;Object.defineProperty(w,'onmessage',{get:()=>handler,set(){throw Error('cache setter failed')},configurable:true});let m=E.legal(pos())[0];handler({data:{requestId:serial,type:'done',data:{move:m,pv:[m],score:0,depth:1,nodes:1,elapsed:0}}});window.discarded=w.dead;}''')
 assert page.evaluate('moves.length===1 && discarded && worker && !paused && !idleWorker')
 # Cached worker errors must discard only that worker; current hint still works.
 page.click('#pause');page.select_option('#mode','human');page.select_option('#human','0');page.click('#new');page.click('#hint')
 page.evaluate('''()=>{let m=E.legal(pos())[0];worker.onmessage({data:{requestId:serial,type:'done',data:{move:m,pv:[m],score:0,depth:1,nodes:1,elapsed:0}}});window.oldIdle=idleWorker;idleWorker.onerror({message:'cache fault'});}''')
 assert page.evaluate('!!hint && !idleWorker && oldIdle.dead && !paused')
 # No file selected, failed stale read, and current valid import are distinct paths.
 page.evaluate('''async()=>await $('file').onchange({target:{files:[],value:'x'}})''');assert page.evaluate('moves.length===0')
 page.evaluate('''()=>{let reject;const promise=new Promise((_,r)=>reject=r);window.failedRead=$('file').onchange({target:{files:[{size:10,text:()=>promise}],value:'x'}});window.rejectRead=reject;}''');page.click('#flip');page.evaluate('''async()=>{rejectRead(Error('stale failure'));await failedRead;}''');assert 'Import rejected' not in page.locator('#substatus').inner_text()
 # Ponder cache is replaced by a hint and a manually cancelled route.
 page.check('#ponder');assert page.evaluate('workerKind==="ponder"');page.click('#hint');assert page.evaluate('workerKind==="hint"');page.evaluate('''()=>{let m=E.legal(pos())[0];worker.onmessage({data:{requestId:serial,type:'done',data:{move:m,pv:[m],score:0,depth:1,nodes:1,elapsed:0}}})}''');page.locator('[data-square="3"]').click();page.click('#cancelRoute');assert page.evaluate('path===null && selected===null')
 # Saved true and false preferences must be restored exactly.
 for value in (True,False):
  page.evaluate('''v=>load({version:1,geometry:'queen',first:0,moves:[],settings:{mode:'hotseat',ponder:v,flip:v}})''',value);assert page.evaluate('[ponder,flip]')==[value,value]
 # A programmatic next callback on live review state must remain at the live endpoint.
 page.evaluate("$('next').onclick()");assert page.evaluate('review===null && paused');page.click('#resume')
 assert not errors,errors;capture(page,'test_campaign17_browser');b.close();print('PASS: sparse variation, boolean metadata, cache setter failure, idle-worker fault, stale read rejection, route cancel')
