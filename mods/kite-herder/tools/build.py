"""Everything the mod shows, drawn from code: python build.py <out> silk|lacquer|discs|kites|bits|sparks|pond|storm|tails [hours]
silk-on and lacquer-on paint the sheets that carry the land on, for windows wider than the first ones."""
import os, sys
import numpy as np
from PIL import Image
OUT, WHAT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)


def save(a, name): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).save(f'{OUT}/{name}.png', optimize=True)


if WHAT.split('-')[0] in ('silk', 'lacquer'):
    on = '-on' if WHAT.endswith('-on') else ''; os.environ['LAND'] = on[1:]
    import lacquer, paint
    silk = WHAT.startswith('silk'); look, cut = 'light' if silk else 'dark', slice(paint.TOP, paint.TOP + paint.ROWS)
    for hour in sys.argv[3:] or paint.HOURS:
        back, front = (paint.silk if silk else lacquer.lacquer)(hour); save(back[cut], f'back-{hour}-{look}{on}'); save(front[cut], f'front-{hour}-{look}{on}')
if WHAT == 'discs':
    import discs as D
    for hour in ('dawn', 'day', 'dusk'): save(D.silk_sun(hour), f'sun-{hour}-light'); save(D.lacquer_sun(hour), f'sun-{hour}-dark')
    face = D.eggshell()
    for day in range(1, 31): save(D.silk_moon(day), f'moon-{day:02d}-light'); save(D.lacquer_moon(day, face), f'moon-{day:02d}-dark')
if WHAT == 'kites':
    import kites as K
    from vec import raster
    n, m = len(K.PIGMENTS), len(K.SHAPES)
    for theme, make in (('light', K.silk), ('dark', K.lacquer)):
        for size, k in (('l', .5), ('s', .27)):
            w, h = K.W * k, K.H * k; cw, ch = np.ceil(w * 2.2) / 2.2, np.ceil(h * 2.2) / 2.2; body = defs = ''
            for i, sh in enumerate(K.SHAPES):
                for j, (_, base, spark) in enumerate(K.PIGMENTS):
                    b, d = K.kite(sh, make(base, spark)); u = f'{i}x{j}'
                    for name in ('wing', 'cb'): b, d = b.replace(f'#{name})', f'#{name}{u})').replace(f'id="{name}"', f'id="{name}{u}"'), d.replace(f'id="{name}"', f'id="{name}{u}"')
                    body += f'<svg x="{j*cw}" y="{i*ch}" width="{w}" height="{h}" viewBox="0 0 {K.W} {K.H}">{b}</svg>'; defs += d
            sheet = raster(body, cw * n, ch * m, 2.2, defs); pw, ph = round(cw * 2.2), round(ch * 2.2)
            for i, sh in enumerate(K.SHAPES):
                for j, (pig, *_) in enumerate(K.PIGMENTS):
                    tile = sheet[i*ph:(i+1)*ph, j*pw:(j+1)*pw]
                    save(K.gild(tile, w=2 if size == 'l' else 1.5) if theme == 'dark' and size == 'l' else K.gild(tile, w=1) if theme == 'dark' else tile, f'kite-{sh}-{pig}-{theme}-{size}')
