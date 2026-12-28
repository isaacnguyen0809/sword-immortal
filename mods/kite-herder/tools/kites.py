"""Six paper kites. Each is drawn in a 230 x 150 box around the point its string is tied to; tails stream right, downwind."""
import math, sys
from vec import path, raster

W, H = 230, 150
AT = (82, 72)                 # where the string is tied
SHAPES = ['flute', 'diamond', 'carp', 'butterfly', 'swallow', 'star']


def mix(a, b, k):
    A, B = ([int(h[i:i+2], 16) for i in (1, 3, 5)] for h in (a, b))
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * k) for x, y in zip(A, B))


class Pen:
    def __init__(self, c, turn):
        self.c, self.out, self.turn = c, [], math.radians(turn)
        self.deg = turn

    def at(self, x, y):
        """A point of the turned kite, in box coordinates."""
        s, k = math.sin(self.turn), math.cos(self.turn)
        return AT[0] + x * k - y * s, AT[1] + x * s + y * k

    def fill(self, pts, col, extra=''):
        self.out.append(f'<path d="{path(pts)}" fill="{col}" {extra}/>')

    def shape(self, pts, col, w=1.7, extra=''):
        self.out.append(f'<path d="{path(pts)}" fill="{col}" stroke="{self.c["line"]}" stroke-width="{w}" stroke-linejoin="round" {extra}/>')

    def line(self, pts, w, col=None, extra=''):
        self.out.append(f'<path d="{path(pts, closed=False)}" fill="none" stroke="{col or self.c["line"]}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')

    def dot(self, x, y, r, col, line=0):
        self.out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"' + (f' stroke="{self.c["line"]}" stroke-width="{line}"' if line else '') + '/>')

    def group(self, draw):
        self.out.append(f'<g transform="translate({AT[0]} {AT[1]}) rotate({self.deg})">'); draw(); self.out.append('</g>')

    def ribbon(self, start, length, swing, width, col, waves=1.5, drop=0, phase=0.0, taper=.25, edge=.8):
        """A paper streamer blowing right from a point, twisting as it goes."""
        n = 26; up, down = [], []
        for i in range(n + 1):
            t = i / n
            a = phase + t * waves * 2 * math.pi
            x = start[0] + length * t
            y = start[1] + drop * t + swing * (t ** .8) * (math.sin(a) - math.sin(phase) * (1 - t))
            half = width * (1 - (1 - taper) * t) * (.5 + .5 * abs(math.cos(a * .5 + .5)))
            slope = math.atan2(drop / length + swing * waves * 2 * math.pi / length * math.cos(a), 1)
            up.append((x + math.sin(slope) * half, y - math.cos(slope) * half)); down.append((x - math.sin(slope) * half, y + math.cos(slope) * half))
        self.out.append(f'<path d="{path([(*up[0], "c"), *up[1:-1], (*up[-1], "c"), (*down[-1], "c"), *down[-2:0:-1], (*down[0], "c")])}" fill="{col}" stroke="{self.c["line"]}" stroke-width="{edge}" stroke-linejoin="round"/>')


