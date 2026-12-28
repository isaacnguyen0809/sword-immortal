"""Hoa đăng: paper lotus lanterns for the pond, one for each pigment, and the light each throws on the water."""
import numpy as np
from paint import S, noise, rgb, step
from vec import path, raster
import kites as K

BOX, AT = (38, 34), (19, 27)          # a lantern, and where it sits on the water
LIGHT, FIRE = (84, 66), (42, 38)      # its light, and the same point in it
mix = K.mix


def petal(length, wide, angle, fill, line, vein, w):
    q = [(0, 0, 'c'), (-wide * .66, -length * .20), (-wide, -length * .50), (-wide * .56, -length * .82), (0, -length, 'c'), (wide * .56, -length * .82), (wide, -length * .50), (wide * .66, -length * .20)]
    return (f'<g transform="rotate({angle})"><path d="{path(q)}" fill="{fill}" stroke="{line}" stroke-width="{w}" stroke-linejoin="round"/>'
            f'<path d="M0 {-length*.24:.1f}L0 {-length*.76:.1f}" stroke="{vein}" stroke-width=".5" opacity=".55"/></g>')


def lantern(base, night, plain=False):
    """`plain`: for the small ones, with fewer and heavier lines."""
    line, w = ('#EBC26C', .75) if night else ('#3A2F52', .8)
    if plain: line, w = ('#EBC26C', 1.28) if night else ('#655A88', 1.05)
    lit, mid = ('#FFF1C4', mix(mix(base, '#FFFFFF', .16), '#FFC27A', .20)) if night else ('#FFF6DA', mix(base, '#FFE3C4', .44))
    tip, back = (mix(base, '#FFFFFF', .06), mix(base, '#2A0F0A', .26)) if night else (mix(base, '#FFFFFF', .04), mix(base, '#4A3A66', .20))
    vein = '#FFF3CF' if night else '#FFFFFF'; leaf, rim = ('#173A34', '#C9963F') if night else ('#6E9E97', '#3A2F52')
    defs = (f'<radialGradient id="lit" gradientUnits="userSpaceOnUse" cx="0" cy="-1" r="13"><stop offset="0" stop-color="{lit}"/><stop offset=".34" stop-color="{mix(lit, mid, .55)}"/><stop offset=".72" stop-color="{mid}"/><stop offset="1" stop-color="{tip}"/></radialGradient>'
            f'<radialGradient id="back" gradientUnits="userSpaceOnUse" cx="0" cy="-3" r="17"><stop offset="0" stop-color="{lit}"/><stop offset=".45" stop-color="{mid}"/><stop offset="1" stop-color="{back}"/></radialGradient>'
            '<radialGradient id="fire"><stop offset="0" stop-color="#FFFDF0"/><stop offset=".45" stop-color="#FFE9A6" stop-opacity=".95"/><stop offset="1" stop-color="#FFC45E" stop-opacity="0"/></radialGradient>')
    o = f'<g transform="translate({AT[0]} {AT[1]})"><ellipse cx="0" cy=".6" rx="14.4" ry="3.5" fill="{leaf}" stroke="{rim}" stroke-width="{w}"/>'
    for a in (-64, 64, -43, 43, -21, 21, 0): o += petal(18.5 - abs(a) * .05, 5.2, a, 'url(#back)', line, vein, w)
    o += '<ellipse cx="0" cy="-10" rx="9.5" ry="9" fill="url(#fire)"/>'
    if not plain: o += '<path d="M0 -17.4C2.4 -13.6 2.5 -11.4 0 -10.2C-2.5 -11.4 -2.2 -13.8 0 -17.4Z" fill="#FFF8DC" stroke="#F08A2C" stroke-width=".6"/>'
    for a in (-84, 84, -58, 58, -31, 31, 0): o += petal(12.6 - abs(a) * .012, 5.3, a, 'url(#lit)', line, vein, w)
    return raster(o + '</g>', *BOX, S * (.46 if plain else 1), defs)


def light(base, night):
    """What it gives to the dark: a glow round the flame, and a path on the water that the ripples cut."""
    w, h = (int(round(v * S)) for v in LIGHT); y, x = np.mgrid[0:h, 0:w].astype(np.float32); x = (x + .5) / S - FIRE[0]; y = (y + .5) / S - FIRE[1]
    warm = rgb('#FFC873') if night else rgb('#FFD9A0'); own = rgb(mix(base, '#FFB968', .5) if night else mix(base, '#FFE2BE', .55))
    d = np.hypot(x, (y + 9) * 1.08); glow = np.clip(1 - d / 29, 0, 1) ** 2.1 * (.74 if night else .62)
    n = noise(31, 9, 1.6, 2.0, (h, w)); down = np.clip(y, 0, None); wide = 6.2 + down * .30
    cut = .52 + .48 * np.sin(down * 1.75 + n * .9 - .6); trail = np.exp(-((x + n * 1.1) / wide) ** 2) * np.exp(-down / 9.5) * step(-.5, 1.5, y) * cut * (.95 if night else .72)
    k = np.clip(np.exp(-(d / 11) ** 2) + trail * .55, 0, 1)[..., None]; col = own + (warm - own) * k; a = np.clip(np.where(y > 0, np.maximum(glow * np.exp(-down / 11), trail), glow), 0, 1)
    edge = step(0, 5, x + FIRE[0]) * step(0, 5, LIGHT[0] - FIRE[0] - x) * step(0, 5, LIGHT[1] - FIRE[1] - y); return np.dstack([np.clip(col, 0, 1), a * edge])


def ripple(night):
    """Two rings on the water, seen low."""
    w, h = (int(round(v * S)) for v in (92, 26)); y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot((x + .5) / w * 2 - 1, (y + .5) / h * 2 - 1)
    a = np.exp(-((d - .86) / .045) ** 2) * .9 + np.exp(-((d - .60) / .04) ** 2) * .5; return np.dstack([np.broadcast_to(rgb('#FFDC8E' if night else '#FFFFFF'), (h, w, 3)), np.clip(a, 0, 1) * (d < .99)])
