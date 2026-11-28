from browser_support import launch, screenshot_path
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import sys
html=Path(__file__).with_name('Quixo-Ultra.html').read_text(encoding='utf-8')
with sync_playwright() as p:
    browser=launch(p)
    page=browser.new_page(reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html)
    page.evaluate('''() => {window.Worker=class {postMessage(){setTimeout(()=>this.onmessage({data:{result:{move:{from:12,to:12}}}}),0)} terminate(){}}}''')
    page.locator('#mode').select_option('ai');page.locator('#side').select_option('2');page.wait_for_timeout(300)
    if '--repro' in sys.argv:
        print('malformed AI:',page.locator('#count').inner_text(),page.locator('#status').inner_text());assert page.locator('#count').inner_text()=='0'
    else:
        expect(page.locator('#count')).to_have_text('1');expect(page.locator('#status')).to_contain_text('Player O')
    page.locator('#openStudio').click();page.locator('#studioDepth').select_option('1');page.locator('#studioAnalyze').click();page.wait_for_timeout(300)
    if '--repro' in sys.argv:
        print('malformed Studio:',errors);assert errors
    else:
        expect(page.locator('#studioResult')).to_contain_text('44 legal actions');assert not errors,errors
    if '--repro' not in sys.argv:
        # Shorten just the recovery watchdog in this fault-injection test.
        page.evaluate("""() => {const real=setTimeout;window.setTimeout=(f,ms,...a)=>real(f,ms===10000?30:ms,...a);window.Worker=class{postMessage(){} terminate(){}}}""")
        page.locator('#studioAnalyze').click();expect(page.locator('#studioResult')).to_contain_text('44 legal actions')
        page.locator('#openGame').click();page.locator('#reset').click();expect(page.locator('#count')).to_have_text('1')
        # A null message is a protocol failure, not a page exception.
        page.evaluate("""() => {window.Worker=class{postMessage(){setTimeout(()=>this.onmessage({data:null}),0)} terminate(){}}}""")
        page.locator('#reset').click();expect(page.locator('#count')).to_have_text('1');assert not errors,errors
    if '--repro' not in sys.argv:
        page.locator('#openTournament').click();page.locator('#tournamentRun').click()
        expect(page.locator('#tournamentStatus')).to_contain_text('Invalid worker message');expect(page.locator('#tournamentRun')).to_be_enabled();expect(page.locator('#tournamentExport')).to_be_disabled()
        page.evaluate("""() => {window.Worker=class{postMessage(){setTimeout(()=>this.onmessage({data:{result:{}}}),0)} terminate(){}}}""")
        page.locator('#tournamentRun').click();expect(page.locator('#tournamentStatus')).to_contain_text('Invalid worker result')
        # Every cancelled game search owns exactly one worker and URL, even under rapid reset.
        page.locator('#openGame').click();page.evaluate("""() => {const realCreate=URL.createObjectURL,realRevoke=URL.revokeObjectURL;window.auditResources={created:0,revoked:0,workers:0,terminated:0};URL.createObjectURL=function(b){auditResources.created++;return realCreate.call(URL,b)};URL.revokeObjectURL=function(u){auditResources.revoked++;return realRevoke.call(URL,u)};window.Worker=class{constructor(){auditResources.workers++}postMessage(){}terminate(){auditResources.terminated++}};for(let i=0;i<50;i++)document.querySelector('#reset').click();document.querySelector('#mode').value='local';document.querySelector('#mode').dispatchEvent(new Event('change'));}""")
        assert page.evaluate('auditResources.created===50&&auditResources.revoked===50&&auditResources.workers===50&&auditResources.terminated===50');assert not errors,errors
    browser.close()
print('Repair cases: invalid AI/studio results, null message and silent-worker watchdog recovery, tournament message rejection and 50 resource-lifecycle cycles passed.' if '--repro' not in sys.argv else 'Baseline failures reproduced.')
