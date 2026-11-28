from browser_support import launch, screenshot_path
from pathlib import Path
import json
from playwright.sync_api import sync_playwright, expect
HTML=Path(__file__).with_name('Quixo-Ultra.html').read_text(encoding='utf-8')
with sync_playwright() as p:
    browser=launch(p)
    page=browser.new_page(reduced_motion="reduce", viewport={'width':1100,'height':1000});errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    # Navigation is blocked by sandbox policy. Model storage explicitly and re-open
    # the bundled game in a fresh page with the saved serialized data.
    def load(page, saved=None):
        stub='<script>window.savedData='+json.dumps(saved)+';Object.defineProperty(window,"localStorage",{value:{getItem:k=>window.savedData,setItem:(k,v)=>{window.savedData=v}}});</script>'
        page.set_content(HTML.replace('<body>','<body>'+stub,1))
    load(page);page.locator('#mode').select_option('puzzle');expect(page.locator('#puzzleSelect option')).to_have_count(132)
    expect(page.locator('#academyProgress')).to_have_text('0 / 132 solved')
    def move(m):
        page.locator(f'[data-key="cube-{m["from"]}"]').click()
        fr,to=m['from'],m['to'];r,c=divmod(to,5)
        if fr//5==r: key=f'arrow-{r}-{-1 if c==0 else 5}'
        else: key=f'arrow-{-1 if r==0 else 5}-{c}'
        page.locator(f'[data-key="{key}"]').click()
    ids=page.evaluate('P.map((p,i)=>i).filter(i=>i<12||P[i].plies===5).concat(P.map((p,i)=>i).filter(i=>i>=12&&P[i].plies===1).slice(0,4),P.map((p,i)=>i).filter(i=>i>=12&&P[i].plies===3).slice(0,4))')
    for count,i in enumerate(ids):
        page.locator('#puzzleSelect').select_option(str(i));expect(page.locator('#count')).to_have_text('0')
        wrong=page.evaluate('''() => {let p=puzzle();return Q.legalMoves(board,turn).find(m=>T.moveKey(m)!==T.moveKey(p.solution));}''')
        move(wrong);expect(page.locator('#status')).to_contain_text('failed');expect(page.locator('.cube:enabled')).to_have_count(0)
        expect(page.locator('#academyProgress')).to_have_text(f'{count} / 132 solved')
        page.locator('#undo').click();expect(page.locator('#count')).to_have_text('0')
        for _ in range(3):
            if page.locator('#status').inner_text()=='Puzzle solved!':break
            page.locator('#hint').click();expect(page.locator('.arrow.suggested')).to_have_count(1);page.locator('.arrow.suggested').click()
        expect(page.locator('#status')).to_have_text('Puzzle solved!');expect(page.locator('.cube.win')).not_to_have_count(0)
        expect(page.locator('#academyProgress')).to_have_text(f'{count+1} / 132 solved')
        page.locator('#undo').click();expect(page.locator('#status')).to_contain_text('Find the forced win')
        page.locator('#reset').click();expect(page.locator('#count')).to_have_text('0')
    saved=page.evaluate('savedData');page.close();page=browser.new_page(reduced_motion="reduce", viewport={'width':1100,'height':1000});page.on('pageerror',lambda e: errors.append(str(e)));load(page,saved);page.locator('#mode').select_option('puzzle');expect(page.locator('#academyProgress')).to_have_text(f'{len(ids)} / 132 solved')
    page.locator('#tier').select_option('5');expect(page.locator('#puzzleSelect option')).to_have_count(12);expect(page.locator('#nextUnsolved')).to_be_disabled()
    page.locator('#puzzleSelect').select_option(page.locator('#puzzleSelect option').last.get_attribute('value'));expect(page.locator('#nextPuzzle')).to_be_disabled()
    page.locator('#tier').select_option('1');expect(page.locator('#puzzleSelect option')).to_have_count(60);page.locator('#nextUnsolved').click();assert page.evaluate('!progress.has(puzzle().key)')
    page.locator('#tier').select_option('3');expect(page.locator('#puzzleSelect option')).to_have_count(60);page.locator('#tier').select_option('all');expect(page.locator('#puzzleSelect option')).to_have_count(132)
    page.locator('#puzzleSelect').select_option('0');page.locator('#hint').click();page.locator('.arrow.suggested').click();expect(page.locator('#academyProgress')).to_have_text(f'{len(ids)} / 132 solved')
    page.locator('#tier').select_option('5');page.screenshot(path=screenshot_path('quixo-v1.0.0-academy.png'));page.locator('#mode').select_option('local');expect(page.locator('#puzzleControls')).to_be_hidden();expect(page.locator('.cube.selectable')).to_have_count(16)
    assert not errors,errors
    # Opaque origins (and browsers blocking storage): progress remains usable, no crash.
    blocked=browser.new_page(reduced_motion="reduce", );blocked.set_content(HTML);blocked.locator('#mode').select_option('puzzle');expect(blocked.locator('#academyProgress')).to_contain_text('session only');blocked.locator('#hint').click();blocked.locator('.arrow.suggested').click();expect(blocked.locator('#academyProgress')).to_contain_text('1 / 132 solved')
    browser.close()
print(f'Puzzle Chromium: {len(ids)} challenges solved, failed, undone and reset; 12 advanced, all original; serialized progress re-open (storage stub), duplicate completion, tier filtering, next unsolved and blocked storage passed.')