def flute(p):       # the flute kite of the north: a long leaf wing, a crescent tail, three bamboo flutes singing on top
    c = p.c
    for x, ph in ((-15, .4), (15, 1.6)):
        p.ribbon(p.at(x, 50), 92 - x * .6, 9, 2.6, c['tint'] if x < 0 else c['base'], 1.6, 6, ph)
    def draw():
        p.line([(0, -44), (0, 52)], 2.6)
        p.shape([(-19, 40, 'c'), (-10, 48), (0, 51), (10, 48), (19, 40, 'c'), (13, 56), (0, 63), (-13, 56)], c['base'])
        wing = [(-70, 7, 'c'), (-50, -11), (-24, -21), (0, -24), (24, -21), (50, -11), (70, 7, 'c'), (44, 14), (20, 17), (0, 18), (-20, 17), (-44, 14)]
        p.shape(wing, 'url(#wing)', 2)
        p.fill([(-61, 4.5, 'c'), (-46, -7), (-23, -15.5), (0, -18), (23, -15.5), (46, -7), (61, 4.5, 'c'), (42, 9), (20, 11.6), (0, 12.4), (-20, 11.6), (-42, 9)], c['paper'], 'opacity=".9"')
        for side in (-1, 1):
            p.fill([(side*12, -15.6, 'c'), (side*28, -13), (side*44, -6.4), (side*55, 2.4, 'c'), (side*40, 5.4), (side*24, 8), (side*12, 9.4, 'c'), (side*15.4, -3)], c['base'], 'opacity=".92"')
            p.fill([(side*19, -10, 'c'), (side*30, -8), (side*42, -2, 'c'), (side*30, 2.4), (side*19, 4, 'c'), (side*21, -3)], c['tint'])
        for x in (-36, -18, 18, 36): p.line([(x, -20 + abs(x) * .19), (x * 1.02, 0), (x, 16 - abs(x) * .06)], .8, None, 'opacity=".55"')
        p.dot(0, -3, 10.4, c['deep'], 1.2); p.dot(0, -3, 6.6, c['spark']); p.dot(0, -3, 2.6, c['deep'])
        for w, y, h in ((21, -31, 7), (15, -38.4, 6), (10, -44.6, 5)):
            p.out.append(f'<rect x="{-w}" y="{y - h/2}" width="{2*w}" height="{h}" rx="{h/2}" fill="{c["spark"]}" stroke="{c["line"]}" stroke-width="1.3"/>')
            p.line([(-w + 5, y - h/2 + .6), (-w + 5, y + h/2 - .6)], 1); p.line([(w - 5, y - h/2 + .6), (w - 5, y + h/2 - .6)], 1)
    p.group(draw)


def diamond(p):      # the plain diamond every child makes first, with bows down its tail
    c = p.c; end = p.at(0, 52)
    n = 40; tail = []
    for i in range(n + 1):
        t = i / n; tail.append((end[0] + 108 * t, end[1] + 4 * t + 13 * (t ** .7) * math.sin(t * 9.2 + .3)))
    p.line(tail, 1.3)
    for i in (8, 16, 24, 32, 39):
        x, y = tail[i]; a = math.atan2(tail[min(i + 1, n)][1] - tail[i - 1][1], tail[min(i + 1, n)][0] - tail[i - 1][0]); s = 7.4 - i * .07
        co, si = math.cos(a), math.sin(a)
        q = lambda u, v: (x + u * co - v * si, y + u * si + v * co, 'c')
        for d in (-1, 1): p.shape([q(0, 0), q(-s * .62, d * s), q(s * .62, d * s)], c['spark'] if i % 16 else c['base'], .9)
    def draw():
        T, R, B, L, O = (0, -46, 'c'), (34, -10, 'c'), (0, 54, 'c'), (-34, -10, 'c'), (0, -10, 'c')
        p.fill([T, O, L], 'url(#wing)'); p.fill([T, R, O], c['paper']); p.fill([L, O, B], c['paper']); p.fill([O, R, B], 'url(#wing)')
        p.fill([(0, -34, 'c'), (8, -20), (22, -13.5, 'c'), (0, -13.5, 'c')], c['tint']); p.fill([(0, 34, 'c'), (-7, 10), (-22, -6.5, 'c'), (0, -6.5, 'c')], c['tint'])
        p.shape([T, R, B, L], 'none', 2.2)
        p.line([(0, -45), (0, 53)], 1.3); p.line([(-33, -10), (0, -13), (33, -10)], 1.3)
        for a in range(0, 360, 90):
            p.out.append(f'<g transform="translate(0 -10) rotate({a+45})">'); p.shape([(0, 0, 'c'), (4.6, -6), (0, -13, 'c'), (-4.6, -6)], c['spark'], 1); p.out.append('</g>')
        p.dot(0, -10, 3.4, c['deep'], 1)
    p.group(draw)


