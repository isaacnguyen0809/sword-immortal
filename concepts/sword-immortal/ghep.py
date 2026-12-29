"""Ghép tranh tạo bằng model ảnh thành dải nền và nhân vật của app. usage: ghep.py <thư mục ra>
Đọc art/<tên>.png (nhân vật trên nền xanh lá hoặc hồng thuần) và art/nen.png; tách nền, thêm hào quang theo trạng thái, xếp vào dải 1440 x 132."""
import math, sys, os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter, minimum_filter
import tien_nhan as N, scene
S, W, H = 2, 1440, 132; ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art")
hexa = N.hexa
def step(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def load(name): return np.asarray(Image.open(f"{ART}/{name}.png").convert("RGB")).astype(np.float32)/255
def cut(name):
    """Tách nền màu thuần: độ phủ lấy từ độ trội của màu nền, rồi khử ánh màu nền trên viền."""
    a = load(name); bg = np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), 0); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if bg[1] > .5 > bg[0]: ex, full = g-np.maximum(r, b), bg[1]-max(bg[0], bg[2])                                  # xanh lá
    else: ex, full = np.minimum(r, b)-g, min(bg[0], bg[2])-bg[1]                                                   # hồng
    al = np.clip(1-ex/full, 0, 1); al = step(.10, .92, al); c = np.clip((a-bg*(1-al[..., None]))/np.maximum(al[..., None], .06), 0, 1)
    if bg[1] > .5 > bg[0]: c[..., 1] = np.minimum(c[..., 1], np.maximum(c[..., 0], c[..., 2])+.02)
    else: k = np.minimum(c[..., 0], c[..., 2]); d = np.clip(k-c[..., 1]-.04, 0, None); c[..., 0] -= d; c[..., 2] -= d
    ys, xs = np.where(al > .2); return np.dstack([c, al])[ys.min():ys.max()+1, xs.min():xs.max()+1]
def fit(a, h):
    """Thu nhỏ có alpha nhân sẵn, rồi làm nét nhẹ để tóc và nét mực không bị mờ."""
    w = max(1, round(a.shape[1]*h/a.shape[0])); p = a.copy(); p[..., :3] *= p[..., 3:]; r = np.stack([np.asarray(Image.fromarray(p[..., i]).resize((w, h), Image.LANCZOS)) for i in range(4)], -1); r = np.clip(r, 0, 1)
    c = np.where(r[..., 3:] > 1e-3, r[..., :3]/np.maximum(r[..., 3:], 1e-3), 0); s = np.clip(c+.55*(c-np.stack([gaussian_filter(c[..., i], 1) for i in range(3)], -1)), 0, 1); return np.dstack([s, r[..., 3]])
def put(dst, rgb, al):
    o = al+dst[..., 3]*(1-al); dst[..., :3] = np.where(o[..., None] > 1e-4, (rgb*al[..., None]+dst[..., :3]*(dst[..., 3]*(1-al))[..., None])/np.maximum(o, 1e-4)[..., None], 0); dst[..., 3] = o
def paste(dst, a, x, y):
    h, w = a.shape[:2]; y0, x0, y1, x1 = max(y, 0), max(x, 0), min(y+h, dst.shape[0]), min(x+w, dst.shape[1]); dst[y0:y1, x0:x1] = a[y0-y:y1-y, x0-x:x1-x]
def halo_layer(st, R):
    """Hào quang của tien_nhan (kiểu B), bán kính R px thật."""
    n = 140; body, _ = N.halo((n/2, n/2), st, "B"); return fit(N.svg(f'<svg width="{n}" height="{n}">{body}</svg>', n, n, 6), round(n*R/47))
def sprite(fig, st, h, head, R, light=1.0, edge=None):
    """Sprite RGBA có lề: quầng sáng, hào quang sau đầu, viền sáng, rồi nhân vật. head: tâm đầu theo tỉ lệ khung hình đã cắt."""
    f = fit(fig, h); m = round(max(R*1.7, 26)); A = np.zeros((h+2*m, f.shape[1]+2*m, 4), np.float32); F = np.zeros_like(A); F[m:m+h, m:m+f.shape[1]] = f; g = hexa(N.HALO[st]); al = F[..., 3]; full = np.broadcast_to(g, F[..., :3].shape); k = .35 if st == "idle" else 1
    put(A, full, np.clip(gaussian_filter(al, 9)*.34*k, 0, .6)); hl = halo_layer(st, R); hy, hx = round(m+head[1]*h-hl.shape[0]/2), round(m+head[0]*f.shape[1]-hl.shape[1]/2); L = np.zeros_like(A); paste(L, hl, hx, hy)
    put(A, full, np.clip(gaussian_filter(L[..., 3], R*.16)*.9+gaussian_filter(L[..., 3], R*.42)*.6, 0, .75)*k); put(A, L[..., :3], L[..., 3]*(1 if st != "idle" else .55))
    rim = np.clip(gaussian_filter(maximum_filter(al, 3), .7)-al, 0, 1); put(A, np.broadcast_to(hexa(edge or N.mix(N.HALO[st], "#FFFFFF", .45)), F[..., :3].shape), rim*(.85 if st != "idle" else .3))
    F[..., :3] = np.clip(F[..., :3]*light, 0, 1); put(A, F[..., :3], al*(1 if st != "idle" else .82)); return A, m

