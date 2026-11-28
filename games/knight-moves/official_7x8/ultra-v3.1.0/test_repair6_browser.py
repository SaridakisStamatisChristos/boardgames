from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_coverage import attach,capture
P=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(reduced_motion="reduce");errors=[];page.on('pageerror',lambda e:errors.append(str(e)));attach(page);page.set_content((P/'KnightMoves.html').read_text());page.context.set_offline(True)
 page.evaluate('''()=>{window.Worker=class{postMessage(m){this.sent=m;}terminate(){throw Error('synthetic terminate failure');}};}''');page.select_option('#mode','auto');page.click('#new')
 page.evaluate('''()=>{window.old=worker;window.stale=worker.onmessage;window.staleId=worker.sent.requestId;}''');page.click('#new');assert page.evaluate('worker!==old && moves.length===0 && !!worker && !paused')
 page.evaluate('''()=>{let m=E.legal(pos())[0];stale({data:{requestId:staleId,type:'done',data:{move:m,depth:1,score:0,nodes:1,elapsed:1,pv:[m]}}});}''');assert page.evaluate('moves.length===0 && !paused')
 page.click('#pause');assert page.evaluate('paused && !worker && !idleWorker && searchTimer===null');page.click('#resume');assert page.evaluate('!!worker && !paused')
 # Cache an idle worker by completing an AI move in human mode, then inject failure during its cleanup.
 page.select_option('#mode','human');page.select_option('#human','1');page.click('#new');page.evaluate('''()=>{let m=E.legal(pos())[0];worker.onmessage({data:{requestId:worker.sent.requestId,type:'done',data:{move:m,depth:1,score:0,nodes:1,elapsed:1,pv:[m]}}});}''');assert page.evaluate('moves.length===1 && !!idleWorker && !worker');page.evaluate('idleWorker.onerror({message:"fault"})');assert page.evaluate('!idleWorker && !worker');page.click('#new');assert page.evaluate('moves.length===0 && !!worker && !paused');assert not errors,errors;capture(page,'test_repair6_browser');b.close();print('PASS: throwing active and idle worker termination; stale messages rejected; restart/pause/resume recovered.')
