"""The dark look: sơn mài. Coats of lacquer rubbed through to one another, gold sprinkled along the ridges."""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, maximum_filter
import fig
from paint import *
from paint import split

CHROME = '#0C0D0F'
GOLD = [rgb('#6E4A1C'), rgb('#B98533'), rgb('#E3B558'), rgb('#FFE7A6')]


def dust(img, density, seed, bright=1.0, cool=0.0):
    """Sprinkle metal powder: density 0..1 is how much of the lacquer it hides."""
    r = np.random.default_rng(seed); out = img; ph, pw = img.shape[:2]
    for size, share in ((1, .62), (2, .30), (3, .10)):
        h, w = (ph + size - 1) // size + 1, (pw + size - 1) // size + 1
        grain = r.random((h, w), np.float32); tone = r.random((h, w), np.float32) ** 1.5
        jy, jx = r.integers(0, size), r.integers(0, size)
        up = lambda a: np.repeat(np.repeat(a, size, 0), size, 1)[jy:jy+ph, jx:jx+pw]
        hit = (up(grain) < density * share).astype(np.float32); k = np.clip(up(tone) * bright, 0, 1) * 3
        i = np.clip(k.astype(int), 0, 2); G = np.stack(GOLD); col = G[i] + (G[i + 1] - G[i]) * (k - i)[..., None]
        if cool: col = mix(col, rgb('#D9DEE6') * (.45 + .55 * k[..., None] / 3), float(cool))
        if size > 1: hit = gaussian_filter(hit, .45)
        out = out * (1 - hit[..., None]) + col * hit[..., None]
    return out


# One land in four lights, as lacquer has them: night is black, dawn sea green over cinnabar, day the brown of a cockroach's wing under gold leaf,
# dusk all vermilion. wear: coats rubbed through (color, strength). gold: how much of it lies in the sky and on the land.
HOURS = {
    'night': dict(sky=[(0, '#0A090B'), (34, '#110C0D'), (64, '#22110F'), (88, '#43190F'), (104, '#5A2112'), (118, '#2A1411'), (132, CHROME)],
                  wear=[('#8E2C17', .30), ('#1D3A34', .30), ('#B07A2C', .13)], stars=.0055, haze=('#7A4A1E', .22), air=1.0, bank=.27, leaf=0,
                  cols=[('#2B1612', .62, 26, .34, .45), ('#1C100F', .82, 24, .52, .25), ('#130D0D', .92, 20, .72, .10), ('#0B090A', .96, 17, .92, 0)], hill='#0B0909'),
    'dawn': dict(sky=[(0, '#0A1718'), (28, '#112A2B'), (50, '#25393A'), (68, '#5A4334'), (84, '#99471F'), (98, '#B9471D'), (112, '#5E2415'), (132, CHROME)],
                 wear=[('#2F6A62', .42), ('#7A2A1A', .30), ('#C78A34', .20)], stars=.0016, haze=('#D8702C', .34), air=1.25, bank=.40, leaf=.0,
                 cols=[('#4A2A22', .60, 26, .42, .25), ('#2B1C1B', .80, 24, .58, .12), ('#1A1414', .90, 20, .76, .05), ('#0E0C0C', .96, 17, .95, 0)], hill='#0E0B0A'),
    'day': dict(sky=[(0, '#2B120B'), (28, '#46200F'), (52, '#6A3514'), (74, '#8C4D1B'), (94, '#A3632A'), (110, '#5A2B14'), (132, CHROME)],
                wear=[('#A8461C', .34), ('#4B1A0E', .40), ('#DDA548', .18)], stars=0, haze=('#E0A040', .30), air=1.1, bank=.30, leaf=.62,
                cols=[('#5E3418', .58, 26, .50, .0), ('#3B2114', .80, 24, .62, .0), ('#241512', .90, 20, .80, .0), ('#120D0B', .96, 17, .98, 0)], hill='#120C09',
                ink=dict(hat='#8C3519', hat2='#521A0E', shirt='#7E1F14', shirt2='#5C160F'), edge='#2A0F08'),                             # before a sun of gold leaf nothing else is gold
    'dusk': dict(sky=[(0, '#14090D'), (26, '#300C11'), (50, '#5C1112'), (72, '#8E1B12'), (90, '#B93014'), (102, '#C24A1B'), (114, '#541A11'), (132, CHROME)],
                 wear=[('#C23A18', .34), ('#3B0C16', .42), ('#D08B34', .16)], stars=.0010, haze=('#E8602A', .40), air=1.35, bank=.42, leaf=.0,
                 cols=[('#4B1813', .62, 26, .44, .10), ('#2A1011', .82, 24, .58, .05), ('#180C0E', .92, 20, .76, 0), ('#0D090A', .96, 17, .95, 0)], hill='#0D0909'),
}


