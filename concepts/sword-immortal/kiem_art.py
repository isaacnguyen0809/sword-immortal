"""Kiếm và kiếm quang cho mod, mỗi thứ một lớp. usage: kiem_art.py <thư mục art bản thử>. Khung 230 x 230, tâm (115, 115)."""
import sys, os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import mod_art as M, ghep as G
OUT, N, U = M.OUT, 288, 288/230
SHAPES = ["flute", "diamond", "carp", "butterfly", "swallow", "star"]      # tên hình của mod; mỗi tên một kiếm quang: thẳng, rồng, song kiếm, lông vũ, sen, sóng
CUT = [268, 258, 236, 268, 255, 262]
TILT = 11.0
TIP = [(480, 222), (484, 222), (473, 188), (490, 200), (492, 198), (492, 198)]
def split(a, i):
    """Chuôi và lưỡi về một lớp, kiếm quang về lớp kia."""
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)*(512/a.shape[1]); s = M.step(CUT[i]-5, CUT[i]+5, x)
    if i == 0: s = np.where((x > 215) & (y > 284), 1, s)
    if i == 1: s = np.where(y < 236, np.where(x < 302, 0, s), s)
    low = y > 214+.2*(475-x)      # thanh dưới của song kiếm: bỏ, một phiên chỉ là một kiếm
    if i == 2: s = np.where(low, 0, s)
    if i == 3: s = np.where((x < 312) & (y < 226), 0, s)
    if i == 4: s = np.where(((x < 292) & (y < 233)) | ((x < 279) & (y > 257)), 0, s)
    if i != 2: s = np.where((x < 306) & (y < TIP[i][1]+.2*(TIP[i][0]-x)-10), 0, s)      # quang tràn lên trên chuôi
    sw, li = a.copy(), a.copy(); sw[..., 3] *= s; li[..., 3] *= np.where(s >= 1, 0, 1-s)
    if i == 2: li[..., 3] *= np.where(low, 1-M.step(135, 212, x), 1)
    return sw, li
def join(a, sw, i, lit):
    """Kiếm lúc bay: đoạn quang sát chuôi dính liền vào kiếm và một luồng sáng chảy qua chuôi tới hộ thủ, nên quang có mờ đi cũng không hở."""
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)*(512/a.shape[1]); d = (y-(TIP[i][1]+.2*(TIP[i][0]-x)))*.98; c = CUT[i]
    core = np.exp(-(d/7.5)**2)*M.step(c-75, c-5, x)*(1-M.step(c+58, c+92, x))*.95; hot = np.exp(-(d/3.2)**2)[..., None]*.65; o = np.dstack([M.hexa(lit)*(1-hot)+hot, core]).astype(np.float32)
    near = a.copy(); near[..., 3] *= M.step(c-85, c-15, x)*(1-M.step(c, c+8, x))*(1-M.step(16, 26, np.abs(d))); G.put(o, near[..., :3], near[..., 3]); G.put(o, sw[..., :3], sw[..., 3]); return o
def turn(a, deg, k, cx, cy, wide=1.0):
    """Xoay thuận chiều kim đồng hồ `deg` quanh (cx, cy) của hình, phóng `k`, đặt vào giữa khung. `wide`: bề ngang thân kiếm so với chiều dài."""
    S = 3; t = np.radians(deg); c, s = np.cos(t), np.sin(t); T = np.radians(-TILT); u = np.array([np.cos(T), np.sin(T)]); v = np.array([-u[1], u[0]]); W = np.outer(u, u)+wide*np.outer(v, v); A = np.linalg.inv(np.array([[c, -s], [s, c]]) @ W * (k*U*S)); n = N*S; m = n/2
    p = a.copy(); p[..., :3] *= p[..., 3:]; ch = [np.asarray(Image.fromarray(p[..., i]).transform((n, n), Image.AFFINE, (A[0, 0], A[0, 1], cx-A[0, 0]*m-A[0, 1]*m, A[1, 0], A[1, 1], cy-A[1, 0]*m-A[1, 1]*m), Image.BICUBIC).resize((N, N), Image.LANCZOS)) for i in range(4)]; o = np.clip(np.dstack(ch), 0, 1); o[..., :3] = np.clip(o[..., :3]/np.maximum(o[..., 3:], 1e-3), 0, 1); return o
def over(*ls):
    o = np.zeros((N, N, 4), np.float32)
    for l in ls: G.put(o, l[..., :3], l[..., 3])
    return o
def aura(a, col, r, k):
    g = np.clip(gaussian_filter(a[..., 3], r)*k, 0, 1); return np.dstack([np.broadcast_to(M.hexa(col), (N, N, 3)), g]).astype(np.float32)
