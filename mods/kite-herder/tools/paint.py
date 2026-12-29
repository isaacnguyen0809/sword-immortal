"""The panorama behind the kites, on silk: one land in the light of four hours. lacquer.py has the same land for the dark look.
Units are layout px (y down); the picture is drawn at S physical px per unit and melts into the window color at its foot."""
import os
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from vec import raster
import fig

S = 2.2
W, H = 2400, 132
AT = W if os.environ.get('LAND') == 'on' else 0   # where this sheet begins: the second one carries the land on, for windows wider than the first
PW, PH = int(W * S), int(round(H * S))
Y, X = np.mgrid[0:PH, 0:PW].astype(np.float32); X = AT + (X + .5) / S; Y = (Y + .5) / S
SUN = (246, 66, 51)                       # x, y, radius: where the light comes from; the sun and the moon pass here (discs.py)
FIG = .365                                # the herder's scale
FOOT = (SUN[0] - 132 * FIG, 109.5)        # the herder's left edge, and the ground under the buffalo
HAND = (FOOT[0] + fig.HAND[0] * FIG, FOOT[1] + (fig.HAND[1] - fig.GROUND) * FIG)


def rgb(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32) / 255
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, k):
    """Blend colours by k: a number, or a weight per pixel (an axis fewer than the colours)."""
    return a + (b - a) * (k[..., None] if isinstance(k, np.ndarray) and k.ndim else k)


def noise(seed, sx, sy, beta=1.8, shape=None):
    """Smooth random field, mean 0 and spread 1; features about sx by sy units. Its right edge goes on at its left one."""
    h, w = shape or (PH, PW)
    r = np.random.default_rng(seed)
    f = np.fft.rfft2(r.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None] * S * sy; fx = np.fft.rfftfreq(w)[None] * S * sx
    k = np.sqrt(fx * fx + fy * fy); a = 1 / (1 + k ** 2) ** (beta / 2); a[0, 0] = 0
    n = np.fft.irfft2(f * a, (h, w)).astype(np.float32)
    return (n - n.mean()) / n.std()


def ramp(stops, y):
    ys = [s[0] for s in stops]; cs = np.stack([rgb(s[1]) for s in stops])
    return np.stack([np.interp(y, ys, cs[:, i]) for i in range(3)], -1).astype(np.float32)


def carry(a):
    """A sheet that carries the land on begins with what the first one ended with (along the last axis), and ends like it, so that another can follow."""
    return a + (a[..., -1:] - a[..., :1]) * np.exp(-(XS - AT) / 12) if AT else a


def wave(x, n):
    """How far along x is in waves of length n; on the second sheet a whole number of them, for the same reason."""
    return x / n if not AT else AT / n + (x - AT) / W * 2 * np.pi * round(W / n / 2 / np.pi)


def peaks(r, clusters, x, since=0):
    """Steep towers with round heads, in clusters (centre, spread, count, height)."""
    h = np.zeros_like(x)
    for cx, spread, count, top in clusters:
        for _ in range(count):
            u = r.normal(0, .42); c = cx + u * spread
            hh = top * np.exp(-u * u * 1.5) * r.uniform(.55, 1.0); w = hh * r.uniform(.30, .62) + 3.5
            d = np.abs(x - c) / w * np.where(x < c, 1, r.uniform(.8, 1.25))
            one = hh * np.clip(1 - np.clip(d, 0, 1) ** r.uniform(2.2, 4.2), 0, 1) ** r.uniform(.55, .95)
            if cx >= since: h = np.maximum(h, one)
        skirt = top * .22 * np.exp(-((x - cx) / (spread * 1.25)) ** 2)
        if cx >= since: h = np.maximum(h, skirt)
    return h


def towers(seed, clusters, further):
    """The heights of a range of karst. `further` are its clusters on the second sheet, counted from where that begins."""
    r = np.random.default_rng(seed); h = peaks(r, clusters, XS)
    n = gaussian_filter1d(r.standard_normal(PW), 1.6 * S) * 2.6 + gaussian_filter1d(r.standard_normal(PW), 5 * S) * 7
    if AT:                                 # what the first sheet cut off, towers of its own, and at the end those that lead over again
        h = np.maximum(h, peaks(np.random.default_rng(seed + 1000), further, XS - AT) * step(0, 80, XS - AT)); h = np.maximum(h, peaks(np.random.default_rng(seed), clusters, XS - AT, since=W - 500))
    return h + carry(n) * np.clip(h / 12, .12, 1)


