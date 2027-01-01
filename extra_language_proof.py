from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
r=Path(__file__).parent
path=r/'fonts/GPTFont-Regular.ttf'
cm=TTFont(path).getBestCmap()
im=Image.new('RGB',(1500,500),'#f6f4ec');d=ImageDraw.Draw(im)
f=ImageFont.truetype(str(path),70)
d.text((40,20),'GPT FONT · Korean sample (partial)',fill='#647363')
for y,t in [(85,'안녕하세요 감사합니다 한글'),(210,'학교 문자 꿈 미래 행복'),(335,'ㄱ ㄴ ㄷ ㄹ ㅁ ㅂ ㅅ ㅇ ㅈ ㅎ')]:
 assert all(ord(c) in cm for c in t)
 d.text((40,y),t,font=f,fill='#263228')
im.save(r/'preview'/'korean-specimen.png')
