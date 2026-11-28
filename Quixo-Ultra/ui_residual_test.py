"""Adversarial rank metadata and ordered progress: source-bound UI residual tests."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_support import launch
ROOT=Path(__file__).resolve().parent
JS=r'''() => {
 const $=id=>document.getElementById(id),click=id=>$(id).click(),change=(id,v)=>{$(id).value=String(v);$(id).dispatchEvent(new Event('change'))},check=(ok,msg)=>{if(!ok)throw Error('ASSERT: '+msg)};
 const rows=[],test=(name,fn)=>{try{fn();rows.push({name:'residual: '+name,status:'PASS'})}catch(e){rows.push({name:'residual: '+name,status:'FAIL',error:String(e)})}};
 const workers=[];window.Worker=class{constructor(){workers.push(this);this.dead=false}postMessage(data){this.data=data}terminate(){this.dead=true}emit(data){this.onmessage({data})}};
 const current=()=>workers.at(-1),studio=(b,p,depth)=>{click('openStudio');click('studioClear');$('studioText').value=QuixoStudio.encode(b,p);click('studioImport');change('studioDepth',depth);click('studioAnalyze');return current()};
 const rejectRank=(w,r,msg)=>{try{w.emit({result:r});check(w.dead&&$('studioResult').textContent==='Analyzing…',msg)}finally{click('studioCancel')}};
 test('rank rejects excessive completed depth even when partial',()=>{const b=Array(25).fill(0),w=studio(b,1,1),r=QuixoStudio.rank(b,1,{depth:2,budget:120000});check(r.depth===2&&r.moves.length===44,'rank fixture');r.status='partial';rejectRank(w,r,'accepted partial ranking exceeding requested depth')});
 const board=[0,0,0,2,2,2,2,0,2,2,2,2,2,0,0,0,0,1,2,2,2,1,2,1,2],player=1;
 function terminalPVs(){return Quixo.legalMoves(board,player).map(move=>{const r=Quixo.apply(board,player,move);if(r.winner)return {move,score:0,pv:[move]};const reply=Quixo.legalMoves(r.board,r.turn).find(m=>Quixo.apply(r.board,r.turn,m).winner);check(reply,'terminal continuation fixture');return {move,score:0,pv:[move,reply]}})}
 test('fractional completed depth rejected even if every PV terminates',()=>{const w=studio(board,player,3),moves=terminalPVs();check(moves.length===20&&moves.some(v=>v.pv.length===2),'fractional fixture');rejectRank(w,{status:'partial',depth:2.5,nodes:1,moves},'accepted fractional completed depth')});
 test('PV longer than declared depth rejected even when terminal',()=>{const w=studio(board,player,1),moves=QuixoStudio.rank(board,player,{depth:1,budget:120000}).moves;const alt=terminalPVs().find(v=>v.pv.length===2);check(alt,'overlong fixture');const target=moves.find(v=>v.move.from===alt.move.from&&v.move.to===alt.move.to);check(target,'root fixture');target.pv=alt.pv;rejectRank(w,{status:'complete',depth:1,nodes:1,moves},'accepted terminal PV beyond declared depth')});
 test('progress opening must match pair sequence even within valid range',()=>{click('openTournament');change('tournamentPairs',2);change('tournamentMax',2);change('tournamentDepth',1);change('tournamentBudget',100);click('tournamentRun');const w=current(),r=QuixoTournament.run(w.data.config);check(r.games[2].opening===2&&r.games[2].aColor===1,'progress fixture');try{w.emit({progress:{completed:1,total:4,game:r.games[2]}});check(w.dead&&$('tournamentMeter').value===0&&$('tournamentStatus').textContent.includes('Invalid worker progress'),'accepted valid-range but wrong opening pair')}finally{click('tournamentCancel')}});
 test('paired report cannot swap both color assignments',()=>{click('openTournament');change('tournamentPairs',1);change('tournamentMax',2);change('tournamentDepth',1);change('tournamentBudget',100);click('tournamentRun');const w=current(),r=QuixoTournament.run(w.data.config);check(r.games[0].aColor===1&&r.games[1].aColor===2,'pair fixture');r.games[0].aColor=2;r.games[1].aColor=1;r.summary=QuixoTournament.summarize(r.games,r.config.seed);try{w.emit({result:r});check(w.dead&&$('tournamentExport').disabled&&$('tournamentStatus').textContent.includes('Invalid worker result'),'accepted swapped pair colors')}finally{click('tournamentCancel')}});
 return rows;
}'''

def exercise_residual(browser,html):
    with browser.new_context(reduced_motion='reduce') as context:
        page=context.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
        page.set_content(html,timeout=5000);rows=page.evaluate(JS)
        if errors:rows.append({'name':'uncaught page exceptions','status':'FAIL','error':str(errors)})
        return rows

if __name__=='__main__':
    import sys
    with sync_playwright() as p:
        browser=launch(p);rows=exercise_residual(browser,Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'Quixo-Ultra.html').read_text(encoding='utf-8'));browser.close()
    print(json.dumps(rows,indent=2));raise SystemExit(any(r['status']!='PASS' for r in rows))
