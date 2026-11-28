"""Differential replay of four fixed UI mutants; never alters the raw mutation ledger."""
import json
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_support import launch

ROOT = Path(__file__).resolve().parent
CASES = {
    'app-70': ('app.js', 455, 460, 'false', 'true', 'startup'),
    'app-78': ('app.js', 12235, 12237, '<=', '<', 'puzzle'),
    'studio-ui-209': ('studio-ui.js', 1455, 1457, '||', '&&', 'studio'),
    'studio-ui-10': ('studio-ui.js', 10028, 10033, 'false', 'true', 'navigation'),
}
JS = r'''async scenario => {
  const el=id=>document.getElementById(id);
  const check=(v,m)=>{if(!v)throw Error(m)};
  const click=id=>el(id).click();
  const change=(id,v)=>{el(id).value=String(v);el(id).dispatchEvent(new Event('change',{bubbles:true}));};
  const snapshot=()=>({
    status:el('status').textContent, board:[...board], turn, win, animating, busy,
    history:history.length, selected, puzzleState:puzzleState&&{...puzzleState},
    buttons:[...el('board').querySelectorAll('button')].map(b=>[b.dataset.key,b.disabled,b.className]),
    academy:el('academyProgress').textContent,
  });
  const result=[];
  if(scenario==='startup'){
    result.push(snapshot());check(animating===false,'startup animation flag');
    change('mode','local');result.push(snapshot());click('reset');result.push(snapshot());
    return {observations:result};
  }
  if(scenario==='puzzle'){
    const pindex=h=>QuixoPuzzles.findIndex(p=>p.plies===h);
    function setup(h,speed){
      change('mode','puzzle');change('tier','all');change('puzzleSelect',pindex(h));
      change('animationSpeed',speed);
      check(puzzleState.left===h&&history.length===0,'puzzle setup');
    }
    function move(m){
      const cube=el('board').querySelector('[data-key="cube-'+m.from+'"]');
      check(cube&&!cube.disabled,'legal source');cube.click();
      const row=Math.floor(m.from/5)===Math.floor(m.to/5);
      const dir=row?(m.to%5===0?'left':'right'):(m.to<5?'top':'bottom');
      const label='Insert at '+String.fromCharCode(65+m.to%5)+(Math.floor(m.to/5)+1)+' from '+dir;
      const arrow=[...el('board').querySelectorAll('.arrow:enabled')].find(a=>a.getAttribute('aria-label')===label);
      check(arrow,'legal insertion');arrow.click();
    }
    const resize=()=>window.dispatchEvent(new Event('resize'));
    for(const h of [1,3,5]){
      setup(h,0);result.push(snapshot());move(QuixoPuzzles[pindex(h)].solution);result.push(snapshot());
      check(!animating,'synchronous completion');
      if(h>1){
        check(history.length===2&&puzzleState.left===h-2,'defender reply horizon');
        if(puzzleState.phase==='playing'){
          const a=QuixoTactics.analyze(board,turn,puzzle().turn,{plies:puzzleState.left});
          const next=QuixoTactics.optimal(a)[0];check(next,'next proof move');move(next);result.push(snapshot());
        }
      }
      click('undo');result.push(snapshot());click('reset');result.push(snapshot());
    }
    // Real animated callback, cancellation, stale promise settlement and forced completion.
    for(const event of ['reset','undo','resize','speed']){
      setup(3,600);move(QuixoPuzzles[pindex(3)].solution);
      check(animating&&history.length===1&&puzzleState.left===2,'live attack animation');result.push(snapshot());
      if(event==='resize'){resize();resize();}
      else if(event==='speed')change('animationSpeed',0);
      else click(event);
      await new Promise(resolve=>setTimeout(resolve,0));
      result.push(snapshot());
      if(event==='reset'||event==='undo')check(history.length===0&&puzzleState.left===3&&!animating,'cancelled callback changed state');
      else check(history.length===2&&puzzleState.left===1,'forced completion reply');
      click('reset');
    }
    return {observations:result};
  }
  const studioSnap=()=>({
    status:el('studioStatus').textContent,mode:el('studioToggle').textContent,
    path:el('studioPath').textContent,
    buttons:[...el('studioBoard').querySelectorAll('button')].map(b=>[b.dataset.studioKey,b.disabled,b.className]),
  });
  if(scenario==='studio'){
    click('openStudio');result.push(studioSnap());
    check([...el('studioBoard').querySelectorAll('.arrow')].every(b=>b.disabled),'editing enables arrow');
    el('studioBoard').querySelector('.cube').click();result.push(studioSnap());
    click('studioToggle');el('studioBoard').querySelector('.cube:enabled').click();result.push(studioSnap());
    const arrow=el('studioBoard').querySelector('.arrow:enabled');check(arrow,'selected legal move');arrow.click();result.push(studioSnap());
    click('studioToggle');result.push(studioSnap());
    if(!el('studioBack').disabled){click('studioBack');result.push(studioSnap());}
    click('studioClear');result.push(studioSnap());
    click('studioLoadGame');result.push(studioSnap());
    el('studioText').value=QuixoStudio.encode([1,1,1,1,1,...Array(20).fill(0)],1);click('studioImport');
    click('studioToggle');result.push(studioSnap());
    check([...el('studioBoard').querySelectorAll('.arrow')].every(b=>b.disabled),'terminal arrow enabled');
    return {observations:result};
  }
  if(scenario==='navigation'){
    const views=['Game','Studio','Tournament'], traces=[];
    const visible=()=>views.map(v=>!el(v.toLowerCase()+'View').hidden);
    for(const from of views)for(const to of views){
      click('openGame');click('open'+from);
      if(from==='Studio')el('studioBoard').querySelector('.cube:enabled')?.focus();
      const obs=new MutationObserver(()=>{});
      obs.observe(el('gameView'),{attributes:true,attributeFilter:['hidden'],attributeOldValue:true});
      click('open'+to);const records=obs.takeRecords();obs.disconnect();
      traces.push({from,to,oldValues:records.map(r=>r.oldValue)});
      const state=visible();check(state.filter(Boolean).length===1&&state[views.indexOf(to)],'wrong final view');
      result.push({from,to,state,pressed:views.map(v=>el('open'+v).getAttribute('aria-pressed')),
        focus:document.activeElement?.id||document.activeElement?.dataset?.studioKey||document.activeElement?.tagName});
    }
    return {observations:result,traces};
  }
  throw Error('unknown scenario');
}'''

