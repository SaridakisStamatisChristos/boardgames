"""Fast independent lifecycle contracts; assertion-only short-circuit for mutation replay."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
from browser_support import launch
ROOT=Path(__file__).resolve().parent
PROBE_NAMES=(
    'lifecycle: tournament cancellation releases controls',
    'lifecycle: AI scheduling is idempotent while busy',
    'lifecycle: puzzle locks input during defender animation',
    'lifecycle: Studio terminal proof requires zero nodes',
    'lifecycle: Studio terminal focus lands on status',
    'lifecycle: game fallback distinguishes error from no legal moves',
)
JS=r'''() => {
 const $=id=>document.getElementById(id),click=id=>$(id).click(),change=(id,v)=>{$(id).value=String(v);$(id).dispatchEvent(new Event('change'))},check=(ok,msg)=>{if(!ok)throw Error('ASSERT: '+msg)};
 const rows=[],test=(name,fn)=>{try{fn();rows.push({name:'lifecycle: '+name,status:'PASS'})}catch(e){rows.push({name:'lifecycle: '+name,status:'FAIL',error:String(e)})}};
 const workers=[];window.Worker=class{constructor(){workers.push(this);this.dead=false}postMessage(data){this.data=data}terminate(){this.dead=true}emit(data){this.onmessage({data})}};
 const current=()=>workers.at(-1),local=()=>{click('openGame');change('mode','local');change('animationSpeed',0);click('reset')};
 test('tournament cancellation releases controls',()=>{click('openTournament');click('tournamentRun');const w=current();check(w&&$('tournamentRun').disabled&&$('tournamentTactics').disabled&&!$('tournamentCancel').disabled,'tournament did not lock controls');click('tournamentCancel');check(w.dead&&!$('tournamentRun').disabled&&!$('tournamentTactics').disabled&&$('tournamentCancel').disabled,'tournament cancellation left controls locked');});
 test('AI scheduling is idempotent while busy',()=>{local();change('mode','ai');change('side',2);click('reset');const w=current(),n=workers.length;try{check(w&&!w.dead,'AI worker missing');schedule();check(current()===w&&workers.length===n&&!w.dead,'busy AI scheduled duplicate worker');}finally{local()}});
 test('puzzle locks input during defender animation',()=>{local();change('mode','puzzle');change('tier','3');const i=QuixoPuzzles.findIndex(p=>p.plies===3),p=QuixoPuzzles[i];change('puzzleSelect',i);const original=visual.play;let pending;visual.play=(b,s,r,ms,done)=>{pending=done};try{playPuzzle(p.solution);check(typeof pending==='function','missing attacker animation');const first=pending;pending=null;first();check(typeof pending==='function'&&turnFromGame()===p.turn&&Number($('count').textContent)===2,'missing defender animation');const m=Quixo.legalMoves(boardFromGame(),p.turn)[0];check(m,'no legal continuation');playPuzzle(m);check(Number($('count').textContent)===2,'puzzle accepted input during defender animation');}finally{visual.play=original;local()}});
 test('Studio terminal proof requires zero nodes',()=>{local();click('openStudio');click('studioClear');const b=Array(25).fill(0);for(let i=0;i<5;i++)b[i]=2;$('studioText').value=QuixoStudio.encode(b,1);click('studioImport');check($('studioVerify').disabled,'terminal verify control enabled');try{$('studioVerify').onclick();const w=current();w.emit({result:{status:'terminal',nodes:0}});check($('studioResult').textContent==='Already terminal. · 0 nodes'&&w.dead,'zero-node terminal proof rejected');}finally{click('studioClear')}});
 test('Studio terminal focus lands on status',()=>{local();click('openStudio');click('studioClear');const b=Array(25).fill(0);for(let i=0;i<5;i++)b[i]=2;$('studioText').value=QuixoStudio.encode(b,1);click('studioImport');try{$('studioBoard').querySelector('.cube').focus();click('studioToggle');check(document.activeElement===$('studioStatus'),'terminal render did not focus status');}finally{click('studioClear');local()}});
 test('game fallback distinguishes error from no legal moves',()=>{for(const failed of [true,false]){local();change('mode','ai');change('side',2);change('difficulty','easy');click('reset');const w=current(),oldBest=QuixoAdvanced.bestMove,oldLegal=Quixo.legalMoves,oldSet=window.setTimeout,oldClear=window.clearTimeout;let pending=null;try{QuixoAdvanced.bestMove=()=>{if(failed)throw Error('injected engine failure');return null};Quixo.legalMoves=()=>[];window.setTimeout=(f,ms)=>{check(ms===0,'unexpected fallback delay');pending=f;return 900001};window.clearTimeout=id=>{if(id!==900001)oldClear(id)};w.onmessageerror();check(typeof pending==='function','missing fallback');pending();check($('hintText').textContent===(failed?'Computer search failed.':'No legal moves.'),'incorrect no-move fallback status');}finally{QuixoAdvanced.bestMove=oldBest;Quixo.legalMoves=oldLegal;window.setTimeout=oldSet;window.clearTimeout=oldClear;local()}}});
 return rows;
}'''

def exercise_probes(browser,html):
    errors=[]
    try:
        with browser.new_context(reduced_motion='reduce') as context:
            page=context.new_page();page.on('pageerror',lambda e: errors.append(str(e)))
            # Mutable test facade for explicit engine failure injection; source stays unchanged.
            anchor="<script>'use strict';\nconst Q=globalThis.Quixo,B="
            if html.count(anchor)!=1:raise ValueError('game controller anchor missing')
            page.set_content(html.replace(anchor,"<script>globalThis.QuixoAdvanced={...globalThis.QuixoAdvanced};</script>"+anchor,1),timeout=5000)
            rows=page.evaluate(JS)
    except Exception as exc:
        # Infrastructure failures are not assertion detections; full replay can still run.
        rows=[{'name':name,'status':'FAIL','error':str(exc)} for name in PROBE_NAMES]
    if errors:rows.append({'name':'uncaught page exceptions','status':'FAIL','error':str(errors)})
    return rows

def probe_detected(rows):
    named=[r for r in rows if r['name']!='uncaught page exceptions']
    return [r['name'] for r in named]==list(PROBE_NAMES) and all(r['status'] in ('PASS','FAIL') for r in named) and any(r['status']=='FAIL' and r.get('error','').startswith('Error: ASSERT: ') for r in named)

if __name__=='__main__':
    import sys
    with sync_playwright() as p:
        b=launch(p);rows=exercise_probes(b,Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'Quixo-Ultra.html').read_text(encoding='utf-8'));b.close()
    print(json.dumps(rows,indent=2));raise SystemExit(any(r['status']!='PASS' for r in rows))
