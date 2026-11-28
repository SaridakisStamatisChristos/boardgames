from browser_support import launch, screenshot_path
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import json
HTML=Path(__file__).with_name('Quixo-Ultra.html').read_text(encoding='utf-8')
with sync_playwright() as p:
    browser=launch(p)
    page=browser.new_page(reduced_motion="reduce", viewport={'width':1100,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(HTML)
    page.locator('#mode').select_option('local');page.get_by_role('button',name='C1 blank',exact=True).click();page.get_by_role('button',name='Insert at A1 from left',exact=True).click()
    page.locator('#openStudio').click();expect(page.locator('#gameView')).to_be_hidden();expect(page.locator('#studioBoard .cube:enabled')).to_have_count(25)
    page.locator('#studioLoadGame').click();expect(page.get_by_role('button',name='Studio A1 X',exact=True)).to_be_visible();expect(page.locator('#studioTurn')).to_have_value('2')
    page.locator('#studioBrush').select_option('2');page.get_by_role('button',name='Studio C3 blank',exact=True).click();expect(page.get_by_role('button',name='Studio C3 O',exact=True)).to_be_visible()
    page.locator('#studioExport').click();code=page.locator('#studioText').input_value();assert code[4]=='2';page.locator('#studioClear').click();page.locator('#studioImport').click();expect(page.get_by_role('button',name='Studio C3 O',exact=True)).to_be_visible()
    page.locator('#studioText').fill('bad');page.locator('#studioImport').click();expect(page.locator('#studioResult')).to_contain_text('Import refused');expect(page.get_by_role('button',name='Studio C3 O',exact=True)).to_be_visible()
    page.locator('#studioDepth').select_option('2');page.locator('#studioAnalyze').click();expect(page.locator('#studioResult')).to_contain_text('completed depth 2');assert page.locator('#studioMoves li').count()>0;expect(page.locator('#studioPV')).not_to_be_empty()
    page.locator('#studioMoves li').nth(1).locator('button').nth(1).click();expect(page.locator('#studioPV')).not_to_be_empty();page.locator('#studioMoves li').first.locator('button').first.click();expect(page.locator('#studioBack')).to_be_enabled();expect(page.locator('#studioMoves li')).to_have_count(0);page.locator('#studioBack').click();page.locator('#studioExport').click();assert page.locator('#studioText').input_value()==code
    # Normal board exploration from empty, keyboard and mouse.
    page.locator('#studioClear').click();page.locator('#studioToggle').click();page.get_by_role('button',name='Studio C1 blank',exact=True).focus();page.keyboard.press('Enter');assert page.evaluate("document.activeElement.matches('#studioBoard .arrow:enabled')");page.keyboard.press('Enter');expect(page.locator('#studioStatus')).to_contain_text('O to move');assert page.evaluate("document.activeElement.matches('#studioBoard .cube:enabled')");page.locator('#studioBack').click();expect(page.locator('#studioStatus')).to_contain_text('X to move')
    # Catalog positions used as custom puzzles, but reachability intentionally untrusted.
    puzzle=page.evaluate('QuixoPuzzles.find(p=>p.plies===5)');payload={'format':'quixo-custom-v1','position':'QX1:'+str(puzzle['turn'])+':'+''.join(map(str,puzzle['board'])),'plies':5,'solution':{'from':12,'to':12},'reachability':'verified'}
    page.locator('#studioText').fill(json.dumps(payload));page.locator('#studioImport').click();expect(page.locator('#studioResult')).to_contain_text('verify again');expect(page.locator('#studioExportPuzzle')).to_be_disabled();page.locator('#studioVerify').click();expect(page.locator('#studioResult')).to_contain_text('Verified: unique');page.locator('#studioExportPuzzle').click();actual=json.loads(page.locator('#studioText').input_value());assert actual['solution']!=payload['solution'] and actual['reachability']=='unverified'
    page.locator('#studioAnalyze').click();expect(page.locator('#studioResult')).to_contain_text('completed depth');page.screenshot(path=screenshot_path('quixo-v1.0.0-preview.png'),full_page=True)
    # Worker delivers after cancellation; result must be discarded.
    page.evaluate('''() => {window.pendingStudio=[];window.Worker=class{constructor(){pendingStudio.push(this)}postMessage(d){this.data=d}terminate(){this.dead=true}deliver(){this.onmessage({data:{result:QuixoStudio[this.data.kind](this.data.board,this.data.turn,this.data.opts)}})}};}''')
    page.locator('#studioAnalyze').click();expect(page.locator('#studioCancel')).to_be_enabled();page.locator('#studioClear').click();page.evaluate('pendingStudio[0].deliver()');expect(page.locator('#studioMoves li')).to_have_count(0)
    page.locator('#studioAnalyze').click();page.locator('#studioCancel').click();page.evaluate('pendingStudio[1].deliver()');expect(page.locator('#studioResult')).to_have_text('Analysis cancelled.')
    page.locator('#studioAnalyze').click();page.locator('#openGame').click();page.evaluate('pendingStudio[2].deliver()');expect(page.locator('#count')).to_have_text('1');expect(page.get_by_role('button',name='A1 X',exact=True)).to_be_visible();page.locator('#openStudio').click();expect(page.locator('#studioMoves li')).to_have_count(0)
    # Worker constructor fallback.
    page.evaluate('() => {window.Worker=class{constructor(){throw Error("blocked")}};}');page.locator('#studioAnalyze').click();expect(page.locator('#studioResult')).to_contain_text('completed depth')
    page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');assert not errors,errors
    browser.close()
print('Chromium studio: editor, import/export, ranked PV, board exploration/back, custom proof, stale worker, cancellation, fallback, game preservation, mobile width passed.')