def replay(browser, html, scenario):
    context = browser.new_context(reduced_motion='no-preference')
    try:
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.set_content(html, timeout=15000)
        result = page.evaluate(JS, scenario)
        assert not errors, errors
        return result
    finally:
        context.close()

def main():
    subprocess.run(['node', 'ui_survivor_model.js'], cwd=ROOT, check=True, timeout=30)
    manifest = json.loads(subprocess.check_output(['node', 'ui_ast_candidates.js', '100000'], cwd=ROOT, timeout=30))
    assert manifest['available'] == 844 and len(manifest['selected']) == 844
    by_id = {m['id']: m for m in manifest['selected']}
    original = (ROOT / 'Quixo-Ultra.html').read_text(encoding='utf-8')
    results = []
    with sync_playwright() as p:
        browser = launch(p, 'chromium')
        try:
            for mid, (file, start, end, old, new, scenario) in CASES.items():
                m = by_id[mid]
                assert (m['file'], m['start'], m['end'], m['old'], m['replacement']) == (file, start, end, old, new), m
                source = (ROOT / file).read_text(encoding='utf-8')
                u = source.encode('utf-16-le')
                assert u[start*2:end*2].decode('utf-16-le') == old
                changed = (u[:start*2] + new.encode('utf-16-le') + u[end*2:]).decode('utf-16-le')
                token = '<script>' + source + '</script>'
                assert original.count(token) == 1
                mutant = original.replace(token, '<script>' + changed + '</script>', 1)
                a, b = replay(browser, original, scenario), replay(browser, mutant, scenario)
                assert a['observations'] == b['observations'], (mid, a, b)
                row = {'id':mid, 'equal_event_boundary_snapshots':len(a['observations'])}
                if scenario == 'navigation':
                    witnesses = [{'original': x, 'mutant': y} for x,y in zip(a['traces'],b['traces']) if x != y]
                    assert witnesses, 'expected stronger DOM trace distinction absent'
                    row['dom_trace_counterexamples'] = witnesses
                results.append(row)
        finally:
            browser.close()
    print(json.dumps({'scope':'selected differential browser traces, not mutation kills or whole-program proofs','results':results},indent=2))

if __name__ == '__main__':
    main()