def leaf(img, amount):
    """Gold leaf laid square by square on the upper sky, torn at the edges and worn thin: only a breath of it is left."""
    r = np.random.default_rng(91); cell = 23.0; gx = X + 1.6 * noise(81, 12, 12, 1.8); gy = Y + 3 + 1.6 * noise(82, 12, 12, 1.8)
    i, j = np.floor(gx / cell).astype(int), np.floor(gy / cell).astype(int); first = int(AT / cell)                                                  # the leaf the first sheet ends with
    tone = np.roll(r.random((int(H / cell) + 4, int(W / cell) + 4)), -first, 1)[np.clip(j, 0, 7), np.clip(i - first, 0, int(W / cell) + 3)]
    fx, fy = gx / cell - i, gy / cell - j; seam = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * cell
    worn = step(-.5, .75, noise(83, 34, 15, 2.0) + .55 * noise(84, 5, 5, 1.6)) * (1 - step(64, 98, Y)); lap = np.exp(-(seam / .55) ** 2)
    k = np.clip(worn * (.26 + .30 * tone) + worn * lap * .30, 0, 1) * amount; gold = mix(rgb('#A9691F'), rgb('#F0C15E'), np.clip(tone * .7 + .15 * noise(85, 3, 3, 1.4) + .2, 0, 1))
    return mix(img, gold, k)


def before(hour='night'):
    """Lacquer, worn coats, stars and gold mist: everything behind the sun or the moon."""
    q = HOURS[hour]; warm = noise(5, 230, 26, 2.2); gran = noise(3, 1.6, 1.6, 1.3)
    img = ramp(q['sky'], Y)
    img = img * (1 + .13 * warm + .05 * gran)[..., None]
    if q['leaf']: img = leaf(img, q['leaf'])
    for seed, (col, a) in zip((31, 32, 33), q['wear']):
        n = noise(seed, 46, 15, 2.6); band = step(1.02, 1.16, n) * (1 - step(1.75, 2.0, n)); img = mix(img, rgb(col), band * a * step(20, 60, Y))
    if q['stars']: img = dust(img, q['stars'] * (1 - step(40, 96, Y)), 41, 1.2, .35)
    c = noise(6, 150, 12, 2.3) + .35 * noise(7, 40, 7, 2.0); band = step(.55, 2.3, c) * step(-4, 24, Y) * (1 - step(70, 104, Y)); img = dust(img, band * q['bank'], 42, .9 * q['air'])
    x0, y0, R = SUN; d = np.hypot(X - x0, Y - y0); img = mix(img, rgb(q['haze'][0]), np.exp(-np.clip(d - R, 0, None) / 34) * q['haze'][1])
    return np.clip(dust(img, np.exp(-np.clip(d - R, 0, None) / 70) * .10, 45, 1.05), 0, 1)


def after(img, hour='night'):
    """Karst in gold powder, the hill, the herder: everything in front of the sun or the moon."""
    q = HOURS[hour]; mist = noise(9, 170, 9, 2.2)
    for (base, seed, *range_), (col, dens, fade, gold, cool) in zip(RANGES, q['cols']):
        ridge = base - towers(seed, *range_); dist = Y - ridge[None]; inside = step(-.45, .45, dist); d = np.clip(dist, 0, None)
        img = mix(img, rgb(col), np.clip(dens * np.exp(-d / (fade * 1.7)), 0, 1) * inside)
        side = np.clip(np.gradient(ridge) * S * np.sign(X[0] - SUN[0]) * -1, -.4, 1.2); side = gaussian_filter1d(side, 3)
        lean = np.clip(.55 + .6 * side, .18, 1.2)[None]
        img = dust(img, np.clip(gold * lean * (np.exp(-d / (fade * .30)) * .95 + np.exp(-d / fade) * .20), 0, .97) * inside, seed + 100, .72 + .3 * gold, cool)
        img = mix(img, GOLD[2], np.exp(-((dist - .35) / .55) ** 2) * np.clip(.25 + .75 * lean, 0, 1) * gold * .85)
        m = np.exp(-((Y - base - 2) / 7) ** 2) * np.clip(.5 + .4 * mist, 0, 1); img = dust(img, m * .20, seed + 200, .8, .2)
    if AT: return img
    ridge = hill(XS); dist = Y - ridge[None]; inside = step(-.5, .5, dist); d = np.clip(dist, 0, None)
    img = mix(img, rgb(q['hill']), np.clip(1.02 - d / 60, 0, 1) * inside); img = dust(img, np.exp(-d / 3.2) * inside * .62 * (1 - step(330, 470, X)), 61, .85)
    img = grass(img, ridge, '#0B0909', 71, 0, 412, 300, (3, 8.5), 1); img = grass(img, ridge, '#D3A04A', 72, 0, 400, 230, (3, 8), .9); img = grass(img, ridge, '#FFE2A0', 74, 60, 360, 60, (3, 7), .9)
    f = raster(f'<g transform="scale({FIG})">{fig.herder({**fig.LACQUER, **q.get('ink', {})})}</g>', fig.W * FIG + 4, fig.H * FIG + 4, S); f = np.pad(f, ((3, 0), (3, 0), (0, 0)))
    a = f[..., 3]; rim = np.clip(gaussian_filter(maximum_filter(a, 3), .5) - a, 0, 1); lay = np.dstack([np.broadcast_to(rgb(q['edge']) if 'edge' in q else GOLD[2], (*a.shape, 3)), rim * .95])
    px, py = int(FOOT[0] * S) - 3, int((FOOT[1] - fig.GROUND * FIG) * S) - 3
    img = over(img, lay.astype(np.float32), px, py); img = over(img, f, px, py)
    img = grass(img, ridge + .8, '#0B0909', 73, 190, 320, 60, (3, 7), 1); img = grass(img, ridge + .8, '#C89443', 75, 190, 320, 50, (3, 7), .9)
    return img


def lacquer(hour):
    """The picture in two sheets, for the sun or the moon to pass between."""
    return before(hour), split(lambda img: after(img, hour))
