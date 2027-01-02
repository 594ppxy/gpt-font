"""Compile independent original SVG pen paths into installable OpenType fonts.
Requires Python fontTools and GEOS C library (libgeos_c); Brotli is required for WOFF2.
No system font or external glyph shape is read by this builder.
"""
from pathlib import Path
try:
 import brotli  # required for all-format delivery; fail before touching prior fonts
except ImportError as e:
 raise RuntimeError('Brotli is required: use /usr/bin/python3 or install project requirements') from e
from ctypes import CDLL,c_void_p,c_int,c_uint,c_double,POINTER,byref
from ctypes.util import find_library
import xml.etree.ElementTree as ET
import math,json,hashlib
from fontTools.svgLib.path import parse_path
from fontTools.pens.basePen import BasePen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont
from fontTools.misc.timeTools import timestampSinceEpoch
ROOT=Path(__file__).parent; OUT=ROOT/'fonts';OUT.mkdir(exist_ok=True)
VERSION='0.2.6'
G=CDLL(find_library('geos_c')); V=c_void_p; I=c_int; U=c_uint; D=c_double
def api(n,rest,*args):
 f=getattr(G,n);f.restype=rest;f.argtypes=list(args);return f
init=api('initGEOS',None,V,V);init(None,None)
create=api('GEOSCoordSeq_create',V,U,U)
setx=api('GEOSCoordSeq_setX',I,V,U,D);sety=api('GEOSCoordSeq_setY',I,V,U,D)
line=api('GEOSGeom_createLineString',V,V);buffer=api('GEOSBuffer',V,V,D,I)
coll=api('GEOSGeom_createCollection',V,I,POINTER(V),U);union=api('GEOSUnaryUnion',V,V)
destroy=api('GEOSGeom_destroy',None,V);typ=api('GEOSGeomTypeId',I,V)
getn=api('GEOSGetNumGeometries',I,V);getg=api('GEOSGetGeometryN',V,V,I)
exterior=api('GEOSGetExteriorRing',V,V);holes=api('GEOSGetNumInteriorRings',I,V);hole=api('GEOSGetInteriorRingN',V,V,I)
seq=api('GEOSGeom_getCoordSeq',V,V);size=api('GEOSCoordSeq_getSize',I,V,POINTER(U))
getx=api('GEOSCoordSeq_getX',I,V,U,POINTER(D));gety=api('GEOSCoordSeq_getY',I,V,U,POINTER(D))
valid=api('GEOSisValid',c_int,V)
class Flatten(BasePen):
 def __init__(self):super().__init__(None);self.strokes=[];self.p=[]
 def _moveTo(self,p):self.p=[p]
 def _lineTo(self,p):self.p.append(p)
 def _qCurveToOne(self,c,p):
  a=self.p[-1];n=max(4,min(24,math.ceil((math.dist(a,c)+math.dist(c,p))/3)))
  self.p.extend(tuple((1-t)**2*a[i]+2*t*(1-t)*c[i]+t*t*p[i] for i in range(2)) for t in [j/n for j in range(1,n+1)])
 def _curveToOne(self,c,d,p):
  a=self.p[-1];n=max(5,min(32,math.ceil((math.dist(a,c)+math.dist(c,d)+math.dist(d,p))/3)))
  self.p.extend(tuple((1-t)**3*a[i]+3*(1-t)**2*t*c[i]+3*(1-t)*t*t*d[i]+t**3*p[i]for i in range(2))for t in [j/n for j in range(1,n+1)])
 def _endPath(self):
  if len(self.p)>1:self.strokes.append(self.p)
  self.p=[]
 def _closePath(self):
  if self.p and self.p[-1]!=self.p[0]:self.p.append(self.p[0])
  self._endPath()
def make_buffer(pts,w):
 s=create(len(pts),2)
 for j,(x,y) in enumerate(pts):setx(s,j,x);sety(s,j,y)
 l=line(s);q=buffer(l,w/2,8);destroy(l)
 if not q:raise ValueError('GEOS buffer failed')
 return q
