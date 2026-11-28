from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_coverage import attach,capture
P=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(reduced_motion="reduce");errors=[];page.on('pageerror',lambda e:errors.append(str(e)));attach(page);page.set_content((P/'KnightMoves.html').read_text());page.context.set_offline(True)
 page.select_option('#mode','human');page.select_option('#human','1');page.select_option('#level','analysis');page.click('#new')
 page.evaluate("()=>{worker.onmessage({data:{requestId:serial,type:'progress',data:{score:0,depth:95,nodes:1,elapsed:0,pv:[],backend:'MCTS'}}});}");assert page.evaluate('!paused && !!worker')
 for expr in ["{type:'progress',data:{score:0,depth:1,nodes:1,elapsed:0,pv:[],backend:{toString:null}}}","{type:'progress',data:{score:0,depth:33,nodes:1,elapsed:0,pv:[]}}","{type:'error',data:{toString:null}}","{type:'progress',data:{score:0,depth:96,nodes:1,elapsed:0,pv:[],backend:'MCTS'}}"]:
  page.evaluate('()=>{worker.onmessage({data:{...('+expr+'),requestId:serial}});}');assert page.evaluate('paused && !worker && moves.length===0');assert 'invalid' in page.locator('#substatus').inner_text().lower();page.click('#resume')
 page.select_option('#level','casual');page.wait_for_function('moves.length===1',timeout=15000);assert not errors,errors;capture(page,'test_repair4_browser');b.close();print('PASS: malformed backend metadata, oversized reported depth, nonstring error payload, recovery and legal AI reply.')
