"""Curated controller mutation tests, actual DOM, isolated pages. Never count timeout as detection."""
import collections,hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright,Error,TimeoutError
from browser_support import launch
from ui_protocol_test import exercise
ROOT=Path(__file__).resolve().parent
# Single-location mutations of contracts that are exercised by ui_protocol_test.
MUTATIONS={
'app.js':[
('corner arrows','ready&&aligned&&dests.has(to)','ready&&dests.has(to)'),
('undo side',"board=h.board;turn=h.turn;last=h.last;win=0;selected=null;$('hintText').textContent='';render();schedule();","board=h.board;turn=3-h.turn;last=h.last;win=0;selected=null;$('hintText').textContent='';render();schedule();"),
('stale callback','if(closed||e!==epoch)return;','if(false)return;'),
('worker response closed','if(closed||timer!==null)return;const r=data?.result;','if(timer!==null)return;const r=data?.result;'),
('worker score','!Number.isFinite(r.score)||','false||'),
('worker node cap','r.nodes>opts.budget','false'),
('dispose worker','if(worker)worker.terminate();if(url)URL.revokeObjectURL(url);','if(url)URL.revokeObjectURL(url);'),
('dispose URL','if(worker)worker.terminate();if(url)URL.revokeObjectURL(url);','if(worker)worker.terminate();'),
],
'studio-ui.js':[
('rank duplicate action','!legal.delete(`${v.move?.from}:${v.move?.to}`)','!legal.has(`${v.move?.from}:${v.move?.to}`)'),
('proof count','r.distance===opts.plies&&r.count>=2','r.distance===opts.plies&&r.count>=1'),
('shorter distance','r.distance<opts.plies&&r.count>=1','r.distance<=opts.plies&&r.count>=1'),
('false terminal','r.nodes===0&&!!S.terminal(b,p)','r.nodes===0'),
('valid proof refused','r.distance===opts.plies&&r.count===1','r.distance!==opts.plies&&r.count===1'),
('export proof','if(proof?.status===\'verified\')','if(false)'),
('stale rank callback','if(closed||epoch!==e)return;dispose();','if(false)return;dispose();'),
('studio release URL','worker?.terminate();if(url)URL.revokeObjectURL(url);};job={dispose};','worker?.terminate();};job={dispose};'),
],
 'tournament-ui.js':[
('wrong color','g.aColor!==(p.completed-1)%2+1','false'),
('missing timeout','armWatchdog();worker.postMessage({kind,config:c});','worker.postMessage({kind,config:c});'),
('wrong timeout duration','300000);','300001);'),
('watchdog refresh','armWatchdog();$(\'tournamentMeter\').value=p.completed;','$(\'tournamentMeter\').value=p.completed;'),
('watchdog cleanup','clearTimeout(watchdog);watchdog=null;','watchdog=null;'),
('watchdog previous timer','function armWatchdog(){clearTimeout(watchdog);','function armWatchdog(){'),
('forged timing','m.overrun!==(c.mode===\'time\'?Math.max(0,m.elapsed-c.ms):0)','false'),
('tactics node cap',"(c.mode==='time'||v.nodes<=(c.mode==='depth'?1000000:c.budget))",'true'),
('stale progress','if(token!==epoch)return;if(!data','if(false)return;if(!data'),
('valid progress refused','p.completed!==$(\'tournamentMeter\').value+1','p.completed===$(\'tournamentMeter\').value+1'),
('cancel release','worker?.terminate();worker=null;if(url)URL.revokeObjectURL(url);','worker?.terminate();worker=null;'),
('cancel guard','function cancel(){if(worker){','function cancel(){if(false){'),
('valid report refused','return same(r.summary,T.summarize(r.games,c.seed))&&same(r.openings,T.openings(c));','return false;'),
('seed binding','&&same(r.openings,T.openings(c))',''),
('progress move cap',"!Array.isArray(g.moves)||g.moves.length>c.maxPlies||!['line','move-limit','no-legal-move'].includes(g.reason)","!Array.isArray(g.moves)||!['line','move-limit','no-legal-move'].includes(g.reason)"),
('final game list missing',"$('tournamentGames').replaceChildren();for(const g of r.games)appendGame(g);","$('tournamentGames').replaceChildren();"),
]}
def main():
    html=(ROOT/'Quixo-Ultra.html').read_text(encoding='utf-8');rows=[];hashes={}
    with sync_playwright() as p:
        b=launch(p);base=b.new_page(reduced_motion='reduce');baseline=exercise(base,html);base.close();assert all(r['status']=='PASS' for r in baseline),baseline
        for file,mutations in MUTATIONS.items():
            src=(ROOT/file).read_text(encoding='utf-8');hashes[file]=hashlib.sha256(src.encode()).hexdigest();assert html.count('<script>'+src+'</script>')==1
            for i,(name,old,new) in enumerate(mutations):
                assert src.count(old)==1,(file,name,src.count(old));changed=src.replace(old,new,1);page=b.new_page(reduced_motion='reduce');row={'file':file,'id':f'{file}:{i+1}','name':name,'old':old,'replacement':new}
                try:
                    tests=exercise(page,html.replace('<script>'+src+'</script>','<script>'+changed+'</script>',1));fail=[r for r in tests if r['status']!='PASS'];row.update(status='detected' if any('ASSERT: ' in r.get('error','') for r in fail) else 'runtime-error' if fail else 'survived',failures=fail)
                except TimeoutError as e:row.update(status='timeout',error=str(e))
                except Error as e:row.update(status='inconclusive',error=str(e))
                finally:page.close()
                rows.append(row);print(row['id'],name,row['status'],flush=True)
        b.close()
    result={'scope':'curated single-location UI controller mutations; not full AST inventory','sourceHashes':hashes,'baseline':baseline,'counts':dict(collections.Counter(r['status'] for r in rows)),'rows':rows};(ROOT/'evidence/ui-mutation.json').write_text(json.dumps(result,indent=2)+'\n');print(result['counts']);assert len(rows)==sum(map(len,MUTATIONS.values())) and all(r['status']=='detected' for r in rows),result['counts']
if __name__=='__main__':main()
