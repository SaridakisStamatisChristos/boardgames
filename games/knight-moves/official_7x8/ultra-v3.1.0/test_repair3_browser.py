from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_coverage import attach,capture
P=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(reduced_motion="reduce");errors=[];page.on('pageerror',lambda e:errors.append(str(e)));attach(page);page.set_content((P/'KnightMoves.html').read_text());page.context.set_offline(True)
 page.select_option('#mode','human');page.select_option('#human','1');page.select_option('#level','casual')
 # Simulate a worker which accepts the message but never replies, using a shortened watchdog only in the harness.
 page.evaluate('''()=>{window.RealWorker=Worker;window.realSetTimeout=setTimeout;window.Worker=class{postMessage(){} terminate(){this.terminated=true}};window.setTimeout=(f,ms,...a)=>realSetTimeout(f,ms===5250?20:ms,...a);}''');page.click('#new');page.wait_for_function('paused && !worker',timeout=2000);assert 'timed out' in page.locator('#substatus').inner_text();assert page.evaluate('searchTimer===null && moves.length===0')
 page.evaluate('''()=>{window.Worker=RealWorker;window.setTimeout=realSetTimeout;}''');page.click('#resume');page.wait_for_function('moves.length===1 && !!idleWorker',timeout=10000);assert page.evaluate('searchTimer===null');page.evaluate('''()=>{let w=idleWorker;w.onerror({message:'idle crash'});}''');assert page.evaluate('idleWorker===null');
 # Cache errors must not poison subsequent search.
 page.evaluate('''()=>{let m=E.legal(pos())[0];apply(m);}''');page.wait_for_function('moves.length===3',timeout=10000)
 page.select_option('#level','analysis');page.click('#new');page.evaluate('''()=>{let w=worker;w.onmessageerror({});}''');assert page.evaluate('paused && !worker && searchTimer===null');assert 'decoded' in page.locator('#substatus').inner_text()
 # Two individually legal moves cannot serve as a mismatched reported PV and chosen move.
 page.click('#resume');page.evaluate('''()=>{let [a,b]=E.legal(pos());worker.onmessage({data:{requestId:serial,type:'done',data:{move:a,depth:1,score:0,nodes:1,elapsed:1,pv:[b]}}});}''');assert page.evaluate('paused && !worker && moves.length===0 && searchTimer===null');assert 'Variation does not start' in page.locator('#substatus').inner_text()
 # Stale watchdog callback after a new match must not pause the replacement game.
 page.select_option('#level','casual');page.evaluate('''()=>{window.savedTimers=[];window.setTimeout=(f,ms,...a)=>{if(ms===5250)savedTimers.push(f);return realSetTimeout(f,ms,...a)};}''');page.click('#resume');page.select_option('#mode','hotseat');page.click('#new');page.evaluate('savedTimers[0]()');assert page.evaluate('!paused && !worker && moves.length===0 && searchTimer===null');page.evaluate('window.setTimeout=realSetTimeout')
 assert not errors,errors;capture(page,'test_repair3_browser');b.close();print('PASS: silent-worker timeout, retry, idle-worker fault, message decoding, inconsistent PV, stale timeout cancellation.')
