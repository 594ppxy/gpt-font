"""Report actual compiled Unicode block coverage; never create font glyphs."""
from pathlib import Path
from fontTools.ttLib import TTFont
import json
r=Path(__file__).parent;m=set(TTFont(r/'fonts/GPTFont-Regular.ttf').getBestCmap())
blocks=[('Basic Latin',0,0x7f),('Latin-1 Supplement',0x80,0xff),('Latin Extended-A',0x100,0x17f),('Latin Extended-B',0x180,0x24f),('IPA Extensions',0x250,0x2af),('Spacing Modifier Letters',0x2b0,0x2ff),('Latin Extended Additional',0x1e00,0x1eff),('Greek and Coptic',0x370,0x3ff),('Greek Extended',0x1f00,0x1fff),('Cyrillic',0x400,0x4ff),('General Punctuation',0x2000,0x206f),('Mathematical Operators',0x2200,0x22ff),('Box Drawing',0x2500,0x257f),('CJK Symbols and Punctuation',0x3000,0x303f),('Hiragana',0x3040,0x309f),('Katakana',0x30a0,0x30ff),('Bopomofo',0x3100,0x312f),('Hangul Compatibility Jamo',0x3130,0x318f),('CJK Unified Ideographs Extension A',0x3400,0x4dbf),('CJK Unified Ideographs',0x4e00,0x9fff),('Hangul Syllables',0xac00,0xd7a3),('Vertical Forms',0xfe10,0xfe1f),('CJK Compatibility Forms',0xfe30,0xfe4f),('Small Form Variants',0xfe50,0xfe6f),('Halfwidth and Fullwidth Forms',0xff00,0xffef),('Miscellaneous Symbols and Pictographs',0x1f300,0x1f5ff),('Emoticons',0x1f600,0x1f64f),('Transport and Map Symbols',0x1f680,0x1f6ff),('Supplemental Symbols and Pictographs',0x1f900,0x1f9ff),('Symbols and Pictographs Extended-A',0x1fa70,0x1faff),('CJK Unified Ideographs Extension B',0x20000,0x2a6df)]
report={}
for name,a,b in blocks:
 n=sum(a<=c<=b for c in m)
 report[name]={'mapped':n,'block_codepoint_span':b-a+1,'range':f'U+{a:04X}–U+{b:04X}'}
report['scope']='Compiled cmap count within block boundaries; block span includes reserved or control slots where applicable. Not a claim of full language or emoji sequence support.'
(r/'coverage-blocks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('Compiled block coverage:',{k:v['mapped']for k,v in report.items()if isinstance(v,dict)and v['mapped']})