XS = AT + (np.arange(PW) + .5) / S
RANGES = [  # base line, seed, clusters, and further ones on the second sheet
    (99, 11, [(60, 90, 9, 30), (430, 90, 9, 34), (700, 120, 12, 42), (1040, 130, 12, 34), (1390, 120, 12, 46), (1720, 140, 13, 38), (2080, 150, 13, 46), (2350, 90, 9, 34)],
     [(300, 110, 11, 40), (640, 130, 12, 34), (960, 120, 12, 46), (1310, 140, 13, 36), (1640, 130, 12, 42)]),
    (106, 23, [(560, 60, 9, 52), (900, 70, 8, 40), (1210, 80, 11, 56), (1560, 70, 9, 46), (1900, 100, 12, 56), (2230, 80, 9, 50)],
     [(130, 80, 9, 44), (470, 70, 10, 54), (820, 80, 9, 42), (1150, 90, 11, 56), (1520, 70, 9, 44)]),
    (114, 37, [(470, 50, 6, 34), (780, 50, 7, 48), (1110, 55, 6, 32), (1460, 60, 8, 50), (1790, 60, 7, 38), (2120, 70, 9, 52)],
     [(240, 60, 8, 46), (590, 55, 6, 34), (930, 60, 8, 50), (1270, 55, 6, 36), (1600, 60, 8, 48)]),
    (122, 53, [(400, 40, 4, 18), (640, 55, 6, 30), (990, 55, 7, 36), (1320, 55, 6, 26), (1650, 55, 7, 36), (1980, 60, 6, 30), (2300, 60, 7, 38)],
     [(190, 55, 6, 26), (520, 55, 7, 36), (860, 55, 6, 30), (1190, 60, 7, 38), (1540, 55, 6, 28)]),
]


def hill(x):
    y = np.interp(x, [0, 60, 130, 190, 250, 310, 360, 410, 470, 2400], [93, 95.5, 101, 106.5, 109, 111, 115, 122, 134, 150])
    return gaussian_filter1d(y, 16 * S)


def grass(img, ridge, col, seed, lo, hi, n, reach=(3, 8), alpha=.9):
    """Blades along the crest, bent by the wind to the right."""
    r = np.random.default_rng(seed); out = []
    for _ in range(n):
        x = r.uniform(lo, hi); y = np.interp(x, XS, ridge) + 1.2; h = r.uniform(*reach); b = r.uniform(.25, .9) * h
        out.append(f'<path d="M{x-.55:.2f} {y:.2f}Q{x+b*.2:.2f} {y-h*.7:.2f} {x+b:.2f} {y-h:.2f}Q{x+b*.35+.3:.2f} {y-h*.5:.2f} {x+.55:.2f} {y:.2f}Z" fill="{col}" opacity="{r.uniform(.55, 1)*alpha:.2f}"/>')
    return over(img, raster(''.join(out), 520, H, S), 0, 0)


def over(img, layer, px, py, alpha=1.0):
    h, w = layer.shape[:2]; h = min(h, PH - py); w = min(w, PW - px)
    a = layer[:h, :w, 3:] * alpha; img[py:py+h, px:px+w] = img[py:py+h, px:px+w] * (1 - a) + layer[:h, :w, :3] * a
    return img


