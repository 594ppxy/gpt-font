"""Verify actual box-drawing cell width and raster seams; no generated glyph design."""
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json
r=Path(__file__).parent;files=[r/'fonts'/n for n in ['GPTFont-Regular.ttf','GPTFont-Regular.otf','GPTFont-Regular.woff2']]
report={'scope':'Actual U+2500–257F box glyph fixed full-em advance; representative horizontal/vertical seam rendering. Explicitly tests only supported symbols.','formats':{}}
for p in files:
 f=TTFont(p);cm=f.getBestCmap();chars=sorted(c for c in cm if 0x2500<=c<=0x257f)
 assert all(f['hmtx'].metrics[cm[c]][0]==1000 for c in chars)
 x={'available_box_glyphs':len(chars),'all_fixed_full_em':True}
 if p.suffix in ('.ttf','.otf'):
  z=ImageFont.truetype(str(p),100)
  for name,cp,expect,vertical in [('single_horizontal',0x2500,1,False),('single_vertical',0x2502,1,True),('double_horizontal',0x2550,2,False),('double_vertical',0x2551,2,True)]:
   if cp not in cm:continue
   im=Image.new('L',(400,400),0);d=ImageDraw.Draw(im)
   if vertical:
    for y in (100,200,300):d.text((100,y),chr(cp),font=z,anchor='ls',fill=255)
    # Each glyph's centerline goes from y=-120 to880, so seam at baseline+12.
    cut=112+100
    a=np.asarray(im)>80;line=a[cut-1:cut+2,:].all(axis=0)
   else:
    for xx in (50,150,250):d.text((xx,200),chr(cp),font=z,anchor='ls',fill=255)
    a=np.asarray(im)>80;line=a[:,149:152].all(axis=1)
   runs=int(np.count_nonzero(line & ~np.r_[False,line[:-1]]))
   assert runs==expect,(p.name,name,runs,expect)
   x[name+'_raster_seam_runs']=runs
 report['formats'][p.name]=x
(r/'box-proof.json').write_text(json.dumps(report,indent=2));print(report)
