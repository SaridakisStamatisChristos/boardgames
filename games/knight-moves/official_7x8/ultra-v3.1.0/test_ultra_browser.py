from pathlib import Path
from browser_coverage import attach,capture
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']); page=b.new_page(reduced_motion="reduce",viewport={'width':1280,'height':1000});errors=[];network=[];page.on('pageerror',lambda e: errors.append(str(e)));page.on('request',lambda r:network.append(r.url) if r.url.startswith(('http://','https://')) else None)
 attach(page)
 # Direct file navigation preferred; fallback to exact HTML only if sandbox blocks it.
 try:
  page.goto((P/'KnightMoves.html').as_uri(),wait_until='load',timeout=5000);assert page.locator('.square').count()==56;direct=True
 except Exception as e:
  print('Direct file navigation unavailable:',str(e).splitlines()[0]);page.close();page=b.new_page(reduced_motion="reduce",viewport={'width':1280,'height':1000});page.on('pageerror',lambda e: errors.append(str(e)));page.on('request',lambda r:network.append(r.url) if r.url.startswith(('http://','https://')) else None);attach(page);page.set_content((P/'KnightMoves.html').read_text());direct=False
 page.context.set_offline(True)
 for geometry in ['queen','straight']:
  for engine in ['native','tactical','strategic','nnue','selective','mcts','optimized','hybrid','reference']:
   page.select_option('#mode','human');page.select_option('#human','1');page.select_option('#first','0');page.select_option('#level','casual');page.select_option('#geometry',geometry);page.select_option('#engineMode',engine);page.uncheck('#useBook');page.uncheck('#draw');page.click('#new');page.wait_for_function("document.getElementById('ply').textContent==='1 / 1'",timeout=10000)
   assert page.evaluate('positions[1].geometry')==geometry;assert page.evaluate('engineMode')==engine;assert page.evaluate('!!stats && stats.depth>0');assert page.evaluate('!!KnightEngine.normalize(positions[0], moves[0])')
   if engine in ['native','tactical','strategic','nnue','selective']:assert page.evaluate('stats.backend')=='WebAssembly'
   if engine=='mcts':assert page.evaluate('stats.backend')=='MCTS'
 print('PASS: all nine opponents under both passing rules, offline, legal replies.')
 page.select_option('#engineMode','native');page.check('#draw');page.click('#new');page.wait_for_function("document.getElementById('ply').textContent==='1 / 1'");assert page.evaluate('stats.backend')=='WebAssembly';print('PASS: native repetition-aware search.')
 page.uncheck('#draw');page.select_option('#geometry','queen');page.check('#useBook');page.click('#new');page.wait_for_function("document.getElementById('ply').textContent==='1 / 1'");assert page.evaluate('stats.book===true');print('PASS: opening book.')
 page.uncheck('#useBook');page.select_option('#level','analysis');page.click('#new');page.select_option('#mode','hotseat');page.click('#new');assert page.locator('#ply').inner_text()=='0 / 0';page.wait_for_timeout(500);assert page.locator('#ply').inner_text()=='0 / 0';print('PASS: new match cancels active AI.')
 page.select_option('#level','casual');page.locator('[data-square="1"]').click();page.locator('[data-square="16"]').click();assert page.locator('#ply').inner_text()=='1 / 1';page.click('#hint');page.wait_for_function('!!hint',timeout=20000);page.click('#undo');assert page.locator('#ply').inner_text()=='0 / 0';print('PASS: human move, hint and undo.')
 page.select_option('#mode','human');page.select_option('#human','0');page.select_option('#engineMode','native');page.check('#ponder');page.select_option('#level','casual');page.click('#new');page.wait_for_function('!!idleWorker && !worker',timeout=10000);assert page.locator('#ply').inner_text()=='0 / 0';page.locator('[data-square="1"]').click();page.locator('[data-square="16"]').click();page.wait_for_function("document.getElementById('ply').textContent==='2 / 2'",timeout=10000);assert page.evaluate('stats.cacheReused');page.uncheck('#ponder');print('PASS: pondering never makes a human move; subsequent reply reuses cache.')
 page.select_option('#level','expert');page.select_option('#mode','human');page.select_option('#human','0');page.click('#new');page.screenshot(path=str(P/'preview-ultra.png'),full_page=True)
 if direct:
  page.select_option('#mode','hotseat');page.click('#new');page.locator('[data-square="1"]').click();page.locator('[data-square="16"]').click();page.reload();assert page.locator('#ply').inner_text()=='1 / 1';print('PASS: direct local-file navigation and persistence on reload.')
 assert not errors,errors;assert not network,network;print('PASS: zero network requests, no page errors.');capture(page,"test_ultra_browser");b.close()