CHROME = '#E9E7EF'
# One land in four lights. sky: y and color. cols: the four ranges, far to near (two washes, density, how soon it thins out).
HOURS = {
    'dawn': dict(sky=[(0, '#AFACDC'), (26, '#C3B8E0'), (52, '#DEC8DF'), (76, '#F3D5D2'), (96, '#F9E0CF'), (114, '#F3E7E6'), (132, CHROME)],
                 glow=('#FFD3A6', .62), cool=('#A9B4E2', .38), cloud=('#FFF3EA', .72), under=('#E7A9BE', .30),
                 cols=[('#A79CD6', '#B8A6D0', .52, 26), ('#857BC2', '#9A8AC4', .66, 25), ('#645BA6', '#7C74B8', .72, 22), ('#4C447F', '#5F6CA6', .72, 17)],
                 lit=('#FBC7AC', .62), mist='#F6E9EA', ground=[(90, '#5B5490'), (112, '#6F68A6'), (132, '#B4AED0')], rim=('#F2B48E', .55), grass=('#4A4380', '#F4C08F', '#544C8C'), ink={}),
    # azurite and malachite, as in the old blue-green landscapes
    'day': dict(sky=[(0, '#86BBDB'), (26, '#A2CDE2'), (52, '#C3DFE6'), (76, '#DFECE4'), (96, '#F3F2E2'), (114, '#F0F0EC'), (132, CHROME)],
                glow=('#FFF3CC', .58), cool=('#74ABD8', .36), cloud=('#FFFFFF', .88), under=('#A9C6DE', .34),
                cols=[('#93BFD2', '#A2C8D0', .54, 26), ('#69A6B8', '#7FB3BA', .66, 25), ('#3F8F92', '#5DA19E', .74, 22), ('#2F7480', '#3F8781', .76, 17)],
                lit=('#FFF1C4', .66), mist='#F5F7F1', ground=[(90, '#3F8273'), (112, '#64A08B'), (132, '#B3CCC4')], rim=('#F4E6A2', .60), grass=('#2C6A5E', '#EBDD8C', '#387767'), ink=dict(rim='#FFF0C2', hat='#D79E58', hat2='#A06A36')),
    'dusk': dict(sky=[(0, '#6660AE'), (26, '#9C70B8'), (52, '#DC7F9F'), (76, '#F79A7C'), (96, '#FDBD84'), (114, '#F6DACF'), (132, CHROME)],
                 glow=('#FF9450', .60), cool=('#565BB0', .46), cloud=('#FFD2A4', .74), under=('#BF4F80', .44),
                 cols=[('#9A74BE', '#AC7CB4', .56, 26), ('#7452A6', '#8A62A6', .70, 25), ('#533B8A', '#694892', .78, 22), ('#3C2C68', '#4F3A7A', .80, 17)],
                 lit=('#FFAE80', .70), mist='#FAD6C8', ground=[(90, '#453472'), (112, '#604A8A'), (132, '#B7A3CA')], rim=('#FF9660', .62), grass=('#372A62', '#FFAA70', '#42336E'), ink=dict(ink='#2B2348', far='#43376A', rim='#FFC08E')),
    'night': dict(sky=[(0, '#2F356D'), (26, '#404786'), (52, '#5B61A0'), (76, '#8184B8'), (96, '#A9AACF'), (114, '#D0CDE2'), (132, CHROME)],
                  glow=('#C6CCEE', .42), cool=('#272D60', .34), cloud=('#A6ACD8', .46), under=('#343A7A', .36),
                  cols=[('#646AAA', '#6E73B0', .54, 26), ('#4A5098', '#565C9E', .66, 25), ('#363C80', '#424888', .76, 22), ('#272C64', '#333974', .80, 17)],
                  lit=('#DDE1F6', .58), mist='#B9BCDC', ground=[(90, '#272B5E'), (112, '#3E437E'), (132, '#9E9EC4')], rim=('#C8CDEE', .50), grass=('#20244E', '#A9AFDC', '#292E60'), ink=dict(ink='#1D1A3A', far='#322F58', rim='#DFE2F4', skin='#5A3A3A', shirt='#8A3A38', shirt2='#6E2C2E', trousers='#17142E', hat='#D8CDB4', hat2='#9C8E86', line='#141128')),
}


def before(hour):
    """Everything behind the sun or the moon: the wash of the sky, its clouds, at night its stars."""
    c = HOURS[hour]; sky = ramp(c['sky'], Y)
    # light pools around the sun and cools to the right
    d = np.hypot((X - SUN[0]) / 2.6, Y - SUN[1])
    img = mix(sky, rgb(c['glow'][0]), np.exp(-(d / 78) ** 2) * c['glow'][1])
    img = mix(img, rgb(c['cool'][0]), step(700, 2300, X) * c['cool'][1] * (1 - step(30, 118, Y)))
    if hour == 'night': img = stars(img)
    # broken high cloud, one color underneath and another on top
    n = noise(5, 150, 13, 2.3) + .35 * noise(6, 40, 7, 2.0)
    k = step(.25, 1.9, n) * step(-6, 26, Y) * (1 - step(66, 100, Y))
    img = mix(img, rgb(c['cloud'][0]), k * c['cloud'][1])
    return mix(img, rgb(c['under'][0]), step(.4, 1.8, np.roll(n, -int(5 * S), 0)) * (1 - k) * c['under'][1] * (1 - step(66, 100, Y)))


