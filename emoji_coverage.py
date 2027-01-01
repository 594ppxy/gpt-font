"""Count only official fully qualified singleton emoji codepoints in actual compiled cmap.
No ZWJ, flag pairs, skin tone compositions, variation sequences or glyph generation."""
from pathlib import Path
from fontTools.ttLib import TTFont
import json
r=Path(__file__).parent
data=Path('/usr/share/unicode/emoji/emoji-test.txt')
if not data.exists():
 raise RuntimeError('Official Unicode emoji-test.txt required for this optional QA check')
cm=set(TTFont(r/'fonts/GPTFont-Regular.ttf').getBestCmap())
single=set()
for l in data.read_text().splitlines():
 if '; fully-qualified' not in l:continue
 a=l.split(';')[0].strip().split()
 if len(a)!=1:continue
 c=int(a[0],16)
 if 0x1f1e6<=c<=0x1f1ff or 0x1f3fb<=c<=0x1f3ff:continue
 single.add(c)
report={'official_data':'Unicode emoji-test.txt (local distribution; singleton fully-qualified entries)','actual_mapped_singleton_emoji':len(cm&single),'official_singletons_considered':len(single),'unmapped_singleton_emoji':len(single-cm),'scope':'Actual monocolor glyph coverage. Some emojis require color distinction or additional presentation sequences; unsupported intentionally not faked. No ZWJ/flag pair/skin tone/variation sequence support asserted.'}
(r/'emoji-coverage.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(report)