def carp(p):        # a carp swimming up the wind
    c = p.c
    a, b = p.at(33, -3), p.at(33, 4)
    p.ribbon(a, 104, 11, 8.5, 'url(#wing)', 1.15, -8, .2, .12, 1.4)
    p.ribbon(b, 90, 10, 7.5, c['tint'], 1.2, 15, 1.1, .12, 1.4)
    def draw():
        p.shape([(-18, 12, 'c'), (-12, 30), (4, 44, 'c'), (9, 30), (8, 13, 'c')], c['tint'], 1.6)
        for k in (-8, -1, 5): p.line([(k * .7 - 3, 14), (k + 1, 26), (k * 1.1 + 2, 36)], .8, None, 'opacity=".6"')
        p.shape([(-22, -14, 'c'), (-10, -33), (12, -37), (30, -22, 'c'), (12, -15)], c['base'], 1.6)
        for k in (-8, 1, 10): p.line([(k - 4, -17), (k + 1, -26), (k + 6, -32)], .8, None, 'opacity=".6"')
        body = [(-58, 1, 'c'), (-48, -11), (-28, -18), (-4, -17), (18, -10), (37, -3), (37, 4), (18, 11), (-4, 17), (-28, 17), (-48, 11)]
        p.shape(body, 'url(#wing)', 2)
        p.out.append(f'<clipPath id="cb"><path d="{path(body)}"/></clipPath><g clip-path="url(#cb)">')
        p.fill([(-60, 6), (-30, 6.5), (0, 6), (40, 2), (40, 22), (-60, 24)], c['paper'], 'opacity=".9"')
        for row, y in enumerate((-13, -6.5, 0, 6.5, 13)):
            for x in range(-26, 34, 9): p.line([(x + (row % 2) * 4.5, y - 4.6), (x + 5.4 + (row % 2) * 4.5, y), (x + (row % 2) * 4.5, y + 4.6)], 1, None, 'opacity=".62"')
        p.fill([(-60, -20), (-36, -20), (-31, 0), (-36, 20), (-60, 20)], c['base'])
        p.line([(-37, -17), (-31, 0), (-37, 17)], 1.6)
        p.out.append('</g>')
        p.shape(body, 'none', 2)
        p.dot(-45, -4, 5, c['paper'], 1.2); p.dot(-46, -4.4, 2.5, c['line'])
        p.line([(-57, 3), (-62, 9), (-60, 15)], 1.3); p.line([(-55, 5), (-56, 12), (-52, 17)], 1.3)
        p.fill([(-40, 5, 'c'), (-33, 3), (-28, 9, 'c'), (-34, 12)], c['spark'])
    p.group(draw)


def butterfly(p):      # a butterfly
    c = p.c
    for x, ph in ((-20, .2), (20, 1.4)): p.ribbon(p.at(x, 38), 84 - x * .5, 9, 2.3, c['spark'] if x < 0 else c['tint'], 1.7, 5, ph)
    def draw():
        for s in (-1, 1):
            p.shape([(0, 3, 'c'), (s*14, 5), (s*31, 12), (s*34, 27), (s*21, 41, 'c'), (s*11, 33), (s*4, 19)], c['tint'], 1.9)
            p.fill([(s*6, 11, 'c'), (s*17, 12), (s*26, 19), (s*20, 31, 'c'), (s*12, 24)], c['spark'])
            p.dot(s*20, 21, 3.4, c['deep'], .8)
            up = [(0, 3, 'c'), (s*9, -20), (s*31, -39), (s*55, -36, 'c'), (s*57, -16), (s*43, 3), (s*19, 9)]
            p.shape(up, 'url(#wing)', 2)
            p.fill([(s*8, -2, 'c'), (s*15, -17), (s*32, -30), (s*47, -28, 'c'), (s*47, -14), (s*36, 0), (s*19, 3)], c['paper'], 'opacity=".92"')
            for a, b in (((s*4, 1), (s*44, -27)), ((s*4, 2), (s*46, -13)), ((s*4, 1), (s*29, -29))): p.line([a, ((a[0]+b[0])/2, (a[1]+b[1])/2 + 1.6), b], .9, None, 'opacity=".55"')
            p.dot(s*36, -18, 7.4, c['base'], 1.2); p.dot(s*36, -18, 3.4, c['spark']); p.dot(s*51, -28, 2, c['spark']); p.dot(s*52.6, -20, 1.6, c['spark'])
            p.line([(s*1, -16), (s*6, -34), (s*16, -47), (s*21, -45)], 1.2)
        p.shape([(0, -20), (4.2, -11), (3.4, 6), (0, 28, 'c'), (-3.4, 6), (-4.2, -11)], c['deep'], 1.2)
        p.dot(0, -17, 4.4, c['deep'], 1)
    p.group(draw)


