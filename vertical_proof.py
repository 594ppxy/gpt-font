"""Verify actual GSUB vertical substitutions and render sample using RAQM/HarfBuzz."""
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont,features
import re,json,hashlib
r=Path(__file__).parent;expected={}
for line in (r/'vertical_features.fea').read_text().splitlines():
 m=re.match(r'\s*sub (uni[0-9A-F]+) by (uni[0-9A-F]+);',line)
 if m:expected[m.group(1)]=m.group(2)
report={}
for path in sorted((r/'fonts').glob('*')):
 font=TTFont(path);table=font['GSUB'].table
 features_found={}
 for fr in table.FeatureList.FeatureRecord:
  if fr.FeatureTag not in ('vert','vrt2'):continue
  mapped={}
  for li in fr.Feature.LookupListIndex:
   for sub in table.LookupList.Lookup[li].SubTable:
    mapped.update(sub.mapping)
  assert all(mapped.get(a)==b for a,b in expected.items()),(path,fr.FeatureTag)
  features_found[fr.FeatureTag]=len(mapped)
 assert set(features_found)=={'vert','vrt2'}
 report[path.name]=features_found
f=ImageFont.truetype(str(r/'fonts/GPTFont-Regular.ttf'),84,layout_engine=ImageFont.Layout.RAQM)
assert features.check('raqm')
im=Image.new('RGB',(920,1000),'#f6f4ea');d=ImageDraw.Draw(im)
for i,text in enumerate(['「學習」','《上學路》','友情、合作。','（你好）！','〖文字〗']):
 d.text((790-147*i,100),text,font=f,fill='#30352d',direction='ttb',features=['vert','vrt2'])
d.text((45,24),'GPT FONT · vertical layout',fill='#333333')
(r/'preview').mkdir(exist_ok=True)
im.save(r/'preview'/'vertical-specimen.png')
same=0;changed=0
for a,b in expected.items():
 ca,cb=chr(int(a[3:],16)),chr(int(b[3:],16))
 x=f.getmask(ca,direction='ttb',features=['vert','vrt2'])
 y=f.getmask(cb,direction='ttb',features=['-vert','-vrt2'])
 z=f.getmask(ca,direction='ttb',features=['-vert','-vrt2'])
 same+=x.size==y.size and bytes(x)==bytes(y)
 changed+=x.size!=z.size or bytes(x)!=bytes(z)
report['RAQM_actual_render']={'available':True,'tested_pairs':len(expected),'vertical_base_matches_literal_alt':same,'vertical_feature_changes_render':changed,'image_sha256':hashlib.sha256((r/'preview'/'vertical-specimen.png').read_bytes()).hexdigest(),'scope':'Actual RAQM vertical render; exact masks can differ due orientation and advance. GSUB mappings were checked directly in all 3 fonts.'}
(r/'vertical-test.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))
