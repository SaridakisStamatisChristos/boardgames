"""Linux Chromium process-tree PSS stress; bounded observation, not proof of no leaks."""
import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from browser_support import launch
ROOT=Path(__file__).resolve().parent

def sample(root):
    parents={}
    for path in Path('/proc').iterdir():
        if not path.name.isdecimal():continue
        try:parents[int(path.name)]=int((path/'stat').read_text().rsplit(')',1)[1].split()[1])
        except (FileNotFoundError,ProcessLookupError,PermissionError,ValueError,IndexError):continue
    ids={root}
    while True:
        expanded=ids|{pid for pid,parent in parents.items() if parent in ids}
        if expanded==ids:break
        ids=expanded
    readings={}
    for pid in sorted(ids):
        try:
            fields={line.split(':',1)[0]:line.split(':',1)[1].strip() for line in Path(f'/proc/{pid}/smaps_rollup').read_text().splitlines() if ':' in line}
            readings[str(pid)]={k:int(fields[k].split()[0])*1024 for k in ('Pss','Rss','Private_Clean','Private_Dirty')}
        except (FileNotFoundError,ProcessLookupError):continue
        except OSError:
            if not Path(f'/proc/{pid}').exists():continue
            raise
    assert str(root) in readings and len(readings)>1,readings
    return {'processes':len(readings),'pss':sum(x['Pss'] for x in readings.values()),'rss':sum(x['Rss'] for x in readings.values()),'private':sum(x['Private_Clean']+x['Private_Dirty'] for x in readings.values()),'pids':readings}

def main():
    if sys.platform!='linux':raise SystemExit('Process-tree PSS requires Linux')
    with sync_playwright() as p:
        browser=launch(p,'chromium');page=browser.new_page(reduced_motion='reduce');page.set_content((ROOT/'Quixo-Ultra.html').read_text(encoding='utf-8'));errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        bc=browser.new_browser_cdp_session();info=bc.send('SystemInfo.getProcessInfo')['processInfo'];root=next(x['id'] for x in info if x['type']=='browser');cdp=page.context.new_cdp_session(page)
        page.evaluate('''() => {window.audit={live:new Set(),created:0,revoked:0};const create=URL.createObjectURL,revoke=URL.revokeObjectURL;URL.createObjectURL=function(b){const u=create.call(URL,b);audit.live.add(u);audit.created++;return u};URL.revokeObjectURL=function(u){audit.live.delete(u);audit.revoked++;return revoke.call(URL,u)};}''')
        page.locator('#animationSpeed').select_option('0');page.locator('#difficulty').select_option('easy')
        def cycle():
            page.locator('#mode').select_option('ai');page.locator('#side').select_option('2');page.locator('#reset').click();expect(page.locator('#count')).to_have_text('1',timeout=15000)
            page.locator('#reset').click();page.locator('#mode').select_option('local')
            page.locator('#openStudio').click();page.locator('#studioDepth').select_option('1');page.locator('#studioAnalyze').click();expect(page.locator('#studioResult')).to_contain_text('44 legal actions',timeout=15000)
            page.evaluate("() => {document.getElementById('studioAnalyze').click();document.getElementById('studioCancel').click()}");page.locator('#openTournament').click()
            for id,v in [('tournamentPairs','1'),('tournamentMax','2'),('tournamentDepth','1'),('tournamentBudget','100')]:page.locator('#'+id).fill(v)
            page.locator('#tournamentRun').click();expect(page.locator('#tournamentStatus')).to_have_text('Completed.',timeout=15000)
            page.evaluate("() => {document.getElementById('tournamentRun').click();document.getElementById('tournamentCancel').click()}");page.locator('#openGame').click()
        def settled():
            page.wait_for_timeout(300);cdp.send('HeapProfiler.collectGarbage');page.wait_for_timeout(150)
            resources=page.evaluate('({created:audit.created,revoked:audit.revoked,live:audit.live.size})');assert resources['live']==0 and resources['created']==resources['revoked'],resources
            return {**sample(root),'resources':resources}
        for _ in range(3):cycle()
        base=settled();samples=[]
        for _ in range(5):
            for _ in range(3):cycle()
            samples.append(settled())
        limit=max(64*1024*1024,int(base['pss']*.35));delta=samples[-1]['pss']-base['pss'];peak=max(s['pss'] for s in samples)-base['pss']
        result={'scope':'Chromium root and live Linux descendants; post-GC PSS avoids shared-page double counting; bounded workload, not leak-free certification','browser':browser.version,'warmup_cycles':3,'cycles':15,'completed_workloads_per_cycle':3,'baseline':base,'samples':samples,'delta':delta,'peak_delta':peak,'limit':limit,'page_errors':errors}
        result['passed']=delta<=limit and peak<=2*limit and samples[-1]['processes']<=base['processes']+4 and not errors
        (ROOT/'evidence/browser-process.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('baseline','samples')},indent=2));browser.close();assert result['passed'],result
if __name__=='__main__':main()
