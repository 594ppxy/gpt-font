"""Measure GB2312 graphical repertoire from exact compiled cmap.
No glyph design, external shape import or codepoint alias generation."""
from pathlib import Path
import json
from fontTools.ttLib import TTFont
r=Path(__file__).resolve().parent
w=r/'work' if (r/'work').is_dir() else r
font=TTFont(w/'fonts/GPTFont-Regular.ttf')
actual=set(font.getBestCmap())
all_codes=set()
for a in range(0xa1,0xf8):
 for b in range(0xa1,0xff):
  try:c=bytes([a,b]).decode('gb2312')
  except UnicodeDecodeError:continue
  if len(c)==1:all_codes.add(ord(c))
han={c for c in all_codes if 0x3400<=c<=0x9fff}
def record(code):
 missing=code-actual
 return {'mapped':len(code&actual),'standard_codepoint_total':len(code),'missing':len(missing),'characters_missing':''.join(chr(c) for c in sorted(missing))}
report={'full_GB2312':record(all_codes),'GB2312_Hanzi':record(han),'GB2312_other':record(all_codes-han),'scope':'Compiled cmap coverage only; not semantic validation. Includes ideographic space if actually mapped.'}
(w/'standard-coverage-full.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print({k:v for k,v in report.items() if k!='scope'})
