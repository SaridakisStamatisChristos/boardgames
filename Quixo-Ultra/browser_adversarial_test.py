from browser_support import launch, screenshot_path
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
HTML=Path(__file__).with_name('Quixo-Ultra.html').read_text(encoding='utf-8')
# Deliberately deliver queued responses even after terminate to exercise epoch guard.
FAKE='''window.pending=[]; window.Worker=class {constructor(){pending.push(this)} postMessage(data){this.data=data} terminate(){this.terminated=true} deliver(){this.onmessage({data:{result:QuixoAdvanced.bestMove(this.data.board,this.data.player,this.data.opts)}})}};'''
with sync_playwright() as p:
    browser=launch(p)
    page=browser.new_page(reduced_motion="reduce", ); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(HTML)
    page.locator('#mode').select_option('local')
    page.get_by_role('button',name='C1 blank',exact=True).focus();page.keyboard.press('Enter')
    assert page.evaluate("document.activeElement.matches('.arrow:enabled')")
    page.keyboard.press('Enter');expect(page.locator('#count')).to_have_text('1')
    assert page.evaluate("document.activeElement.matches('.cube:enabled')")
    page.locator('#hint').click();expect(page.locator('.arrow.suggested')).to_have_count(1)
    page.locator('.arrow.suggested').click();expect(page.locator('#count')).to_have_text('2')
    # Instrument real worker creation and termination. Fail if execution falls back silently.
    page.evaluate('''() => {const Real=Worker;window.workers=[];window.Worker=class extends Real{constructor(...a){super(...a);workers.push(this);this.addEventListener('message',e=>{this.received=!!e.data.result})} terminate(){this.terminated=true;super.terminate()}}}''')
    page.locator('#mode').select_option('ai');page.locator('#side').select_option('2');expect(page.locator('#count')).to_have_text('1')
    assert page.evaluate('workers.length===1 && workers[0].terminated===true && workers[0].received===true')
    # All normal work succeeded without main-thread fallback.
    page.evaluate('() => {'+FAKE+'}')
    page.locator('#side').select_option('1')
    def move():
        page.get_by_role('button',name='C1 blank',exact=True).click();page.get_by_role('button',name='Insert at A1 from left',exact=True).click()
    move();expect(page.locator('#status')).to_contain_text('thinking');page.locator('#undo').click()
    page.evaluate('pending[0].deliver()');expect(page.locator('#count')).to_have_text('0');assert page.evaluate('pending[0].terminated')
    move();page.locator('#difficulty').select_option('hard');assert page.evaluate('pending[1].terminated && pending.length===3')
    page.evaluate('pending[1].deliver()');expect(page.locator('#count')).to_have_text('1')
    page.evaluate('pending[2].deliver()');expect(page.locator('#count')).to_have_text('2')
    page.locator('#hint').click();page.locator('#reset').click();page.evaluate('pending[3].deliver()');expect(page.locator('#count')).to_have_text('0');expect(page.locator('.selected')).to_have_count(0)
    # Worker construction failure must still give a valid move.
    page.evaluate('() => {window.Worker=class{constructor(){throw Error("blocked")}}}')
    page.locator('#difficulty').select_option('easy');move();expect(page.locator('#count')).to_have_text('2')
    # Worker runtime failure recovery.
    page.locator('#reset').click();page.evaluate('() => {window.Worker=class{postMessage(){setTimeout(()=>this.onerror({preventDefault(){}}),0)} terminate(){}}}')
    move();expect(page.locator('#count')).to_have_text('2')
    assert not errors,errors
    browser.close()
print('Adversarial Chromium: keyboard, hint, real worker lifecycle, stale completion after undo/reset/difficulty switch, construction/runtime fallback passed.')
