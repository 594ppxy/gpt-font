"""Verify each shipped active SVG against the literal manually authored source manifest."""
import json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
r=Path(__file__).parent
manifest=json.loads((r/'provenance.json').read_text())
source={}
for p in (r/'batch-source').glob('*.tsv'):
 for line in p.read_text().splitlines():
  c,d=line.split('\t',1)
  assert len(c)==1
  source.setdefault((ord(c),d),set()).add(p.name)
actual={int(p.stem[1:],16):p for p in (r/'glyphs').glob('U*.svg')}
assert len(actual)==len(manifest)
for item in manifest:
 cp=int(item['unicode'][2:],16);p=actual[cp]
 assert hashlib.sha256(p.read_bytes()).hexdigest()==item['svg_sha256'],p
 d=next(x.attrib['d']for x in ET.parse(p).iter()if x.tag.endswith('path'))
 declared=set(item['literal_hand_authored_source'])
 if 'GPT-Font-v0.0.2.zip untouched original' in declared:
  assert (r/'original-112'/p.name).read_bytes()==p.read_bytes(),p
 else:
  assert declared==source[(cp,d)],p
print('All',len(actual),'active original SVGs verified against literal source.')