def small(a, n): p = a.copy(); p[..., :3] *= p[..., 3:]; q = np.dstack([np.asarray(Image.fromarray(p[..., i]).resize((n, n), Image.LANCZOS)) for i in range(4)]); q = np.clip(q, 0, 1); q[..., :3] = np.clip(q[..., :3]/np.maximum(q[..., 3:], 1e-3), 0, 1); return q
ANGLES = [18, 36, 54, 72, 109]
def ghost(li, i, lit):
    """Linh ảnh sau thân kiếm: hình rồng, sen, sóng... giữ nguyên chiều, để kiếm đứng lên vẫn nhận ra là thanh nào."""
    f = li.shape[1]/512; y, x = np.mgrid[0:li.shape[0], 0:li.shape[1]].astype(np.float32)/f; li = li.copy(); d = np.abs(y-(TIP[i][1]+.2*(TIP[i][0]-x)))
    near = 1-M.step(26, 38, d) if i == 1 else 1                  # rồng: chỉ vệt nối với chuôi tan dần, đầu rồng nằm ngay phía trên thì giữ nguyên
    li[..., 3] *= 1-M.step(CUT[i]-75, CUT[i]-8, x)*near
    ys, xs = np.where(li[..., 3] > .12); w, h = xs.max()-xs.min(), ys.max()-ys.min(); mx, my = (xs.min()+xs.max())/2, (ys.min()+ys.max())/2
    if i == 0: g = turn(li, 90+TILT, 128/w, mx, my+6/(128/w), 1.5)
    else: k = min(142/w, 104/h); g = turn(li, 0 if i != 3 else -14, k, mx, my-14/k, 1.1)      # cả hình nằm gọn trong khung, tâm ở giữa lưỡi kiếm
    g[..., :3] = g[..., :3]*.8+M.hexa(lit)*.2; return g
def soft(m):
    """Tan dần về mép khung: không chỗ nào bị cắt thẳng."""
    e = np.arange(N)/U; s = M.step(1, m, e)*(1-M.step(230-m, 229, e)); return s[:, None]*s[None]
