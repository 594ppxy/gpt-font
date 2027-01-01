"""Non-fallback multilingual proof rendered from the compiled TTF."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
r=Path(__file__).parent; p=r/'fonts/GPTFont-Regular.ttf'; m=TTFont(p).getBestCmap()
img=Image.new('RGB',(1600,1500),'#f6f4ec');d=ImageDraw.Draw(img)
def line(x,y,s,size,color='#2a3028'):
 bad=[c for c in s if ord(c)not in m]
 if bad:raise ValueError('Missing glyphs in proof: '+''.join(bad))
 f=ImageFont.truetype(str(p),size);d.text((x,y),s,font=f,fill=color)
def group(y,title,s,size=60):
 line(80,y,title,30,'#71806f')
 line(80,y+42,s,size)
 d.line((80,y+119,1520,y+119),fill='#c9d1bf',width=1)
line(80,38,'GPT FONT',88)
line(84,133,'多语言与特殊符号 · 实际字体样张',42,'#5b735c')
group(215,'简体中文','上学路上的红灯，家乡的山河。',67)
group(355,'繁體中文','學習與創造，讓夢想成為現實。',67)
group(495,'汉语拼音','Nǐ hǎo, wǒ jiào Pípi.  Xuéxí yǔ chuàngzào.',58)
group(635,'日文假名','こんにちは、ありがとう。  カタカナ',63)
group(775,'Greek / Cyrillic','Γειά σου!  Привет, мир!',60)
group(915,'全角与数学','ＡＢＣ１２３　①②③　∮ ≡ ∠　♂ ♀',64)
group(1055,'注音符号','ㄅㄆㄇㄈ  ㄉㄊㄋㄌ  ㄧㄨㄩ',61)
line(80,1190,'制表符（1em 行高）',35,'#71806f')
f=ImageFont.truetype(str(p),56)
for i,s in enumerate(['┌─────┬─────┐','│　　　　　│　　　　　│','├─────┼─────┤','│　　　　　│　　　　　│','└─────┴─────┘']):
 assert all(ord(c) in m for c in s)
 d.text((82,1240+56*i),s,font=f,fill='#242824')
line(920,1250,'😀 😊 ⭐ ✨ 🚀 🎉',56)
img.save(r/'preview'/'language-specimen.png')
