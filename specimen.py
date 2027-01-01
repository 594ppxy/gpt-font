from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
from collections import Counter
r=Path(__file__).parent;p=r/'fonts/GPTFont-Regular.ttf'; cm=TTFont(p).getBestCmap()
im=Image.new('RGB',(1600,1100),'#f5f2e9');d=ImageDraw.Draw(im)
def font(n):return ImageFont.truetype(str(p),n)
def line(x,y,s,n,fill='#20221f'):
 absent={c for c in s if ord(c) not in cm}
 if absent: raise ValueError('Missing specimen chars '+str(absent))
 d.text((x,y),s,font=font(n),fill=fill)
line(78,52,'GPT FONT',103)
line(83,168,'原创手写文字',66,'#5c6756')
d.line((83,260,1517,260),fill='#899682',width=2)
line(83,300,'皮皮虾，新年快乐！',112)
line(83,475,'我们看山河、星空和未来。',75)
line(83,590,'科学技术 · 设计开发 · 生活梦想',65,'#465743')
d.line((83,702,1517,702),fill='#899682',width=2)
line(83,735,'Aa Bb Cc Dd Ee Ff Gg  0123456789',65)
line(83,835,'± × ÷ ≠ ≈  √  ∞  ∑  →  ←  π',62)
line(83,930,'😀 😊 😂 👍 ✨ ⭐ 🔥 🎉 😎 🌈',70)
d.text((83,1060),f'{len(cm)-3} independent original outlines  /  {len(cm)} mapped code points  /  monochrome emoji',fill='#4e5d50')
im.save(r/'preview'/'specimen.png')
