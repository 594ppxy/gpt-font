"""Flag potential shape issues for human/model review ONLY.
A local system font is used as a visual reference for QA, never as a glyph source.
No reference path, image or outline is copied into the project or output font.
Approximate distance metrics are not proof of character correctness.
"""
from PIL import Image,ImageFont
from pathlib import Path
from fontTools.ttLib import TTFont
import numpy as np
from scipy.ndimage import distance_transform_edt
import json
r=Path(__file__).parent; p=r/'fonts/GPTFont-Regular.ttf';cm=TTFont(p).getBestCmap()
ref_path='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';orig=ImageFont.truetype(str(p),72);ref=ImageFont.truetype(ref_path,72,index=2);ref_cm=TTFont(ref_path,fontNumber=2).getBestCmap()
def mask(font,c):
 m=font.getmask(c); im=Image.frombytes('L',m.size,bytes(m))
 box=im.getbbox()
 if not box:return None
 im=im.crop(box).resize((48,48),Image.Resampling.LANCZOS)
 return np.asarray(im)>64
flag=[];unavailable=[]
for cp in cm:
 if not(0x3400<=cp<=0x9fff or 0x20000<=cp<=0x323af):continue
 if cp not in ref_cm:unavailable.append(cp);continue
 a,b=mask(orig,chr(cp)),mask(ref,chr(cp))
 if a is None or b is None:continue
 da=distance_transform_edt(~a);db=distance_transform_edt(~b)
 # robust directional distance means, normalized shape mismatch; font style variation causes false positives.
 m1=float(db[a].mean());m2=float(da[b].mean());score=m1+m2
 flag.append({'char':chr(cp),'unicode':f'U+{cp:04X}','score':round(score,3),'from_original':round(m1,3),'from_reference':round(m2,3)})
flag.sort(key=lambda x:x['score'],reverse=True)
report={'scope':'Visual QA heuristic only; local Noto Sans CJK SC comparator was used for semantics screening, no glyph source copying. High scores can be normal handwritten variations; do not auto-modify or auto-delete.','checked_hanzi':len(flag),'comparator_missing_codepoints':len(unavailable),'review_priority':flag[:1000], 'risk_score_quantiles':{str(q):round(float(np.percentile([x['score'] for x in flag],q)),3) for q in [0,25,50,75,90,95,99,100]}}
(r/'visual-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('checked',len(flag),'highest flags',' '.join(x['char'] for x in flag[:25]))
