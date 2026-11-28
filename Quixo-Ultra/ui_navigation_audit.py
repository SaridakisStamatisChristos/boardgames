"""Finite navigation trace comparison, not unrestricted DOM equivalence."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from playwright.sync_api import sync_playwright
from browser_support import launch

ROOT = Path(__file__).resolve().parent
JS = r'''() => {
const $=id=>document.getElementById(id), actions=['Game','Studio','Tournament'];
const snapshots=[],errors=[],workers=[];
window.Worker=class{constructor(){this.dead=false;workers.push(this)}postMessage(d){this.data=d}terminate(){this.dead=true}};
const click=x=>$('open'+x).click();
const state=()=>({hidden:actions.map(x=>$(x.toLowerCase()+'View').hidden),pressed:actions.map(x=>$('open'+x).getAttribute('aria-pressed')),focus:document.activeElement?.id||document.activeElement?.dataset?.studioKey||document.activeElement?.dataset?.key||document.activeElement?.tagName,live:workers.filter(x=>!x.dead).length,analysis:$('studioAnalyze').disabled,tournament:$('tournamentRun').disabled,board:$('studioBoard').children.length});
function walk(seq){if(seq.length===5){for(const focus of ['nav','content']){click('Game');for(const x of seq){const visible=actions.find(a=>!$(a.toLowerCase()+'View').hidden);if(focus==='content'){if(visible==='Studio'){$('studioBoard').querySelector('.cube')?.focus();$('studioAnalyze').click()}else if(visible==='Tournament'){$('tournamentRun').focus();$('tournamentRun').click()}else{$('board').querySelector('.cube:enabled')?.focus()}}else{$('open'+x).focus()}click(x);const s=state();if(s.hidden.filter(v=>!v).length!==1||s.pressed.filter(v=>v==='true').length!==1||s.hidden[actions.indexOf(x)]||s.pressed[actions.indexOf(x)]!=='true')errors.push({seq,focus,x,s});snapshots.push(s)} }return;}for(const x of actions)walk([...seq,x]);}
walk([]);click('Studio');const records=[];const observer=new MutationObserver(()=>{});observer.observe($('gameView'),{attributes:true,attributeOldValue:true,attributeFilter:['hidden']});click('Tournament');for(const r of observer.takeRecords())records.push({old:r.oldValue});observer.disconnect();click('Game');return {snapshots,errors,records};
}'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    bundle = (ROOT / 'Quixo-Ultra.html').read_bytes()
    source = (ROOT / 'studio-ui.js').read_bytes()
    manifest = json.loads(subprocess.check_output(['node', 'ui_ast_candidates.js', '100000'], cwd=ROOT, timeout=30))
    assert manifest['available'] == 844
    m, = [x for x in manifest['selected'] if x['id'] == 'studio-ui-10']
    assert (m['file'], m['old'], m['replacement']) == ('studio-ui.js', 'false', 'true')
    u = source.decode('utf-8').encode('utf-16-le')
    i, j = m['start'] * 2, m['end'] * 2
    assert u[i:j].decode('utf-16-le') == m['old']
    changed = (u[:i] + m['replacement'].encode('utf-16-le') + u[j:]).decode('utf-16-le').encode('utf-8')
    token = b'<script>' + source + b'</script>'
    assert bundle.count(token) == 1
    mutant = bundle.replace(token, b'<script>' + changed + b'</script>', 1)
    results = []
    with sync_playwright() as p:
        browser = launch(p, 'chromium')
        for h in (bundle, mutant):
            with browser.new_context(reduced_motion='reduce') as context:
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.set_content(h.decode('utf-8'), timeout=5000)
                r = page.evaluate(JS)
                r['pageErrors'] = errors
                results.append(r)
        version = browser.version
        browser.close()
    a, b = results
    assert not a['errors'] and not b['errors'] and not a['pageErrors'] and not b['pageErrors']
    assert len(a['snapshots']) == 2430 and a['snapshots'] == b['snapshots']
    # The internal DOM trace is observably different: do not claim full equivalence.
    assert a['records'] != b['records']
    report = {'scope': 'Finite depth-five navigation traces, two focus regimes, injected workers; not full DOM trace equivalence',
              'candidate': m, 'stableSnapshots': len(a['snapshots']), 'baselineTrace': a['records'], 'mutantTrace': b['records'],
              'browser': version, 'sourceHash': hashlib.sha256(source).hexdigest(), 'bundleHash': hashlib.sha256(bundle).hexdigest()}
    print(json.dumps(report, indent=2))
    if args.output:
        args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

if __name__ == '__main__':
    main()
