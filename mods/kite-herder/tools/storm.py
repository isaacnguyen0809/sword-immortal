"""Weather over the panorama: banks of curling clouds, rain, lightning. The curls are those carved on old Vietnamese beams (vân mây).
Silk: ink that ran into wet paper. Lacquer: slate-black clouds drawn in silver leaf, since gold is for fair nights."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter
from paint import S, mix, noise, rgb, step
from vec import raster

W, H = 2070, 74            # a bank, and where it starts on the panorama: 340 units from the left
START = 340


def swirl(cx, cy, r, turn, way):
    """A line that winds into the heart of a curl."""
    pts = []
    for i in range(34):
        t = i / 33; a = turn + way * t * 2 * math.pi * 1.42; q = r * (1 - .80 * t ** .85); pts.append(f'{cx + q * math.cos(a):.1f} {cy + q * math.sin(a):.1f}')
    return 'M' + 'L'.join(pts)


def bank(seed, big, low, c, w, hole):
    """Curls hanging from the top edge, each lying over the last; ribbons of flat cloud between them."""
    r = np.random.default_rng(seed); o = ''; x = -20.; lobes = []
    while x < W + 30:
        q = r.uniform(.55, 1.25) * big; swell = .5 + .5 * math.sin(x / 210 + seed) * math.sin(x / 83 + seed * 2.1)
        if swell > hole: lobes.append((x, low * (.02 + .62 * swell) + r.uniform(-3, 3), q * (.62 + .55 * swell)))
        x += q * r.uniform(.92, 1.25)
    for _ in range(int(W / 95)):                                                                                       # the ribbons, thin and level
        x, y, n = r.uniform(0, W), low * r.uniform(.45, 1.05), r.uniform(46, 120); h = r.uniform(3.2, 5.4)
        o += (f'<path d="M{x:.1f} {y:.1f}C{x+n*.2:.1f} {y-h:.1f} {x+n*.7:.1f} {y-h:.1f} {x+n:.1f} {y-h*.2:.1f}C{x+n*.78:.1f} {y+h*.5:.1f} {x+n*.3:.1f} {y+h*.7:.1f} {x:.1f} {y:.1f}Z" fill="{c["far"]}" stroke="{c["line"]}" stroke-width="{w*.8}" stroke-opacity=".7"/>')
    order = sorted(range(len(lobes)), key=lambda i: (i % 3, i))                                                        # every third lies in front: scales, not a row of coins
    for i in order:
        x, y, q = lobes[i]; way = 1 if r.random() < .55 else -1; turn = r.uniform(.15, .55) * math.pi if way > 0 else r.uniform(.5, .85) * math.pi
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{q:.1f}" fill="url(#body)" stroke="{c["line"]}" stroke-width="{w}"/>'
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{q*.86:.1f}" fill="none" stroke="{c["line"]}" stroke-width="{w*.5}" stroke-opacity=".55"/>'
        o += f'<path d="{swirl(x, y, q * .72, turn, way)}" fill="none" stroke="{c["line"]}" stroke-width="{w}" stroke-linecap="round"/>'
    defs = f'<linearGradient id="body" gradientUnits="objectBoundingBox" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["top"]}"/><stop offset=".6" stop-color="{c["mid"]}"/><stop offset="1" stop-color="{c["rim"]}"/></linearGradient>'
    return raster(o, W, H, S, defs)


SILK = dict(top='#4A4B7C', mid='#6F71A3', rim='#A5A5C9', far='#8D8EB8', line='#2F2B55')
LAC = dict(top='#0E1013', mid='#1B1F25', rim='#343A43', far='#1A1D22', line='#B9C0CC')


def ends(ph, pw):
    """Clouds thin out toward the herder, and at the far end."""
    x = (np.arange(pw)[None] + .5) / S; return step(0, 190, x) * (1 - step(W - 160, W, x))


def silk(front):
    p = bank(5 if front else 11, 19 if front else 25, 36 if front else 46, SILK, .95 if front else .8, .43 if front else .2); ph, pw = p.shape[:2]; y = (np.arange(ph)[:, None] + .5) / S
    wet = noise(61, 34, 12, 2.2, (ph, pw)); gran = noise(62, 1.5, 1.5, 1.3, (ph, pw)); a = p[..., 3]
    run = gaussian_filter(a, 2.6 * S) * .55                                                                                       # ink that crept past the brush line
    al = np.maximum(a * (.90 + .06 * wet), run * (1 - a)) * (1 - step(H - 26, H, y) * .9); col = mix(np.broadcast_to(rgb('#7D7FAE'), p.shape[:2] + (3,)), p[..., :3], np.clip(a * 1.2, 0, 1)) * (1 + .05 * wet + .035 * gran)[..., None]
    return np.dstack([np.clip(col, 0, 1), np.clip(al, 0, 1) * ends(ph, pw) * (.95 if front else .78)])


def lacquer(front):
    p = bank(5 if front else 11, 19 if front else 25, 36 if front else 46, LAC, .95 if front else .8, .43 if front else .2); ph, pw = p.shape[:2]; y = (np.arange(ph)[:, None] + .5) / S; r = np.random.default_rng(8)
    lum = p[..., :3].mean(-1); leaf = step(.42, .62, lum) * (p[..., 3] > .5)                                                      # silver leaf is torn, and brighter here than there
    torn = r.random((ph, pw)); tone = .62 + .38 * noise(63, 9, 5, 2.0, (ph, pw)).clip(-1, 1); silver = mix(rgb('#4F5762'), rgb('#DDE2EA'), np.clip(tone * (.40 + .6 * torn), 0, 1))
    col = mix(p[..., :3], silver, leaf * (torn > .07)); hit = (r.random((ph, pw)) < .05 * step(10, 60, y)) * (p[..., 3] > .5); col = mix(col, rgb('#C9A25A'), hit * .8)
    return np.dstack([np.clip(col, 0, 1), p[..., 3] * (1 - step(H - 26, H, y) * .9) * ends(ph, pw) * (.97 if front else .72)])


def rain(night, seed):
    """A tall sheet of fine slanting rain: it falls past the window once."""
    w, h, k = 1240, 1420, 1.1; pw, ph = int(w * k), int(h * k); r = np.random.default_rng(seed); a = np.zeros((ph, pw), np.float32)
    for _ in range(2300):
        x, y, n, v = r.uniform(-60, w), r.uniform(0, h), r.uniform(9, 24), r.uniform(.25, 1)
        m = int(n * k * 1.3); t = np.linspace(0, 1, m); px = ((x + t * n * .16) * k); py = ((y + t * n) * k); ix, iy = px.astype(int), py.astype(int); ok = (ix >= 0) & (ix < pw - 1) & (iy >= 0) & (iy < ph)
        f = (px - ix)[ok]; g = v * np.sin(np.pi * t[ok]) ** .6; a[iy[ok], ix[ok]] = np.maximum(a[iy[ok], ix[ok]], g * (1 - f)); a[iy[ok], ix[ok] + 1] = np.maximum(a[iy[ok], ix[ok] + 1], g * f)
    return np.dstack([np.broadcast_to(rgb('#DCE3EE' if night else '#4B4C80'), (ph, pw, 3)), a * (.62 if night else .60)])


def bolt(night, seed):
    """Lightning, 210 x 120 units: a trunk that wanders down and loses branches, and the light it throws."""
    w, h = 210, 120; r = np.random.default_rng(seed); o = ''
    def walk(x, y, to, wide, lean, depth):
        nonlocal o; pts = [(x, y)]
        while pts[-1][1] < to:
            px, py = pts[-1]; pts.append((px + lean + r.uniform(-7.5, 7.5), py + r.uniform(4.5, 10)))
            if depth and r.random() < .26: walk(*pts[-1], min(to, pts[-1][1] + r.uniform(16, 44)), wide * .5, r.choice((-1, 1)) * r.uniform(3, 6), depth - 1)
        for i in range(len(pts) - 1): o += f'<path d="M{pts[i][0]:.1f} {pts[i][1]:.1f}L{pts[i+1][0]:.1f} {pts[i+1][1]:.1f}" stroke="#FFFFFF" stroke-width="{wide * (1 - .62 * i / len(pts)):.2f}" stroke-linecap="round"/>'
    walk(105, -4, 104, 2.5, r.uniform(-1.6, 1.6), 2); a = raster(o, w, h, S)[..., 3]
    halo = gaussian_filter(a, 2.2 * S) * 2.6 + gaussian_filter(a, 9 * S) * 4.2; core = rgb('#FFF8E0'); glow = rgb('#F2B94E') if night else rgb('#FFD27A'); k = np.clip(a * 1.6, 0, 1)
    col = mix(np.broadcast_to(glow, a.shape + (3,)), core, k); al = np.maximum(a, np.clip(halo, 0, 1) * (.62 if night else .85))
    if not night:                                                                                                                  # by day it needs an edge of ink to stand off the pale sky
        ink = np.clip(gaussian_filter(a, .8 * S) * 2.4, 0, 1) * (1 - k); col = mix(col, rgb('#5A3F86'), ink * .55); al = np.maximum(al, ink * .8)
    return np.dstack([np.clip(col, 0, 1), np.clip(al, 0, 1)])
