"""Mây khi máy quá tải: bốn cụm mây thuỷ mặc trôi ngang, tách khỏi nền xanh, tô lại theo giờ đêm và ngày, xếp thưa vào lớp sau và lớp trước. usage: may.py <thư mục art>"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__)); Q = 2.2; W, H = 4554, 163          # 2070 x 74 px của app, vẽ ở 2.2x
INK = {"dark": ["#1B4656", "#3C7F8A", "#8FBDBF", "#E2EEE9"], "light": ["#4B6472", "#7C96A1", "#B9C9CE", "#FBFCFA"]}      # từ mực đậm tới nét sáng
SEE = {"dark": (.34, .60), "light": (.42, .72)}                                       # độ đậm của lớp sau và lớp trước

def strokes():
    a = np.asarray(Image.open(f"{HERE}/art/may.png").convert("RGB")).astype(np.float32)/255
    green = a[..., 1]-np.maximum(a[..., 0], a[..., 2]); alpha = np.clip(1-(green-.02)/.90, 0, 1); alpha[alpha < .05] = 0      # phần xanh dư chính là phần nền lộ qua mây
    rgb = np.clip((a-(1-alpha[..., None])*np.array([0, .98, .01]))/np.maximum(alpha[..., None], .05), 0, 1)
    gold = binary_dilation((rgb[..., 0]-rgb[..., 2] > .12) & (alpha > .3), iterations=4); lum = rgb @ np.array([.35, .3, .35]); keep = (alpha > .3) & ~gold       # đốm vàng: lấy màu mực quanh nó
    lum = np.where(gold, gaussian_filter(lum*keep, 14)/np.maximum(gaussian_filter(keep.astype(np.float32), 14), 1e-3), lum); out = []; h = a.shape[0]//4
    for i in range(4):
        l, m = lum[i*h:(i+1)*h], alpha[i*h:(i+1)*h]; y = np.where((m > .2).sum(1) > 8)[0]; x = np.where((m > .2).any(0))[0]; s = np.s_[max(0, y[0]-6):y[-1]+6, max(0, x[0]-6):x[-1]+6]; out.append((l[s], m[s]))
    return out

def layer(src, plan, look, see):
    """plan: (cụm, x trái, y trên, rộng, cao nhất), theo px của app"""
    out = np.zeros((H, W, 4), np.float32); ink = np.array([[int(c[i:i+2], 16)/255 for i in (1, 3, 5)] for c in INK[look]])
    for i, x, y, w, high in plan:
        l, m = src[i]; size = (round(w*Q), min(round(high*Q), round(w*Q*l.shape[0]/l.shape[1])))
        l, m = [np.clip(np.asarray(Image.fromarray(v.astype(np.float32)).resize(size, Image.LANCZOS)), 0, 1) for v in (l*m, m)]; l = np.clip(l/np.maximum(m, .02), 0, 1)
        rgb = np.dstack([np.interp(l, [.10, .32, .58, .88], ink[:, c]) for c in range(3)]); x0, y0 = round(x*Q), round(y*Q); assert y0+size[1] <= H and x0+size[0] <= W, (i, size)
        out[y0:y0+size[1], x0:x0+size[0]] = np.dstack([rgb, m*see])
    return Image.fromarray((np.clip(out, 0, 1)*255+.5).astype("uint8"))

BACK = [(2, 670, 2, 400, 42), (3, 1540, 6, 420, 44)]
FRONT = [(0, 70, 8, 560, 52), (1, 1080, 14, 500, 50)]

if __name__ == "__main__":
    src = strokes()
    for look in INK:
        for name, plan, see in (("back", BACK, SEE[look][0]), ("front", FRONT, SEE[look][1])): layer(src, plan, look, see).save(f"{sys.argv[1]}/storm-{name}-{look}.png")
