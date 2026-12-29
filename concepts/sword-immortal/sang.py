"""Bốn thời khắc cho cả hai giao diện, cảnh ban ngày, nét viền kiếm trên nền sáng, ao sen màu đêm xanh. usage: sang.py <thư mục art> (chạy sau mod_art.py và kiem_art.py)"""
import os, sys, glob
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, maximum_filter, median_filter
import mod_art as M, ghep as G, tien_canh as T, tien_nhan as N
OUT, Q, hexa, step = M.OUT, M.Q, M.hexa, M.step
PW, PH = 5280, 273; HOURS = ("dawn", "day", "dusk", "night"); SUN = (246, 63.7)
load = lambda n: np.asarray(Image.open(f"{OUT}/{n}.png").convert("RGBA")).astype(np.float32)/255
y, x = np.mgrid[0:PH, 0:PW].astype(np.float32)/Q
def tint(rgb, col, a): a = np.broadcast_to(a, rgb.shape[:2])[..., None]; return rgb*(1-a)+hexa(col)*a
def screen(rgb, col, a): return rgb+(1-rgb)*hexa(col)*np.broadcast_to(a, rgb.shape[:2])[..., None]
def strip(bk, on, hour, look):
    """Dải tranh trên hộp cmd-k: một quãng trời núi không có người, chừa chỗ cho kiếm."""
    f = bk[..., :3]*(1-on[..., 3:])+on[..., :3]*on[..., 3:]; x0 = round(470*Q); Image.fromarray((np.clip(f, 0, 1)*255).astype("uint8")).crop((x0, 60, x0+1404, 232)).save(f"{OUT}/launch-{hour}-{look}.png")
def dark(hour):
    """Đêm là bản đã duyệt; giờ khác chỉ ngả màu ở chân trời và nền trời, cảnh vẫn là đêm tiên."""
    bk, fr, on = load("back-night-dark")[..., :3], load("front-night-dark"), load("front-night-dark-on"); low = np.exp(-((y-78)/26)**2); top = 1-step(0, 70, y)
    if hour == "dawn": bk = screen(screen(bk, "#D9738C", low*.42), "#5A4FA8", top*.22); g = np.array([1.10, .97, 1.0])
    elif hour == "day": bk = screen(screen(bk, "#4FB3C4", low*.38), "#2F6FB0", top*.34); g = np.array([1.06, 1.12, 1.10])
    else: bk = screen(screen(bk, "#E08A46", low*.46), "#7A3F8E", top*.26); g = np.array([1.14, .98, .92])
    for f in (fr, on): f[..., :3] = np.clip(f[..., :3]*g, 0, 1)
    M.save(bk, f"back-{hour}-dark"); M.save(bk, f"back-{hour}-dark-on"); M.save(fr, f"front-{hour}-dark"); M.save(on, f"front-{hour}-dark-on"); strip(bk, on, hour, "dark")
