from browser_support import launch, screenshot_path
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import json
with sync_playwright() as p:
    browser=launch(p)
    page=browser.new_page(reduced_motion='reduce',viewport={'width':1100,'height':1000})
    errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(Path(__file__).with_name('Quixo-Ultra.html').read_text(encoding='utf-8'))
    page.locator('#mode').select_option('local')
    page.get_by_role('button',name='C1 blank',exact=True).click()
    page.get_by_role('button',name='Insert at A1 from left',exact=True).click()
    page.locator('#openTournament').click()
    expect(page.locator('#tournamentView')).to_be_visible()
    expect(page.locator('#gameView')).to_be_hidden()
    page.locator('#tournamentPairs').fill('2');page.locator('#tournamentMax').fill('8');page.locator('#tournamentBudget').fill('100');page.locator('#tournamentDepth').fill('2')
    page.locator('#tournamentRun').click()
    expect(page.locator('#tournamentStatus')).to_have_text('Completed.',timeout=30000)
    expect(page.locator('#tournamentGames li')).to_have_count(4)
    page.locator('#tournamentExport').click()
    report=json.loads(page.locator('#tournamentReport').input_value());assert len(report['games'])==4 and report['summary']['completePairs']==2
    page.locator('#tournamentTactics').click();expect(page.locator('#tournamentStatus')).to_have_text('Completed.',timeout=30000)
    expect(page.locator('#tournamentSummary')).to_contain_text('/132 correct')
    page.locator('#tournamentPairs').fill('0');page.locator('#tournamentRun').click();expect(page.locator('#tournamentStatus')).to_have_text('Invalid tournament configuration')
    page.locator('#tournamentPairs').fill('100');page.locator('#tournamentMax').fill('300');page.locator('#tournamentBudget').fill('1000000');page.locator('#tournamentDepth').fill('8');page.locator('#tournamentRun').click();page.locator('#tournamentCancel').click();expect(page.locator('#tournamentStatus')).to_contain_text('Cancelled');expect(page.locator('#tournamentExport')).to_be_disabled()
    page.locator('#tournamentRun').click();page.locator('#openStudio').click();expect(page.locator('#studioView')).to_be_visible();expect(page.locator('#tournamentView')).to_be_hidden()
    page.locator('#openGame').click();expect(page.locator('#count')).to_have_text('1');expect(page.locator('#status')).to_contain_text('Player O')
    page.locator('#openTournament').click();page.evaluate("() => {window.Worker=class {constructor(){throw Error('blocked worker')}}}")
    page.locator('#tournamentRun').click();expect(page.locator('#tournamentStatus')).to_contain_text('blocked worker');expect(page.locator('#tournamentRun')).to_be_enabled();expect(page.locator('#tournamentCancel')).to_be_disabled()
    page.set_viewport_size({'width':375,'height':800});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert not errors,errors
    browser.close();print('Tournament browser suite: match, export, tactics, malformed inputs, cancellation, tab isolation, blocked worker, mobile passed')
