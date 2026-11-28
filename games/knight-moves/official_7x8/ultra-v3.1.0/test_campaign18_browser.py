"""Additional observable browser control-flow and fault contracts."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_coverage import attach,capture
ROOT=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(reduced_motion="reduce");page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));attach(page)
 page.set_content((ROOT/'KnightMoves.html').read_text());page.context.set_offline(True)
 page.evaluate('''()=>{window.Worker=class{postMessage(m){this.sent=m;}terminate(){this.dead=true;}}}''')
 # A URL allocation failure before construction must be recoverable.
 page.evaluate('''()=>{window.realCreate=URL.createObjectURL;URL.createObjectURL=()=>{throw Error('allocation failed')};}''');page.click('#hint');assert page.evaluate('paused && !worker');assert 'allocation failed' in page.locator('#substatus').inner_text();page.evaluate('()=>{URL.createObjectURL=realCreate;}');page.click('#resume');page.click('#hint')
 # Empty PV is allowed: the chosen move itself still has to be legal.
 page.evaluate('''()=>{let m=E.legal(pos())[0];worker.onmessage({data:{requestId:serial,type:'done',data:{move:m,pv:[],score:0,depth:1,nodes:1,elapsed:0}}});window.oldError=idleWorker.onerror;}''');assert page.evaluate('!!hint && !!idleWorker')
 page.click('#hint');assert page.evaluate('!!worker && !idleWorker');page.evaluate('oldError({message:"stale cache event"})');assert page.evaluate('!!worker && !paused')
 # PV kind mismatch and source mismatch must each be rejected.
 for field in ('kind','from'):
  page.evaluate('''field=>{let ms=E.legal(pos()),m=ms.find(x=>x.kind==='block'),pv=ms.find(x=>field==='kind'?x.kind==='pass':x.kind==='block'&&x.from!==m.from);if(!pv)throw Error('fixture');worker.onmessage({data:{requestId:serial,type:'done',data:{move:m,pv:[pv],score:0,depth:1,nodes:1,elapsed:0}}})}''',field)
  assert page.evaluate('paused && !worker && moves.length===0');assert 'Variation does not start' in page.locator('#substatus').inner_text();page.click('#resume');page.click('#hint')
 page.click('#pause');page.select_option('#mode','hotseat');page.click('#new')
 # Selecting a non-target empty cell clears selection instead of making a move.
 page.locator('[data-square="1"]').click();page.locator('[data-square="0"]').click();assert page.evaluate('selected===null && moves.length===0')
 page.locator('[data-square="1"]').click();page.locator('[data-square="16"]').click();assert page.evaluate('moves.length===1')
 page.evaluate('apply(E.legal(pos())[0])');assert page.evaluate('moves.length===2');page.click('#prev');assert page.evaluate('review===1');page.click('#prev');assert page.evaluate('review===0');page.evaluate('choose(3)');assert page.evaluate('review===0 && path===null && moves.length===2');page.click('#next');assert page.evaluate('review===1');page.click('#next');assert page.evaluate('review===null');page.click('#resume')
 # Undo in automatic mode leaves the machine paused.
 page.select_option('#mode','auto');page.click('#new');page.evaluate('''()=>{let m=E.legal(pos())[0];worker.onmessage({data:{requestId:serial,type:'done',data:{move:m,pv:[m],score:0,depth:1,nodes:1,elapsed:0}}})}''');assert page.evaluate('moves.length===1');page.click('#undo');assert page.evaluate('paused && !worker && moves.length===0')
 assert not errors,errors;capture(page,'test_campaign18_browser');b.close();print('PASS: URL allocation failure, stale cached error, empty PV, kind/from mismatch, review isolation, automatic undo')
