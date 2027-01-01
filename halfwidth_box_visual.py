"""Render actual glyphs at fixed em-cell positions, not synthetic box lines."""
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).parent;p=r/'fonts/GPTFont-Regular.ttf';f=TTFont(p);cm=f.getBestCmap()
font=ImageFont.truetype(str(p),60);grid=ImageFont.truetype(str(p),46);label=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
im=Image.new('RGB',(1400,680),'#f8f6ef');d=ImageDraw.Draw(im);ink='#173529'
d.text((50,26),f'GPT FONT · ACTUAL {len(cm)-3:,} GLYPHS / JAPANESE & BOX DRAWING',font=label,fill='#3b4d43')
lines=['半角カタカナ / ｶﾀｶﾅ・ﾃｽﾄ｡','日本語の文字：東京都・京都・大阪。','GBK全部汉字：龞　鼀　鿿　龫　讝　犪']
for x,y,s in [(50,85,lines[0]),(50,160,lines[1]),(50,550,lines[2])]:
 assert all(ord(c) in cm for c in s);d.text((x,y),s,font=font,fill=ink)
tables=[['┌────┬────┐','│文字　　│漢字　　│','├────┼────┤','│甲乙　　│丙丁　　│','└────┴────┘'],['╔════╦════╗','║Ａ　　Ｂ║Ｃ　　Ｄ║','╠════╬════╣','║１　　２║３　　４║','╚════╩════╝']]
for x,t in zip([50,710],tables):
 for i,row in enumerate(t):
  assert len(row)==11 and all(ord(c) in cm and f['hmtx'].metrics[cm[ord(c)]][0]==1000 for c in row)
  d.text((x,270+i*46),row,font=grid,anchor='ls',fill=ink)
im.save(r/'preview/halfwidth-box-specimen.png')
