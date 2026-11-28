"""Validate the source-pinned evidence ledger, prove the finite immobility lemma,
and record scoped equivalences. No mutation is counted as killed by classification.
"""
from pathlib import Path
from itertools import combinations
from collections import Counter
from math import comb
import hashlib, json, os, sys
ROOT = Path(__file__).resolve().parent
OUT = Path(os.environ.get('KM_RESOLUTION_OUT', ROOT/'evidence/campaign21')).resolve()
D = ROOT/'evidence'
BASE = D/'campaign19/baseline-core'
JOBS = json.loads((D/'campaign20/unresolved-mutations.json').read_text())
PREV = json.loads((D/'campaign20/mutation-summary.json').read_text())
assert len(JOBS)==PREV['remaining']==252
# The source is frozen. Mutation coordinates are JavaScript string offsets; these
# pinned files contain no astral code points, so Python's indexing is identical.
SOURCES = {n:(BASE/n).read_text() for n in ('engine.js','advanced.js','ultra.js')}
for row in JOBS:
    m=row['mutation']; s=SOURCES[m['file']]
    assert all(ord(c)<=0xffff for c in s)
    assert hashlib.sha256(s.encode()).hexdigest()==m['source_sha256']
    assert s[m['start']:m['end']]==m['original']
ident=lambda m: (m['file'],m['source_sha256'],m['start'],m['end'],m['original'],m['text'])
assert len({ident(j['mutation']) for j in JOBS})==len(JOBS)
lanes=('directed','precision','final','fallback')
observations={i:[] for i in range(len(JOBS))}
counts={}
for lane in lanes:
    calname='calibration.json' if lane=='directed' else lane+'-calibration.json'
    cal=json.loads((OUT/calname).read_text())
    assert all(v['historical']['result']==v['current']['result']=='survived' for v in cal.values())
    rows=[json.loads(s) for s in (OUT/(lane+'-results.jsonl')).read_text().splitlines() if s]
    assert len({r['index'] for r in rows})==len(rows)
    for r in rows:
        i=r['index']; assert 0<=i<len(JOBS)
        assert ident(r)==ident(JOBS[i]['mutation'])
        assert r['group'] in cal
        observations[i].append({'lane':lane,'result':r['result'],'group':r['group'],'error':r.get('error')})
    if lane=='directed': assert {r['index'] for r in rows}==set(range(len(JOBS)))
    counts[lane]=dict(Counter(r['result'] for r in rows))