SKY = {"day": ["#86C5D8", "#B9E0E2", "#F3EED6"], "dawn": ["#BFCBEE", "#F0CFD8", "#FCE6C4"], "dusk": ["#9A8FCF", "#E8A5A6", "#FAD39A"], "night": ["#3C4887", "#6474B2", "#A3B2D6"]}
def light():
    a = Image.open(f"{G.ART}/nen-ngay.png").convert("RGB"); hh = round(a.width*PH/(PW/2)); y0 = round(.475*a.height)
    half = np.asarray(a.crop((0, y0, a.width, y0+hh)).resize((PW//2, PH), Image.LANCZOS)).astype(np.float32)/255; ref = np.asarray(a.crop((0, round(.55*a.height), a.width, round(.57*a.height)))).reshape(-1, 3).mean(0)/255
    img = np.concatenate([half, half[:, ::-1]], 1); drop = gaussian_filter(np.maximum(ref[0]-img[..., 0], (ref[2]-img[..., 2])*.7), (1, 1.5)); hot = np.maximum.accumulate(np.clip((drop-.05)/.06, 0, 1)*(y > 14), 0)
    ridge = np.array([np.argmax(hot[:, i] > .6) if hot[:, i].max() > .6 else PH*.7 for i in range(PW)], np.float32); ridge = gaussian_filter1d(median_filter(ridge, 13, mode="wrap"), 1.2); al = step(-2, 4, np.arange(PH)[:, None]-ridge[None])
    m = np.clip((img-.5)*1.10+.47, 0, 1); n = T.noise(5, 150, 12, 2.3, (PH, PW)); n2 = T.noise(6, 60, 9, 2.1, (PH, PW)); d = np.hypot(x-SUN[0], y-SUN[1])
    hero = M.key(np.asarray(Image.open(f"{G.ART}/kiem-tien.png").convert("RGB")).astype(np.float32)/255); hero = M.cape(hero); h = G.fit(hero, round(M.HERO_H*Q)); h[..., :3] = np.clip(h[..., :3]*1.12+.01, 0, 1)
    pad = np.zeros((PH, PW, 4), np.float32); G.paste(pad, h, round(M.HERO_X*Q), round(M.HERO_Y*Q)); rim = np.clip(gaussian_filter(maximum_filter(pad[..., 3], 3), .6)-pad[..., 3], 0, 1)*.8
    for hour in HOURS:
        s = SKY[hour]; stops = [(0, s[0]), (46, s[1]), (84, s[2]), (124, s[2])]; bk = np.stack([np.interp(y[:, 0], [v[0] for v in stops], [hexa(v[1])[i] for v in stops]) for i in range(3)], -1)[:, None]*np.ones((1, PW, 1)); night = hour == "night"
        bk = tint(bk, "#FFFFFF" if not night else "#8F9FD6", step(.5, 2.2, n)*(.46 if not night else .30)*step(0, 16, y)*(1-step(70, 100, y)))      # mây mỏng
        bk = tint(bk, "#FFF6DC" if not night else "#DCE4FF", np.exp(-np.clip(d-46, 0, None)/34)*(.62 if not night else .4))                      # quầng sáng sau người
        bk = T.dust(bk.astype(np.float32), (step(.6, 2, n2)*.012+.002)*(1-step(60, 95, y))+np.exp(-np.clip(d-50, 0, None)/40)*.028, 41, 1.1)
        g = {"day": (1, 1, 1), "dawn": (1.04, .95, .98), "dusk": (1.03, .88, .86), "night": (.44, .52, .78)}[hour]; fr = np.dstack([np.clip(m*np.array(g), 0, 1), al]).astype(np.float32); on = fr.copy()
        glow = np.broadcast_to(hexa("#FFF1C9"), (PH, PW, 3)); G.put(fr, glow, (rim).astype(np.float32)); hp = pad.copy(); hp[..., :3] *= np.array(g)*.35+.65; G.put(fr, hp[..., :3], hp[..., 3])
        mist = (np.exp(-((y-119)/9)**2)*np.clip(.55+.25*n2, 0, 1)*.6).astype(np.float32); fog = np.broadcast_to(hexa("#FFFFFF" if not night else "#8C9ACB"), (PH, PW, 3)); G.put(fr, fog, mist); G.put(on, fog, mist)
        M.save(bk, f"back-{hour}-light"); M.save(bk, f"back-{hour}-light-on"); M.save(fr, f"front-{hour}-light"); M.save(on, f"front-{hour}-light-on"); strip(bk, on, hour, "light")
def tomb():
    """Cùng dáng núi với bản tối (kéo từng cột cho khớp), nên các mũi kiếm cắm đúng chỗ ở cả hai."""
    X0, W, Y0, H = 505, 168, 40, 84; box = (slice(round(Y0*Q), round((Y0+H)*Q)), slice(round(X0*Q), round((X0+W)*Q))); full = load("front-day-light-on"); c = full[:, box[1]]; want = load("trung-dark"); n = want.shape[1]; xx = np.arange(n)/Q
    raw = load("front-night-dark-on")[box]; top = lambda al: np.array([np.argmax(al[:, j] > .5) for j in range(al.shape[1])], float); go = gaussian_filter1d(top(c[..., 3])-round(Y0*Q)-top(raw[..., 3]), 2); o = np.zeros_like(want)
    for j in range(n):
        r = np.clip(np.arange(want.shape[0])+round(Y0*Q)+int(round(go[j])), 0, full.shape[0]-1); o[:, j] = c[r, j]
    yy = np.arange(want.shape[0])[:, None]/Q; o[..., 3] *= step(4, 52, xx)[None]*(1-step(W-52, W-4, xx))[None]*(1-step(60, 82, yy)*.7); M.save(o, "trung-light"); o[..., :3] *= np.array([.44, .52, .78]); M.save(o, "trung-night")
def ink():
    """Trên trời sáng lưỡi kiếm trắng sẽ chìm: mỗi dáng có một nét mực và bóng mờ nằm dưới kiếm, dùng chung cho mọi màu."""
    for p in sorted(glob.glob(f"{OUT}/*-azure.png")):
        pose, shape = os.path.basename(p)[:-4].split("-")[:2]
        if pose not in ("kiem", "dung", "nghieng", "cam") and not pose.startswith("xoay"): continue
        a = load(os.path.basename(p)[:-4])[..., 3]; a = step(.72, .96, a) if pose[:4] in ("nghi", "xoay") else step(.25, .7, a)
        line = np.clip(gaussian_filter(maximum_filter(a, 5), .8), 0, 1)*(.85 if pose != "cam" else .55); soft = np.clip(gaussian_filter(a, 5)*1.2, 0, 1)*.32; o = np.maximum(line, soft); M.save(np.dstack([np.broadcast_to(hexa("#22305A"), a.shape+(3,)), o]), f"vien-{pose}-{shape}")
    for p in glob.glob(f"{OUT}/kite-*-dark-?.png"):
        a = load(os.path.basename(p)[:-4]); big = p.endswith("-l.png"); s = step(.8, .98, a[..., 3]); line = np.clip(gaussian_filter(maximum_filter(s, 5 if big else 3), .7), 0, 1)*(.8 if big else .7); o = np.dstack([np.broadcast_to(hexa("#22305A"), s.shape+(3,)), line]).astype(np.float32); G.put(o, a[..., :3], a[..., 3]); M.save(o, os.path.basename(p)[:-4].replace("-dark-", "-light-"))
def pond():
    a = load("pond-dark"); v = a[..., :3].max(-1, keepdims=True); base = hexa("#0C0D0F"); gold = step(.35, .6, a[..., 0]-a[..., 2])*step(.3, .5, a[..., 1]); red = np.clip((a[..., 0]-base[0])*2.6, 0, 1)      # nước đỏ sơn mài thành nước đêm xanh, vụn vàng giữ nguyên
    water = base+(hexa("#1F6A80")-base)*red[..., None]; a[..., :3] = water*(1-gold[..., None])+a[..., :3]*gold[..., None]; M.save(a, "pond-dark")
    for p in glob.glob(f"{OUT}/lantern-*-dark-?.png"): Image.open(p).save(p.replace("-dark-", "-light-"))
    Image.open(f"{OUT}/letter-dark.png").save(f"{OUT}/letter-light.png")
if __name__ == "__main__":
    for look in ("dark", "light"):
        if os.path.exists(f"{OUT}/moon-15-{look}.png"): os.replace(f"{OUT}/moon-15-{look}.png", f"{OUT}/moon-{look}.png")
    import multiprocessing as mp
    with mp.get_context("fork").Pool(4) as p: r = [p.apply_async(dark, (h,)) for h in ("dawn", "day", "dusk")]+[p.apply_async(light), p.apply_async(ink), p.apply_async(pond)]; [q.get() for q in r]
    tomb(); strip(load("back-night-dark")[..., :3], load("front-night-dark-on"), "night", "dark")
    for g in ("tail-*", "egret-*", "moon-[0-9]*", "sun-*-dark*"): [os.remove(p) for p in glob.glob(f"{OUT}/{g}.png")]
