"""Two static cuts, because this Herdr draws every weight of its bundled variable fonts alike: a semibold Geist for titles, a display italic for headlines."""
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
OUT = sys.argv[1]
for src, family, axes in (('geist.ttf', 'Kite Herder Title', {'wght': 600}), ('newsreader-i.ttf', 'Kite Herder Display', {'wght': 500, 'opsz': 30})):
    f = instantiateVariableFont(TTFont('fonts-src/' + src), axes); ps = family.replace(' ', '') + '-Regular'; n = f['name']
    for i in (16, 17, 21, 22, 25): n.removeNames(nameID=i)
    for i, v in ((1, family), (2, 'Regular'), (3, ps), (4, family), (6, ps)): n.setName(v, i, 3, 1, 0x409); n.setName(v, i, 1, 0, 0)
    f['OS/2'].usWeightClass = 400; f['OS/2'].fsSelection = (f['OS/2'].fsSelection & ~0b100001) | 0b1000000; f['head'].macStyle = 0
    if 'STAT' in f: del f['STAT']
    f.save(f'{OUT}/{ps}.ttf'); print(ps, len(f.getGlyphOrder()), all(ord(c) in f.getBestCmap() for c in 'Sửa lỗi hàng đợi xử lý ẰỆỘƯ 0123456789'))
