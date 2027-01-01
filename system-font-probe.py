"""Read-only real fontconfig scan of TTF/CFF OTF; no system installation or glyph design."""
from pathlib import Path
import subprocess,json,shutil
r=Path(__file__).parent;out={'scope':'Linux Fontconfig metadata discovery of actual files; no desktop installation asserted. WOFF2 intended for web.'}
for n in ('GPTFont-Regular.ttf','GPTFont-Regular.otf'):
 p=r/'fonts'/n
 v=subprocess.run(['fc-scan','--format','%{family}\t%{style}\t%{postscriptname}\t%{fontversion}\t%{fontformat}\t%{scalable}\n',str(p)],capture_output=True,text=True,check=True).stdout.strip().split('\t')
 assert len(v)==6 and 'GPT Font' in v[0] and 'Regular' in v[1] and v[2]=='GPTFont-Regular'
 out[n]={'family':v[0],'style':v[1],'postscript_name':v[2],'fontversion_raw':v[3],'format':v[4],'scalable':v[5]}
(r/'system-font-probe.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(out)
