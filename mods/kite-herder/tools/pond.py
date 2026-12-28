"""A lotus pond for the foot of the sidebar, 470 x 92 units, in both techniques: the water, and the plants to lay over it."""
import math
import numpy as np
from paint import S, mix, noise, ramp, rgb, step
from scipy.ndimage import gaussian_filter
from vec import path, raster

W, H = 470, 92
PW, PH = int(W * S), int(round(H * S))
Y, X = np.mgrid[0:PH, 0:PW].astype(np.float32); X = (X + .5) / S; Y = (Y + .5) / S


def leaf(cx, cy, rx, ry, c, seed, turn=0):
    """A floating leaf seen at a low angle: wavy rim, a notch, veins from the heart."""
    r = np.random.default_rng(seed); pts = []; n = 22; a0 = r.uniform(0, 6.28)
    for i in range(n):
        a = 2 * math.pi * i / n; k = 1 + .045 * math.sin(3 * a + a0) + .03 * math.sin(7 * a + a0 * 2) + r.uniform(-.015, .015); pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    hx, hy = cx - rx * .06, cy - ry * .10; o = f'<g transform="rotate({turn} {cx} {cy})"><path d="{path(pts)}" fill="url(#leaf)" stroke="{c["line"]}" stroke-width="1"/>'
    for i in range(0, n, 2):
        x, y = pts[i]; o += f'<path d="M{hx:.1f} {hy:.1f}Q{(hx+x)/2:.1f} {(hy+y)/2 - ry*.10:.1f} {hx+(x-hx)*.93:.1f} {hy+(y-hy)*.93:.1f}" stroke="{c["vein"]}" stroke-width=".6" fill="none" opacity=".75"/>'
    return o + f'<ellipse cx="{hx}" cy="{hy}" rx="{rx*.07:.1f}" ry="{ry*.10:.1f}" fill="{c["vein"]}"/></g>'


def parasol(cx, cy, rx, ry, foot, c, tilt=0):
    """A leaf held over the water: its top, its drooping rim, its stem."""
    stem = f'<path d="M{cx} {cy+ry*.4}Q{cx-3+tilt*.4} {(cy+foot)/2} {cx+tilt*.5} {foot}" fill="none" stroke="{c["line"]}" stroke-width="2.6" stroke-linecap="round"/><path d="M{cx} {cy+ry*.4}Q{cx-3+tilt*.4} {(cy+foot)/2} {cx+tilt*.5} {foot}" fill="none" stroke="{c["stem"]}" stroke-width="1.4" stroke-linecap="round"/>'
    n = 13; low = [(cx + rx * (1 - 2 * i / (n - 1)), cy + ry * (.55 + (.95 if i % 2 else .30) * math.sin(math.pi * i / (n - 1)))) for i in range(n)]
    top = [(cx - rx, cy + ry * .55, 'c'), (cx - rx * .62, cy - ry * .55), (cx, cy - ry * .82), (cx + rx * .62, cy - ry * .55), (cx + rx, cy + ry * .55, 'c')]
    o = stem + f'<g transform="rotate({tilt} {cx} {cy})"><path d="{path(top + low[1:-1])}" fill="url(#leaf)" stroke="{c["line"]}" stroke-width="1.1"/>'
    for i in range(1, n - 1): o += f'<path d="M{cx} {cy-ry*.62:.1f}Q{(cx+low[i][0])/2:.1f} {cy-ry*.5:.1f} {low[i][0]:.1f} {low[i][1]-1:.1f}" stroke="{c["vein"]}" stroke-width=".6" fill="none" opacity=".75"/>'
    return o + '</g>'


