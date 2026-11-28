"""Real browser regression for pass preview confirmation and repeated sphere moves."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
with sync_playwright() as p:
    executable=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium')
    browser=p.chromium.launch(executable_path=executable, args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(); page.set_default_timeout(5000)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.evaluate("Object.defineProperty(window,'localStorage',{value:{getItem:()=>null,setItem:()=>{}}})");page.set_content((P/'KnightMoves.html').read_text());page.context.set_offline(True)
    def square(x): page.locator(f'[data-square="{x}"]').click()
    for geometry in ('straight','queen'):
        page.select_option('#mode','hotseat');page.select_option('#geometry',geometry);page.select_option('#first','0');page.click('#new')
        page.uncheck('#draw');page.click('#new');page.check('#manualRoute')
        # Same sphere moves back and forth after alternating opponent turns.
        for i,(start,end) in enumerate([(3,2),(52,51),(2,3),(51,52),(3,2),(52,51)]):
            square(start);square(end)
            assert page.evaluate('path.length===2 && moves.length=== '+str(i))
            square(end)
            assert page.evaluate(f'path===null && moves.length==={i+1} && pos().balls[{i%2}]==={end}')
        # Multiple receivers remain legal; clicking a different highlighted receiver extends the route.
        page.click('#new');square(3);square(2);square(1)
        assert page.evaluate('path.join(",")==="3,2,1" && moves.length===0')
        square(1);assert page.evaluate('pos().balls[0]===1 && moves.length===1 && path===null')
        page.click('#undo');assert page.evaluate('moves.length===0 && pos().balls[0]===3')
        square(3);square(2);page.click('#cancelRoute');assert page.evaluate('path===null && moves.length===0 && pos().balls[0]===3')
        square(3);square(2);page.click('#finish');assert page.evaluate('moves.length===1 && pos().balls[0]===2')
    assert not errors,errors
    browser.close()
    print('PASS: repeated sphere moves, both geometries, route extension, undo, cancel and explicit finish; no browser errors')
