"""Verify actual halfwidth katakana and punctuation retain half-em advances without scaling source paths."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from PIL import Image,ImageDraw,ImageFont
import json
r=Path(__file__).parent
report={'scope':'Actual halfwidth glyph metrics and conservative bbox fit; shape is independently authored narrow, only bearing centered. No scaling or glyph creation.','formats':{}}
for n in ['GPTFont-Regular.ttf','GPTFont-Regular.otf','GPTFont-Regular.woff2']:
 f=TTFont(r/'fonts'/n);cm=f.getBestCmap();g=f.getGlyphSet();cps=sorted(c for c in cm if 0xff61<=c<=0xff9f)
 edges=[]
 for cp in cps:
  name=cm[cp];assert f['hmtx'].metrics[name][0]==500
  p=BoundsPen(g);g[name].draw(p);a,b,c,d=p.bounds;assert a>=0 and c<=500,(n,cp,p.bounds)
  edges.append((a,c))
 report['formats'][n]={'actual_halfwidth_codepoints':len(cps),'all_advances':500,'minimum_x':min(a for a,c in edges)if edges else None,'maximum_x':max(c for a,c in edges)if edges else None}
 if n.endswith('.ttf') or n.endswith('.otf'):
  z=ImageFont.truetype(str(r/'fonts'/n),100);s=''.join(chr(c)for c in cps)
  assert abs(z.getlength(s)-len(cps)*50)<0.1
  report['formats'][n]['raster_advance_total_at_100px']=z.getlength(s)
(r/'halfwidth-proof.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(report)
