"""Collect actual CDP coverage of the inline UI (not worker scripts)."""
import json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sessions={}
def attach(page):
 if not os.environ.get('KM_BROWSER_COVERAGE'):return
 c=page.context.new_cdp_session(page);c.send('Profiler.enable');c.send('Debugger.enable');c.send('Profiler.startPreciseCoverage',{'callCount':True,'detailed':True});sessions[id(page)]=c

def capture(page,name):
 c=sessions.get(id(page))
 if not c:return
 expected=(ROOT/'ui.js').read_text().strip();out=[]
 for script in c.send('Profiler.takePreciseCoverage')['result']:
  try:source=c.send('Debugger.getScriptSource',{'scriptId':script['scriptId']})['scriptSource']
  except Exception:continue
  if source.strip()==expected:out.append({'source':source,'functions':script['functions']})
 if not out:raise AssertionError('No inline UI coverage found')
 dest=Path(os.environ['KM_BROWSER_COVERAGE']);dest.mkdir(exist_ok=True,parents=True);(dest/(name+'.json')).write_text(json.dumps(out))

def summary(folder):
 # CDP offsets count UTF-16 code units. Map them before comparing to physical lines.
 rows=list(Path(folder).glob('*.json'));assert rows
 source=(ROOT/'ui.js').read_text();encoded=source.encode('utf-16-le');length=len(encoded)//2;covered=bytearray(length);blocks={}
 for f in rows:
  for item in json.loads(f.read_text()):
   text=item['source'];assert text.strip()==source.strip();offset=(len(text[:len(text)-len(text.lstrip())].encode('utf-16-le'))-len(source[:len(source)-len(source.lstrip())].encode('utf-16-le')))//2
   ranges=[r for fn in item['functions'] for r in fn['ranges']];ranges.sort(key=lambda r:r['endOffset']-r['startOffset'],reverse=True);run=bytearray(length)
   for r in ranges:
    a=max(0,r['startOffset']-offset);b=min(length,r['endOffset']-offset);run[a:b]=bytes([int(r['count']>0)])*max(0,b-a);key=(a,b);blocks[key]=blocks.get(key,False) or r['count']>0
   for i,x in enumerate(run):covered[i]|=x
 lines=[];miss=[];offset=0
 for i,line in enumerate(source.splitlines(keepends=True),1):
  n=len(line.encode('utf-16-le'))//2
  if line.strip() and not line.lstrip().startswith('//'):
   lines.append(i)
   if not any(covered[offset:offset+n]):miss.append(i)
  offset+=n
 # Raw CDP spans are not a stable partition: an uncalled function may be
 # emitted as one zero-count range in one capture and as several covered
 # ranges in another. Keep the historical identity-based metric, but also
 # partition at every observed boundary and measure the union of execution.
 boundaries=sorted({0,length}|{v for a,b in blocks for v in (a,b)})
 spans=[(a,b) for a,b in zip(boundaries,boundaries[1:]) if encoded[2*a:2*b].decode('utf-16-le',errors='replace').strip()]
 canonical=sum(all(covered[a:b]) for a,b in spans)
 raw_false_negatives=sum(not hit and a<b and all(covered[a:b]) for (a,b),hit in blocks.items())
 return {'scope':'ui.js inline browser script only, aggregated across listed CDP runs','runs':[x.name for x in rows],'physical_nonblank_lines':len(lines),'executed_lines':len(lines)-len(miss),'line_percent':100*(len(lines)-len(miss))/len(lines),'missed_lines':miss,'observed_ranges':len(blocks),'executed_ranges':sum(blocks.values()),'range_percent':100*sum(blocks.values())/len(blocks),'canonical_ranges':len(spans),'canonical_executed_ranges':canonical,'canonical_range_percent':100*canonical/len(spans),'raw_zero_ranges_fully_executed_in_union':raw_false_negatives,'source_unit_percent':100*sum(covered)/length}
if __name__=='__main__':
 import sys
 print(json.dumps(summary(sys.argv[1]),indent=2))
