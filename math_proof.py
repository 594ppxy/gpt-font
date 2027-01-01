"""Actual compiled math/symbol sample with visible missing indicators, no fallback shapes."""
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
from pathlib import Path
import json
r=Path(__file__).parent;p=r/'fonts/GPTFont-Regular.ttf';cm=TTFont(p).getBestCmap()
texts=[
('Logic and sets','∀x∈ℝ: x²≥0     A∪B ⊆ C ∧ A∩B=∅'),
('Summation','∑ᵢ₌₁ⁿ i = n(n+1)/2'),
('Integration','∫₀¹ x² dx = ⅓'),
('Limits','lim x→0 sin(x)/x = 1'),
('Field notation','∇·E = ρ/ε₀'),
('Relations and arrows','α → β ⇔ β ↔ α     √2 ≈ 1.414'),
('Currency','£ € $ ¥ ₩ ₹ ₽ ₿')]
labelpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
label=ImageFont.truetype(labelpath,20);font=ImageFont.truetype(str(p),49)
im=Image.new('RGB',(1600,860),'#f6f3eb');d=ImageDraw.Draw(im)
d.text((65,32),'GPT FONT   /   MATH & SYMBOLS',font=ImageFont.truetype(labelpath,30),fill='#183a28')
y=100;info={}
for title,v in texts:
 missing=sorted({c for c in v if ord(c)not in cm});info[title]={'sample':v,'missing':missing}
 d.text((65,y),title+('   /   missing: '+' '.join(f'U+{ord(c):04X}'for c in missing)if missing else '   /   all sample characters covered'),font=label,fill='#687c6d')
 x=65
 for c in v:
  if ord(c) in cm:
   d.text((x,y+30),c,font=font,fill='#1b3025');x+=font.getlength(c)
  else:
   d.rectangle((x+2,y+37,x+36,y+72),outline='#9c4b43',width=1);d.text((x+6,y+42),'?',font=label,fill='#9c4b43');x+=40
 y+=108
im.save(r/'preview/math-symbol-specimen.png');(r/'math-sample-coverage.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
print('Actual sample coverage',{k:v['missing']for k,v in info.items()})
