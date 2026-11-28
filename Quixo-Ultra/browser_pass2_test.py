from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from browser_support import launch

with sync_playwright() as p:
    browser=launch(p);page=browser.new_page(reduced_motion='reduce');errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(Path(__file__).with_name('Quixo-Ultra.html').read_text(encoding='utf-8'))
    page.evaluate('''() => {
      window.RealWorker=Worker;window.inject=null;
      window.Worker=class{postMessage(data){const response=inject(data);setTimeout(()=>this.onmessage({data:response}),0)}terminate(){}};
    }''')
    page.locator('#openTournament').click();page.locator('#tournamentPairs').fill('1');page.locator('#tournamentMax').fill('2');page.locator('#tournamentBudget').fill('100');page.locator('#tournamentDepth').fill('2');
    # Well-shaped summary, but the game objects are null. Must never be exportable.
    page.evaluate('''() => {inject=d=>{const r=QuixoTournament.run(d.config);r.games=[null,null];return {result:r}}}''')
    page.locator('#tournamentRun').click();expect(page.locator('#tournamentStatus')).to_contain_text('Invalid worker result',timeout=2000);expect(page.locator('#tournamentExport')).to_be_disabled()
    # Replayed legal record with corrupted final board; same shape and valid summary.
    page.evaluate('''() => {inject=d=>{const r=QuixoTournament.run(d.config);r.games[0].finalBoard=Array(25).fill(0);return {result:r}}}''')
    page.locator('#tournamentRun').click();expect(page.locator('#tournamentStatus')).to_contain_text('Invalid worker result',timeout=2000)
    # Reject progress with an invalid termination reason before rendering it.
    page.evaluate('''() => {inject=d=>({progress:{completed:1,total:2,game:{opening:1,aColor:1,outcome:'unresolved',moves:[],reason:{toString:0,valueOf:0}}}})}''')
    page.locator('#tournamentRun').click();expect(page.locator('#tournamentStatus')).to_contain_text('Invalid worker progress',timeout=2000);expect(page.locator('#tournamentRun')).to_be_enabled()
    # Valid, structurally consistent report must still be accepted.
    page.evaluate('''() => {inject=d=>({result:QuixoTournament.run(d.config)})}''')
    page.locator('#tournamentRun').click();expect(page.locator('#tournamentStatus')).to_have_text('Completed.',timeout=3000);expect(page.locator('#tournamentExport')).to_be_enabled()
    # Studio must reject an incomplete nonterminal PV and a misordered ranking.
    page.locator('#openStudio').click();page.locator('#studioDepth').select_option('2')
    page.evaluate('''() => {inject=d=>{const r=QuixoStudio.rank(d.board,d.turn,d.opts);r.moves[0].pv=r.moves[0].pv.slice(0,1);r.moves.reverse();return {result:r}}}''')
    page.locator('#studioAnalyze').click();expect(page.locator('#studioResult')).to_contain_text('completed depth 2');assert page.evaluate('''() => {const r=QuixoStudio.rank(Array(25).fill(0),1,{depth:2,budget:120000});return document.querySelector('#studioMoves li button').textContent.endsWith('· '+r.moves[0].score)&&document.querySelector('#studioPV').textContent.includes('O ')}''')
    assert not errors,errors;browser.close()
print('Pass 2: malformed result, corrupted replay, malformed progress, valid report, truncated and misordered PV recovery passed.')
