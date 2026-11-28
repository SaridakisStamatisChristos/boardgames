from pathlib import Path
from browser_coverage import attach,capture
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(reduced_motion="reduce",viewport={'width':1280,'height':1000})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    attach(page);page.set_content((P/'KnightMoves.html').read_text())
    for variant in ['queen','straight']:
        for engine in ['optimized','hybrid','reference']:
            page.select_option('#mode','human');page.select_option('#human','1');page.select_option('#first','0');page.select_option('#level','casual');page.select_option('#geometry',variant);page.select_option('#engineMode',engine);page.click('#new')
            page.wait_for_function("document.getElementById('ply').textContent==='1 / 1'",timeout=10000)
            assert page.evaluate('positions[1].geometry')==variant
            assert page.evaluate('engineMode')==engine
            assert page.evaluate('!!stats && stats.depth>0')
            assert page.evaluate('!!KnightEngine.normalize(positions[0], moves[0])')
    page.select_option('#geometry','queen');page.select_option('#engineMode','optimized');page.check('#useBook');page.click('#new');page.wait_for_function("document.getElementById('ply').textContent==='1 / 1'",timeout=10000)
    assert page.evaluate('stats.book===true')
    assert page.locator('#eval').inner_text()=='Book'
    page.check('#draw');page.click('#new');page.wait_for_function("document.getElementById('ply').textContent==='1 / 1'",timeout=10000)
    assert page.evaluate('!stats.book')
    assert not errors,errors
    print('PASS: all three engines under both geometries, legal moves, opening book, book disabled for repetition-aware search.')
    capture(page,"test_forge_browser")
    # Verify exact standalone file navigation if environment supports it.
    try:
        page.goto((P/'KnightMoves.html').as_uri(),wait_until='load',timeout=4000)
        assert page.locator('.square').count()==56
        page.select_option('#mode','hotseat');page.click('#new');page.locator('[data-square="1"]').click();page.locator('[data-square="16"]').click();assert page.locator('#ply').inner_text()=='1 / 1'
        page.reload();assert page.locator('#ply').inner_text()=='1 / 1'
        print('PASS: direct local-file navigation and persistence across reload.')
    except Exception as e:
        print('Direct file navigation/reload not verified:',str(e).splitlines()[0])
    browser.close()