if WHAT == 'bits':
    import paint
    from paint import noise, rgb, step, S
    from vec import raster
    w, h = 2760, 52; pw, ph = int(w * S), int(h * S); y = (np.arange(ph)[:, None] + .5) / S; x = (np.arange(pw)[None] + .5) / S
    n = noise(77, 210, 9, 2.3, (ph, pw)) + .3 * noise(78, 50, 5, 2.0, (ph, pw)); drift = step(.35, 2.1, n) * step(0, 16, y) * (1 - step(32, 50, y))
    for on, a in (('', drift * step(330, 560, x)), ('-on', drift)):                                                                       # none over the herder; the second sheet follows the first, and itself
        save(np.dstack([np.broadcast_to(rgb('#FBF1F1'), (ph, pw, 3)), a * .80]), f'mist-light{on}')
        r = np.random.default_rng(9); hit = (r.random((ph, pw)) < a * .09).astype(np.float32); t = r.random((ph, pw)); t = (np.where(hit, t, .5) if on else t)[..., None] ** 1.4
        save(np.dstack([rgb('#8A5F26') + (rgb('#FFE7A6') - rgb('#8A5F26')) * t, hit * .9]), f'mist-dark{on}')
    def disc(name, col, size, soft, top):
        q = (np.arange(size) + .5) / size * 2 - 1; d = np.hypot(*np.meshgrid(q, q)); save(np.dstack([np.broadcast_to(rgb(col), (size, size, 3)), np.clip(1 - d, 0, 1) ** soft * top]), name)
    disc('glow-light', '#FFF7E4', 260, 1.5, .95); disc('glow-dark', '#FFBE55', 260, 2.0, .55); disc('firefly', '#FFE58F', 40, 2.4, 1)
    pose = (('a', 'M-7 -3.4C-4.6 -4.2 -2 -2.6 0 0C2.2 -3.4 5 -5.2 8 -5C5.4 -3.8 3.4 -1.6 1.4 1.4C3 1.6 4.6 1.4 6 .6C4.4 2.8 1.6 3 -1 1.8C-2.2 .2 -4.4 -2.2 -7 -3.4Z', 'M-7 -3.4C-4.6 -4.2 -2 -2.6 0 0C2.2 -3.4 5 -5.2 8 -5'),
            ('b', 'M-8 .8C-5 -1.6 -2 -1.4 0 0C2.4 -2 5.6 -2.2 8.4 .2C5.6 -.4 3.4 0 1.4 1.6C3 2 4.6 1.8 6 1.2C4.4 3.2 1.6 3.2 -1 1.9C-2.6 .6 -5 .2 -8 .8Z', 'M-8 .8C-5 -1.6 -2 -1.4 0 0C2.4 -2 5.6 -2.2 8.4 .2'))
    for theme, fill, line in (('light', '#FFFAF4', '#5B5490'), ('dark', '#E9DFC8', '#C08E3C')):
        for p, body, wing in pose: save(raster(f'<g transform="translate(9 7)"><path d="{body}" fill="{fill}"/><path d="{wing}" fill="none" stroke="{line}" stroke-width=".7" opacity=".8"/></g>', 19, 12, 4.4), f'egret-{p}-{theme}')
if WHAT == 'sparks':
    import sparks as P
    for look, night in (('light', False), ('dark', True)):
        save(P.ember(night), f'ember-{look}'); save(P.letter(night), f'letter-{look}')
        for tone in P.TONES: save(P.flare(night, tone), f'flare-{tone}-{look}')
if WHAT == 'pond':
    import kites as K, lantern as N, pond
    for look, night in (('light', False), ('dark', True)):
        water, plants = pond.lacquer() if night else pond.silk(); save(water, f'pond-{look}'); save(plants, f'plants-{look}'); save(N.ripple(night), f'ripple-{look}')
        for name, base, _ in K.PIGMENTS:
            save(N.lantern(base, night), f'lantern-{name}-{look}-l'); save(N.lantern(base, night, True), f'lantern-{name}-{look}-s'); save(N.light(base, night), f'light-{name}-{look}')
if WHAT == 'storm':
    import storm as T
    for look, make in (('light', T.silk), ('dark', T.lacquer)):
        save(make(False), f'storm-back-{look}'); save(make(True), f'storm-front-{look}'); save(T.rain(look == 'dark', 3), f'rain-{look}')
        for i in range(3): save(T.bolt(look == 'dark', 20 + i * 7), f'bolt-{i}-{look}')
if WHAT == 'tails':
    import fig, lacquer, paint
    from scipy.ndimage import gaussian_filter, maximum_filter
    from vec import raster
    x, y, w, h = fig.TAIL; k = paint.FIG; Q = 4.4
    for look, book, ink in (('light', paint.HOURS, fig.INK), ('dark', lacquer.HOURS, fig.LACQUER)):
        for hour, q in book.items():
            c = {**ink, **q.get('ink', {})}; body = raster(f'<g transform="scale({k}) translate({-x} {-y})">{fig.herder(c)}</g>', w * k, h * k, Q)[..., 3]
            for i, swing in enumerate((-.5, -.32, -.15, .02, .35, .68, .92, 1.05)):
                t = raster(f'<g transform="scale({k}) translate({-x} {-y})">{fig.tail(c, swing)}</g>', w * k, h * k, Q)
                if look == 'dark':                                                                                                    # its thread of gold, but none across the rump
                    a = t[..., 3]; rim = np.clip(gaussian_filter(maximum_filter(a, 5), 1) - a, 0, 1) * (1 - np.clip(maximum_filter(body, 5) * 1.2, 0, 1)) * .95; col = paint.rgb(q['edge']) if 'edge' in q else lacquer.GOLD[2]
                    al = a + rim * (1 - a); t = np.dstack([(t[..., :3] * a[..., None] + col * (rim * (1 - a))[..., None]) / np.maximum(al, 1e-4)[..., None], al])
                save(t, f'tail-{i}-{hour}-{look}')
