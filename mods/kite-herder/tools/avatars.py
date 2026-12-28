"""The kites folded small: body only, cropped and centred in a square, for rows and headers."""
import sys
import numpy as np
import kites as K
from PIL import Image
from vec import raster
OUT, px = sys.argv[1], 84
K.Pen.ribbon = lambda self, *a, **k: None
for theme, make in (('light', K.silk), ('dark', K.lacquer)):
    body = defs = ''; n, m = len(K.PIGMENTS), len(K.SHAPES)
    for i, sh in enumerate(K.SHAPES):
        for j, (_, base, spark) in enumerate(K.PIGMENTS):
            p = K.Pen(make(base, spark), K.TURN[sh]); getattr(K, sh)(p); s = ''.join(p.out); s = s[s.index('<g transform="translate'):]
            c = p.c; d = f'<linearGradient id="wing" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["tint"]}"/><stop offset=".45" stop-color="{c["base"]}"/><stop offset="1" stop-color="{c["deep"]}"/></linearGradient>'
            u = f'{i}x{j}'
            for name in ('wing', 'cb'): s, d = s.replace(f'#{name})', f'#{name}{u})').replace(f'id="{name}"', f'id="{name}{u}"'), d.replace(f'id="{name}"', f'id="{name}{u}"')
            body += f'<svg x="{j*K.W}" y="{i*K.H}" width="{K.W}" height="{K.H}" viewBox="0 0 {K.W} {K.H}">{s}</svg>'; defs += d
    sheet = raster(body, K.W * n, K.H * m, 1.5, defs); w, h = int(K.W * 1.5), int(K.H * 1.5)
    for i, sh in enumerate(K.SHAPES):
        for j, (pig, *_) in enumerate(K.PIGMENTS):
            t = sheet[i*h:(i+1)*h, j*w:(j+1)*w]; ys, xs = np.nonzero(t[..., 3] > .03); t = t[ys.min():ys.max()+1, xs.min():xs.max()+1]; s = max(t.shape[:2]) + 8
            q = np.zeros((s, s, 4), np.float32); y0, x0 = (s - t.shape[0]) // 2, (s - t.shape[1]) // 2; q[y0:y0+t.shape[0], x0:x0+t.shape[1]] = t
            if theme == 'dark': q = K.gild(q, w=3)
            q[..., :3] *= q[..., 3:]; im = Image.merge('RGBA', [Image.fromarray(q[..., c]).resize((px, px), Image.LANCZOS).convert('F').point(lambda v: v * 255 + .5).convert('L') for c in range(4)])
            a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; a[..., :3] = np.where(al > 0, a[..., :3] / np.maximum(al, 1e-3), 0); Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'{OUT}/kite-{sh}-{pig}-{theme}-a.png', optimize=True)
