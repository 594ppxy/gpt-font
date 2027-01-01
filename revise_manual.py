"""Install individually manually authored replacement paths and keep previous originals separately."""
from pathlib import Path
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen
import html,sys,hashlib,shutil,json
root=Path(__file__).parent;dest=root/'glyphs'; hist=root/'source-history';hist.mkdir(exist_ok=True)
report=[]
for l in Path(sys.argv[1]).read_text().splitlines():
 c,d=l.split('\t',1);assert len(c)==1
 pen=RecordingPen();parse_path(d,pen);assert pen.value
 f=dest/f'U{ord(c):04X}.svg';assert f.exists()
 old=hashlib.sha256(f.read_bytes()).hexdigest(); backup=hist/f'{f.stem}-{old[:12]}.svg';shutil.copyfile(f,backup)
 f.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><path transform="scale(10)" fill="none" stroke="black" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round" d="'+html.escape(d,quote=True)+'"/></svg>\n')
 report.append(dict(char=c,previous_sha=old,new_sha=hashlib.sha256(f.read_bytes()).hexdigest(),reason='Manual visual review and independently redrawn correction'))
log=hist/'manual-revisions.json'
old=json.loads(log.read_text()) if log.exists() else []
log.write_text(json.dumps(old+report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False))
