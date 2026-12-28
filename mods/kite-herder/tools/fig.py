"""The herder: a boy in a nón lá on a water buffalo, one arm up, holding every string. 260 x 210 units, facing right."""
import math, sys
from vec import path, raster

W, H = 260, 210
BACK = -13                # the boy's place on the back
HAND = (134 + BACK, 40)   # where the strings leave
GROUND = 193


TAIL = (-40, 92, 88, 92)  # the box its tail stays in, wherever it swings


def tail(c, swing=0.):
    """The buffalo's tail: 0 as it hangs in the picture, 1 flicked back, below 0 against its legs. It bends more toward the tip."""
    def turn(p, by, at): a = math.radians(30) * swing * by; x, y = p[0] - at[0], p[1] - at[1]; return (at[0] + x * math.cos(a) - y * math.sin(a), at[1] + x * math.sin(a) + y * math.cos(a), *p[2:])
    root = (40, 101); line = [root] + [turn(p, by, root) for p, by in (((28, 108), .30), ((20, 124), .60), ((19, 141), .88), ((13, 153), 1.1))]; end = line[-1]; dx, dy = end[0] - 13, end[1] - 153
    tuft = [turn((x + dx, y + dy, *q), 1.5, end) for x, y, *q in ((17, 146), (10, 154), (5, 168), (6, 175, 'c'), (13, 169), (19, 160), (21, 149))]
    return f'<path d="{path(line, closed=False)}" fill="none" stroke="{c["ink"]}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/><path d="{path(tuft)}" fill="{c["ink"]}"/>'