def petal(length, wide, angle, c, x=0, y=0, fill='url(#petal)'):
    q = [(0, 0, 'c'), (-wide * .62, -length * .22), (-wide, -length * .50), (-wide * .58, -length * .82), (0, -length, 'c'), (wide * .58, -length * .82), (wide, -length * .50), (wide * .62, -length * .22)]
    return f'<g transform="translate({x} {y}) rotate({angle})"><path d="{path(q)}" fill="{fill}" stroke="{c["line"]}" stroke-width=".8"/><path d="M0 {-length*.12:.1f}L0 {-length*.72:.1f}M{-wide*.4:.1f} {-length*.25:.1f}Q{-wide*.5:.1f} {-length*.5:.1f} {-wide*.22:.1f} {-length*.74:.1f}M{wide*.4:.1f} {-length*.25:.1f}Q{wide*.5:.1f} {-length*.5:.1f} {wide*.22:.1f} {-length*.74:.1f}" stroke="{c["pvein"]}" stroke-width=".45" fill="none" opacity=".7"/></g>'


def flower(cx, cy, s, foot, c, lean=0):
    o = f'<path d="M{cx} {cy}Q{cx-4+lean} {(cy+foot)/2} {cx+lean} {foot}" fill="none" stroke="{c["line"]}" stroke-width="2.8"/><path d="M{cx} {cy}Q{cx-4+lean} {(cy+foot)/2} {cx+lean} {foot}" fill="none" stroke="{c["stem"]}" stroke-width="1.5"/><g transform="translate({cx} {cy}) scale({s})">'
    for a in (-74, 74, -48, 48, -23, 23, 0): o += petal(23 - abs(a) * .045, 6.2, a, c)
    o += f'<path d="M-6 -6Q0 -14 6 -6L4 0L-4 0Z" fill="{c["pod"]}" stroke="{c["line"]}" stroke-width=".7"/>' + ''.join(f'<path d="M{x*.5} -5L{x} -12.5" stroke="{c["pod"]}" stroke-width="1"/>' for x in (-8, -5, -2, 2, 5, 8))
    for a in (-60, 60, -33, 33, -9, 12): o += petal(17 - abs(a) * .03, 5.8, a, c)
    for a in (-88, 88): o += petal(15, 4.6, a, c)
    return o + '</g>'


def bud(cx, cy, s, foot, c):
    return f'<path d="M{cx} {cy}Q{cx+5} {(cy+foot)/2} {cx+2} {foot}" fill="none" stroke="{c["line"]}" stroke-width="2.6"/><path d="M{cx} {cy}Q{cx+5} {(cy+foot)/2} {cx+2} {foot}" fill="none" stroke="{c["stem"]}" stroke-width="1.4"/><g transform="translate({cx} {cy}) rotate(9) scale({s})">' + ''.join(petal(19 - abs(a) * .1, 5.4, a, c) for a in (-15, 15, 0)) + '</g>'


def dragonfly(x, y, s, turn, c):
    w = lambda a, l: f'<g transform="rotate({a})"><path d="M0 0C{l*.3} -3.4 {l*.8} -3.6 {l} -.6C{l*.9} 2 {l*.4} 2 0 0Z" fill="{c["wing"]}" fill-opacity=".8" stroke="{c["line"]}" stroke-width=".5"/></g>'
    return f'<g transform="translate({x} {y}) rotate({turn}) scale({s})">{w(-58, 15)}{w(-122, 15)}{w(-34, 13)}{w(-146, 13)}<path d="M0 -3L0 17" stroke="{c["line"]}" stroke-width="2.6" stroke-linecap="round"/><path d="M0 -2L0 16" stroke="{c["fly"]}" stroke-width="1.5" stroke-linecap="round"/><circle cx="0" cy="-4.6" r="2.3" fill="{c["fly"]}" stroke="{c["line"]}" stroke-width=".6"/></g>'


def plants(c):
    """Lotus on both sides, and open water between them for the lanterns."""
    d = f'<linearGradient id="leaf" x1="0" y1="0" x2=".7" y2="1"><stop offset="0" stop-color="{c["tint"]}"/><stop offset=".5" stop-color="{c["leaf"]}"/><stop offset="1" stop-color="{c["deep"]}"/></linearGradient><linearGradient id="petal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["tip"]}"/><stop offset=".55" stop-color="{c["mid"]}"/><stop offset="1" stop-color="{c["pale"]}"/></linearGradient>'
    s = leaf(84, 63, 17, 4.2, c, 5) + leaf(219, 62, 19, 4.6, c, 4) + leaf(268, 64.5, 22, 5, c, 8)
    s += parasol(32, 31, 32, 12, 78, c, -5) + bud(80, 27, .92, 68, c) + parasol(261, 43, 20, 7.6, 72, c, 6)
    s += flower(224, 39, 1.02, 72, c, 3) + leaf(43, 76, 38, 8.4, c, 6) + leaf(240, 76.5, 27, 6.2, c, 9) + leaf(296, 78, 19, 4.6, c, 11)
    s += dragonfly(83, 7.5, .72, 24, c)
    return raster(f'<g transform="translate(0 8)">{s}</g>', W, H, S, d)


