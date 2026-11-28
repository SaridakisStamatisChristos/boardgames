"""Offline real Worker integration, cancellation, fallback, and repeated handoff."""
from pathlib import Path
import shutil, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
HTML=(ROOT/'KnightMoves.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(reduced_motion='reduce');errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(HTML);p.context.set_offline(True)
 p.evaluate('''()=>{Object.defineProperty(navigator,'hardwareConcurrency',{value:4});const Original=window.Worker;window.liveWorkers=new Set();window.createdWorkers=0;window.Worker=class extends Original{constructor(...a){super(...a);createdWorkers++;liveWorkers.add(this);}terminate(){liveWorkers.delete(this);return super.terminate();}}}''')
 for g in ('straight','queen'):
  for draw in (False,True):
   for k,v in [('geometry',g),('mode','human'),('human','0'),('first','0'),('engineMode','parallel'),('level','club')]:p.select_option('#'+k,v)
   p.locator('#draw').set_checked(draw);p.click('#new');p.evaluate('choose(3);choose(2)');p.wait_for_function('moves.length===2 && !worker',timeout=12000);assert p.evaluate('!paused && liveWorkers.size===0 && !!E.normalize(positions[1],moves[1])');assert 'Parallel WASM' in p.locator('#backend').inner_text();p.evaluate('choose(2);choose(3)');p.wait_for_function('moves.length===4 && !worker',timeout=12000);assert p.evaluate('!paused && liveWorkers.size===0')
 print('PASS: 8 real parallel AI handoffs, both geometries and repetition settings, reused facade, offline',flush=True)
 p.select_option('#mode','auto');p.select_option('#level','analysis');p.click('#new');p.wait_for_function('liveWorkers.size>0');p.click('#pause');p.wait_for_function('liveWorkers.size===0');n=p.evaluate('moves.length');p.wait_for_timeout(250);assert p.evaluate('moves.length')==n;assert p.evaluate('paused && !worker');print('PASS: pause cancels all workers and rejects stale replies',flush=True)
 p.select_option('#mode','human');p.select_option('#level','casual');p.click('#new');p.evaluate('choose(3);choose(2)');p.wait_for_function('moves.length===2 && !worker');assert 'fallback' in p.locator('#backend').inner_text();assert p.evaluate('liveWorkers.size===0');print('PASS: short-budget serial fallback',flush=True)
 p.select_option('#level','club');p.select_option('#mode','auto');p.click('#new');p.wait_for_function('moves.length>=3',timeout=15000);p.click('#pause');p.wait_for_function('liveWorkers.size===0');assert not errors,errors;print('PASS: automatic repeated turns, no page errors or retained workers',flush=True)
 b.close()
