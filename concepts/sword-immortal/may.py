"""Mây giông: tách các cụm mây khỏi nền xanh rồi ghép thành lớp sau và lớp trước. usage: may.py <thư mục art>"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import label
HERE = os.path.dirname(os.path.abspath(__file__)); Q = 2.2; W, H = 4554, 163          # 2070 x 74 px của app, vẽ ở 2.2x

def banks(name):
    a = np.asarray(Image.open(f"{HERE}/art/{name}.png").convert("RGB")).astype(np.float32)/255
    green = a[..., 1]-np.maximum(a[..., 0], a[..., 2]); alpha = np.clip(1-(green-.02)/.90, 0, 1); alpha[alpha < .04] = 0    # phần xanh dư chính là phần nền lộ qua mây
    rgb = np.clip((a-(1-alpha[..., None])*np.array([0, .98, .01]))/np.maximum(alpha[..., None], .05), 0, 1); rgb[..., 1] = np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2]))
    rows, n = label((alpha > .3).sum(1) > 12); out = []
    for i in range(1, n+1):
        y = np.where(rows == i)[0]
        if len(y) < 40: continue
        y0, y1 = max(0, y[0]-6), y[-1]+10; x = np.where((alpha[y0:y1] > .1).any(0))[0]
        out.append(np.dstack([rgb, alpha])[y0:y1, x[0]:x[-1]+1])
    assert len(out) == 4, (name, len(out)); return out

def layer(src, plan, tone):
    """plan: (cụm, x trái, rộng, sâu nhất, lật), theo px của app"""
    out = np.zeros((H, W, 4), np.float32)
    for i, x, w, deep, flip in plan:
        b = src[i][:, ::-1] if flip else src[i]; b = b.copy(); b[..., :3] *= b[..., 3:]
        size = (round(w*Q), round((deep+5)*Q)); im = np.dstack([np.asarray(Image.fromarray(b[..., c]).resize(size, Image.LANCZOS)) for c in range(4)])
        im = np.clip(im[round(5*Q):], 0, 1); x0 = round(x*Q); h = min(H, im.shape[0]); w1 = min(W-x0, im.shape[1]); im = im[:h, :w1]     # mép trên phẳng nằm ngoài cửa sổ
        out[:h, x0:x0+w1] = im+out[:h, x0:x0+w1]*(1-im[..., 3:])
    rgb = out[..., :3]/np.maximum(out[..., 3:], 1e-4); mul, fade = tone
    return Image.fromarray((np.clip(np.dstack([rgb*np.array(mul), out[..., 3]*fade]), 0, 1)*255+.5).astype("uint8"))

BACK = [(3, 0, 530, 38, True), (1, 600, 550, 34, True), (0, 1120, 410, 40, True), (2, 1600, 470, 36, False)]          # hở trời quanh x = 560 và 1560, cùng chỗ hở với lớp trước
FRONT = [(0, 60, 480, 48, False), (3, 610, 520, 40, False), (2, 1060, 460, 54, True), (1, 1590, 470, 46, False)]

if __name__ == "__main__":
    out = sys.argv[1]
    for look, name, far in (("dark", "may-dem", ([.80, .88, 1.06], .85)), ("light", "may-sang", ([1.10, 1.13, 1.15], .80))):
        src = banks(name); layer(src, BACK, far).save(f"{out}/storm-back-{look}.png"); layer(src, FRONT, ([1, 1, 1], 1)).save(f"{out}/storm-front-{look}.png")
