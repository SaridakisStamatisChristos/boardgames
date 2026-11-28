from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_coverage import attach,capture
P=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(reduced_motion="reduce");errors=[];page.on('pageerror',lambda e:errors.append(str(e)));attach(page);page.set_content((P/'KnightMoves.html').read_text());page.context.set_offline(True)
 page.evaluate('''()=>{window.Worker=class{postMessage(m){this.sent=m;}terminate(){this.terminated=true;}};}''');page.select_option('#mode','auto');page.click('#new')
 page.evaluate('''()=>{window.firstId=worker.sent.requestId;window.oldWorker=worker;let m=E.legal(pos())[0];worker.onmessage({data:{requestId:firstId,type:'done',data:{move:m,depth:1,score:0,nodes:1,elapsed:1,pv:[m]}}});}''');assert page.evaluate('moves.length===1 && worker===oldWorker && worker.sent.requestId!==firstId')
 page.evaluate('''()=>{let m=E.legal(pos())[0];worker.onmessage({data:{requestId:firstId,type:'done',data:{move:m,depth:1,score:0,nodes:1,elapsed:1,pv:[m]}}});worker.onmessage({data:{requestId:firstId,type:'error',data:'late error'}});}''');assert page.evaluate('moves.length===1 && !paused && worker===oldWorker')
 page.evaluate('''()=>{let m=E.legal(pos())[0];worker.onmessage({data:{requestId:worker.sent.requestId,type:'done',data:{move:m,depth:1,score:0,nodes:1,elapsed:1,pv:[m]}}});}''');assert page.evaluate('moves.length===2 && !paused')
 page.evaluate('''()=>{worker.onmessage({data:{type:'error',data:'missing request ID'}});}''');assert page.evaluate('paused && !worker && moves.length===2');assert 'identity' in page.locator('#substatus').inner_text();assert not errors,errors;capture(page,'test_repair5_browser');b.close();print('PASS: cached worker reuse; stale done/error rejected even when legal; current reply accepted; missing request identity fails safely.')
