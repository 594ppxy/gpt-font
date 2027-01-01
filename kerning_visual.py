"""Render actual hand-selected kerning pairs; no font geometry edited."""
from PIL import Image,ImageDraw,ImageFont,features
from pathlib import Path
r=Path(__file__).parent;f=ImageFont.truetype(str(r/'fonts/GPTFont-Regular.ttf'),68)
label=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',21)
big=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',30)
im=Image.new('RGB',(1280,720),'#f6f3eb');d=ImageDraw.Draw(im)
d.text((55,30),'GPT FONT   /   OPTICAL SPACING',font=big,fill='#183a28')
d.text((55,80),'33 hand-selected GPOS kerning pairs',font=label,fill='#65776a')
for i,txt in enumerate(('AVATAR','WAVE · TODAY','Typography','Year after year')):
 y=140+i*130
 d.text((55,y),txt,font=f,features=['-kern'],fill='#95958c')
 d.text((660,y),txt,font=f,features=['kern'],fill='#163e2a')
 d.text((55,y+103),f'kerning off · {f.getlength(txt,features=["-kern"]):.1f}px',font=label,fill='#77786e')
 d.text((660,y+103),f'kerning on · {f.getlength(txt,features=["kern"]):.1f}px',font=label,fill='#577960')
im.save(r/'preview/kerning-specimen.png')
