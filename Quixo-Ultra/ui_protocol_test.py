"""Deterministic real-DOM controller tests with injected worker responses and virtual timers."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_support import launch
ROOT=Path(__file__).resolve().parent
JS=r'''() => {
 const $=id=>document.getElementById(id), click=id=>$(id).click(), change=(id,v)=>{$(id).value=String(v);$(id).dispatchEvent(new Event('change'));}, check=(v,m)=>{if(!v)throw Error('ASSERT: '+m)};
 const cases=[];const test=(name,f)=>{try{f();cases.push({name,status:'PASS'})}catch(e){cases.push({name,status:'FAIL',error:String(e)})}};
 const realSet=setTimeout,realClear=clearTimeout;let seq=0,timers=new Map(),workers=[],urls=new Set(),dupes=0;
 window.setTimeout=(f,ms,...a)=>{const id=++seq;timers.set(id,{f:()=>f(...a),ms});return id;};window.clearTimeout=id=>timers.delete(id);
 const tick=ms=>{for(const [id,t] of [...timers])if(t.ms===ms&&timers.delete(id))t.f();};
 const zero=()=>{for(let i=0;i<5;i++)tick(0)};
 const oldCreate=URL.createObjectURL,oldRevoke=URL.revokeObjectURL;
 URL.createObjectURL=b=>{const u=oldCreate.call(URL,b);urls.add(u);return u};URL.revokeObjectURL=u=>{if(!urls.delete(u))dupes++;oldRevoke.call(URL,u)};
 window.Worker=class{constructor(){workers.push(this);this.dead=false}postMessage(d){this.data=d}terminate(){if(this.dead)dupes++;this.dead=true}emit(data){this.onmessage({data})}};
 const current=()=>workers.at(-1), emit=r=>current().emit({result:r}), finished=()=>check(urls.size===0&&dupes===0,'leaked or double-released resource');
 const text=id=>$(id).textContent, has=(id,s)=>text(id).includes(s), assertReady=()=>check(!$('tournamentRun').disabled&&$('tournamentCancel').disabled&&$('tournamentExport').disabled,'tournament controls not recovered');
 change('animationSpeed',0);change('mode','local');
 test('game legal turn and undo',()=>{click('reset');const b=boardFromGame();check(document.querySelectorAll('#board .cube.selectable').length===16,'outer ring');document.querySelector('#board [data-key="cube-0"]').click();check(document.querySelectorAll('#board .arrow:enabled').length===2,'corner arrows');document.querySelector('#board .arrow:enabled').click();check(turnFromGame()===2&&Number(text('count'))===1,'first turn');check(boardFromGame().filter(x=>x===1).length===1,'piece count');click('undo');check(turnFromGame()===1&&JSON.stringify(boardFromGame())===JSON.stringify(b),'undo');});
 test('game stale response after reset',()=>{change('mode','ai');change('side',2);const old=current();click('reset');const active=current();check(old.dead&&!active.dead,'wrong worker ownership');old.emit({result:{move:{from:0,to:4},score:0,depth:1,nodes:1}});check(Number(text('count'))===0,'stale response changed game');active.emit({result:{move:{from:0,to:4},score:0,depth:1,nodes:1}});check(Number(text('count'))===1&&turnFromGame()===2,'active response did not commit');finished();});
 test('game invalid worker score and budget fallback',()=>{click('reset');const w=current();w.emit({result:{move:{from:0,to:4},score:Infinity,depth:1,nodes:1}});check(w.dead&&Number(text('count'))===0,'invalid score accepted');zero();check(Number(text('count'))===1,'fallback did not play');click('reset');const w2=current();w2.emit({result:{move:{from:0,to:4},score:0,depth:1,nodes:10001}});check(w2.dead&&Number(text('count'))===0,'invalid budget accepted');zero();check(Number(text('count'))===1,'budget fallback did not play');finished();});
 change('mode','local');click('openStudio');change('studioDepth',1);
 test('studio duplicate root and stale result',()=>{click('studioAnalyze');const old=current();click('studioCancel');click('studioAnalyze');const w=current(),d=w.data,r=QuixoStudio.rank(d.board,d.turn,d.opts);old.emit({result:r});check(has('studioResult','Analyzing'),'stale rank');r.moves[1]=r.moves[0];w.emit({result:r});check(w.dead&&has('studioResult','Analyzing'),'duplicate rank accepted');zero();check(has('studioResult','44 legal actions'),'rank fallback failed');finished();});
 test('studio false multiple and shorter proof metadata',()=>{change('studioHorizon',3);for(const r of [{status:'multiple',distance:3,count:1,nodes:1},{status:'shorter',distance:3,count:1,nodes:1},{status:'terminal',nodes:0}]){click('studioVerify');emit(r);zero();check(has('studioResult','No forced win'),'invalid proof metadata accepted: '+r.status);finished();}});
 test('studio valid proof and export',()=>{const p=QuixoPuzzles.find(x=>x.plies===1);$('studioText').value=QuixoStudio.encode(p.board,p.turn);click('studioImport');change('studioHorizon',1);click('studioVerify');const w=current(),d=w.data,r=QuixoStudio.verify(d.board,d.turn,d.opts);check(r.status==='verified','fixture must be unique');w.emit({result:r});check(has('studioResult','Verified')&&!$('studioExportPuzzle').disabled,'valid proof rejected');click('studioExportPuzzle');check($('studioText').value.startsWith('{'),'export did not publish JSON');check(JSON.parse($('studioText').value).position===r.puzzle.position,'export mismatch');finished();});
 click('openTournament');change('tournamentPairs',1);change('tournamentMax',2);change('tournamentDepth',1);change('tournamentBudget',100);
 test('tournament wrong progress pair order',()=>{click('tournamentRun');current().emit({progress:{completed:1,total:2,game:{opening:1,aColor:2,outcome:'unresolved',moves:[],reason:'move-limit'}}});check(has('tournamentStatus','Invalid worker progress'),'wrong pair order accepted');assertReady();finished();});
 click('tournamentCancel');
 test('tournament silent worker watchdog',()=>{click('tournamentRun');const w=current();tick(300000);check(w.dead&&has('tournamentStatus','No worker progress'),'silent worker not recovered');assertReady();finished();});
 click('tournamentCancel');
 test('tournament valid report and forged timing',()=>{click('tournamentRun');let w=current();let r=QuixoTournament.run(w.data.config);w.emit({result:r});check(has('tournamentStatus','Completed')&&!$('tournamentExport').disabled,'valid report rejected');check($('tournamentGames').children.length===r.games.length,'final game list missing validated records');finished();click('tournamentRun');w=current();r=QuixoTournament.run(w.data.config);r.games[0].moves[0].overrun=1;r.games[0].moves[0].elapsed=2;r.summary=QuixoTournament.summarize(r.games,r.config.seed);w.emit({result:r});check(has('tournamentStatus','Invalid worker result'),'non-time overrun accepted');assertReady();finished();});
 test('tournament progress refresh and cancellation timer',()=>{click('tournamentRun');const w=current(),r=QuixoTournament.run(w.data.config),before=[...timers].find(([id,t])=>t.ms===300000)?.[0];check(before!==undefined,'no watchdog');w.emit({progress:{completed:1,total:2,game:r.games[0]}});check(has('tournamentStatus','Completed 1/2')&&!w.dead,'valid progress rejected');const after=[...timers].filter(([id,t])=>t.ms===300000);check(after.length===1&&after[0][0]!==before,'watchdog not refreshed');click('tournamentCancel');check(![...timers.values()].some(t=>t.ms===300000),'watchdog not cleared');finished();});
 test('tournament tactics rejects excessive nodes',()=>{click('tournamentTactics');const w=current(),r=QuixoTournament.tactics(w.data.config.a,w.data.config);r.items[0].nodes=w.data.config.budget+1;w.emit({result:r});check(has('tournamentStatus','Invalid worker result'),'tactics over budget accepted');assertReady();finished();});
 test('tournament stale message after cancellation',()=>{click('tournamentRun');const old=current();click('tournamentCancel');click('tournamentRun');const w=current();old.emit(null);old.emit({progress:{completed:1,total:2,game:{opening:1,aColor:1,outcome:'unresolved',moves:[],reason:'move-limit'}}});check(!w.dead&&has('tournamentStatus','Running')&&$('tournamentMeter').value===0,'stale message changed new worker progress');click('tournamentCancel');finished();});
 window.setTimeout=realSet;window.clearTimeout=realClear;return cases;
}'''
def exercise(page,html):
    errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.set_content(html,timeout=5000)
    rows=page.evaluate(JS)
    if errors:rows.append({'name':'uncaught page exceptions','status':'FAIL','error':str(errors)})
    return rows
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--html',type=Path,default=ROOT/'Quixo-Ultra.html');ap.add_argument('--output',type=Path);a=ap.parse_args()
    with sync_playwright() as p:
        b=launch(p);page=b.new_page(reduced_motion='reduce');rows=exercise(page,a.html.read_text(encoding='utf-8'));b.close()
    print(json.dumps(rows,indent=2));
    if a.output:a.output.write_text(json.dumps(rows,indent=2)+'\n')
    raise SystemExit(any(r['status']!='PASS' for r in rows))
