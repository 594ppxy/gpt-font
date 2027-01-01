from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
import json,unicodedata,hashlib,collections,sys,math
r=Path(__file__).parent; fs=sorted((r/'fonts').glob('*'));src={int(p.stem[1:],16)for p in (r/'glyphs').glob('U*.svg')}
expected=src|{32,160,0x3000};report={}
# Three real-format contour validations run concurrently in separate Python processes.
from concurrent.futures import ThreadPoolExecutor
import subprocess
def validate_format(p):
 q=subprocess.run([sys.executable,str(r/'validate_format.py'),str(p)],capture_output=True,text=True,check=True)
 return p.name,json.loads(q.stdout)
with ThreadPoolExecutor(max_workers=min(3,len(fs))) as ex:
 for name,result in ex.map(validate_format,fs):report[name]=result
cats=collections.Counter('Hanzi' if 0x3400<=c<=0x9fff or 0x20000<=c<=0x323af else 'ASCII' if c<127 else 'Hangul syllables' if 0xac00<=c<=0xd7a3 else 'Hangul Jamo' if 0x3130<=c<=0x318f or 0x1100<=c<=0x11ff else 'Kana' if 0x3040<=c<=0x30ff else 'Latin extended' if (0xc0<=c<=0x2ff or 0x1e00<=c<=0x1eff) else 'Greek' if (0x370<=c<=0x3ff or 0x1f00<=c<=0x1fff) else 'Cyrillic' if 0x400<=c<=0x52f else 'emoji/symbol' if c>=0x1f000 or c in(0x2764,0x2728,0x2b50) else 'punctuation/other' for c in src)
report['categories']=dict(cats);report['limitations']='Developmental handwritten outlines, one standalone glyph per mapped Unicode code point. Emoji monochrome, no ZWJ or variation-selector sequences. Visual review sampled, not all glyphs proofread. No borrowed fonts.'
(r/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
size=68; font=ImageFont.truetype(str(r/'fonts/GPTFont-Regular.ttf'),size)
chars=sorted(src); cols=14; rows=(len(chars)+cols-1)//cols; page_rows=12
pdir=r/'preview';pdir.mkdir(exist_ok=True)
starts=list(range(0,rows,page_rows))
if '--sample' in sys.argv and len(starts)>7:
 starts=sorted(set(starts[i*(len(starts)-1)//6] for i in range(7)))
 for old in pdir.glob('proof-*.png'):old.unlink()
for start in starts:
 part=chars[start*cols:(start+page_rows)*cols]; h=((len(part)+cols-1)//cols)*94+70
 im=Image.new('RGB',(cols*90,h),'#f6f4ed');d=ImageDraw.Draw(im);d.text((20,20),'GPT FONT  •  ORIGINAL GLYPH PROOF  /  '+str(start//page_rows+1),fill='#30302e')
 for i,cp in enumerate(part):
  x=90*(i%cols);y=70+94*(i//cols);d.rectangle((x+1,y+1,x+89,y+93),outline='#ddd9cb');d.text((x+45,y+40),chr(cp),font=font,fill='#171815',anchor='mm');d.text((x+6,y+78),f'{cp:04X}',fill='#777')
 im.quantize(colors=32,method=Image.Quantize.MEDIANCUT).save(pdir/f'proof-{start//page_rows+1:02}.png',optimize=True)
report['proof_pages_rendered']=len(starts);report['proof_mode']='sampled pages' if len(starts)<math.ceil(rows/page_rows) else 'all pages'
(r/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False))
