"""Compare actual polygon outline samples between TTF, CFF OTF and WOFF2.
Does not create or edit any glyphs."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from PIL import ImageFont
import numpy as np,json
r=Path(__file__).parent
files=[r/'fonts'/n for n in ('GPTFont-Regular.ttf','GPTFont-Regular.otf','GPTFont-Regular.woff2')]
fonts=[TTFont(p) for p in files]
cm=[f.getBestCmap() for f in fonts]
assert set(cm[0])==set(cm[1])==set(cm[2])
gs=[f.getGlyphSet() for f in fonts]
cps=sorted(set(cm[0])-{32,160,0x3000})
def paths(g,name):
 p=RecordingPen();g[name].draw(p);rs=[];row=[]
 for op,args in p.value:
  if op in ('moveTo','lineTo'):
   if op=='moveTo' and row:rs.append(np.array(row));row=[]
   q=args[0]
   if not row or q!=row[-1]:row.append(q)
  elif op in ('closePath','endPath'):
   if row:rs.append(np.array(row));row=[]
  else:raise AssertionError('Unexpected nonpolygon segment '+op)
 if row:rs.append(np.array(row))
 return rs
def key(rs):
 keys=[]
 for r0 in rs:
  ring=[tuple(x)for x in r0]
  if len(ring)>1 and ring[0]==ring[-1]:ring=ring[:-1]
  changed=True
  while changed and len(ring)>2:
   changed=False;out=[]
   for i,b in enumerate(ring):
    a=ring[i-1];c=ring[(i+1)%len(ring)]
    ab=(b[0]-a[0],b[1]-a[1]);bc=(c[0]-b[0],c[1]-b[1])
    if abs(ab[0]*bc[1]-ab[1]*bc[0])<1e-6 and ab[0]*bc[0]+ab[1]*bc[1]>=0:changed=True
    else:out.append(b)
   if len(out)<3:break
   ring=out
  j=min(range(len(ring)),key=lambda k:ring[k]);keys.append(tuple(ring[j:]+ring[:j]))
 return sorted(keys)
def distance(a,b):
 aa=np.concatenate(a); starts=np.concatenate(b);ends=np.concatenate([np.roll(c,-1,axis=0)for c in b]);v=ends-starts
 denom=np.maximum((v*v).sum(axis=1),1);worst=0.0
 for q in aa:
  t=np.clip(((q-starts)*v).sum(axis=1)/denom,0,1)
  worst=max(worst,float(np.sqrt(((q-(starts+t[:,None]*v))**2).sum(axis=1).min())))
 return worst
n=min(240,len(cps));sample=[cps[i*(len(cps)-1)//max(1,n-1)]for i in range(n)]
findings=[];maximum=0
for cp in sample:
 a,b,c=[paths(g,m[cp])for g,m in zip(gs,cm)]
 def same(x,y):return len(x)==len(y) and all(np.array_equal(r,s) for r,s in zip(x,y))
 ac=same(a,c);ab=same(a,b)
 if not ac:assert key(a)==key(c),('WOFF2 geometry mismatch',cp)
 if not ab and key(a)!=key(b):
  d=max(distance(a,b),distance(b,a));maximum=max(maximum,d);findings.append({'char':chr(cp),'max_boundary_vertex_distance_font_units':d})
  assert d<=1.01,('CFF geometry deviation above 1 font unit',cp,d)
 # all sampled actual horizontal advances should be equal in the three formats
 assert len({f['hmtx'].metrics[m[cp]]for f,m in zip(fonts,cm)})==1
pil=[ImageFont.truetype(str(p),68)for p in files[:2]]
for cp in sample[::2]:
 assert all(f.getmask(chr(cp)).getbbox() is not None for f in pil)
report={'sampled_visible_glyphs':n,'TTF_WOFF2_normalized_geometry_mismatches':0,'TTF_CFF_normalized_geometry_differences':findings,'max_sampled_TTF_CFF_boundary_difference_font_units':maximum,'TTF_OTF_actual_raster_nonempty_sampled':len(sample[::2]),'scope':'Polygon geometry normalized for redundant collinear vertices, samples only. Unoptimized CFF preserves original outline segments; up to 1 font unit of sampled boundary deviation is permitted only for encoding differences; rasterizers may differ by format.'}
(r/'format-parity.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False))
