"""Chromium CDP post-GC heap and DOM counters; real worker/reset and injected cancellation."""
import json, statistics
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from browser_support import launch
ROOT=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=launch(p);page=browser.new_page(reduced_motion='reduce');page.set_content((ROOT/'Quixo-Ultra.html').read_text(encoding='utf-8'));cdp=page.context.new_cdp_session(page)
    cdp.send('HeapProfiler.enable');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.evaluate('''() => {window.heapAudit={live:new Set(),created:0,revoked:0};const create=URL.createObjectURL,revoke=URL.revokeObjectURL;URL.createObjectURL=function(b){const u=create.call(URL,b);heapAudit.live.add(u);heapAudit.created++;return u};URL.revokeObjectURL=function(u){heapAudit.live.delete(u);heapAudit.revoked++;return revoke.call(URL,u)};}''')
    def cycle(n):
        page.evaluate('''n=>{const $=id=>document.getElementById(id),change=(id,v)=>{$(id).value=v;$(id).dispatchEvent(new Event('change'))};change('mode','ai');change('side','2');for(let i=0;i<n;i++)$('reset').click();change('mode','local');$('openStudio').click();for(let i=0;i<n;i++){$('studioAnalyze').click();$('studioCancel').click();}$('openTournament').click();for(let i=0;i<n;i++){$('tournamentRun').click();$('tournamentCancel').click();}$('openGame').click();}''',n)
        page.wait_for_timeout(200)
        assert page.evaluate('heapAudit.live.size===0 && heapAudit.created===heapAudit.revoked')
    def sample():
        cdp.send('HeapProfiler.collectGarbage');page.wait_for_timeout(100);cdp.send('HeapProfiler.collectGarbage');return {**cdp.send('Runtime.getHeapUsage'),**cdp.send('Memory.getDOMCounters')}
    cycle(8);base=sample();samples=[]
    for _ in range(5):cycle(12);samples.append(sample())
    # Allow JIT and engine-internal cache growth. Gate sustained retained growth and detached DOM, not reserved capacity.
    delta=samples[-1]['usedSize']-base['usedSize'];peak=max(s['usedSize'] for s in samples)-base['usedSize'];limit=max(1024*1024,base['usedSize']*.20)
    assert delta<=limit and peak<=2*limit,(base,samples)
    assert samples[-1]['nodes']<=base['nodes']+100 and samples[-1]['documents']<=base['documents']+1,(base,samples)
    assert not errors,errors
    result=dict(baseline=base,samples=samples,delta=delta,peakDelta=peak,limit=limit,cycles=5*12*3,warmup=8*3,resources=page.evaluate('({created:heapAudit.created,revoked:heapAudit.revoked,live:heapAudit.live.size})'),browser=browser.version,scope='renderer isolate after explicit GC; not total browser RSS or individual worker heaps')
    (ROOT/'evidence/heap.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
