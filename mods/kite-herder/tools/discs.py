"""The sun in the light of each hour, and the moon on each day of its month: sheets to slide between the sky and the land."""
import numpy as np
from scipy.spatial import cKDTree
from paint import S, SUN, mix, noise, ramp, rgb, step, threads
from lacquer import GOLD, dust

R, SIDE = SUN[2], 170                     # units; the disc sits in the middle of its sheet
N = int(round(SIDE * S)); SHAPE = (N, N)
V, U = np.mgrid[0:N, 0:N].astype(np.float32); U = (U + .5) / S - SIDE / 2; V = (V + .5) / S - SIDE / 2
RR = np.hypot(U, V); DISC = 1 - step(R - .5, R + .5, RR); FAR = np.clip(RR - R, 0, None); FADE = 1 - step(R + 14, SIDE / 2 - 1, RR)


def sheet(painter):
    """Color and cover of what `painter(img)` lays on: one go on black, one on white."""
    black = painter(np.zeros((*SHAPE, 3), np.float32)); cover = 1 - (painter(np.ones((*SHAPE, 3), np.float32)) - black).mean(-1)
    return np.dstack([np.clip(black / np.maximum(cover, 1e-4)[..., None], 0, 1), np.clip(cover, 0, 1)])


def down(*colors): return ramp(list(zip((-R, -R * .1, R), colors)), V)


SILK = {'dawn': (('#EE5A3C', '#F4805A', '#FBC08F'), '#FFC59A'), 'day': (('#FFBE3F', '#FFD066', '#FFE9AE'), '#FFF8DE'), 'dusk': (('#DA3126', '#EC5338', '#FB9C60'), '#FFAA72')}
LACQUER = {'dawn': (('#B4281A', '#DA4A1F', '#F39A3C'), '#E0752C'), 'dusk': (('#8C1213', '#C62A16', '#F0702A'), '#F0582A')}


def silk_sun(hour):
    """A wash of vermilion, paler at the foot; at noon of gamboge."""
    colors, halo = SILK[hour]; body = down(*colors) * (1 + .018 * noise(8, 9, 9, 1.7, SHAPE)[..., None])
    out = sheet(lambda img: mix(mix(img, rgb(halo), np.exp(-FAR / 11) * .55 * FADE), body, DISC * .94)); out[..., :3] = np.clip(out[..., :3] * threads(6, SHAPE), 0, 1); return out


def lacquer_sun(hour):
    """Cinnabar rubbed up through gold dust; at noon a disc of gold leaf, square by square, ringed in cinnabar."""
    if hour == 'day':
        cell = 12.5; a = .42; gx = U * np.cos(a) + V * np.sin(a) + .7 * noise(51, 7, 7, 1.7, SHAPE); gy = V * np.cos(a) - U * np.sin(a) + .7 * noise(52, 7, 7, 1.7, SHAPE)
        i, j = np.floor(gx / cell).astype(int) + 20, np.floor(gy / cell).astype(int) + 20; tone = np.random.default_rng(53).random((40, 40))[j, i]
        fx, fy = gx / cell % 1, gy / cell % 1; seam = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * cell; crease = noise(54, 2.2, 2.2, 1.5, SHAPE)
        body = mix(rgb('#DE9C34'), rgb('#FFE7A0'), np.clip(.18 + .62 * tone + .13 * crease, 0, 1)); body = mix(body, rgb('#A5321A'), np.exp(-(seam / .42) ** 2) * .55 + step(1.9, 2.5, crease) * .5)
        ring = np.exp(-((RR - R + 1.4) / 1.5) ** 4); body = mix(body, rgb('#B42E18'), ring * .92); halo, glow = '#F2B84E', .34
    else:
        colors, halo = LACQUER[hour]; glow = .40; body = down(*colors) * (1 + .10 * noise(55, 26, 9, 2.1, SHAPE) + .04 * noise(56, 1.6, 1.6, 1.3, SHAPE))[..., None]
        body = dust(np.clip(body, 0, 1), np.clip(.03 + .52 * step(-R * .15, R * 1.05, V + 5 * noise(57, 20, 5, 2.0, SHAPE)), 0, 1), 58, 1.0)
    def paint(img):
        img = mix(img, rgb(halo), np.exp(-FAR / 15) * glow * FADE); img = dust(img, np.exp(-FAR / 13) * .50 * (RR > R) * FADE, 43, 1.05); img = mix(img, body, DISC)
        return mix(img, GOLD[3], np.exp(-((RR - R) / .8) ** 2) * .85)
    return sheet(paint)