def one(job):
    i, pig = job; col = M.PIG[pig]; lit = "#%02X%02X%02X" % tuple(round(255*(v+(1-v)*.35)) for v in M.hexa(col)); sheet = np.asarray(Image.open(f"{G.ART}/kiemquang.png").convert("RGB")).astype(np.float32)/255; h, w = sheet.shape[:2]; r, c = i//3, i % 3
    a = M.dye(M.key(sheet[r*h//2:(r+1)*h//2, c*w//3:(c+1)*w//3]), col); a[..., :3] = np.clip(a[..., :3]*1.12+.03, 0, 1); sw, li = split(a, i); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)*(512/a.shape[1]); grip = (M.step(CUT[i]+2, CUT[i]+8, xx)*(1-M.step(CUT[i]+54, CUT[i]+62, xx))*(np.abs(yy-(TIP[i][1]+.2*(TIP[i][0]-xx))) < 12))[..., None]*.5; sw[..., :3] = np.clip(sw[..., :3]*(1-grip)+(M.hexa(lit)*1.12)*grip, 0, 1)      # chuôi sáng lên cho khỏi chìm vào trời
    a[..., 3] = np.maximum(sw[..., 3], li[..., 3]); f = a.shape[1]/512
    ys, xs = np.where(a[..., 3] > .3); cx, cy = (xs.min()+xs.max())/2, (ys.min()+ys.max())/2; k = 224/(xs.max()-xs.min()); ys, xs = np.where((sw[..., 3] > .3) & (np.arange(a.shape[1])[None] > CUT[i]*f)); sx = (xs.min()+xs.max())/2; sy = (TIP[i][1]+.2*(TIP[i][0]-sx/f))*f; long = xs.max()-xs.min(); ku = (150 if i == 0 else 168)/long      # kiếm thẳng có tua dài, thu lại cho tua khỏi chạm mép
    n = f"{SHAPES[i]}-{pig}"; fly = join(a, sw, i, lit); fs = turn(fly, 0, k, cx, cy, 1.25); fw = li.copy(); fw[..., 3] *= 1-M.step(CUT[i]-170, CUT[i]-70, np.arange(a.shape[1])[None]/f); fw = np.dstack([gaussian_filter(v, 1.2) for v in np.moveaxis(turn(fw, 0, k, cx, cy, 1.1), 2, 0)]); fw[..., 3] *= M.step(0, 16, np.arange(N)/U)[None]; M.save(fw, f"gio-{n}"); left = M.step(0, 16, np.arange(N)/U)[None]; fl = turn(li, 0, k, cx, cy, 1.1); fq = over(aura(fl, lit, 7, .6), fl); fq[..., 3] *= left; M.save(fs, f"kiem-{n}"); M.save(fq, f"quang-{n}")
    up = M.gild(turn(sw, 90+TILT, ku, sx, sy, 1.5), 3, .5); gh = ghost(li, i, lit); up[..., 3] *= soft(14); M.save(up, f"dung-{n}")
    g2 = gh.copy(); g2[..., 3] *= .92; M.save(over(aura(up, col, 20, 2.6), aura(gh, lit, 8, .8), g2, aura(up, lit, 9, 1.3), aura(up, lit, 3, .8))*np.dstack([np.ones((N, N, 3)), soft(12)]), f"minh-{n}")
    ln = M.gild(turn(sw, 90+TILT+38, ku*.96, sx, sy, 1.5), 3, .5); g3 = gh.copy(); g3[..., 3] *= 0 if i == 0 else .34; M.save(over(aura(ln, col, 18, 1.2), g3, aura(ln, lit, 6, .7), ln)*np.dstack([np.ones((N, N, 3)), soft(14)]), f"nghieng-{n}")
    yy = np.arange(N)[:, None]/U; cam = up.copy(); gray = cam[..., :3].mean(-1, keepdims=True); cam[..., :3] = cam[..., :3]*.7+gray*.3*np.array([.85, .97, 1.08]); cam[..., 3] *= 1-M.step(158, 186, yy); M.save(np.clip(cam, 0, 1), f"cam-{n}")
    for deg in ANGLES:                                           # xoay đều quanh một điểm đi dần từ giữa cả vệt về giữa thân kiếm
        s = min(deg/90, 1); px, py, z, wd = cx+(sx-cx)*s, cy+(sy-cy)*s, k+(ku-k)*s, 1.25+.25*s; t = turn(fly if deg < 60 else sw, deg+TILT*s, z, px, py, wd); q = turn(li, deg+TILT*s, z, px, py, 1.1); q[..., 3] *= max(0, 1-s*1.15); M.save(over(aura(t, lit, 8, .7), q, M.gild(t, 3, .4))*np.dstack([np.ones((N, N, 3)), soft(16)]), f"xoay{deg}-{n}")
    whole = over(fq, fs); M.save(whole, f"kite-{n}-dark-l"); M.save(small(whole, 150), f"kite-{n}-dark-s"); ic = turn(sw, -45+TILT, 232/long, sx, sy, 2.3); steel = np.clip(1-(ic[..., :3].max(-1)-ic[..., :3].min(-1))*4, 0, 1)[..., None]*.62; ic[..., :3] = ic[..., :3]*(1-steel)+M.hexa(lit)*ic[..., :3].max(-1, keepdims=True)*1.15*steel; ic = np.clip(ic, 0, 1); M.save(small(over(aura(ic, lit, 10, 1.1), M.gild(ic, 5, .8)), 84), f"kite-{n}-dark-a")
def tomb():
    """Kiếm trủng: một ngọn núi lấy từ chính nền, và chỗ cắm từng thanh kiếm cũ trên sườn. Ghi trung.json: x, y của mũi, từ góc trái trên."""
    import json
    Q = 2.2; X0, W, Y0, H = 505, 168, 40, 84; f = np.asarray(Image.open(f"{OUT}/front-night-dark-on.png").convert("RGBA")).astype(np.float32)/255; c = f[round(Y0*Q):round((Y0+H)*Q), round(X0*Q):round((X0+W)*Q)].copy(); x = np.arange(c.shape[1])/Q; al = c[..., 3].copy(); top = np.array([np.argmax(al[:, j] > .5) for j in range(c.shape[1])])/Q
    c[..., 3] *= (M.step(0, 26, x)*(1-M.step(W-26, W, x)))[None]; c[..., :3] = np.clip(c[..., :3]*1.12, 0, 1); M.save(c, "trung-dark"); M.save(c, "trung-light")
    base = np.asarray(Image.open(f"{OUT}/dung-flute-indigo.png").convert("RGBA")).astype(np.float32)/255; im = Image.fromarray((base*255).astype("uint8"))
    for i, d in enumerate((-13, 3, 15)):
        a = np.asarray(im.rotate(d, Image.BICUBIC)).astype(np.float32)/255; g = a[..., :3].mean(-1, keepdims=True); a = a.copy(); a[..., :3] = np.clip(g*np.array([.74, .84, .88])*.95, 0, 1); a = M.gild(a, 3, .55); M.save(small(a, 120), f"co-{i}")
    peak = W/2; order = sorted(range(11), key=lambda i: abs(i-5)); json.dump([[round(24+i*(W-48)/10, 1), round(float(top[min(len(top)-1, round((24+i*(W-48)/10)*Q))]), 1)] for i in order], open("trung.json", "w"))
if __name__ == "__main__":
    import multiprocessing as mp
    with mp.get_context("fork").Pool(5) as p: p.map(one, [(i, g) for i in range(6) for g in M.PIG])
    tomb()