# trạng thái, ảnh, tâm x, tâm y (px giao diện), chiều cao người, tâm đầu trong ảnh đã cắt, bán kính hào quang theo chiều cao, độ sáng, lật
CAST = [("asks", "hoi", 548, 64, 120, (.50, .09), .125, 1.05), ("finished", "xong", 696, 64, 92, (.50, .145), .165, 1.0), ("working", "bay", 850, 44, 70, (.644, .16), .20, 1.35), ("blocked", "chan", 1000, 66, 112, (.50, .175), .185, 1.35), ("working", "thu", 1150, 50, 86, (.555, .115), .125, 1.25), ("idle", "nghi", 1300, 88, 50, (.25, .11), .19, .9)]
def band(crop, bright=1.0):
    """crop = (y đầu, y cuối) theo tỉ lệ chiều cao ảnh nền; ảnh được kéo đủ bề ngang 1440."""
    a = Image.open(f"{ART}/nen.png").convert("RGB"); h = round(crop[0]*a.height); hh = round(a.width*H/W); img = np.asarray(a.crop((0, h, a.width, h+hh)).resize((W*S, H*S), Image.LANCZOS)).astype(np.float32)/255*bright
    y = (np.arange(H*S)+.5)[:, None]/S; k = step(110, 131.5, y)[..., None]; return img*(1-k)+hexa("#0C0D0F")*k
def compose(img, cast):
    y, x = np.mgrid[0:H*S, 0:W*S].astype(np.float32)/S; signs = ""
    for st, name, cx, cy, h, head, r, light in cast:
        if st == "finished": img = img+(hexa("#9DF5C6")-img)*(np.exp(-((x-cx)/9)**2)*(1-step(cy, cy+h*.45, y))*.38)[..., None]
        f = cut(name); a, m = sprite(f, st, h*S, head, h*S*r, light); N.lay(img, a, round(cx*S-a.shape[1]/2), round(cy*S-a.shape[0]/2)); w = h*f.shape[1]/f.shape[0]; hx, hy = cx-w/2+head[0]*w, cy-h/2+head[1]*h
        if st == "asks": signs += scene.talisman(cx-w/2+.735*w, cy-h/2+.085*h, .88, "?", False)
        if st == "blocked": signs += scene.talisman(hx+h*.37, hy+2, .88, "!", True)
        if st == "finished": signs += f'<circle cx="{hx+h*r+7}" cy="{hy-h*r+3}" r="4.6" fill="#7DB95B" stroke="#0C0D0F" stroke-width="1.4"/>'
    l = N.svg(signs, W, H, S); g = l.copy(); g[..., 3] = np.clip(gaussian_filter(l[..., 3], 7)*.7, 0, 1); g[..., :3] = np.stack([gaussian_filter(l[..., i]*l[..., 3], 7) for i in range(3)], -1)/np.maximum(gaussian_filter(l[..., 3], 7), 1e-4)[..., None]; N.lay(img, np.clip(g, 0, 1), 0, 0); N.lay(img, l, 0, 0); return img
if __name__ == "__main__":
    out = sys.argv[1]; y0 = float(sys.argv[2]) if len(sys.argv) > 2 else .408; save = lambda a, n: Image.fromarray((np.clip(a, 0, 1)*255+.5).astype("uint8")).save(f"{out}/{n}.png")
    save(compose(band((y0, 1), 1.18).copy(), CAST), "dai-art"); a, _ = sprite(cut("hoi"), "asks", 200, (.50, .09), 25); save(a, "sp-art")
    scene.band = lambda look: '<img src="dai-art.png" width="1440" height="132" style="display:block">'; scene.furnace = lambda look: '<img src="lo-dem.png" width="330" height="96" style="display:block">'; scene.figure = lambda *a: '<image href="sp-art.png" x="-14" y="-14" width="148" height="148"/>'
    open(f"{out}/app-art.html", "w", encoding="utf-8").write(scene.app("dark"))
