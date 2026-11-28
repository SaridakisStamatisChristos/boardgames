from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_coverage import attach,capture
P=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)));attach(page);page.set_content((P/'KnightMoves.html').read_text());page.context.set_offline(True)
 page.select_option('#mode','human');page.select_option('#human','1');page.select_option('#level','analysis');page.click('#new')
 # Real worker is terminated after capturing callback; injected result exercises protocol receiver.
 for payload,expected in [(None,'Invalid AI response'),({'type':'progress','data':{'score':0,'depth':-1,'nodes':1,'elapsed':0,'pv':[]}},'Invalid AI response'),({'type':'progress','data':{'score':0,'depth':1,'nodes':-1,'elapsed':0,'pv':[]}},'Invalid AI response'),({'type':'weird','data':{}},'Invalid AI response'),({'type':'error','data':'synthetic failure'},'synthetic failure'),({'type':'done','data':{'move':None,'score':0,'depth':0,'nodes':0,'elapsed':0,'pv':[]}},'no move'),({'type':'done','data':{'move':{'kind':'block','from':3,'to':0},'score':0,'depth':1,'nodes':1,'elapsed':0,'pv':[]}},'Invalid AI move'),({'type':'progress','data':{'score':0,'depth':1,'nodes':1,'elapsed':0,'pv':[{'kind':'block','from':3,'to':0}]}},'Invalid AI variation')]:
  page.evaluate('''payload=>{let w=worker;w.terminate();w.onmessage({data:{...payload,requestId:serial}});}''',payload)
  assert page.evaluate('paused && !worker && !idleWorker && moves.length===0');assert expected in page.locator('#substatus').inner_text();page.click('#resume');assert page.evaluate('!!worker')
 page.evaluate("()=>{let w=worker;w.terminate();w.onerror({message:'synthetic crash'});}");assert 'worker failed' in page.locator('#substatus').inner_text();assert page.evaluate('paused && !worker')
 # Constructor and synchronous postMessage failure must pause and permit retry.
 page.evaluate("()=>{window.savedWorker=Worker;window.Worker=function(){throw Error('constructor failure')};}");page.click('#resume');assert 'could not start' in page.locator('#substatus').inner_text()
 page.evaluate("()=>{window.Worker=class{terminate(){}postMessage(){throw Error('post failure')}};}");page.click('#resume');assert 'request failed' in page.locator('#substatus').inner_text()
 page.evaluate('()=>{window.Worker=window.savedWorker;}');page.select_option('#level','casual');page.click('#resume');page.wait_for_function('moves.length===1',timeout=20000)
 # Bad file content or size cannot replace an existing match.
 for raw,size in [('not-json',8),('{}',2000001),('{"version":1,"geometry":"any","first":0,"moves":[]}',60)]:
  page.evaluate('''async ([raw,size])=>{await $('file').onchange({target:{files:[{size,text:async()=>raw}],value:'x'}})}''',[raw,size]);assert 'Import rejected' in page.locator('#substatus').inner_text();assert page.evaluate('moves.length===1')
 # Repetition draw import may not continue after a third occurrence.
 page.select_option('#mode','hotseat');page.click('#new');page.evaluate('''()=>{let s=E.initial(),ms=[];for(let i=0;i<2;i++)for(let m of [{kind:'pass',from:3,to:2},{kind:'pass',from:52,to:51},{kind:'pass',from:2,to:3},{kind:'pass',from:51,to:52}]){let n=E.normalize(s,m);ms.push(n);s=E.apply(s,n);}window.drawRec={version:1,geometry:'queen',first:0,moves:ms,settings:{mode:'hotseat',drawRule:true}};load(drawRec);}''');assert page.evaluate('result().winner===null && result().reason==="threefold repetition"')
 assert page.evaluate('''()=>{let x=structuredClone(drawRec);x.moves.push({kind:'pass',from:3,to:2});try{load(x);return false}catch{return true}}''')
 page.click('#new');page.check('#manualRoute');page.locator('[data-square="3"]').click();page.locator('[data-square="2"]').click();page.locator('[data-square="55"]').click();assert 'Pass not yet committed' in page.locator('#substatus').inner_text();page.keyboard.press('Escape');assert page.evaluate('path===null');page.click('#flip');page.click('#flip');page.click('#pause');page.click('#resume')
 # Storage recovery (mocked storage boundary; real file:// remains blocked by environment).
 page.select_option('#mode','hotseat');page.click('#new');page.locator('[data-square="1"]').click();page.locator('[data-square="16"]').click();saved=page.evaluate('JSON.stringify(record())')
 page2=b.new_page();attach(page2);page2.evaluate('''saved=>{Object.defineProperty(window,'localStorage',{value:{getItem:()=>saved,setItem:()=>{throw Error('quota exceeded')}}})}''',saved);page2.set_content((P/'KnightMoves.html').read_text());assert page2.evaluate('moves.length===1 && paused');assert 'Saved match restored' in page2.locator('#substatus').inner_text();page2.click('#new');assert page2.evaluate('moves.length===0');capture(page2,'test_storage_recovery');page2.close()
 page3=b.new_page();attach(page3);page3.evaluate('''()=>{Object.defineProperty(window,'localStorage',{value:{getItem:()=>'{broken',setItem:()=>{}}})}''');page3.set_content((P/'KnightMoves.html').read_text());assert page3.evaluate('moves.length===0');assert page3.locator('.square').count()==56;capture(page3,'test_storage_corrupt');page3.close()
 assert not errors,errors;capture(page,'test_adversarial_browser');b.close();print('PASS: malformed worker replies, worker errors, failed worker creation and dispatch, retry, corrupt/oversize imports, post-draw rejection, route cancellation and orientation.')