# Exhaustive finite proof: each of the four non-carrier blocks must have all its
# knight destinations occupied to be immobile. The required occupancy includes
# the blocks themselves; enemy ownership and carrier position can only add
# constraints. There are exactly ten blocks total on a legal board.
K=[]
for i in range(56):
    x,y=i%7,i//7
    K.append(sum(1<<j for j in range(56) if abs(x-j%7)*abs(y-j//7)==2))
assert all(bool(K[i]&(1<<j))==bool(K[j]&(1<<i)) for i in range(56) for j in range(56))
hist=Counter(); witness=None; minimum=57
for xs in combinations(range(56),4):
    occ=0
    for i in xs: occ|=(1<<i)|K[i]
    k=occ.bit_count(); hist[k]+=1
    if k<minimum:
        minimum=k; witness={'noncarrier_blocks':xs,'required_occupancy':[j for j in range(56) if occ&(1<<j)]}
assert sum(hist.values())==comb(56,4)==367290 and minimum==11
proof={'method':'exhaustive enumeration using independent coordinate-product knight predicate','combinations':sum(hist.values()),'minimum_required_occupied_squares':minimum,'available_blocks':10,'histogram':dict(sorted(hist.items())),'minimum_witness':witness,'conclusion':'Every valid nonterminal position has at least one legal knight move.'}
(OUT/'immobility-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
# Source-pinned classification. These arguments concern valid game states and
# deterministic node/simulation budgets with a nonbinding wall-clock deadline;
# they are not universal timing-equivalence or corrupted-memory proofs.
notes={}
def classify(ids,kind,reason,assumptions):
    for i in ids:
        assert i not in notes
        notes[i]={'category':kind,'argument':reason,'scope':assumptions}
classify([24,77,78,162,163],'unreachable-nonterminal-no-move',
 'After the winner check, the side has four non-carrier blocks. The exhaustive occupancy lemma establishes at least one legal knight move. The empty-move branch is unreachable.',
 'Canonical valid 7x8 positions, five blocks each, unmodified game rules and valid engine state.')
classify([48,131],'equivalent-terminal-condition',
 'The legal generators return an empty list for a terminal goal state. The occupancy lemma proves the converse for valid positions. Thus terminal and no legal moves are equivalent predicates here, and replacing OR with AND does not change the result.',
 'Valid state and correct unmutated legal generator.')
classify([26],'algebraic-equivalence',
 'canPass is symmetric for two friendly squares: identical intermediate cells, alignment and opposing-block obstruction; canPass(x,x) is false. Counting linked unordered pairs with y>x or y<=x yields exactly one contribution per edge in either case.',
 'Canonical valid positions, integer square indices, pure pass predicate.')
classify([105],'algebraic-equivalence',
 'The raw neural evaluator is called only with sign=+1 or sign=-1. Multiplication and division by either value are the same signed IEEE-754 operation on its finite product; the accumulator and tanh therefore receive identical values.',
 'Validated neural coefficients and finite features, unmodified neural call sites.')
# The unused helper has a single identifier occurrence in the exact source.
import re
assert len(re.findall(r'\bid\b',SOURCES['ultra.js']))==1
assert not re.search(r'\beval\s*\(|\bFunction\s*\(',SOURCES['ultra.js'])
classify([192,193,194,195,196,197],'dead-helper',
 'The private id arrow function has no callers, exports, or other identifier occurrences in the pinned Ultra module; neither its body nor any changed expression executes.',
 'The shipped module as written; no source-introspecting debugger or external rewrite.')
classify([221],'equivalent-terminal-safety-fallback',
 'After a legal move from a live position, the opponent sphere is unchanged and the only possible terminal event is the mover scoring (the occupancy lemma excludes immobilization). The original branch then returns true. Without that branch, the repetition check may return true; otherwise legal moves of the terminal child are empty and the negated immediate-threat check returns true as well.',
 'Legal transition from a valid live state; unchanged rule functions.')
classify([246,248,249],'equivalent-draw-adjudication',
 'In a fixed MCTS tree each node has a unique parent path, and the base history is fixed. The occurrence count for a given node is therefore invariant across simulations. A repeated nonterminal node cannot acquire children: expand returns 0 before assigning children. Original traversal stops at that node and backs up 0; removing the early draw break or routing through expand still reaches the same leaf, returns 0, and makes the same backup. Induction on the simulations gives identical tree state and selected values.',
 'Validated fixed history, deterministic simulation count, nonbinding deadline, pure rule/evaluator calls; not a claim of equal elapsed time.')
ledger=[]
for i,j in enumerate(JOBS):
    o=observations[i]; killed=next((x for x in reversed(o) if x['result']=='killed'),None)
    if killed: status='detected'; classification=None
    elif i in notes: status='scoped-classified'; classification=notes[i]
    else: status='unclassified'; classification=None
    ledger.append({'index':i,'mutation':j['mutation'],'status':status,'observations':o,'classification':classification})
status=Counter(x['status'] for x in ledger)
byfile={f:dict(Counter(x['status'] for x in ledger if x['mutation']['file']==f)) for f in SOURCES}
summary={'historical_population':PREV['historical_population'],'previous_cumulative_detected':PREV['cumulative_detected'],'campaign_population':len(JOBS),'new_detected':status['detected'],'scoped_classified':status['scoped-classified'],'unclassified':status['unclassified'],'historical_syntax_invalid':1,'historical_cumulative_detected':PREV['cumulative_detected']+status['detected'],'classified_categories':dict(Counter(x['classification']['category'] for x in ledger if x['classification'])),'lanes':counts,'by_file':byfile,'disclaimer':'Historical source-pinned cohort only; prior kills were not rerun. Detections include white-box contracts, stable ordering/performance policies and explicit injected faults; scoped classifications are not kills or machine-checked general program equivalence.'}
assert summary['historical_cumulative_detected']+summary['scoped_classified']+summary['unclassified']+1==summary['historical_population']
(OUT/'resolution-ledger.json').write_text(json.dumps(ledger,indent=2)+'\n')
(OUT/'resolution-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
if summary['unclassified']: sys.exit(2)