def swallow(p):        # a swallow, wings swept
    c = p.c
    for x, dr, ph in ((-13, -3, .2), (13, 9, .9)): p.ribbon(p.at(x, 58), 74 - x * .4, 7, 2.1, c['spark'], 1.4, dr, ph)
    def draw():
        for s in (-1, 1): p.shape([(0, 20, 'c'), (s*7, 34), (s*18, 63, 'c'), (s*6, 50), (0, 38, 'c')], 'url(#wing)', 1.8)
        wing = [(0, -22, 'c'), (20, -27), (46, -21), (76, 10, 'c'), (50, 1), (28, 3), (10, 14, 'c'), (0, 16), (-10, 14, 'c'), (-28, 3), (-50, 1), (-76, 10, 'c'), (-46, -21), (-20, -27)]
        p.shape(wing, 'url(#wing)', 2)
        for s in (-1, 1):
            p.fill([(s*13, -19, 'c'), (s*30, -20), (s*48, -13), (s*63, 1, 'c'), (s*46, -6), (s*28, -5), (s*14, 1, 'c')], c['paper'], 'opacity=".9"')
            for a, b in ((22, 27), (33, 38), (44, 50)): p.line([(s*a, -19 + (a-22)*.13), (s*b, -5 + (a-22)*.1)], .9, None, 'opacity=".6"')
            p.dot(s*22, -11.6, 3.4, c['spark'], .8)
        p.shape([(0, -40, 'c'), (7, -30), (9, -12), (7, 10), (0, 32, 'c'), (-7, 10), (-9, -12), (-7, -30)], c['deep'], 1.5)
        p.fill([(0, -20, 'c'), (5, -8), (4, 8), (0, 22, 'c'), (-4, 8), (-5, -8)], c['paper'])
        for y in (-4, 3, 10): p.line([(-3.4, y), (0, y + 2.4), (3.4, y)], 1, c['base'])
        for s in (-1, 1): p.dot(s*3.4, -28, 1.7, c['paper'])
    p.group(draw)


def star(p):      # the mid-autumn star lantern, flown as a kite
    c = p.c
    for x, col, ph in ((-15, c['spark'], .3), (0, c['base'], 1.2), (15, c['tint'], 2.1)): p.ribbon(p.at(x, 40), 80 - x * .5, 9, 2.4, col, 1.6, 7 + x * .2, ph)
    def draw():
        p.out.append(f'<circle r="42" fill="{c["paper"]}" opacity=".34"/><circle r="42" fill="none" stroke="{c["line"]}" stroke-width="6.2"/><circle r="42" fill="none" stroke="{c["spark"]}" stroke-width="3.6"/>')
        for i in range(20):
            a = math.radians(i * 18); p.line([(42 * math.cos(a), 42 * math.sin(a)), (47.4 * math.cos(a), 47.4 * math.sin(a))], 1.5, c['base'])
        out = [(42 * math.sin(math.radians(72 * i)), -42 * math.cos(math.radians(72 * i))) for i in range(5)]
        inn = [(17 * math.sin(math.radians(72 * i + 36)), -17 * math.cos(math.radians(72 * i + 36))) for i in range(5)]
        for i in range(5):
            o, l, r = out[i], inn[i - 1], inn[i]
            p.fill([(0, 0, 'c'), (*l, 'c'), (*o, 'c')], c['tint']); p.fill([(0, 0, 'c'), (*o, 'c'), (*r, 'c')], 'url(#wing)')
        p.shape([q for i in range(5) for q in ((*out[i], 'c'), (*inn[i], 'c'))], 'none', 2)
        for i in range(5): p.line([(0, 0), out[i]], 1); p.line([(0, 0), inn[i]], .8, None, 'opacity=".6"')
        p.dot(0, 0, 6, c['spark'], 1.2); p.dot(0, 0, 2.4, c['deep'])
    p.group(draw)