def ring(g):
 q=seq(g);n=U();size(q,byref(n));pts=[]
 for i in range(n.value-1):
  x,y=D(),D();getx(q,i,byref(x));gety(q,i,byref(y));p=(round(x.value*10),round(880-y.value*10))
  if not pts or pts[-1]!=p:pts.append(p)
 if len(pts)>1 and pts[0]==pts[-1]:pts.pop()
 return pts
def signed(p):return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))
def contours(g):
 if typ(g)==3:
  for i,r in enumerate([exterior(g)]+[hole(g,j)for j in range(holes(g))]):
   p=ring(r)
   if len(p)<3 or signed(p)==0:continue
   # TrueType: clockwise exterior (y-up), counterclockwise hole.
   if (signed(p)>0)==(i==0):p.reverse()
   yield p
 elif typ(g) in (6,7):
  for i in range(getn(g)):yield from contours(getg(g,i))
def compile_shape(f):
 root=ET.parse(f).getroot();paths=[]
 for e in root.iter():
  if e.tag.split('}')[-1]!='path':continue
  p=Flatten();parse_path(e.attrib['d'],p)
  # The source convention is 100x100 central lines inside a 1000x1000 SVG with scale(10).
  if e.attrib.get('transform','scale(10)')!='scale(10)':raise ValueError(f'Unsupported transform {f}')
  # Increase visual weight moderately while preserving every original pen centreline.
  w=float(e.attrib.get('stroke-width','2.7'))*1.25
  paths.extend(make_buffer(a,w)for a in p.strokes)
 if not paths:raise ValueError(f'Empty {f}')
 c=coll(7,(V*len(paths))(*paths),len(paths));u=union(c);destroy(c)
 if not u or valid(u)!=1:raise ValueError(f'Invalid outline {f}')
 rings=list(contours(u));destroy(u)
 if not rings:raise ValueError(f'Empty outline {f}')
 return rings
def draw(pen,rings):
 for pts in rings:
  pen.moveTo(pts[0])
  for p in pts[1:]:pen.lineTo(p)
  pen.closePath()
