from pathlib import Path
from browser_coverage import attach,capture
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1280,'height':1000})
    errors=[]; requests=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.on('request',lambda r:requests.append(r.url))
    # Restricted browser policy blocks navigation; load exact HTML into about:blank.
    attach(page);page.set_content((P/'KnightMoves.html').read_text())
    assert page.locator('.square').count()==56
    assert page.locator('.piece').count()==10
    assert page.locator('.orb').count()==2
    page.screenshot(path=str(P/'preview.png'),full_page=True)
    page.select_option('#level','casual')
    page.locator('[data-square="1"]').click()
    assert page.locator('.target').count()>0
    page.locator('[data-square="16"]').click()
    page.wait_for_function("document.getElementById('ply').textContent==='2 / 2'",timeout=10000)
    assert 'Your turn' in page.locator('#turn').inner_text()
    page.click('#hint')
    page.wait_for_function("document.querySelectorAll('.hint').length>=2",timeout=10000)
    page.click('#undo'); assert page.locator('#ply').inner_text()=='0 / 0'
    page.select_option('#mode','hotseat');page.click('#new')
    page.check('#manualRoute');page.locator('[data-square="3"]').click();page.locator('[data-square="2"]').click();page.locator('[data-square="1"]').click()
    assert page.locator('#finish').is_enabled()
    page.click('#finish');assert page.locator('#ply').inner_text()=='1 / 1'
    assert 'Obsidian' in page.locator('#turn').inner_text()
    page.click('#prev');assert page.locator('#ply').inner_text()=='0 / 1'
    page.click('#last');page.click('#resume')
    with page.expect_download() as download:page.click('#export')
    f=download.value.path(); page.locator('#file').set_input_files(str(f));page.wait_for_function("document.getElementById('substatus').textContent.includes('imported')")
    assert page.locator('#ply').inner_text()=='1 / 1'
    # No dialog handler: restart must work even when browser dialogs are dismissed.
    page.select_option('#mode','human');page.select_option('#human','1');page.select_option('#first','0');page.click('#new')
    page.wait_for_function("document.getElementById('ply').textContent==='1 / 1'",timeout=10000)
    assert 'Obsidian · Your turn' in page.locator('#turn').inner_text()
    # Reported match: reject the legacy geometry, then resume the recovered position.
    page.locator('#file').set_input_files(str(P/'reported-match.json'))
    page.wait_for_function("document.getElementById('substatus').textContent.includes('Import rejected')")
    assert page.locator('#ply').inner_text()=='1 / 1'
    page.locator('#file').set_input_files(str(P/'recovered-match.json'))
    page.wait_for_function("document.getElementById('substatus').textContent.includes('imported')")
    assert page.locator('#ply').inner_text()=='9 / 9'
    assert page.locator('#geometry').input_value()=='queen'
    assert page.evaluate("!KnightEngine.canPass(pos(),1,52,1)")
    assert page.evaluate("!KnightEngine.legal(pos()).some(m=>m.kind==='pass'&&KnightEngine.goal(1,m.to))")
    page.select_option('#level','casual')
    page.click('#resume')
    page.wait_for_function("document.getElementById('ply').textContent==='10 / 10'",timeout=10000)
    assert 'Your turn' in page.locator('#turn').inner_text()
    assert page.evaluate("KnightEngine.winner(pos())===null")
    assert page.evaluate("moves[9].kind!=='pass'||moves[9].to!==1")
    # Changing the next-match selector must not mutate a live match.
    page.select_option('#geometry','straight')
    assert page.evaluate("pos().geometry==='queen'")
    assert 'Start a new match' in page.locator('#geometryNote').inner_text()
    page.select_option('#mode','hotseat');page.click('#new')
    assert page.evaluate("pos().geometry==='straight'")
    assert page.locator('#geometryNote').inner_text()==''
    page.locator('[data-square="3"]').click()
    assert page.locator('.target').count()==4
    page.click('#cancelRoute')
    with page.expect_download() as download:page.click('#export')
    page.locator('#file').set_input_files(str(download.value.path()))
    page.wait_for_function("document.getElementById('substatus').textContent.includes('imported')")
    assert page.evaluate("pos().geometry==='straight'")
    assert page.locator('#geometry').input_value()=='straight'
    page.select_option('#mode','human');page.select_option('#human','0');page.click('#new')
    page.locator('[data-square="1"]').click();page.locator('[data-square="16"]').click()
    page.wait_for_function("document.getElementById('ply').textContent==='2 / 2'",timeout=10000)
    assert page.evaluate("pos().geometry==='straight'")
    # Reset a nonempty match without any confirmation dialog.
    page.select_option('#mode','hotseat');page.select_option('#geometry','queen');page.select_option('#first','0');page.click('#new')
    assert page.locator('#ply').inner_text()=='0 / 0'
    assert page.evaluate("KnightEngine.key(pos())===KnightEngine.key(KnightEngine.initial('queen',0))")
    assert page.locator('.logmove').count()==0
    assert page.locator('#undo').is_disabled()
    assert page.locator('#depth').inner_text()=='—'
    page.locator('[data-square="1"]').click();page.locator('[data-square="16"]').click()
    page.click('#prev');assert page.locator('#ply').inner_text()=='0 / 1'
    page.click('#new');assert page.locator('#ply').inner_text()=='0 / 0'
    assert page.evaluate('review===null && !paused && selected===null && path===null && hint===null')
    # Restart while a route is in progress.
    page.locator('[data-square="3"]').click();page.locator('[data-square="2"]').click()
    assert page.locator('#finish').is_enabled()
    page.click('#new');assert page.locator('#finish').is_disabled()
    assert page.evaluate('path===null && selected===null')
    # Cancel an in-flight AI worker and prevent it from modifying the new board.
    page.select_option('#mode','human');page.select_option('#level','analysis');page.click('#new')
    page.locator('[data-square="1"]').click();page.locator('[data-square="16"]').click()
    assert page.evaluate('worker!==null')
    page.select_option('#mode','hotseat');page.select_option('#geometry','straight');page.click('#new')
    assert page.evaluate("worker===null && moves.length===0 && pos().geometry==='straight'")
    page.wait_for_timeout(800)
    assert page.locator('#ply').inner_text()=='0 / 0'
    assert page.locator('#thinking').inner_text()==''
    # Restart a paused imported position.
    page.locator('#file').set_input_files(str(P/'recovered-match.json'))
    page.wait_for_function("document.getElementById('substatus').textContent.includes('imported')")
    page.select_option('#mode','hotseat');page.click('#new')
    assert page.locator('#ply').inner_text()=='0 / 0'
    assert page.evaluate('!paused && review===null')
    # Restart a completed game using a legal replay generated by the engine.
    page.evaluate("""() => {let s=KnightEngine.initial(), ms=[]; for(let i=0;i<60&&!KnightEngine.outcome(s);i++){let m=KnightEngine.search(s,{depth:2,ms:100}).move;if(!m)break;ms.push(m);s=KnightEngine.apply(s,m);} if(!KnightEngine.outcome(s))throw Error('No terminal fixture');load({version:1,geometry:'queen',first:0,moves:ms,settings:{mode:'hotseat'}});} """)
    assert page.evaluate('!!result()')
    page.click('#new');assert page.locator('#ply').inner_text()=='0 / 0'
    assert page.evaluate('!result() && !paused')
    page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert not errors,errors
    assert not [r for r in requests if r.startswith(('http://','https://')) and r!='http://localhost/knight-moves'],requests
    capture(page,"test_browser");browser.close()
    print('Browser PASS: injected local document, board, legal move, AI reply, hint, undo, multi-hop pass, history, import/export, either side, legacy rejection, recovered match and legal AI reply, both passing variants, next-match selector, straight-only import/export and AI, restart without dialogs, review/route/worker/paused/terminal resets, mobile width, no external requests or JS errors.')
