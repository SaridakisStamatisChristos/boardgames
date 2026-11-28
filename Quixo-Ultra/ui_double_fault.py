"""Demonstrate the two layers of stale callback defense; not an equivalence proof."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_support import launch
from ui_protocol_test import exercise
import json
ROOT=Path(__file__).resolve().parent
MUTANTS=[('game','app.js',[('if(closed||e!==epoch)return;','if(false)return;'),('if(closed||timer!==null)return;const r=data?.result;','if(timer!==null)return;const r=data?.result;')]),('studio','studio-ui.js',[('if(closed||epoch!==e)return;dispose();','if(false)return;dispose();'),('if(closed||timer!==null)return;const r=data?.result;','if(timer!==null)return;const r=data?.result;')])]
def main():
    html=(ROOT/'Quixo-Ultra.html').read_text(encoding='utf-8');rows=[]
    with sync_playwright() as p:
        b=launch(p)
        for name,f,changes in MUTANTS:
            src=(ROOT/f).read_text(encoding='utf-8');changed=src
            for a,c in changes:
                assert changed.count(a)==1;changed=changed.replace(a,c)
            assert html.count('<script>'+src+'</script>')==1
            pg=b.new_page(reduced_motion='reduce');rs=exercise(pg,html.replace('<script>'+src+'</script>','<script>'+changed+'</script>',1));pg.close();rows.append({'name':name,'scope':'double guard removal','tests':rs,'assertion_detected':any('ASSERT: ' in x.get('error','') for x in rs)})
        b.close()
    (ROOT/'evidence/ui-double-fault.json').write_text(json.dumps(rows,indent=2)+'\n');print([(r['name'],r['assertion_detected']) for r in rows]);assert all(r['assertion_detected'] for r in rows)
if __name__=='__main__':main()
