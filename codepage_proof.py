"""Calculate conservative OS/2 codepage support from actual printable character mappings only."""
from pathlib import Path
import unicodedata,json
ENCODINGS={'cp1252':0,'cp1250':1,'cp1251':2,'cp1253':3,'cp1254':4,'cp1255':5,'cp1256':6,'cp1257':7,'cp1258':8,'cp874':16,'cp932':17,'gb2312':18,'cp949':19,'big5':20,'johab':21}
def encoding_set(enc):
 s=set();upper=256 if enc.startswith('cp125') or enc=='cp874' else 65536
 for n in range(upper):
  b=bytes([n]) if n<=255 else n.to_bytes(2,'big')
  try:v=b.decode(enc)
  except UnicodeError:continue
  if len(v)==1 and not unicodedata.category(v).startswith('C'):s.add(ord(v))
 return s
def coverage(cp):
 out={}
 for enc,bit in ENCODINGS.items():
  s=encoding_set(enc);m=sorted(s-cp)
  out[enc]={'bit':bit,'mapped':len(s&cp),'printable_total':len(s),'missing':len(m),'missing_chars':''.join(map(chr,m))}
 # bit18 explicitly means Chinese simplified support; full GB2312 is supported
 # even if extensions of GBK/CP936 are still being added.
 return out
def flags(cp):
 out=coverage(set(cp));f=0
 for v in out.values():
  if v['missing']==0:f|=1<<v['bit']
 return f&0xffffffff,(f>>32)&0xffffffff
if __name__=='__main__':
 from fontTools.ttLib import TTFont
 r=Path(__file__).parent;report={'scope':'Conservative printable codec coverage using Python standard encodings, control and format codepoints excluded; bit18 represents full GB2312 simplified Chinese. Other flags only complete tested repertoires. No glyph design.','formats':{}}
 for n in ['GPTFont-Regular.ttf','GPTFont-Regular.otf','GPTFont-Regular.woff2']:
  f=TTFont(r/'fonts'/n);cp=set(f.getBestCmap());a,b=flags(cp);o=f['OS/2']
  assert (o.ulCodePageRange1,o.ulCodePageRange2)==(a,b),(n,hex(o.ulCodePageRange1),hex(a))
  report['formats'][n]={'actual_range1':hex(a),'actual_range2':hex(b),'coverage':coverage(cp)}
 (r/'codepage-proof.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 print('Codepage flags verified all formats:',{n:v['actual_range1']for n,v in report['formats'].items()})
