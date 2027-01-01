"""Import only individually hand-authored SVG path strings from approved batch TSV files."""
from pathlib import Path
import sys,json,html,re
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen
ROOT=Path(__file__).parent; dest=ROOT/'glyphs'; report=[]
for path in [Path(x)for x in sys.argv[1:]]:
 counts={'file':path.name,'added':[],'skipped_existing':[],'errors':[]}
 for i,line in enumerate(path.read_text().splitlines(),1):
  if not line.strip():continue
  fields=line.split('\t',1)
  if len(fields)!=2:
   counts['errors'].append([i,'no tab']);continue
  c,d=fields
  if len(c)!=1 or not d.strip().startswith(('M','m')):
   counts['errors'].append([i,'not one Unicode char or invalid path']);continue
  f=dest/f'U{ord(c):04X}.svg'
  if f.exists():counts['skipped_existing'].append(c);continue
  try:
   pen=RecordingPen();parse_path(d,pen)
   if not any(op in ('lineTo','qCurveTo','curveTo') for op,_ in pen.value):raise ValueError('No strokes')
   for op,ps in pen.value:
    for x,y in ps:
     if not (-5<=x<=105 and -5<=y<=105):raise ValueError(f'coordinate overflow {x},{y}')
   f.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><path transform="scale(10)" fill="none" stroke="black" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round" d="'+html.escape(d,quote=True)+'"/></svg>\n')
   counts['added'].append(c)
  except Exception as e:counts['errors'].append([i,c,str(e)])
 report.append(counts)
print(json.dumps(report,ensure_ascii=False))
(ROOT/'last-integration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
