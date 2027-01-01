from pathlib import Path
from fontTools.ttLib import TTFont
from woff2_lossless_encode import encode
import json
for p in (Path('fonts/GPTFont-Regular.ttf'),Path('fonts/GPTFont-Regular.otf')):
 f=TTFont(p,lazy=True,recalcBBoxes=False,recalcTimestamp=False)
 f['head'].fontRevision=.206
 t=p.with_suffix(p.suffix+'.tmp');f.save(t); f.close();t.replace(p)
 print(p,'header revision corrected',flush=True)
r=encode('fonts/GPTFont-Regular.ttf','fonts/GPTFont-Regular.woff2');Path('woff2-encode-report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
print(r,flush=True)
