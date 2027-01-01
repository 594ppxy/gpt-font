"""Verify hand-designed GPOS spacing pairs in actual compiled fonts; no glyph geometry creation."""
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont,features
import re,json
r=Path(__file__).parent
source=(r/'kerning_features.fea').read_text()
expected={(a,b):int(v)for a,b,v in re.findall(r'pos\s+(uni[0-9A-F]+)\s+(uni[0-9A-F]+)\s+(-?\d+);',source)}
report={'scope':'Hand-selected spacing adjustments only; actual glyph geometry independent and unchanged.','manual_pairs':len(expected),'formats':{}}
for n in ['GPTFont-Regular.ttf','GPTFont-Regular.otf','GPTFont-Regular.woff2']:
 f=TTFont(r/'fonts'/n);g=f['GPOS'].table
 lookups={i for feat in g.FeatureList.FeatureRecord if feat.FeatureTag=='kern' for i in feat.Feature.LookupListIndex}
 got={}
 for i in lookups:
  for st in g.LookupList.Lookup[i].SubTable:
   assert st.Format==1
   for first,sets in zip(st.Coverage.glyphs,st.PairSet):
    for q in sets.PairValueRecord:got[first,q.SecondGlyph]=q.Value1.XAdvance
 assert got==expected,(n,len(got),len(expected))
 report['formats'][n]={'actual_kern_pairs':len(got),'verified_exact_adjustments':True}
 if n.endswith('.ttf'):tt=f
 if n.endswith('.ttf') or n.endswith('.otf'):
  ft=ImageFont.truetype(str(r/'fonts'/n),100)
  if features.check('raqm'):
   test={}
   for pair in ['AV','VA','To','Ta','Yo','LT','Wa','fi']:
    v=ft.getlength(pair,features=['kern'])-ft.getlength(pair,features=['-kern'])
    expected_width=expected[('uni%04X'%ord(pair[0]),'uni%04X'%ord(pair[1]))]/10
    assert abs(v-expected_width)<0.1,(n,pair,v,expected_width)
    test[pair]=round(v,3)
   report['formats'][n]['actual_pixel_advance_deltas_at_100px']=test
  # Conservative bounding box clearance: all hand-tuned pairs retain nonnegative side bearing room.
  gs=f.getGlyphSet()
  from fontTools.pens.boundsPen import BoundsPen
  gaps=[]
  for (a,b),k in expected.items():
   pa=BoundsPen(gs);gs[a].draw(pa);pb=BoundsPen(gs);gs[b].draw(pb)
   gaps.append(f['hmtx'].metrics[a][0]+k+pb.bounds[0]-pa.bounds[2])
  assert min(gaps)>=0
  report['formats'][n]['minimum_conservative_bbox_horizontal_gap_units']=min(gaps)
(r/'kerning-proof.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(report)