char_files=sorted((ROOT/'glyphs').glob('U*.svg'))
order=['.notdef','space','uni3000']; maps={0x20:'space',0xa0:'space',0x3000:'uni3000'}; outlines={'.notdef':[[(90,-70),(90,800),(910,800),(910,-70)],[(135,-25),(865,-25),(865,755),(135,755)]],'space':[],'uni3000':[]}
metrics={'.notdef':(1000,90),'space':(280,0),'uni3000':(1000,0)}
seen={}
compile_errors=[]
# Cache only conversion results of identical original SVG bytes; no cached shape can be assigned to another character.
CACHE=ROOT/'.outline-cache';CACHE.mkdir(exist_ok=True)
conversion='centerline-geos-buffer-r1-round8-weight1.25-coords10-y880-v1'
for f in char_files:
 cp=int(f.stem[1:],16)
 if cp in maps:raise ValueError('Duplicate cmap '+f.name)
 name=f'uni{cp:04X}' if cp<=65535 else f'u{cp:X}'
 key=hashlib.sha256(conversion.encode()+f.read_bytes()).hexdigest();cached=CACHE/(f.stem+'-'+key+'.json')
 try:
  if cached.exists():rings=[[tuple(pt) for pt in poly]for poly in json.loads(cached.read_text())]
  else:
   rings=compile_shape(f);cached.write_text(json.dumps(rings,separators=(',',':')))
 except Exception as e:
  compile_errors.append({'glyph':f.stem,'error':str(e)});continue
 xs=[x for p in rings for x,y in p];ys=[y for p in rings for x,y in p]
 if min(xs)<-60 or max(xs)>1060 or min(ys)<-180 or max(ys)>980:
  compile_errors.append({'glyph':f.stem,'error':'outline bounds','bounds':[min(xs),min(ys),max(xs),max(ys)]});continue
 canon=[]
 for r in rings:
  k=min(range(len(r)), key=lambda i:r[i]);canon.append(tuple(r[k:]+r[:k]))
 outlinehash=hashlib.sha256(repr(sorted(canon)).encode()).digest();dup=seen.get(outlinehash)
 if dup:
  compile_errors.append({'glyph':f.stem,'error':'identical compiled outline','other':Path(dup).stem});continue
 seen[outlinehash]=f.name
 if 0x21<=cp<=0x7e or 0xa1<=cp<=0xbf or 0x2070<=cp<=0x209f or 0x1f00<=cp<=0x1fff or 0xc0<=cp<=0x2ff or 0x1e00<=cp<=0x1eff or 0x370<=cp<=0x52f:
  # Measured proportional advance and side bearings; never modifies source pen paths.
  # Latin spacing tuned per Google Fonts review (2027-01): narrow glyphs get
  # symmetric 50-unit bearings with no advance floor; right-open r/f/t get a
  # tighter 30-unit rsb; j (body on the right) gets a 25-unit lsb.
  span=max(xs)-min(xs)
  if cp in (0x72,0x66,0x74):  # r f t
   lsb,rsb=65,30
  elif cp==0x6a:  # j
   lsb,rsb=25,65
  elif span+130<250:  # narrow: i l and punctuation
   lsb=rsb=50
  else:
   lsb=rsb=65
  shift=lsb-min(xs);rings=[[(x+shift,y)for x,y in row]for row in rings];advance=span+lsb+rsb
 elif 0xff61<=cp<=0xff9f:
  # Halfwidth source path is independently hand-authored in narrow design space.
  # Center only its bearing; reject oversized original paths for manual redraw.
  span=max(xs)-min(xs)
  if span>500:
   compile_errors.append({'glyph':f.stem,'error':'halfwidth outline exceeds 500-unit cell','width':span});continue
  shift=(500-span)//2-min(xs);rings=[[(x+shift,y)for x,y in row]for row in rings];advance=500;lsb=min(xs)+shift
 else:advance=1000;lsb=min(xs)
 maps[cp]=name;order.append(name);outlines[name]=rings;metrics[name]=(advance,lsb)
if compile_errors:
 (ROOT/'compile-errors.json').write_text(json.dumps(compile_errors,indent=2))
 print('Compile preflight flagged',len(compile_errors),'drafts; inspect independently before building')
 raise SystemExit(2)
