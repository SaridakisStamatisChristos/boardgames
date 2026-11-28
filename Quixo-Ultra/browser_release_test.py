from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from browser_support import launch

with sync_playwright() as p:
    browser=launch(p)
    page=browser.new_page(reduced_motion='reduce')
    errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(Path(__file__).with_name('Quixo-Ultra.html').read_text(encoding='utf-8'))
    # Exercise cancellation in each controller; verify exact ownership and no duplicate releases.
    page.evaluate('''() => {
      const create=URL.createObjectURL, revoke=URL.revokeObjectURL;
      window.releaseAudit={live:new Set(),created:0,revoked:0,workers:0,terminated:0,duplicate:0};
      const a=releaseAudit;
      URL.createObjectURL=function(b){const u=create.call(URL,b);a.live.add(u);a.created++;return u};
      URL.revokeObjectURL=function(u){if(!a.live.delete(u))a.duplicate++;a.revoked++;return revoke.call(URL,u)};
      window.realWorker=Worker;
      window.Worker=class{constructor(){a.workers++;this.dead=false;}postMessage(){}terminate(){if(this.dead)a.duplicate++;this.dead=true;a.terminated++;}};
      const $=id=>document.getElementById(id), change=(id,v)=>{$(id).value=v;$(id).dispatchEvent(new Event('change'))};
      change('side','2');for(let i=0;i<249;i++)$('reset').click();change('mode','local');
      $('openStudio').click();for(let i=0;i<250;i++){$('studioAnalyze').click();$('studioCancel').click();}
      $('openTournament').click();for(let i=0;i<250;i++){$('tournamentRun').click();$('tournamentCancel').click();}
      $('openGame').click();window.Worker=window.realWorker;
    }''')
    result=page.evaluate('({created:releaseAudit.created,revoked:releaseAudit.revoked,workers:releaseAudit.workers,terminated:releaseAudit.terminated,duplicate:releaseAudit.duplicate,live:releaseAudit.live.size})')
    assert result==dict(created=750,revoked=750,workers=750,terminated=750,duplicate=0,live=0),result
    # Real worker execution after stress: 10 separate jobs, each must make exactly one legal move.
    page.locator('#difficulty').select_option('easy') if page.locator('#difficulty').is_enabled() else None
    page.locator('#mode').select_option('ai');page.locator('#difficulty').select_option('easy')
    for i in range(10):
        page.locator('#reset').click();expect(page.locator('#count')).to_have_text('1')
        assert page.evaluate('turn===2 && board.filter(x=>x===1).length===1 && board.filter(x=>x===2).length===0')
    page.locator('#mode').select_option('local')
    assert page.evaluate('releaseAudit.live.size===0 && releaseAudit.created===releaseAudit.revoked && releaseAudit.duplicate===0')
    assert not errors,errors
    browser.close()
print('750 injected cancellations across game, studio and tournament: no outstanding resources or duplicate releases; 10 real AI jobs completed after stress.')
