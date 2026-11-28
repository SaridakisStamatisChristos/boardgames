from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_coverage import attach,capture
P=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(reduced_motion="reduce");errors=[];page.on('pageerror',lambda e:errors.append(str(e)));attach(page);page.set_content((P/'KnightMoves.html').read_text());page.context.set_offline(True)
 page.select_option('#mode','hotseat');page.click('#new')
 # A pending import must not roll back a later explicit live-setting change.
 for action,expected in [(lambda:page.select_option('#level','casual'),"level==='casual'"),(lambda:page.select_option('#engineMode','mcts'),"engineMode==='mcts'"),(lambda:page.check('#useBook'),"useBook"),(lambda:page.check('#ponder'),"ponder"),(lambda:page.click('#flip'),"flip")]:
  page.evaluate('''()=>{window.raw=JSON.stringify(record());window.waiting=$('file').onchange({target:{files:[{size:100,text:()=>new Promise(r=>window.resolveRead=r)}],value:'x'}});}''')
  action();page.evaluate('''async()=>{resolveRead(raw);await waiting;}''');assert page.evaluate(expected),expected
 # An ordinary import with no intervening change still works.
 page.evaluate('''async()=>{let rec=record();rec.settings.level='master';await $('file').onchange({target:{files:[{size:100,text:async()=>JSON.stringify(rec)}],value:'x'}});}''');assert page.evaluate("level==='master' && paused")
 assert not errors,errors;capture(page,'test_repair10_browser');b.close();print('PASS: delayed import cannot roll back five later live settings; ordinary import accepted')