def herder(c):
    """All but the tail. c: ink (body), far (far legs, horn), rim (light edge), skin, shirt, trousers, hat, hat2 (shade), line."""
    s = []
    P = lambda pts, fill, extra='': s.append(f'<path d="{path(pts)}" fill="{fill}" {extra}/>')
    L = lambda pts, w, col, extra='': s.append(f'<path d="{path(pts, closed=False)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')
    # far side: horn, legs in mid step
    P([(200, 82), (188, 70), (176, 58), (171, 44), (175, 29, 'c'), (180, 43), (189, 56), (201, 66), (208, 78)], c['far'])
    P([(66, 120), (64, 138), (72, 152), (76, 166), (71, 180), (69, 193, 'c'), (81, 193, 'c'), (83, 181), (87, 166), (88, 150), (94, 134), (92, 118)], c['far'])
    P([(168, 130), (174, 146), (184, 156), (188, 166), (184, 178), (183, 185, 'c'), (194, 187, 'c'), (197, 176), (199, 162), (194, 150), (187, 138), (184, 124)], c['far'])
    # body, neck, head in one line
    P([(150, 87), (170, 82), (190, 76), (204, 81), (217, 97), (229, 113), (231, 122), (222, 128.5), (208, 123), (194, 118),
       (184, 129), (174, 146), (150, 156), (116, 160), (84, 155), (58, 148), (39, 134), (33, 114), (40, 97), (58, 89), (82, 91), (110, 94.5)], c['ink'])
    # near legs
    P([(38, 112), (34, 130), (40, 146), (37, 160), (42, 175), (40, 187), (39, 193, 'c'), (54, 193, 'c'), (54, 184), (53, 170), (58, 157), (70, 146), (77, 130), (74, 112)], c['ink'])
    P([(146, 130), (147, 150), (152, 165), (151, 180), (149, 193, 'c'), (163, 193, 'c'), (164, 181), (164, 166), (170, 150), (176, 132)], c['ink'])
    # near horn: back, then up; ear under it
    P([(200, 86), (184, 83.5), (165, 78), (149, 66), (141, 49), (144, 31, 'c'), (150, 47), (161, 60), (178, 67.5), (196, 71), (205, 79)], c['ink'])
    P([(189, 86), (178, 86), (167, 91), (163, 97, 'c'), (175, 99), (186, 96)], c['ink'])
    # light on the back, the face, the horn
    L([(47, 94.5), (62, 90.8), (84, 91.6)], 1.5, c['rim'], 'opacity=".9"')
    L([(120, 94.3), (134, 92.2), (151, 87.6)], 1.5, c['rim'], 'opacity=".9"')
    L([(206, 86.5), (216, 100), (226, 113), (229.5, 119.5)], 1.6, c['rim'], 'opacity=".95"')
    L([(145.2, 36), (150.8, 48.4), (161.6, 61.2), (178, 68.8), (194, 72.2)], 1.3, c['rim'], 'opacity=".9"')
    L([(36.6, 107), (36.8, 122), (44, 136)], 1.1, c['rim'], 'opacity=".5"')
    s.append(f'<ellipse cx="204" cy="95" rx="1.7" ry="2" fill="{c["rim"]}"/>')
    # rope from the nose
    L([(224, 121), (205, 133), (180, 121), (146, 101), (110, 80)], .9, c['line'], 'opacity=".8"')
    s.append(f'<g transform="translate({BACK} 1)">')
    # boy: leg, spool arm, shirt, raised arm
    P([(86, 82), (102, 81), (120, 89), (125, 96), (121, 108), (118, 112), (110, 110), (111, 103), (101, 100), (87, 97)], c['trousers'])
    P([(111, 109), (119, 110), (117, 120), (117, 126), (127, 129), (129, 133), (120, 134), (110, 131), (110, 120)], c['skin'])
    P([(85, 95), (81, 80), (81, 65), (86, 56), (95, 53), (103, 56), (106, 65), (105, 80), (108, 94), (97, 98)], c['shirt'])
    P([(93, 62), (100, 72), (109, 79), (120, 75), (123, 78), (111, 86), (100, 82), (90, 73)], c['shirt2'])
    P([(119, 73), (125, 72), (127, 76), (122, 80), (118, 78)], c['skin'])
    s.append(f'<g transform="rotate(-24 126 73)"><rect x="121" y="68.5" width="10" height="9" rx="1.6" fill="{c["hat"]}"/><rect x="119.6" y="66.8" width="12.8" height="2.6" rx="1.2" fill="{c["line"]}"/><rect x="119.6" y="76.6" width="12.8" height="2.6" rx="1.2" fill="{c["line"]}"/></g>')
    P([(95, 55), (105, 57), (116, 54), (124, 47), (129, 51), (119, 62), (107, 66), (97, 66)], c['shirt'])
    P([(123, 47), (129, 40), (133, 37), (136, 40), (133, 45), (128, 52)], c['skin'])
    # head looking up, then the hat tipped back
    P([(91, 50), (90, 43), (95, 37), (104, 36), (110, 41), (111, 46), (108, 52), (101, 55), (95, 55)], c['skin'])
    P([(89, 50), (87, 42), (92, 36), (99, 38), (96, 45), (95, 53)], c['line'])
    s.append(f'<path d="M71.5 49.5 Q95 45.5 119.5 32.5 Q121 31 119 30.2 Q103 25 88.6 16.4 Q86.8 15.4 86 17.2 Q80.4 33 70.4 46.8 Q69.4 49.4 71.5 49.5Z" fill="{c["hat"]}"/>')
    s.append(f'<path d="M71.5 49.5 Q95 45.5 119.5 32.5 Q98 38.4 71 46.8 Q69.4 49.2 71.5 49.5Z" fill="{c["hat2"]}"/>')
    s.append(f'<path d="M71.2 48 Q79.6 33.8 86.6 16.6 Q83 36 84.6 46.6 Q77 48.6 71.2 48Z" fill="{c["hat2"]}" opacity=".55"/>')
    for a, b, d in ((76.5, 40.6, 112), (80.6, 32.6, 104.6), (84, 24.6, 96.4)):
        s.append(f'<path d="M{a} {b} Q{(a+d)/2} {b-3.6} {d} {b-(d-a)*.29:.1f}" fill="none" stroke="{c["hat2"]}" stroke-width=".7" opacity=".8"/>')
    L([(92, 47), (97, 57), (106, 53), (110, 38)], .8, c['line'], 'opacity=".55"')
    s.append('</g>')
    return ''.join(s)


INK = dict(ink='#352E54', far='#4B4470', rim='#F9D9B0', skin='#7A4A3C', shirt='#A5402F', shirt2='#8B3327', trousers='#2A2546', hat='#F0D49A', hat2='#C99B5C', line='#241F3D')
LACQUER = dict(ink='#0A0808', far='#17100D', rim='#E2B65C', skin='#3A1E14', shirt='#A33524', shirt2='#7E2619', trousers='#0F0B0A', hat='#E8C169', hat2='#A8752E', line='#0A0808')

if __name__ == '__main__':
    import numpy as np
    from PIL import Image
    a = raster(tail(INK) + herder(INK), W, H, 5); b = raster(tail(LACQUER) + herder(LACQUER), W, H, 5)
    def on(img, bg):
        bg = np.array(bg) / 255; al = img[..., 3:]; return img[..., :3] * al + bg * (1 - al)
    out = np.concatenate([on(a, (250, 226, 204)), on(b, (226, 216, 198))], 1)
    Image.fromarray((out * 255).astype('uint8')).resize((1300 * 14 // 10, 1050 * 7 // 10)).save(sys.argv[1])
