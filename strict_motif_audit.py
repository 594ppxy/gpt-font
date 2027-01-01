"""Audit only: flag exact repeated complex contiguous stroke strings; no auto glyph design."""
from pathlib import Path
from collections import defaultdict
import re,json,hashlib
from xml.etree import ElementTree as ET
r=Path(__file__).parent;rep=defaultdict(set)
for f in (r/'glyphs').glob('U*.svg'):
 p=next(x.attrib['d']for x in ET.parse(f).iter()if x.tag.endswith('path'))
 ss=[x.strip()for x in re.findall(r'[Mm][^Mm]*',p)]
 for n,m in ((4,75),(3,95)):
  for i in range(len(ss)-n+1):
   frag=''.join(ss[i:i+n])
   if len(frag)>=m:rep[hashlib.sha256(frag.encode()).hexdigest()].add(f.stem)
out=sorted(({'stroke_sequence_sha256':k,'glyphs':sorted(v),'count':len(v)}for k,v in rep.items()if len(v)>=2),key=lambda x:-x['count'])
(r/'strict-motif-audit.json').write_text(json.dumps({'notice':'Conservative QA flag. Exact repeated complex strings may be independently typed common strokes; copies are not asserted. Keep in draft quarantine until independent redraw/review; no automatic outline modifications.','groups':out},indent=2))
print('strict flags',len(out),'unique candidates',len({x for z in out for x in z['glyphs']}))
