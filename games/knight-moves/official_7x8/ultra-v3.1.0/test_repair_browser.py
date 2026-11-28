from pathlib import Path
from browser_coverage import attach,capture
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']); page=b.new_page(reduced_motion="reduce");errors=[];page.on('pageerror',lambda e: errors.append(str(e)));attach(page);page.set_content((P/'KnightMoves.html').read_text());page.context.set_offline(True)
 page.select_option('#mode','hotseat');page.click('#new');page.locator('[data-square="1"]').click();page.locator('[data-square="16"]').click();assert page.evaluate('moves.length')==1
 # Simulate file.text() completing after the user starts a different game.
 page.evaluate('''() => {window.importRaw=JSON.stringify(record());window.delayedImport=$('file').onchange({target:{files:[{size:100,text:()=>new Promise(resolve=>window.finishRead=resolve)}],value:'x'}});}''')
 page.click('#new');page.evaluate('''async()=>{window.finishRead(window.importRaw);await window.delayedImport;}''');assert page.evaluate('moves.length')==0
 # Two asynchronous imports: the newer one must win even if it completes first.
 page.evaluate('''async()=>{let raw=window.importRaw,empty=JSON.stringify(record());let a=$('file').onchange({target:{files:[{size:100,text:()=>new Promise(resolve=>window.finishOld=resolve)}],value:'x'}});await $('file').onchange({target:{files:[{size:100,text:async()=>raw}],value:'x'}});window.finishOld(empty);await a;}''');assert page.evaluate('moves.length')==1
 print('PASS: stale import cannot overwrite a restarted match or newer import')
 page.select_option('#mode','human');page.select_option('#human','1');page.select_option('#level','analysis');page.select_option('#engineMode','native');page.click('#new');assert page.evaluate('!!worker');page.select_option('#engineMode','mcts');page.select_option('#level','casual');page.wait_for_function('moves.length===1',timeout=20000);assert page.evaluate('stats.backend')=='MCTS';assert page.evaluate('moves.length')==1
 print('PASS: changing opponent and difficulty cancels old search and uses new settings')
 page.select_option('#human','0');page.select_option('#engineMode','native');page.uncheck('#ponder');page.click('#new');assert not page.evaluate('!!worker');page.check('#ponder');page.wait_for_function('!!idleWorker && !worker',timeout=10000);assert page.evaluate('moves.length')==0
 print('PASS: enabling pondering takes effect immediately without making a human move')
 # Simulate a live worker returning an impossible no-move result; show recoverable pause.
 page.select_option('#human','1');page.uncheck('#ponder');page.select_option('#level','analysis');page.click('#new');page.evaluate('''()=>{let w=worker;w.terminate();w.onmessage({data:{requestId:serial,type:'done',data:{move:null,score:0,depth:0,nodes:0,elapsed:0,pv:[]}}});}''');assert page.evaluate('paused');assert 'no move' in page.locator('#substatus').inner_text();assert not page.locator('#resume').is_disabled();print('PASS: unexpected no-move reply becomes recoverable pause')
 assert not errors,errors;capture(page,"test_repair_browser");b.close()
