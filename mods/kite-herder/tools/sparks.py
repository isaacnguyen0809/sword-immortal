"""What runs along a string and what it does when it gets there: a letter going up, a light coming down, the flare at either end."""
import numpy as np
from paint import rgb, step
from vec import raster

TONES = dict(gold=('#F2A93B', '#FFD66B'), jade=('#2F9A72', '#6FD6A6'), amber=('#E4572E', '#FF9A5C'))   # day, night


def field(size):
    q = (np.arange(size) + .5) / size * 2 - 1; x, y = np.meshgrid(q, q); return x, y, np.hypot(x, y)


def ember(night, size=52):
    """A live coal: white heart, gold, and a glow that ends softly. By day its edge is vermilion, or it would drown in the light."""
    _, _, d = field(size); heart = np.exp(-(d / .20) ** 2); body = np.exp(-(d / .40) ** 2); out = np.clip(1 - d, 0, 1) ** 1.7
    a, b, c = (rgb('#FFFBEA'), rgb('#FFD66B'), rgb('#E08A2B')) if night else (rgb('#FFF8E2'), rgb('#FFA53D'), rgb('#E8472A'))
    col = c + (b - c) * body[..., None]; col = col + (a - col) * heart[..., None]
    return np.dstack([col, np.clip(out * (.62 if night else .70) + body * .75 + heart, 0, 1) * (d < 1)])


def flare(night, tone, size=286, seed=4):
    """Night: gold powder thrown outward, with a thin ring. Day: a drop of colour that ran to its edge on wet silk."""
    x, y, d = field(size); r = np.random.default_rng(seed); ang = np.arctan2(y, x)
    base, lift = (rgb(t) for t in TONES[tone])
    if night:
        rays = sum(np.cos(ang * k + p) for k, p in ((7, .4), (11, 2.1), (17, 4.0))) / 3; reach = .60 + .30 * rays
        dens = np.clip(1 - d / np.clip(reach, .2, 1), 0, 1) ** .8 * step(.06, .30, d) * .55 + np.exp(-((d - .66) / .035) ** 2) * .5
        grain = r.random((size // 2, size // 2)).repeat(2, 0).repeat(2, 1); hit = grain < dens * .62; tone_ = (r.random((size // 2, size // 2)) ** 1.3).repeat(2, 0).repeat(2, 1)[..., None]
        col = base * .8 + (rgb('#FFF3CF') * .55 + lift * .45 - base * .8) * tone_; glow = np.exp(-(d / .42) ** 2) * .34
        return np.dstack([np.where(hit[..., None], col, lift), np.clip(np.where(hit, .95, glow), 0, 1) * (d < .99)])
    n = r.standard_normal(1024); f = np.fft.rfft(n) / (1 + (np.arange(513) / 7.) ** 1.5); f[:2] = 0; edge = np.fft.irfft(f, 1024); edge = edge / edge.std() * .017   # a shore as wet paper draws it
    e = d / (1 + np.interp((ang + np.pi) / (2 * np.pi) * 1024, np.arange(1025), np.r_[edge, edge[0]])); fade = .72 + .28 * np.sin(ang * 3 + 1.2) * np.sin(ang * 2 + .4)
    ring = (np.exp(-((e - .80) / .021) ** 2) * .95 + np.exp(-np.clip(.80 - e, 0, None) / .13) * (e < .80) * .62) * fade; wash = np.exp(-(e / .30) ** 2) * .74 + (e < .80) * .10
    drops = np.zeros_like(d)
    for _ in range(11):
        a, q, s = r.uniform(0, 6.28), r.uniform(.87, .96), r.uniform(.006, .016); drops = np.maximum(drops, 1 - step(s * .7, s, np.hypot(x - q * np.cos(a), y - q * np.sin(a))))
    al = np.clip(ring + wash + drops * .7, 0, 1); heart = np.exp(-(e / .34) ** 2)[..., None]; col = base + (rgb('#FFF4DC') - base) * heart
    return np.dstack([col, al * (d < .99)])


def letter(night):
    """The slip of paper children send up a kite string: it climbs by the wind alone. 20 x 16 units, the string runs through its middle."""
    line, paper, shade, seal = ('#120C09', '#F6E7C4', '#D9A94E', '#C9432E') if night else ('#3A2F52', '#FFF9EC', '#F3CFA0', '#C9432E')
    rim = '#E9BD62' if night else line
    s = (f'<g transform="translate(10 8) rotate(-13)"><path d="M-6.4 -4.4L6.2 -4.9L6.8 4.2L-5.9 4.8Z" fill="{paper}" stroke="{rim}" stroke-width="1.15" stroke-linejoin="round"/>'
         f'<path d="M-6.1 -4.2L.3 .9L5.9 -4.6" fill="{shade}" fill-opacity=".55" stroke="{line}" stroke-width=".8" stroke-linejoin="round"/><circle cx=".3" cy=".9" r="1.75" fill="{seal}"/></g>')
    return raster(s, 20, 16, 4.4)
