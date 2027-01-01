"""Independently validate one font's real cmap and nonempty outline for every visible glyph."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
import json,hashlib,sys
r=Path(__file__).parent
p=Path(sys.argv[1]);src={int(x.stem[1:],16)for x in (r/'glyphs').glob('U*.svg')}
f=TTFont(p);cm=f.getBestCmap()
assert set(cm)==src|{32,160,0x3000},(p,len(cm),len(src))
assert len(set(cm.values()))==len(src)+2
assert f['maxp'].numGlyphs==len(src)+3
gs=f.getGlyphSet();x0=10**9;y0=10**9;x1=-10**9;y1=-10**9;overflow=[]
for c in src:
 pen=BoundsPen(gs);gs[cm[c]].draw(pen);assert pen.bounds is not None,(p,c)
 a,b,d,e=pen.bounds;x0=min(x0,a);y0=min(y0,b);x1=max(x1,d);y1=max(y1,e)
 aw=f['hmtx'].metrics[cm[c]][0]
 assert aw>0,(p,c,'nonpositive visible advance')
 # Box-drawing ends intentionally overrun cell edges slightly to connect.
 if a < -65 or d>aw+65 or b < -185 or e>985:overflow.append((hex(c),pen.bounds,aw))
assert not overflow,(p,overflow[:10])
assert f['hmtx'].metrics[cm[0x3000]]==(1000,0)
assert f['hmtx'].metrics[cm[32]]==(500,0)
assert set(f['vmtx'].metrics)==set(f.getGlyphOrder())
assert all(v[0]==1000 for v in f['vmtx'].metrics.values())
assert f['OS/2'].fsType==0
print(json.dumps({'mapped_codepoints':len(cm),'original_drawn':len(src),'glyph_count':f['maxp'].numGlyphs,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':p.stat().st_size,'font_revision':f['head'].fontRevision,'vertical_metrics_checked':len(f['vmtx'].metrics),'spacing_checked':True,'all_visible_bbox_extrema':[x0,y0,x1,y1],'metrics_overflow_count':len(overflow)}))
