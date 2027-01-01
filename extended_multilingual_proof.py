"""Actual extended multilingual samples, no fallback glyph geometry; explicit missing marks."""
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
from pathlib import Path
import json
r=Path(__file__).parent;p=r/'fonts/GPTFont-Regular.ttf';cm=TTFont(p).getBestCmap()
sets={
'Polytonic Greek 1':'Ἐν ἀρχῇ ἦν ὁ λόγος.',
'Polytonic Greek 2':'ἄνθρωπος, φιλοσοφία, ἀρετή.',
'Polytonic Greek 3':'Τῇ γλώσσῃ τῇ ἡμετέρᾳ.',
'Vietnamese':'Tiếng Việt: Nguyễn, Trường, ước mơ.',
'Russian':'Съешь ещё этих мягких французских булок, да выпей чаю.',
'Chinese':'皮皮虾的新年目标：好好学习，独立创造。'}
labelpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
label=ImageFont.truetype(labelpath,20); font=ImageFont.truetype(str(p),49)
im=Image.new('RGB',(1800,740),'#f6f3eb');d=ImageDraw.Draw(im)
d.text((65,30),'GPT FONT   /   EXTENDED SCRIPT SAMPLES',font=ImageFont.truetype(labelpath,30),fill='#183a28')
y=92;info={}
for k,v in sets.items():
 missing=sorted({c for c in v if ord(c)not in cm});info[k]={'sample':v,'missing':missing}
 d.text((65,y),k+('   /   missing: '+' '.join(f'U+{ord(c):04X}'for c in missing)if missing else '   /   all sample characters covered'),font=label,fill='#687c6d')
 x=65
 # Fit each actual sample into the canvas without clipping.
 font=ImageFont.truetype(str(p),49)
 n=sum(font.getlength(c) if ord(c) in cm else 40 for c in v)
 if n>1660:font=ImageFont.truetype(str(p),max(24,int(49*1660/n)))
 for c in v:
  if ord(c) in cm:
   d.text((x,y+27),c,font=font,fill='#1b3025');x+=font.getlength(c)
  else:
   d.rectangle((x+2,y+36,x+36,y+71),outline='#9c4b43',width=1);d.text((x+6,y+40),'?',font=label,fill='#9c4b43');x+=40
 y+=102
im.save(r/'preview/extended-multilingual-specimen.png');(r/'extended-multilingual-coverage.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
print('actual extended sample missing',{k:v['missing']for k,v in info.items()})