TURN = dict(flute=-20, diamond=-26, carp=-13, butterfly=-17, swallow=-24, star=-12)


def kite(shape, c):
    p = Pen(c, TURN[shape]); globals()[shape](p)
    defs = f'<linearGradient id="wing" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["tint"]}"/><stop offset=".45" stop-color="{c["base"]}"/><stop offset="1" stop-color="{c["deep"]}"/></linearGradient>'
    return ''.join(p.out), defs


# eight pigments: base, spark (its partner); tint and deep follow
PIGMENTS = [('vermilion', '#C9432E', '#F0B541'), ('indigo', '#3A56A6', '#EFA15A'), ('ochre', '#DD9A26', '#C9432E'), ('verdigris', '#27877C', '#F0B541'),
            ('violet', '#7650B8', '#F3A6A0'), ('peach', '#D65D86', '#F6CF72'), ('azure', '#3E93C2', '#F08A5B'), ('leaf', '#6E9A3C', '#E8604A')]


def silk(base, spark):
    return dict(base=base, spark=spark, tint=mix(base, '#FFF1E0', .42), deep=mix(base, '#2A1F4A', .42), paper='#FFF6E8', line='#3A2F52')


def gild(img, gold=(.886, .714, .373), w=2):
    """A gold contour round a sprite, so it reads on black."""
    from scipy.ndimage import gaussian_filter, maximum_filter
    import numpy as np
    a = img[..., 3]; ring = np.clip(gaussian_filter(maximum_filter(a, 2 * w - 1), .45), 0, 1) * .92; out = np.empty_like(img)
    al = a + ring * (1 - a); out[..., 3] = al
    for i in range(3): out[..., i] = np.where(al > 0, (img[..., i] * a + gold[i] * ring * (1 - a)) / np.maximum(al, 1e-6), 0)
    return out


def lacquer(base, spark):
    return dict(base=mix(base, '#1A0E08', .16), spark='#E9BD62', tint=mix(base, '#E9BD62', .38), deep=mix(base, '#0D0907', .58), paper='#E9DFC8', line='#120C09')


if __name__ == '__main__':
    import numpy as np
    from PIL import Image
    from concurrent.futures import ThreadPoolExecutor
    def on(img, bg):
        bg = np.array(bg) / 255; al = img[..., 3:]; return img[..., :3] * al + bg * (1 - al)
    jobs = [(s, make, PIGMENTS[i][1:], bg) for make, bg in ((silk, (240, 222, 224)), (lacquer, (24, 18, 18))) for i, s in enumerate(SHAPES)]
    def one(j):
        body, defs = kite(j[0], j[1](*j[2])); return on(raster(body, W, H, 3, defs), j[3])
    with ThreadPoolExecutor(6) as ex: tiles = list(ex.map(one, jobs))
    rows = [np.concatenate(tiles[i:i+3], 1) for i in range(0, 12, 3)]
    Image.fromarray((np.concatenate(rows, 0) * 255).astype('uint8')).resize((1725, 1500)).save(sys.argv[1])
