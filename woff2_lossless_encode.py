"""Encode a TTF losslessly as WOFF2; quality affects compressed bytes only.
Use standard fontTools transform and Brotli encoder with moderate lossless
compression for large font builds. Atomic replace after real cmap validation.
"""
from pathlib import Path
import sys,hashlib,json,brotli
from fontTools.ttLib import TTFont
from fontTools.ttLib import woff2
def encode(ttf,output,quality=6):
 ttf,output=Path(ttf),Path(output)
 temp=output.with_suffix(output.suffix+'.tmp')
 src=TTFont(ttf)
 cm=src.getBestCmap();r=src['head'].fontRevision
 original=woff2.brotli.compress
 def compress(data,*args,**kwargs):
  kwargs.setdefault('quality',quality)
  return original(data,*args,**kwargs)
 try:
  woff2.brotli.compress=compress
  src.flavor='woff2';src.save(temp)
 finally:woff2.brotli.compress=original
 q=TTFont(temp);assert q.getBestCmap()==cm and q['head'].fontRevision==r
 assert q.getGlyphOrder()==src.getGlyphOrder()
 temp.replace(output)
 return {'input_sha256':hashlib.sha256(ttf.read_bytes()).hexdigest(),'woff2_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'size_bytes':output.stat().st_size,'cmap':len(cm),'quality':quality,'scope':'Lossless encoding; all glyph validation and sampled contour equality required separately.'}
if __name__=='__main__':print(json.dumps(encode(sys.argv[1],sys.argv[2]),ensure_ascii=False))