def lit(day):
    """Which part of the disc the sun reaches on a lunar day (1 is new, 15 or 16 full), with a grainy edge."""
    phase = ((day - .5) / 29.53) % 1; u = np.clip(U / R, -1.1, 1.1); v = np.clip(V / R, -1, 1); edge = np.sqrt(np.clip(1 - v * v, 0, 1)); k = np.cos(2 * np.pi * phase); g = .05
    return step(-g, g, u - edge * k) if phase <= .5 else step(-g, g, -u - edge * k)


def share(day): return (1 - np.cos(2 * np.pi * (((day - .5) / 29.53) % 1))) / 2


def seas():
    out = np.zeros(SHAPE, np.float32)
    for sx, sy, sr in ((-16, -17, 13), (2, -22, 9), (15, -12, 10), (21, 3, 7), (-22, 3, 11), (-12, 17, 9), (6, 10, 6)): out = np.maximum(out, np.exp(-(np.hypot(U - sx, V - sy) / sr) ** 2 * 1.2))
    return out


def eggshell(seed=12, n=300):
    """The moon's face in lacquer: cells of shell, each its own white, with dark cracks between them."""
    r = np.random.default_rng(seed); a = r.uniform(0, 2 * np.pi, n); d = R * 1.06 * np.sqrt(r.random(n)); pts = np.stack([d * np.cos(a), d * np.sin(a)], 1); near = RR < R + 3
    q = np.stack([U[near], V[near]], 1) + np.stack([noise(21, 3, 3, 1.6, SHAPE)[near], noise(22, 3, 3, 1.6, SHAPE)[near]], 1) * .36; dd, ii = cKDTree(pts).query(q, k=2)
    tone = r.uniform(.88, 1.02, n); warm = r.uniform(0, 1, n); c = mix(rgb('#F7EFDD'), rgb('#E6D3B0'), warm[ii[:, 0]] * .75) * tone[ii[:, 0]][:, None]
    c = mix(c, rgb('#3B291D'), (1 - step(.03, .40, dd[:, 1] - dd[:, 0])) * .58); face = np.zeros((*SHAPE, 3), np.float32); face[near] = c
    return mix(face, face * rgb('#B9AB98'), seas() * .50) * (1 - .13 * (RR / R)[..., None] ** 3)


def lacquer_moon(day, face):
    s = share(day); dark = dust(np.broadcast_to(rgb('#1B1211'), (*SHAPE, 3)), np.full(SHAPE, .045, np.float32), 44, .8); body = mix(dark, face, lit(day))
    def paint(img):
        img = mix(img, rgb('#8A5520'), np.exp(-FAR / 16) * .30 * s * FADE); img = dust(img, np.exp(-FAR / 14) * .52 * (.12 + .88 * s) * (RR > R) * FADE, 43, 1.05); img = mix(img, body, DISC)
        return mix(img, GOLD[2], np.exp(-((RR - R) / .8) ** 2) * (.45 + .35 * s))
    return sheet(paint)


def silk_moon(day):
    """Bare silk: the painter lays the night around the moon and leaves her out. Her dark side is a thin wash."""
    s, l = share(day), lit(day); wash = noise(61, 8, 8, 1.9, SHAPE)
    face = mix(mix(rgb('#FFFBEC'), rgb('#F3EAD6'), np.clip(.4 + .2 * wash + .3 * V / R, 0, 1)), rgb('#BDB9D2'), seas() * (.42 + .06 * wash))
    def paint(img):
        img = mix(img, rgb('#E3E6FA'), (np.exp(-FAR / 7) * .34 + np.exp(-FAR / 22) * .24) * (.25 + .75 * s) * FADE); img = mix(img, rgb('#8286BC'), DISC * (1 - l) * .34)
        img = mix(img, face, DISC * l * .97); return mix(img, rgb('#F4F2FF'), np.exp(-((RR - R + .3) / .7) ** 2) * (1 - l) * .42)
    out = sheet(paint); out[..., :3] = np.clip(out[..., :3] * threads(7, SHAPE), 0, 1); return out