SILK = dict(line='#3A2F52', leaf='#6E9E97', deep='#4B6F8C', tint='#BFD9C6', vein='#E9F0DD', stem='#7FA894', tip='#DE5F86', mid='#F2A3B4', pale='#FFF1EA', pvein='#C94F78', pod='#F0B541', wing='#FFFFFF', fly='#C9432E')
LAC = dict(line='#D9A94E', leaf='#173A34', deep='#0D1716', tint='#2C5D50', vein='#C08E3C', stem='#17100D', tip='#C5432B', mid='#D98A5C', pale='#F1E3C6', pvein='#8C2B1A', pod='#F2C861', wing='#E9D9B0', fly='#D4553A')


def shade(p):
    """How much each pixel of water lies in the shade of what floats on it."""
    a = gaussian_filter(np.roll(p[..., 3], int(2.4 * S), 0), 1.6 * S); return a * step(58, 70, Y) * (1 - p[..., 3])


def fade(img):
    """Water thins out into the window's own color: at the top as mist, at the right as distance."""
    return np.dstack([img, np.clip(step(14, 46, Y) * step(0, 14, Y) * (1 - step(250, 330, X)), 0, 1)])


def cut(p): return np.dstack([np.clip(p[..., :3], 0, 1), p[..., 3] * (1 - step(285, 335, X))])


def silk(chrome='#E9E7EF'):
    """The water, and what grows in it: lanterns pass between the two."""
    low = noise(4, 40, 7, 2.0, (PH, PW)); img = ramp([(0, chrome), (38, '#E3E1EE'), (64, '#CDCEE7'), (92, '#B4BADF')], Y); img = mix(img, rgb('#F6D9D3'), np.exp(-((X - 160) / 74) ** 2 - ((Y - 58) / 24) ** 2) * .55)
    n = noise(14, 46, 2.2, 2.2, (PH, PW)); img = mix(img, rgb('#FFFFFF'), step(.7, 1.9, n) * step(50, 66, Y) * .55); img = mix(img, rgb('#8F92C4'), step(.8, 2, -n) * step(50, 66, Y) * .28)
    p = plants(SILK); img = mix(img, rgb('#6E74AE'), shade(p) * .55); gran = noise(3, 1.6, 1.6, 1.3, (PH, PW)); p[..., :3] = p[..., :3] * (1 + .03 * gran + .035 * low)[..., None]
    return fade(img), cut(p)


def lacquer(chrome='#0C0D0F'):
    n = noise(14, 46, 2.2, 2.2, (PH, PW)); img = ramp([(0, chrome), (36, '#120D0E'), (64, '#2E1510'), (92, '#180D0B')], Y); img = mix(img, rgb('#5A2414'), np.exp(-((X - 160) / 84) ** 2 - ((Y - 64) / 18) ** 2) * .6)
    q = np.random.default_rng(3); hit = (q.random((PH, PW), np.float32) < step(.6, 2.2, n) * step(49, 64, Y) * .5 + .012).astype(np.float32); t = q.random((PH, PW), np.float32)[..., None]
    p = plants(LAC); img = mix(img, rgb('#090706'), shade(p) * .7); img = mix(img, rgb('#7A5320') + (rgb('#FFE2A0') - rgb('#7A5320')) * t ** 1.4, hit * (1 - .7 * shade(p)))
    q = np.random.default_rng(5); g = (q.random((PH, PW)) < .055)[..., None] * p[..., 3:]; p[..., :3] = p[..., :3] * (1 - g * .8) + rgb('#D9A94E') * g * .8
    return fade(img), cut(p)
