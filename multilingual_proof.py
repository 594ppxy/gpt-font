"""Render real installed font text; missing codepoints explicitly marked, no fallback outline included."""
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
from pathlib import Path
import json
r=Path(__file__).parent;p=r/'fonts/GPTFont-Regular.ttf';cm=TTFont(p).getBestCmap()
sets={'French':'Élève, où êtes-vous ? Ça va très bien.','Polish':'Pchnąć w tę łódź jeża lub ośm skrzyń fig.','German':'Fünf große Bücher über Äpfel, Öl und Glück.','Icelandic':'Æðislegt! Þú getur skrifað á íslensku.','Czech':'Příliš žluťoučký kůň úpěl ďábelské ódy.','Spanish':'¿Cómo estás? ¡Muy bien, gracias!','Vietnamese':'Chào bạn, hôm nay trời rất đẹp.','IPA':'pʰ tʰ kʰ ʃ ʒ ŋ ɪ ʊ ə ɛ ɔ ɡ ʔ ʁ ʋ'}
labelpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
label=ImageFont.truetype(labelpath,20);font=ImageFont.truetype(str(p),46)
im=Image.new('RGB',(1500,900),'#f6f3eb');d=ImageDraw.Draw(im)
d.text((65,35),'GPT FONT   /   MULTILINGUAL LATIN & IPA',font=ImageFont.truetype(labelpath,27),fill='#183a28')
y=100;info={}
for k,v in sets.items():
 missing=sorted({c for c in v if ord(c)not in cm});info[k]={'sample':v,'missing':missing}
 d.text((65,y),k+('   /   missing: '+' '.join(f'U+{ord(c):04X}'for c in missing)if missing else '   /   all sample characters covered'),font=label,fill='#687c6d')
 x=65
 for c in v:
  if ord(c) in cm:
   d.text((x,y+25),c,font=font,fill='#1b3025');x+=font.getlength(c)
  else:
   d.rectangle((x+2,y+33,x+36,y+68),outline='#9c4b43',width=1);d.text((x+6,y+38),'?',font=label,fill='#9c4b43');x+=40
 y+=95
im.save(r/'preview/multilingual-latin-specimen.png');(r/'multilingual-sample-coverage.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
print('Rendered original compiled Latin samples; missing explicit:',{k:v['missing']for k,v in info.items()})
