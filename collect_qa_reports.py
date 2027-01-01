"""Retain independent QA decisions; distinguish candidate redraws from active accepted SVG paths."""
from pathlib import Path
import json,xml.etree.ElementTree as ET
r=Path(__file__).parent;w=r/'work' if (r/'work').is_dir() else r;qdir=r/'qa-reviews' if (r/'qa-reviews').is_dir() else r;reports=[]
for path in sorted(qdir.glob('qa*-report.json')):
 q=json.loads(path.read_text())
 if not isinstance(q,dict):continue
 if 'records' not in q and 'replacements' in q:
  repairs=[dict(x,status='revised') for x in q['replacements']]
  preserved=[dict(x,status='preserved') if isinstance(x,dict) else {'char':x,'status':'preserved'} for x in q.get('preserve',[])]
  q={'reviewed':q.get('total_reviewed',len(repairs)+len(preserved)),'counts':{'revised':len(repairs),'preserved':len(preserved)},'records':repairs+preserved,'method':q.get('method','')}
 if 'records' not in q:continue
 key=path.name.removesuffix('-report.json')
 q['reviewed']=len(q['records'])
 from collections import Counter
 q['counts']=dict(Counter(x.get('status','unknown') for x in q['records']))
 source=qdir/f'batch-{key}-redraw.tsv'; rows={}
 if source.is_file():
  for l in source.read_text().splitlines():
   if '\t'in l:
    c,d=l.split('\t',1);rows[c]=d
 for rec in q['records']:
  c=rec['char']
  if rec.get('status')!='revised':continue
  f=w/'glyphs'/f'U{ord(c):04X}.svg'
  d=next((x.attrib['d']for x in ET.parse(f).iter()if x.tag.endswith('path')),None) if f.is_file() else None
  rec['active_redraw']=bool(c in rows and d==rows[c])
 q['actually_applied_independent_redraws']=sum(x.get('active_redraw',False)for x in q['records'])
 reports.append({'review_id':key,**q})
out={'scope':'Visual review against standard character structure; comparator images and geometry not distributed. Independently written replacements are credited only if literal path matches active source. Normal style variation is not treated as structural error.','total_reviewed':sum(x.get('reviewed',0)for x in reports),'candidate_redraws':sum(x.get('counts',{}).get('revised',0)for x in reports),'active_redraws':sum(x['actually_applied_independent_redraws']for x in reports),'reviews':reports}
(w/'qa-review-log.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print({k:v for k,v in out.items()if k not in ('reviews','scope')})