def stars(img):
    """Shell white, flicked off a brush: many small ones along the River of Silver, a few that shine."""
    r = np.random.default_rng(77); lay = np.zeros((PH, PW), np.float32); river = lambda x: 40 + 22 * np.sin(wave(x, 420) + .6)
    for i in range(1500):
        x = AT + r.uniform(0, W); y = river(x) + r.normal(0, 13) if i % 5 < 3 else r.uniform(0, 88); q = r.uniform(.22, .5) if i > 90 else r.uniform(.55, 1.0); v = r.uniform(.35, .95) * (1 - step(52, 92, y))
        px, py, m = int((x - AT) * S), int(y * S), int(q * S * 3) + 2
        if v <= 0 or py - m < 0 or py + m >= PH or px - m < 0 or px + m >= PW: continue
        yy, xx = np.mgrid[-m:m+1, -m:m+1]; g = np.exp(-(xx ** 2 + yy ** 2) / (2 * (q * S * .62) ** 2)) * v
        if i <= 90: g = np.maximum(g, np.exp(-np.hypot(xx, yy) / (q * S * 1.7)) * .34 * v)
        lay[py-m:py+m+1, px-m:px+m+1] = np.maximum(lay[py-m:py+m+1, px-m:px+m+1], g)
    haze = np.exp(-((Y - river(X)) / 17) ** 2) * (.5 + .5 * np.clip(noise(15, 60, 10, 2.1), -1, 1)) * step(330, 700, X)
    img = mix(img, rgb('#B9C0EA'), haze * .26); return mix(img, rgb('#FFFDF4'), lay)


def after(img, hour):
    """Karst, mist, the hill and the herder: everything in front of the sun."""
    c = HOURS[hour]; gran = noise(3, 1.6, 1.6, 1.3); low = noise(4, 60, 24, 2.0); mist = noise(9, 170, 9, 2.2)
    for (base, *range_), (a, b, dens, fade) in zip(RANGES, c['cols']):
        ridge = base - towers(*range_); dist = Y - ridge[None]
        cov = step(-.45, .45, dist)
        slope = np.gradient(ridge) * S
        lit = np.clip(slope * np.sign(X[0] - SUN[0]) * -1, 0, 1.4) / 1.4                      # sides that face the sun
        den = dens * np.exp(-np.clip(dist, 0, None) / fade) * (1 + .10 * gran + .16 * low) + .16 * np.exp(-np.clip(dist, 0, None) / .9)
        col = mix(rgb(a), rgb(b), np.clip(.5 + .3 * low + .3 * np.sin(wave(X, 260) + base), 0, 1))
        col = mix(col, rgb(c['lit'][0]), np.exp(-np.clip(dist, 0, None) / 5) * lit[None] * c['lit'][1])
        img = mix(img, col, np.clip(den, 0, .92) * cov)
        m = np.exp(-((Y - base - 1) / 9) ** 2) * np.clip(.62 + .34 * mist, 0, 1)
        img = mix(img, rgb(c['mist']), m * .62)
    if AT: return img                                                                       # the hill and the herder are on the first sheet
    # near ground
    ridge = hill(XS); dist = Y - ridge[None]; cov = step(-.5, .5, dist)
    col = ramp(c['ground'], Y); col = mix(col, rgb(c['rim'][0]), np.exp(-np.clip(dist, 0, None) / 2.6) * c['rim'][1])
    img = mix(img, col, np.clip((.96 - np.clip(dist, 0, None) / 34) * (1 + .06 * gran), 0, 1) * cov)
    g = c['grass']; img = grass(img, ridge, g[0], 71, 0, 412, 420, (3, 8.5)); img = grass(img, ridge, g[1], 72, 90, 380, 90, (3, 7), .75)
    f = raster(f'<g transform="scale({FIG})">{fig.herder({**fig.INK, **c["ink"]})}</g>', fig.W * FIG, fig.H * FIG, S)
    img = over(img, f, int(FOOT[0] * S), int((FOOT[1] - fig.GROUND * FIG) * S))
    return grass(img, ridge + .8, g[2], 73, 190, 320, 90, (3, 7))


def threads(seed, shape):
    """Silk: uneven threads both ways."""
    r = np.random.default_rng(seed)
    weft = gaussian_filter(r.standard_normal(shape), (.45, 9)); warp = gaussian_filter(r.standard_normal(shape), (9, .45))
    cloth = weft / weft.std() + warp / warp.std()
    return (1 + .0075 * (carry(cloth) if shape[1] == PW else cloth))[..., None]


def split(after):
    """What a painter of `after(img)` lays over whatever is there: color and cover, from one go on black and one on white."""
    black = after(np.zeros((PH, PW, 3), np.float32)); cover = 1 - (after(np.ones((PH, PW, 3), np.float32)) - black).mean(-1)
    return np.dstack([np.clip(black / np.maximum(cover, 1e-4)[..., None], 0, 1), np.clip(cover, 0, 1)])


def silk(hour):
    """The picture in two sheets, for the sun to pass between."""
    tex = threads(2, (PH, PW)); back = before(hour) * tex; front = split(lambda img: after(img, hour)); front[..., :3] *= tex; return np.clip(back, 0, 1), np.clip(front, 0, 1)


TOP, ROWS = 5, 273                        # the rows of the picture the band shows: 124 units
