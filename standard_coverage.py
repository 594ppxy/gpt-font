from pathlib import Path
import json
r=Path(__file__).parent;s={int(x.stem[1:],16)for x in(r/'glyphs').glob('U*.svg')}
def enc_ids(enc,as_,bs_):
 u=set()
 for a in as_:
  for b in bs_:
   try:c=bytes([a,b]).decode(enc)
   except UnicodeDecodeError:continue
   if len(c)==1 and 0x3400<=ord(c)<=0x9fff:u.add(ord(c))
 return u
g1=enc_ids('gb2312',range(0xb0,0xd8),range(0xa1,0xff));g2=enc_ids('gb2312',range(0xd8,0xf8),range(0xa1,0xff));b1=enc_ids('big5',range(0xa4,0xc7),list(range(0x40,0x7f))+list(range(0xa1,0xff)))
gbk=enc_ids('gbk',range(0x81,0xff),list(range(0x40,0x7f))+list(range(0x80,0xff)))
report={}
for label,c in [('GB2312一级常用汉字',g1),('GB2312二级汉字',g2),('Big5常用区(编码近似)',b1),('GBK汉字编码覆盖',gbk),('Unicode CJK统一汉字基本区码位',set(range(0x4e00,0xa000))),('Unicode CJK扩展A',set(range(0x3400,0x4dc0))),('Unicode CJK扩展B',set(range(0x20000,0x2a6e0)))]:
 report[label]={'present':len(s&c),'total':len(c),'missing':len(c-s),'missing_chars':''.join(map(chr,sorted(c-s)))}
(r/'standard-coverage.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print({k:(v['present'],v['total'])for k,v in report.items()})
