"""Apply Latin spacing + metadata fixes to the built WOFF2 in place.

Equivalent to rebuilding with the updated build.py metrics logic, for
environments without GEOS. Only side bearings / advances and name/OS2
metadata change; glyph outlines are translated horizontally where the
left side bearing changes, never reshaped.
"""
from fontTools.ttLib import TTFont

PATH = 'fonts/GPTFont-Regular.woff2'
f = TTFont(PATH, lazy=False, recalcBBoxes=False)
cmap = f.getBestCmap()
hmtx = f['hmtx']
glyf = f['glyf']

def proportional(cp):
    return (0x21 <= cp <= 0x7e or 0xa1 <= cp <= 0xbf or
            0x2070 <= cp <= 0x209f or 0x1f00 <= cp <= 0x1fff or
            0xc0 <= cp <= 0x2ff or 0x1e00 <= cp <= 0x1eff or
            0x370 <= cp <= 0x52f)

changed = 0
for cp, gname in sorted(cmap.items()):
    if cp == 0x20:
        hmtx[gname] = (280, 0)
        changed += 1
        continue
    if not proportional(cp):
        continue
    gl = glyf[gname]
    if gl.numberOfContours == 0:
        continue
    span = gl.xMax - gl.xMin
    if cp in (0x72, 0x66, 0x74):      # r f t: right-open
        lsb, rsb = 65, 30
    elif cp == 0x6a:                  # j: body on the right
        lsb, rsb = 25, 65
    elif span + 130 < 250:            # narrow: i l punctuation
        lsb = rsb = 50
    else:
        lsb = rsb = 65
    dx = lsb - gl.xMin
    if dx:
        coords, end_pts, flags = gl.getCoordinates(glyf)
        for i, (x, y) in enumerate(coords):
            coords[i] = (x + dx, y)
        gl.coordinates = coords
        gl.recalcBounds(glyf)
    new = (span + lsb + rsb, lsb)
    if hmtx[gname] != new:
        hmtx[gname] = new
        changed += 1

f['OS/2'].achVendID = 'PPX '
nt = f['name']
for nid, val in ((0, 'Copyright 2027 The GPT Font Project Authors (https://github.com/594ppxy/gpt-font)'),
                 (11, 'https://github.com/594ppxy/gpt-font'),
                 (13, 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'),
                 (14, 'https://openfontlicense.org')):
    nt.setName(val, nid, 3, 1, 0x0409)
    nt.setName(val, nid, 1, 0, 0)

f.flavor = 'woff2'
f.save(PATH + '.new')
print('changed metrics:', changed, 'glyphs:', f['maxp'].numGlyphs)
