"""Factual Unicode stroke-count comparison to prioritize independent visual review.
A handwritten SVG pen path can join or separate strokes, so a discrepancy is never proof of error.
This tool never alters or generates glyphs."""
from pathlib import Path
import json,bz2,xml.etree.ElementTree as ET
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen
r=Path(__file__).parent
data=Path('/usr/share/unicode/Unihan_IRGSources.txt.bz2')
if not data.exists():raise RuntimeError('Unicode Unihan factual stroke-count data required for optional audit')
counts={}
for l in bz2.open(data,'rt',encoding='utf-8'):
 if l.startswith('#'):continue
 f=l.strip().split('\t')
 if len(f)==3 and f[1]=='kTotalStrokes':
  try:counts[int(f[0][2:],16)]=[int(x)for x in f[2].split()]
  except ValueError:pass
items=[];reviewed=0
for p in (r/'glyphs').glob('U*.svg'):
 c=int(p.stem[1:],16)
 if not(0x3400<=c<=0x9fff or 0x20000<=c<=0x323af)or c not in counts:continue
 n=0
 for path in ET.parse(p).iter():
  if not path.tag.endswith('path'):continue
  pen=RecordingPen();parse_path(path.attrib['d'],pen)
  n+=sum(op=='moveTo'for op,args in pen.value)
 if not n:continue
 reviewed+=1
 vals=counts[c];lo=min(vals);hi=max(vals)
 if n<0.5*lo or n>1.8*hi:
  ratio=n/min(vals,key=lambda z:abs(z-n))
  items.append({'char':chr(c),'unicode':f'U+{c:04X}','handwritten_path_count':n,'standard_fact_stroke_counts':vals,'ratio':round(ratio,3)})
items.sort(key=lambda z:min(z['ratio'],1/z['ratio']))
report={'scope':'Risk screening only: path moves are not equivalent to standard stroke counts, joined strokes naturally differ. Unicode Unihan kTotalStrokes factual values used; no glyph geometry copied or generated. Use independent visual judgement.','checked_han':reviewed,'extreme_ratio_candidates':len(items),'review_priority':items[:300]}
(r/'stroke-risk-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('stroke comparison',reviewed,'flags',len(items),'high-risk',''.join(x['char']for x in items[:25]))
