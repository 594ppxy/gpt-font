"""Verify independently authored supplementary Han in actual compiled fonts, no glyph design."""
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
import json,hashlib
r=Path(__file__).parent
src={int(p.stem[1:],16)for p in (r/'glyphs').glob('U*.svg') if 0x20000<=int(p.stem[1:],16)<=0x2a6df}
names=['GPTFont-Regular.ttf','GPTFont-Regular.otf','GPTFont-Regular.woff2']
out={'scope':'Actual Extension B cmap format 12 and raster sample. Not a semantic or orthographic guarantee.','original_ExtB':len(src),'formats':{}}
for n in names:
 f=TTFont(r/'fonts'/n);cp=f.getBestCmap();tet=[t for t in f['cmap'].tables if t.format==12 and t.isUnicode()]
 assert src=={c for c in cp if 0x20000<=c<=0x2a6df}
 assert tet and all(src<=set(t.cmap) for t in tet)
 assert len({cp[c]for c in src})==len(src)
 out['formats'][n]={'format12_subtables':len(tet),'actual_mapped_ExtB':len(src),'unique_glyphs':len(src)}
if src:
 c=sorted(src);ns=min(84,len(c));sample=[c[i*(len(c)-1)//max(1,ns-1)] for i in range(ns)]
 im=Image.new('RGB',(12*100,((len(sample)+11)//12)*100+55),'#f4f2e9');d=ImageDraw.Draw(im)
 d.text((20,18),'GPT FONT  /  EXTENSION B  /  COMPILED ORIGINAL GLYPHS',fill='#22362b')
 for n in names[:2]:
  f=ImageFont.truetype(str(r/'fonts'/n),65)
  tofu=f.getmask(chr(0x10fffd));tobytes=bytes(tofu)
  for cp in sample:
   mask=f.getmask(chr(cp));assert mask.getbbox() and bytes(mask)!=tobytes,(n,hex(cp))
 out['actual_nonempty_and_not_missing_raster_per_TTF_OTF']=len(sample)
 f=ImageFont.truetype(str(r/'fonts'/names[0]),65)
 for i,cp in enumerate(sample):
  x=i%12*100;y=i//12*100+55
  d.rectangle((x+2,y+2,x+98,y+98),outline='#d9d7cb')
  d.text((x+50,y+40),chr(cp),font=f,anchor='mm',fill='#17231c')
  d.text((x+9,y+79),f'U+{cp:X}',fill='#555')
 p=r/'preview'/'extension-b-specimen.png';im.save(p);out['sample_SHA256']=hashlib.sha256(p.read_bytes()).hexdigest()
(r/'supplementary-proof.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(out)
