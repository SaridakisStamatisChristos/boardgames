import csv, json, math, random, os, zipfile, hashlib
from collections import Counter
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, Color, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path('/mnt/data/katamino_expansion'); ROOT.mkdir(exist_ok=True)
from check_shapes import SHAPES,transforms
NAMES='FILNPTUVWXYZ'
COLORS={'F':'#BA5BAB','I':'#F3C444','L':'#EF9137','N':'#53A86C','P':'#D65178','T':'#467DCA','U':'#6F9ED1','V':'#784CAF','W':'#4AADA9','X':'#B85D53','Y':'#C38041','Z':'#6972B5'}
NAVY='#15263F'; DARK='#26354B'; MUTED='#64738A'; LIGHT='#EEF2F7'; HIGHLIGHT='#18A999'; WHITE='#FFFFFF'
font_root='/usr/share/fonts/truetype/dejavu'
for name,fn in [('DejaVu','DejaVuSans.ttf'),('DejaVuBold','DejaVuSans-Bold.ttf')]:
  pdfmetrics.registerFont(TTFont(name,f'{font_root}/{fn}'))

# Parse and independently validate every constructive witness (the second checker does not call the solver).
data=[]
with open(ROOT/'all_subsets.tsv') as f:
 reader=csv.DictReader(f,delimiter='\t')
 for rec in reader:
  k=int(rec['width']);mask=int(rec['mask']);cnt=int(rec['solutions_2cap']);s=rec['witness']
  pieces=''.join(NAMES[i] for i in range(12) if mask & (1<<i))
  assert len(pieces)==k
  if cnt:
   assert len(s)==5*k, (k,mask,len(s))
   assert ''.join(sorted(set(s)))==''.join(sorted(pieces)),(k,mask)
   for p in pieces:
    positions=[(i%k,i//k) for i,q in enumerate(s) if q==p]
    assert len(positions)==5,(k,mask,p)
    dx=min(x for x,y in positions);dy=min(y for x,y in positions)
    canon=tuple(sorted((x-dx,y-dy) for x,y in positions))
    assert canon in transforms(SHAPES[p]),(k,mask,p,canon)
    if p=='I':
      assert len({x for x,y in positions})==1, (k,mask) # Official straight piece #1 restriction
  data.append({'width':k,'mask':mask,'pieces':pieces,'solutions_2cap':cnt,'nodes_first':int(rec['nodes_first']),
               'nodes_checked':int(rec['nodes_checked']),'solution_rows':[s[j*k:(j+1)*k] for j in range(5)] if cnt else []})
solved=[p for p in data if p['solutions_2cap']>0]
failed=[p for p in data if p['solutions_2cap']==0]
assert len(data)==4017 and len(solved)==746 and len(failed)==3271
by_k={k:[p for p in solved if p['width']==k] for k in range(3,13)}
for k,ls in by_k.items():
 for i,p in enumerate(ls,1): p['id']=f'B{k:02d}-{i:03d}'; p['mode']='free'; p['fixed_piece']=None; p['fixed_rows']=None
counts={k:len(by_k[k]) for k in by_k}
print('VALIDATED:',len(data),len(solved),len(failed),'by width',counts,flush=True)

# Full collection: 746 independent selections + 2,254 distinct one-piece preplacement puzzles.
# Guided variants are constructive: every selected anchor uses the corresponding verified witness position.
expanded=list(solved)
for p in solved:
 selected=list(p['pieces'])[:3]
 for piece in selected:
  q=dict(p)
  q['id']=f'A{p["id"][1:]}-{piece}';q['mode']='anchored';q['fixed_piece']=piece
  q['fixed_rows']=[''.join(x if x==piece else '.' for x in row) for row in p['solution_rows']]
  expanded.append(q)
# Add a fourth anchoring alternative to 16 high-piece-count puzzles to reach exactly 3,000.
extra_bases=sorted([p for p in solved if p['width']>=4],key=lambda p:(-p['width'],-p['nodes_first'],p['mask']))[:16]
for p in extra_bases:
 piece=p['pieces'][3]
 q=dict(p);q['id']=f'A{p["id"][1:]}-{piece}';q['mode']='anchored';q['fixed_piece']=piece
 q['fixed_rows']=[''.join(x if x==piece else '.' for x in row) for row in p['solution_rows']]
 expanded.append(q)
assert len(expanded)==3000 and len({p['id'] for p in expanded})==3000
assert len([p for p in expanded if p['mode']=='anchored'])==2254
for q in expanded:
 if q['mode']=='anchored':
  assert set(''.join(q['fixed_rows']))<=set(q['fixed_piece']+'.')
  assert ''.join(q['fixed_rows']).count(q['fixed_piece'])==5
  for rr,full in zip(q['fixed_rows'],q['solution_rows']):
   assert all(x=='.' or x==y for x,y in zip(rr,full))
expanded.sort(key=lambda p:(p['width'], 0 if p['mode']=='anchored' else 1,p['mask'],p['id']))

# A 500-challenge standard-style starter book: no preplaced clues.
quotas={3:7,4:26,5:45,6:70,7:110,8:115,9:75,10:39,11:12,12:1}
assert sum(quotas.values())==500
starter=[]
for k,q in quotas.items():
 src=sorted(by_k[k],key=lambda x:(x['nodes_first'],x['mask']))
 indices=[]
 for j in range(q):
  pos=round((j+0.5)*(len(src)/q)-0.5)
  indices.append(min(max(pos,0),len(src)-1))
 assert len(set(indices))==q,(k,q)
 starter+=sorted((src[i] for i in indices),key=lambda x:x['mask'])
assert len(starter)==500 and len(set(p['id'] for p in starter))==500

# Machine-readable data for verification and custom printouts
meta={
 'title':'Katamino Pocket - Independent 3000 Challenge Expansion',
 'license_note':'Independent educational derivative puzzle catalogue, not published by or affiliated with Gigamic.',
 'created':'2026-11-04',
 'game_format':'5 rows × N columns, N distinct pentominoes; freely rotate and reflect except I vertical only',
 'piece_naming':'Standard pentomino letter names F,I,L,N,P,T,U,V,W,X,Y,Z; match shapes rather than colors.',
 'solution_count_note':'solutions_2cap = 2 means at least 2 exact tilings, not modulo symmetry; one checked witness shown. Guided anchors are fixed pieces in that tiling.',
 'solver':'Deterministic exhaustive DFS with 64-bit board masks, exact piece use, connected-component modulo-5 pruning.',
 'total_selections_tested':len(data),'solvable_selections':len(solved),'unsolvable_selections':len(failed),
 'expanded_challenges':len(expanded),'guided_anchor_variants':2254,
 'counts_by_width':counts,'starter_quotas':quotas,
 'original_booklet_overlap':'Not assessed; some independently constructed puzzles may coincide with the publisher\'s challenges.',
 'piece_coordinates':SHAPES,
 'sources':['https://en.gigamic.com/puzzles/102-katamino-pocket.html',
            'https://cdn.1j1ju.com/medias/51/ff/ee-katamino-pocket-regle.pdf']}
with open(ROOT/'Katamino_3000_Challenges_and_Solutions.json','w') as f:
 json.dump({'metadata':meta,'challenges':expanded,'unsolvable_piece_sets':failed},f,indent=1)
with open(ROOT/'Katamino_Starter_500.json','w') as f:json.dump({'metadata':meta,'challenges':starter},f,indent=1)

W,H=A4; SIDE=34; CW=(W-2*SIDE-2*10)/3; CH=165; TOP=H-88

def txt(c,x,y,s,size=9,color=DARK,bold=False):
 c.setFillColor(HexColor(color));c.setFont('DejaVuBold' if bold else 'DejaVu',size);c.drawString(x,y,str(s))
def centered(c,x,y,s,size=9,color=DARK,bold=False):
 c.setFillColor(HexColor(color));c.setFont('DejaVuBold' if bold else 'DejaVu',size);c.drawCentredString(x,y,str(s))
def rrect(c,x,y,w,h,rad=10,fill=WHITE,stroke=LIGHT):
 c.setFillColor(HexColor(fill));c.setStrokeColor(HexColor(stroke));c.roundRect(x,y,w,h,rad,fill=1,stroke=1)
def draw_shape(c,let,x,y,cell=11):
 arr=SHAPES[let];minx=min(v[0] for v in arr);miny=min(v[1] for v in arr)
 c.setFillColor(HexColor(COLORS[let]));c.setStrokeColor(white)
 for xx,yy in arr:
  c.roundRect(x+(xx-minx)*cell,y+(3-(yy-miny))*cell,cell-0.6,cell-0.6,1.2,fill=1,stroke=0)
def page_footer(c,page,product):
 c.setStrokeColor(HexColor('#DFE6EE'));c.line(SIDE,36,W-SIDE,36)
 txt(c,SIDE,21,'Independent pentomino collection | not an official Gigamic publication',7,MUTED)
 c.setFillColor(HexColor(MUTED));c.setFont('DejaVu',7);c.drawRightString(W-SIDE,21,f'{product}   •   {page}')
def top_header(c,mode,subtitle,page):
 txt(c,SIDE,H-43,'KATAMINO POCKET  /  EXTENDED COLLECTION',12,NAVY,True)
 txt(c,SIDE,H-62,mode+'  |  '+subtitle,8,MUTED)
 page_footer(c,page,mode)
def draw_board(c,x,y,k,rows=None,cell=11.5):
 for yy in range(5):
  for xx in range(k):
   let=rows[yy][xx] if (rows and rows[yy][xx]!='.') else None
   color=COLORS[let] if let else '#F4F7FA'
   c.setFillColor(HexColor(color));c.setStrokeColor(HexColor('#D8E0E9' if not let else '#FAFAFC'))
   c.setLineWidth(.6)
   c.rect(x+xx*cell,y+(4-yy)*cell,cell,cell,stroke=1,fill=1)
   if let:
    # letter is more reliable than colors (which vary between retail versions)
    centered(c,x+(xx+.5)*cell,y+(4-yy)*cell+cell*.31,let,6.3,WHITE if let!='I' else DARK,True)
def draw_card(c,p,x,top,solution=False):
 y=top-CH; rrect(c,x,y,CW,CH,9,WHITE,'#DCE5EF')
 txt(c,x+10,top-21,p['id'],10,NAVY,True)
 c.setFillColor(HexColor(MUTED));c.setFont('DejaVu',7.5);c.drawRightString(x+CW-10,top-21,f"PENTA {p['width']}")
 txt(c,x+10,top-43,'Pieces:  '+' '.join(p['pieces']),8,DARK)
 if not solution and p['mode']=='anchored':
  txt(c,x+10,top-56,'Keep the colored piece fixed',6.7,'#087E70',True)
 cell=min(11.8,(CW-18)/p['width']);
 sx=x+(CW-cell*p['width'])/2
 sy=y+36
 draw_board(c,sx,sy,p['width'],p['solution_rows'] if solution else p.get('fixed_rows'),cell)
 level=min(5,(p['width']-3)//2+1)
 txt(c,x+10,y+13,('SOLUTION / ' if solution else ('GUIDED / ' if p['mode']=='anchored' else 'FREE / '))+f'LEVEL {level}',7,MUTED,True)

def cover(c,edition,mode,count,pagelabel):
 c.setFillColor(HexColor(NAVY));c.rect(0,0,W,H,fill=1,stroke=0)
 txt(c,42,H-91,'UNOFFICIAL  /  MATHEMATICAL PUZZLE COLLECTION',10,'#C9D8EC',True)
 txt(c,42,H-181,'KATAMINO',38,WHITE,True)
 txt(c,42,H-233,'POCKET',38,WHITE,True)
 txt(c,42,H-296,mode.upper(),22,'#7EE4CA',True)
 txt(c,42,H-340,edition,14,WHITE)
 txt(c,42,H-372,f'{count:,} independently generated, exact-cover verified challenges',11,'#D3E1F1')
 # Large abstract piece tiles; constructed from the verified geometry set
 for i,let in enumerate('FILNPTUVWXYZ'):
  col=i%6;row=i//6
  draw_shape(c,let,64+col*84,240-row*104,11)
 txt(c,42,75,'Standard 12 pentominoes  |  5-row adjustable board',10,'#D3E1F1')
 txt(c,42,54,'One published witness tiling per challenge. No affiliation with Gigamic.',8,'#A3BEDB')
 c.showPage()

def instructions(c,edition,mode,count):
 page=2;top_header(c,'HOW TO PLAY',edition,page)
 txt(c,SIDE,H-114,'Your mission',18,NAVY,True)
 y=H-143
 lines=[
  'Each challenge specifies N pentominoes (5 squares per piece).',
  'Set the movable divider to make a board with 5 rows and N columns.',
  'Use exactly the listed pieces. Cover all squares with no gaps or overlaps.',
  'Rotate or flip pieces as needed. Keep the straight I piece vertical:',
  'it must be parallel to the divider, as required by the Pocket rules.',
  'Guided puzzles have a fixed clue piece. Find answers by puzzle ID.',
 ]
 for line in lines:
  txt(c,SIDE+4,y,line,10,DARK);y-=29
 rrect(c,SIDE,H-380,W-2*SIDE,78,12,'#E6F5F0','#B8E7DB')
 txt(c,SIDE+15,H-330,'Free puzzles select pieces; guided puzzles also fix one piece in place.',9,NAVY,True)
 txt(c,SIDE+15,H-351,'The full collection contains 746 free puzzles and 2,254 guided variants.',9,DARK)
 txt(c,SIDE+15,H-368,'A single puzzle can have multiple solutions; one is illustrated.',8,DARK)
 txt(c,SIDE,H-420,'Find the pieces by silhouette',14,NAVY,True)
 txt(c,SIDE,H-442,'Letters are standard pentomino names, not manufacturer piece numbers.',8,MUTED)
 for i,let in enumerate(NAMES):
  col=i%6;row=i//6
  x=SIDE+13+col*85;sy=H-530-row*91
  draw_shape(c,let,x,sy,12)
  txt(c,x+47,sy+20,let,15,NAVY,True)
 txt(c,SIDE,H-754,'Colors are illustrative; your physical set may use a different palette.',8,MUTED)
 c.showPage()

def methodology(c,edition):
 top_header(c,'REFERENCE',edition,3)
 txt(c,SIDE,H-109,'How many piece sets are solvable?',17,NAVY,True)
 txt(c,SIDE,H-139,'Exhaustive enumeration of all selections containing 3 through 12 pieces:',9,DARK)
 tx=SIDE+10; ty=H-170
 txt(c,tx,ty,'PENTA',9,MUTED,True);txt(c,tx+110,ty,'Solvable',9,MUTED,True);txt(c,tx+230,ty,'All selections',9,MUTED,True)
 for i,k in enumerate(range(3,13)):
  yy=ty-(i+1)*27
  if i%2==0:
   c.setFillColor(HexColor('#F5F8FB'));c.roundRect(tx-5,yy-8,330,24,3,fill=1,stroke=0)
  txt(c,tx,yy,str(k),9,NAVY,True);txt(c,tx+110,yy,str(counts[k]),9,DARK)
  txt(c,tx+230,yy,str(math.comb(12,k)),9,DARK)
 txt(c,tx,ty-11*27,'TOTAL',9,NAVY,True)
 txt(c,tx+110,ty-11*27,'746',9,'#087E70',True)
 txt(c,tx+230,ty-11*27,'4,017',9,NAVY,True)
 texty=H-534
 txt(c,SIDE,texty,'Verification and interpretation',13,NAVY,True)
 notes=[
  'All 746 free-play answers passed independent per-piece shape checks.',
  'The program also exhaustively rejected 3,271 unsolvable piece selections.',
  'The 2,254 one-piece anchor variants preserve a checked complete tiling.',
  'Progression uses the piece count, not measured human difficulty.',
  'The puzzles are generated independently; they were not compared against',
  'the 500 official publisher challenges and some may overlap.',
 ]
 for j,s in enumerate(notes):txt(c,SIDE+2,texty-26-20*j,s,8.7,DARK)
 txt(c,SIDE,H-734,'Rules: Gigamic Katamino Pocket (official game); no official affiliation.',8,MUTED)
 txt(c,SIDE,H-752,'Level 1: 3-4 | 2: 5-6 | 3: 7-8 | 4: 9-10 | 5: 11-12 pieces.',8,MUTED)
 c.showPage()

def build_pdf(name,items,edition,mode,solution):
 out=ROOT/name;c=canvas.Canvas(str(out),pagesize=A4,pageCompression=1)
 c.setTitle(f'Katamino Pocket Expansion - {edition} - {mode}')
 c.setAuthor('Independent mathematical puzzle collection')
 cover(c,edition,mode,len(items),mode)
 instructions(c,edition,mode,len(items))
 methodology(c,edition)
 page=3
 kset=sorted(set(p['width'] for p in items))
 for k in kset:
  group=[p for p in items if p['width']==k]
  for start in range(0,len(group),12):
   block=group[start:start+12]
   page+=1
   top_header(c,'ANSWERS' if solution else 'CHALLENGES',f'{edition} / PENTA {k}',page)
   if start==0:
    c.bookmarkPage(f'{mode.lower().replace(" ","_")}_k{k}')
    c.addOutlineEntry(f'PENTA {k}: {len(group)} puzzles',f'{mode.lower().replace(" ","_")}_k{k}',level=0)
   for j,p in enumerate(block):
    col=j%3;row=j//3
    draw_card(c,p,SIDE+col*(CW+10),TOP-row*(CH+10),solution=solution)
   c.showPage()
 c.save(); print(out.name,'pages',page,'bytes',out.stat().st_size,flush=True)
 return out

files=[]
files.append(build_pdf('Katamino_Starter_500_Challenges.pdf',starter,'STARTER 500','Challenge booklet',False))
files.append(build_pdf('Katamino_Starter_500_Solutions.pdf',starter,'STARTER 500','Answer booklet',True))
files.append(build_pdf('Katamino_All_3000_Challenges.pdf',expanded,'COMPLETE 3000','Challenge booklet',False))
files.append(build_pdf('Katamino_All_3000_Solutions.pdf',expanded,'COMPLETE 3000','Answer booklet',True))

readme=f'''# Katamino Pocket: independent 3,000-challenge expansion

Prepared 4 November 2026. Independent educational puzzle collection, not affiliated with Gigamic.

## Outputs

- `Katamino_Starter_500_Challenges.pdf` - manageable 500 free-play challenges.
- `Katamino_Starter_500_Solutions.pdf` - matching verified solutions.
- `Katamino_All_3000_Challenges.pdf` - 746 free-play piece selections, plus 2,254 guided puzzles with one piece fixed to a validated position.
- `Katamino_All_3000_Solutions.pdf` - one verified witness tiling per challenge.
- `Katamino_3000_Challenges_and_Solutions.json` - all challenge records and 3,271 unsolvable selections.
- `Katamino_Starter_500.json` - machine-readable starter selection.
- `solver.cpp` - native exhaustive pentomino solver.
- `check_shapes.py` and `build.py` - independent witness validation and PDF generation.

## Rules

Use a 5-row by N-column rectangle on the original Pocket board with exactly N selected pieces. The standard 12 pentominoes are F I L N P T U V W X Y Z. Match by shape, not colors. The long straight I is vertical (parallel to the divider) as specified for manufacturer's Piece 1. Other shapes may be rotated and reflected. For a guided puzzle, place the colored clue piece exactly as shown, then fill the remaining squares.

## What the enumeration actually proves

The solver exhaustively tested **4,017 subsets** of 3 to 12 pentominoes and found **746 solvable** and **3,271 unsolvable** under the stated geometry and straight-piece restriction. Solvable counts by piece count are {counts}. Each of the 746 independent selections yields a free-play challenge. There are 2,254 additional *guided* tasks, constructed by fixing one piece in the position shown by a verified witness tiling, for **3,000 total tasks**. Guided tasks are different constraints on the same underlying subset; they are not 3,000 different piece selections. Different tasks can have overlapping solutions. Some base sets may overlap the official 500 puzzles because no original-booklet comparison was performed.

Difficulty levels 1 through 5 are based on 3-4, 5-6, 7-8, 9-10, and 11-12 pieces respectively; guided puzzles are generally easier at the same piece count. Ratings are not based on measured human solving time. The 500 starter tasks are all free-play piece selections (no fixed clues).

## Verification

Compile/run: `g++ -O3 -std=c++17 solver.cpp -o solver && ./solver > all_subsets.tsv`.
The solver uses 64-bit cell masks, exhaustive DFS over the first uncovered cell, and connected-region modulo-5 pruning. Independently, `build.py` checks that the witness covers the board, uses every required shape exactly once, uses legal rotations/reflections, and respects vertical orientation of I. Each guided anchor is checked against the witness tiling. `solutions_2cap` is capped at 2; it is not total tilings nor symmetry-reduced count.

## Original game resources

Gigamic product: https://en.gigamic.com/puzzles/102-katamino-pocket.html

Gigamic rulebook (third-party-hosted): https://cdn.1j1ju.com/medias/51/ff/ee-katamino-pocket-regle.pdf
'''
(ROOT/'README.md').write_text(readme)

# Bundle all consumer deliverables plus reproducibility inputs, while omitting generated TSV intermediate.
archive=ROOT/'Katamino_Expansion_COMPLETE.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for fn in files+list(ROOT.glob('*.json'))+[ROOT/'README.md',ROOT/'solver.cpp',ROOT/'check_shapes.py',ROOT/'build.py']:
  z.write(fn,arcname=fn.name)
print('ARCHIVE',archive,archive.stat().st_size,flush=True)
# Save manifest with hashes
with open(ROOT/'manifest.sha256','w') as f:
 for fn in files+[archive]: f.write(hashlib.sha256(fn.read_bytes()).hexdigest()+'  '+fn.name+'\n')
