"""Detect complete repeated literal paths, even one-stroke glyphs. No glyph creation or edits."""
from pathlib import Path
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen
import xml.etree.ElementTree as ET,collections,hashlib,json
r=Path(__file__).parent;g=r/'glyphs';a=collections.defaultdict(list)
for f in g.glob('U*.svg'):
 parts=[]
 for x in ET.parse(f).iter():
  if x.tag.endswith('path'):
   pen=RecordingPen();parse_path(x.attrib['d'],pen)
   parts.append((tuple(pen.value),x.attrib.get('stroke-width','2.7'),x.attrib.get('transform','scale(10)')))
 k=hashlib.sha256(repr(parts).encode()).hexdigest();a[k].append(f.stem)
out={'scope':'All complete normalized literal SVG path records; exact matches are review risks; simple variants can naturally match. No source shape modified.','visible_sources_checked':sum(map(len,a.values())),'groups':[{'sha256':k,'glyphs':v}for k,v in sorted(a.items())if len(v)>1]}
(r/'whole-path-audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print('whole paths',out['visible_sources_checked'],'duplicate groups',len(out['groups']))