(ROOT/'compile-errors.json').write_text('[]\n')
from codepage_proof import flags as codepage_flags
cp_range1,cp_range2=codepage_flags(set(maps))
names={'familyName':'GPT Font','styleName':'Regular','uniqueFontIdentifier':f'GPTFont-Regular-{VERSION}','fullName':'GPT Font Regular','psName':'GPTFont-Regular','version':f'Version {VERSION}','manufacturer':'GPT Font Project','description':'Original independently authored pen paths; developmental character coverage.'}
def base(tt):
 fb=FontBuilder(1000,isTTF=tt);fb.setupGlyphOrder(order);fb.setupCharacterMap(maps)
 if tt:
  gg={}
  for n in order:
   p=TTGlyphPen(None);draw(p,outlines[n]);gg[n]=p.glyph()
  fb.setupGlyf(gg)
 else:
  gg={}
  for n in order:
   p=T2CharStringPen(metrics[n][0],None);draw(p,outlines[n]);gg[n]=p.getCharString(optimize=False)  # preserve tiny backtracking segments; Type2 specialization can collapse them
  fb.setupCFF('GPTFont-Regular',{'FullName':'GPT Font Regular','FamilyName':'GPT Font','Weight':'Regular','version':VERSION},gg,{})
 fb.setupHorizontalMetrics(metrics);fb.setupHorizontalHeader(ascent=950,descent=-200,lineGap=0)
 # Standard uniform CJK vertical advance; no synthetic vertical alternates are generated.
 vo=880
 vm={n:(1000,vo-max((y for poly in outlines[n] for x,y in poly),default=0)) for n in order}
 fb.setupVerticalMetrics(vm);fb.setupVerticalHeader(ascent=500,descent=-500,lineGap=0)
 if not tt:fb.setupVerticalOrigins({n:vo for n in order},defaultVerticalOrigin=vo)
 fb.setupNameTable(names);fb.setupOS2(sTypoAscender=950,sTypoDescender=-200,sTypoLineGap=0,usWinAscent=980,usWinDescent=200,usWeightClass=400,fsSelection=0xC0,fsType=0,ulCodePageRange1=cp_range1,ulCodePageRange2=cp_range2,version=4,achVendID='PPX ');fb.setupPost()
 # Localized Windows names; these describe the same family, not a separate font.
 nt=fb.font['name'];nt.setName('GPT 手写体',1,3,1,0x0804);nt.setName('常规',2,3,1,0x0804);nt.setName('GPT 手写体 常规',4,3,1,0x0804)
 # Copyright / license / vendor metadata (OFL 1.1, no Reserved Font Name).
 for nid,val in ((0,'Copyright 2027 The GPT Font Project Authors (https://github.com/594ppxy/gpt-font)'),
                 (11,'https://github.com/594ppxy/gpt-font'),
                 (13,'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'),
                 (14,'https://openfontlicense.org')):
  nt.setName(val,nid,3,1,0x0409);nt.setName(val,nid,1,0,0)
 fb.setupHead(fontRevision=0.206,created=timestampSinceEpoch(1798725600),modified=timestampSinceEpoch(1798725600))
 fea=ROOT/'vertical_features.fea';kern=ROOT/'kerning_features.fea'
 if fea.exists() or kern.exists():
  from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
  addOpenTypeFeaturesFromString(fb.font,'\n'.join(p.read_text() for p in (fea,kern) if p.exists()))
 return fb
# Parallel format compilation only: both formats receive the exact independently
# authored outline list. On Windows, or when GPTFONT_PARALLEL=0, use sequential mode.
import os,traceback
cff_pid=None
if os.environ.get('GPTFONT_CFF_ONLY')=='1':
 base(False).save(OUT/'GPTFont-Regular.otf')
 print('Rebuilt CFF OTF from',len(char_files),'unchanged literal sources, specialization disabled')
 raise SystemExit(0)
if hasattr(os,'fork') and os.environ.get('GPTFONT_PARALLEL','1')!='0':
 cff_pid=os.fork()
 if cff_pid==0:
  try:
   base(False).save(OUT/'GPTFont-Regular.otf')
  except BaseException:
   traceback.print_exc();os._exit(1)
  os._exit(0)
base(True).save(OUT/'GPTFont-Regular.ttf')
if cff_pid is None:base(False).save(OUT/'GPTFont-Regular.otf')
from woff2_lossless_encode import encode
woff_report=encode(OUT/'GPTFont-Regular.ttf',OUT/'GPTFont-Regular.woff2',quality=6)
(ROOT/'woff2-encode-report.json').write_text(json.dumps(woff_report,indent=2))
if cff_pid is not None:
 _,status=os.waitpid(cff_pid,0)
 if status!=0:raise RuntimeError('Parallel CFF build failed')
(ROOT/'字符清单.txt').write_text(''.join(chr(c)for c in sorted(maps)if c not in (32,160,0x3000)))
(ROOT/'coverage.json').write_text(json.dumps([{'unicode':f'U+{c:04X}','char':chr(c),'glyph':n,'source':'original SVG' if c not in(32,160,0x3000) else 'spacing'} for c,n in sorted(maps.items())],ensure_ascii=False,indent=2))
print('Compiled',len(char_files),'independent outlines;',len(maps),'code points',len(order),'glyphs')
