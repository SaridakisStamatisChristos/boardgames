"""Exercise actual sphere-to-AI handoff on all engines, and mobile/keyboard inputs."""
from pathlib import Path
import shutil, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
HTML=(ROOT/'KnightMoves.html').read_text()
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);page=browser.new_page();page.set_default_timeout(6000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(HTML);page.context.set_offline(True)
 def click(x):page.locator(f'[data-square="{x}"]').click()
 for g in ('straight','queen'):
  for engine in ('native','strategic','tactical','selective','nnue','mcts','optimized','hybrid','reference'):
   for k,v in [('geometry',g),('mode','human'),('human','0'),('first','0'),('engineMode',engine),('level','casual')]:page.select_option('#'+k,v)
   page.click('#new');click(3);click(2);assert page.evaluate('moves.length>=1 && moves[0].kind==="pass" && moves[0].to===2');page.wait_for_function('moves.length===2 && !worker',timeout=15000);assert page.evaluate('pos().turn===0 && !path && selected===null && !paused && !!E.normalize(positions[1],moves[1])');assert page.evaluate('positions[2].geometry')==g
 print('PASS: 18 real human sphere -> AI handoffs across nine engines and both geometries',flush=True)
 page.select_option('#mode','hotseat');page.click('#new');page.locator('[data-square="3"]').focus();page.keyboard.press('Enter');assert page.evaluate('path.length===1');page.locator('[data-square="2"]').focus();page.keyboard.press('Space');assert page.evaluate('moves.length===1 && pos().turn===1');page.locator('[data-square="52"]').focus();page.keyboard.press('Space');page.locator('[data-square="51"]').focus();page.keyboard.press('Enter');assert page.evaluate('moves.length===2 && pos().turn===0');print('PASS: keyboard Enter/Space commits one turn',flush=True)
 mobile=browser.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);mobile.on('pageerror',lambda e:errors.append(str(e)));mobile.set_content(HTML);mobile.select_option('#mode','hotseat');mobile.locator('#new').tap();mobile.locator('[data-square="3"]').tap();mobile.locator('[data-square="2"]').tap();assert mobile.evaluate('moves.length===1 && pos().turn===1');mobile.locator('[data-square="52"]').tap();mobile.locator('[data-square="51"]').tap();assert mobile.evaluate('moves.length===2 && pos().turn===0');assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth');print('PASS: mobile touch handoff, no horizontal overflow',flush=True)
 assert not errors,errors;browser.close()
