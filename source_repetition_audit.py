"""Flag repeated complex consecutive stroke strings for QA (not automatic rejection).
Natural repeated strokes in handwritten characters do not prove automated reuse.
"""
from pathlib import Path
from collections import defaultdict
import re,json,hashlib
r=Path(__file__).parent;rep=defaultdict(set)
for f in (r/'glyphs').glob('U*.svg'):
 from xml.etree import ElementTree as ET
 p=next(x.attrib['d']for x in ET.parse(f).iter()if x.tag.endswith('path'))
 ss=[x.strip()for x in re.findall(r'[Mm][^Mm]*',p)]
 for i in range(len(ss)-2):
  frag=''.join(ss[i:i+3])
  if len(frag)>55:rep[hashlib.sha256(frag.encode()).hexdigest()].add(f.stem)
out=sorted(({'stroke_sequence_sha256':k,'glyphs':sorted(v),'count':len(v)}for k,v in rep.items()if len(v)>=5),key=lambda x:-x['count'])
(r/'repetition-audit.json').write_text(json.dumps({'notice':'Literal same subpath fragments may arise from ordinary radicals or basic strokes. This is a QA flag, not evidence of script synthesis. Each full glyph remains independent source; do not auto-derive or replace outlines.','groups':out[:150]},indent=2))
print('flagged repeated multi-stroke fragments',len(out),'max',out[0]['count']if out else 0)
