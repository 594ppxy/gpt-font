"""Audit actual compiled box-glyph edge topology using Unicode descriptive names.
Tests pixel edges, never generates or modifies original glyph geometry. Dashed
and diagonal glyphs are explicitly excluded because their edge semantics differ.
"""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
from fontTools.ttLib import TTFont
import numpy as np,unicodedata as U,json,sys
r=Path(__file__).parent
if not (r/'fonts').exists():r=r/'work'
report={'scope':'Real raster edge connectivity of Unicode box names; dashed and diagonal symbols excluded. This is a test, not a complete optical/weight proof.','formats':{}}
for p in (r/'fonts/GPTFont-Regular.ttf',r/'fonts/GPTFont-Regular.otf'):
 f=TTFont(p);cm=f.getBestCmap()
 if len(cm)!=len(TTFont(r/'fonts/GPTFont-Regular.ttf').getBestCmap()):continue
 z=ImageFont.truetype(str(p),200)
 checks=[];skips=[]
 for cp in range(0x2500,0x2580):
  name=U.name(chr(cp))
  if cp not in cm or 'DASH' in name or 'DIAGONAL' in name:skips.append({'cp':hex(cp),'name':name});continue
  e={k: k in name for k in ['LEFT','RIGHT','UP','DOWN']}
  if 'HORIZONTAL' in name:e['LEFT']=e['RIGHT']=True
  if 'VERTICAL' in name:e['UP']=e['DOWN']=True
  im=Image.new('L',(270,270),0);d=ImageDraw.Draw(im);d.text((35,210),chr(cp),font=z,anchor='ls',fill=255)
  a=np.asarray(im)>64
  # cell extent x35..235, top34 and bottom234 from em scale=200, baseline210.
  # Require real ink near each edge in interior (not a diagonal corner).
  o={'LEFT':bool(a[40:229,33:38].any()),'RIGHT':bool(a[40:229,233:238].any()),'UP':bool(a[32:37,41:230].any()),'DOWN':bool(a[232:237,41:230].any())}
  checks.append({'cp':f'U+{cp:04X}','name':name,'expected':e,'observed':o,'match':e==o})
 report['formats'][p.name]={'checked':len(checks),'matches':sum(x['match']for x in checks),'mismatches':[x for x in checks if not x['match']],'excluded':skips}
(r/'box-topology-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print({k:{'checked':v['checked'],'matches':v['matches'],'mismatch':[(x['cp'],x['name']) for x in v['mismatches']]}for k,v in report['formats'].items()})
