"""Real browser worker: certified winning move and fallback turn handoff."""
from pathlib import Path
import shutil, os, json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    p=browser.new_page(reduced_motion='reduce'); errors=[];p.on('pageerror',lambda e: errors.append(str(e)));p.set_content((root/'KnightMoves.html').read_text())
    assert p.locator('#engineMode').input_value()=='native'
    data=json.loads((root/'evidence/tablebase29/queries.json').read_text())
    fixture=p.evaluate('''qs=>{for(const q of qs){let p=KnightCertified.proof(q.state,q.history);if(!p)continue;let states=q.history.map(KnightTablebase.parse);let moves=[];for(let i=1;i<states.length;i++){let m=E.legal(states[i-1]).find(m=>E.key(E.apply(states[i-1],m))===q.history[i]);if(!m)throw Error('missing legal transition');moves.push(m);}return {record:{version:1,geometry:q.state.geometry,first:states[0].turn,moves,settings:{mode:'human',human:1-q.state.turn,level:'casual',engineMode:'certified',drawRule:true}},move:p.move};}}''',data)
    assert fixture
    p.evaluate('r=>{load(r);resume()}',fixture['record']);p.wait_for_function('!worker && !travel && moves.length>'+str(len(fixture['record']['moves'])),timeout=15000)
    assert p.evaluate('moves.at(-1)')==fixture['move']; assert 'Certified tablebase' in p.locator('#backend').inner_text()
    p.select_option('#mode','human');p.select_option('#human','1');p.select_option('#engineMode','certified');p.select_option('#level','casual');p.click('#new');p.wait_for_function('moves.length===1 && !worker',timeout=15000)
    assert 'Certified tablebase' not in p.locator('#backend').inner_text(); assert not errors,errors
    print('PASS: default native; real certified browser worker, legal proof move, fallback and turn handoff; zero page errors')
    browser.close()
