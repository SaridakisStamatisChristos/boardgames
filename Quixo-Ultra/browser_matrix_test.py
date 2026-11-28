"""Real browser matrix; separate unavailable, blocked and failed outcomes. No storage mocks."""
import functools, json, os, threading, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright, expect, Error
from browser_support import launch, launch_persistent
ROOT=Path(__file__).resolve().parent
HTML=(ROOT/'Quixo-Ultra.html').read_text(encoding='utf-8')
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def exercise(page):
    errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.locator('#mode').select_option('local')
    for _ in range(4):
        page.locator('.cube.selectable').first.click();page.locator('.arrow:enabled').first.click()
    expect(page.locator('#count')).to_have_text('4')
    page.locator('#undo').click();expect(page.locator('#count')).to_have_text('3')
    page.locator('#mode').select_option('ai');page.locator('#difficulty').select_option('easy');page.locator('#side').select_option('2');expect(page.locator('#count')).to_have_text('1')
    page.locator('#mode').select_option('puzzle');page.locator('#puzzleSelect').select_option('0');page.locator('#hint').click();page.locator('.arrow.suggested').click();expect(page.locator('#status')).to_have_text('Puzzle solved!')
    assert not errors,errors

def storage(browser,url):
    context=browser.new_context(reduced_motion='reduce');page=context.new_page()
    try:
        page.goto(url,wait_until='load',timeout=8000)
        # Prove actual browser storage is usable before exercising UI.
        page.evaluate('localStorage.clear()');exercise(page)
        raw=page.evaluate('localStorage.getItem(QuixoAcademy.STORAGE_KEY)');assert raw and len(json.loads(raw)['solved'])==1
        page.reload(wait_until='load');page.locator('#mode').select_option('puzzle');expect(page.locator('#academyProgress')).to_have_text('1 / 132 solved')
        page.close();page=context.new_page();page.goto(url,wait_until='load');page.locator('#mode').select_option('puzzle');expect(page.locator('#academyProgress')).to_have_text('1 / 132 solved')
        assert page.evaluate('localStorage.getItem(QuixoAcademy.STORAGE_KEY)')==raw
        return {'status':'PASS','reload':True,'fresh_page_same_context':True}
    except Error as e:
        if 'ERR_BLOCKED_BY_ADMINISTRATOR' in str(e) or 'SecurityError' in str(e):return {'status':'BLOCKED','error':str(e)}
        raise
    finally:context.close()

def restart_storage(playwright,name,url):
    with tempfile.TemporaryDirectory(prefix='quixo-profile-') as profile:
        ctx=launch_persistent(playwright,name,profile)
        try:
            page=ctx.pages[0] if ctx.pages else ctx.new_page();page.goto(url,wait_until='load',timeout=8000)
            page.evaluate('localStorage.clear()');exercise(page)
            raw=page.evaluate('localStorage.getItem(QuixoAcademy.STORAGE_KEY)');assert raw and len(json.loads(raw)['solved'])==1
        finally:ctx.close()
        ctx=launch_persistent(playwright,name,profile)
        try:
            page=ctx.pages[0] if ctx.pages else ctx.new_page();page.goto(url,wait_until='load');page.locator('#mode').select_option('puzzle');expect(page.locator('#academyProgress')).to_have_text('1 / 132 solved');assert page.evaluate('localStorage.getItem(QuixoAcademy.STORAGE_KEY)')==raw
        finally:ctx.close()
    return {'status':'PASS','same_profile_browser_restart':True}

def main():
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
    rows=[]
    try:
        with sync_playwright() as p:
            for name in ('chromium','firefox','webkit'):
                row={'browser':name};rows.append(row);kind=getattr(p,name)
                try:b=launch(p,name)
                except Error as e:row.update(status='UNAVAILABLE',error=str(e));continue
                try:
                    row['version']=b.version;page=b.new_page(reduced_motion='reduce');page.set_content(HTML);exercise(page);page.close();row['status']='PASS'
                    row['storage_http']=storage(b,f'http://127.0.0.1:{server.server_port}/Quixo-Ultra.html')
                    row['storage_file']=storage(b,(ROOT/'Quixo-Ultra.html').as_uri())
                except Exception as e:row.update(status='FAIL',error=repr(e))
                finally:b.close()
                if row.get('status')=='PASS':
                    for key,url in [('storage_http',f'http://127.0.0.1:{server.server_port}/Quixo-Ultra.html'),('storage_file',(ROOT/'Quixo-Ultra.html').as_uri())]:
                        if row[key]['status']=='PASS':
                            try:row[key]['restart']=restart_storage(p,name,url)
                            except Exception as e:row[key]['restart']={'status':'FAIL','error':repr(e)};row['status']='FAIL'

    finally:server.shutdown();server.server_close()
    print(json.dumps(rows,indent=2));(ROOT/'evidence/browser-matrix.json').write_text(json.dumps(rows,indent=2)+'\n')
    if any(r['status']=='FAIL' for r in rows):raise SystemExit(1)
    if os.getenv('QUIXO_REQUIRE_ALL_BROWSERS')=='1' and any(r['status']!='PASS' or any(r[k]['status']!='PASS' or r[k].get('restart',{}).get('status')!='PASS' for k in ('storage_http','storage_file')) for r in rows):raise SystemExit(2)
if __name__=='__main__':main()
