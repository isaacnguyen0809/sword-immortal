"""Cảnh trời đêm, kiếm tiên, trăng, đan dược và lá bùa, cùng tên file và kích thước với tranh Kite Herder. usage: mod_art.py <thư mục art>"""
import sys, math, os, colorsys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, maximum_filter
OUT = os.path.abspath(sys.argv[1]); import tempfile; sys.argv[1:] = [tempfile.mkdtemp()]
import ghep as G, scene, tien_nhan as N
from ghep import hexa, step, fit
PIG = dict(vermilion="#D8452F", indigo="#4A67C8", ochre="#E2A02C", verdigris="#2F9A8E", violet="#8A5FD0", peach="#E0709A", azure="#46A3D6", leaf="#7DB046")
Q = 2.2; HAND = (287, 8.6); HERO_X, HERO_H, HERO_Y = 191.0, 109.0, 14.5
def save(a, n): Image.fromarray((np.clip(a, 0, 1)*255+.5).astype("uint8")).save(f"{OUT}/{n}.png", optimize=False, compress_level=6)
def key(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; al = step(.10, .90, np.clip(1-(g-np.maximum(r, b)), 0, 1)); c = np.clip((a-np.array([0, 1, 0])*(1-al[..., None]))/np.maximum(al[..., None], .06), 0, 1); c[..., 1] = np.minimum(c[..., 1], np.maximum(c[..., 0], c[..., 2])+.02); return np.dstack([c, al]).astype(np.float32)
def dye(a, col):
    """Chỉ phần men lam đổi màu; vàng và ngọc trắng giữ nguyên."""
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; v = a[..., :3].max(-1); m = a[..., :3].min(-1); blue = step(.08, .24, (b-r)*(b >= g-.02)/np.maximum(v, .05))*step(.12, .30, (v-m)/np.maximum(v, .05)); base = hexa(col); t = v/.80
    s = np.where((t < 1)[..., None], base*np.clip(t, 0, 1)[..., None]**1.05, base+(1-base)*np.clip((t-1)*1.6+(m/np.maximum(v, .05)-.25)*.6, 0, .8)[..., None]); s = s+(1-s)*(np.clip(m-.32, 0, 1)*.9)[..., None]
    o = a.copy(); o[..., :3] = a[..., :3]*(1-blue[..., None])+s*blue[..., None]; return o
def gild(a, w=3, k=.8):
    al = a[..., 3]; e = np.clip(gaussian_filter(maximum_filter(al, w), .5)-al, 0, 1)*k; o = al+e*(1-al); return np.dstack([(a[..., :3]*al[..., None]+hexa("#E9C672")*(e*(1-al))[..., None])/np.maximum(o, 1e-4)[..., None], o])
def cape(hero):
    """Tranh gốc cắt ngang áo choàng ở mép trái: xé mép đó thành từng dải vải bay, dài ngắn khác nhau, thay cho một đường thẳng."""
    h, w = hero.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32)/h; v = y+x*.32; e = .085+.055*np.sin(v*41)+.035*np.sin(v*97+1.3)+.018*np.sin(v*211+.4); o = hero.copy(); o[..., 3] *= step(0, .035, x-np.clip(e, .012, .2)); return o
def land():
    """Hai tờ: trời ở sau trăng, núi mây và kiếm tiên ở trước. Rộng 2400, nối vòng được."""
    PW, PH = 5280, 273; a = Image.open(f"{G.ART}/nen-nui.png").convert("RGB"); hh = round(a.width/1200*PH/Q); y0 = round(.236*a.height)
    half = np.asarray(a.crop((0, y0, a.width, y0+hh)).resize((PW//2, PH), Image.LANCZOS)).astype(np.float32)/255; img = np.concatenate([half, half[:, ::-1]], 1); y, x = np.mgrid[0:PH, 0:PW].astype(np.float32)/Q
    lum = gaussian_filter(img.max(-1), (2, 5)); sky = lum[:20].mean(); hot = np.maximum.accumulate(np.clip((lum-sky-.035)/.05, 0, 1), 0); ridge = np.array([np.argmax(hot[:, i] > .6) if hot[:, i].max() > .6 else PH*.6 for i in range(PW)], np.float32); ridge = gaussian_filter1d(ridge, 3); al = step(-2, 5, np.arange(PH)[:, None]-ridge[None])
    m = np.clip(img*1.75, 0, 1); m = m+(1-m)*(hexa("#2C6C86")*(np.exp(-((y-104)/26)**2)*.34)[..., None]); rng = np.random.default_rng(3)
    stops = [(0, "#070A1C"), (30, "#101A3E"), (62, "#1D3A62"), (92, "#2F6A7C"), (124, "#0C0D0F")]; bk = np.stack([np.interp(y[:, 0], [s[0] for s in stops], [hexa(s[1])[i] for s in stops]) for i in range(3)], -1)[:, None]*np.ones((1, PW, 1)); import tien_canh as T
    T.S = 2; n = T.noise(5, 150, 12, 2.3, (PH, PW)); n2 = T.noise(6, 60, 9, 2.1, (PH, PW)); bk = bk+(1-bk)*hexa("#6A54B8")*(step(.3, 2, n)*.30*step(0, 20, y)*(1-step(60, 95, y)))[..., None]; bk = bk+(1-bk)*hexa("#3FB0A8")*(step(.4, 2.2, n2)*.22*(1-step(70, 100, y)))[..., None]
    d = np.hypot(x-246, y-63.7); bk = bk+(1-bk)*hexa("#C08A3A")*(np.exp(-np.clip(d-46, 0, None)/46)*.55)[..., None]; bk = T.dust(bk.astype(np.float32), (step(.2, 2, n)*.16+.006)*(1-step(62, 100, y))*(1-.62*step(360, 450, x)*step(6, 22, y))+np.exp(-np.clip(d-50, 0, None)/60)*.07, 41, 1.25)
    save(bk, "bk"); fr = np.dstack([m, al]).astype(np.float32); edge = np.exp(-((np.arange(PH)[:, None]-ridge[None]-2)/2.2)**2)*al; fr[..., :3] = T.dust(fr[..., :3], np.clip(edge*.55+al*.018, 0, 1), 43, 1.0)
    on = fr.copy(); hero = key(np.asarray(Image.open(f"{G.ART}/kiem-tien.png").convert("RGB")).astype(np.float32)/255); hero = cape(hero); h = fit(hero, round(HERO_H*Q)); h[..., :3] = np.clip(h[..., :3]*1.18+.015, 0, 1); hx = round(HERO_X*Q)
    pad = np.zeros((PH, PW, 4), np.float32); G.paste(pad, h, hx, round(HERO_Y*Q)); near = step(100, 122, y); rock = pad[..., 3]*(y > 100)
    # viền sáng trăng quanh người
    rim = np.clip(gaussian_filter(maximum_filter(pad[..., 3], 3), .6)-pad[..., 3], 0, 1); lay = np.dstack([np.broadcast_to(hexa("#FFE2A0"), (PH, PW, 3)), rim*.8]).astype(np.float32); G.put(fr, lay[..., :3], lay[..., 3]); G.put(fr, pad[..., :3], pad[..., 3])
    mist = np.exp(-((y-119)/9)**2)*np.clip(.5+.25*n2, 0, 1)*.42; G.put(fr, np.broadcast_to(hexa("#4F93A6"), (PH, PW, 3)), mist.astype(np.float32))
    for hour in ("dawn", "day", "dusk", "night"): save(bk, f"back-{hour}-dark"); save(bk, f"back-{hour}-dark-on"); save(fr, f"front-{hour}-dark"); save(on, f"front-{hour}-dark-on")
    os.remove(f"{OUT}/bk.png"); full = bk*(1-fr[..., 3:])+fr[..., :3]*fr[..., 3:]; moon = np.asarray(Image.open(f"{OUT}/moon-15-dark.png").convert("RGBA")).astype(np.float32)/255; f = bk.astype(np.float32).copy(); N.lay(f, moon, round((246-85)*Q), round((63.7-85)*Q)); f = f*(1-fr[..., 3:])+fr[..., :3]*fr[..., 3:]
    c = Image.fromarray((np.clip(f, 0, 1)*255).astype("uint8")).crop((round(60*Q), 0, round(60*Q)+1404, 172))
    for hour in ("dawn", "day", "dusk", "night"): c.save(f"{OUT}/launch-{hour}-dark.png")
def bits():
    import glob
    full = Image.open(f"{OUT}/moon-15-dark.png").copy()                    # luôn trăng tròn: trăng khuyết tối làm kiếm tiên chìm mất
    for d in range(1, 31): full.save(f"{OUT}/moon-{d:02d}-dark.png")
    for t in glob.glob(f"{OUT}/tail-*-dark.png"): Image.new("RGBA", Image.open(t).size).save(t)
    s = N.svg('<g transform="translate(10 8) rotate(-68)"><path d="M-3.6 -7 H3.6 V7 H-3.6Z" fill="#F4BF45" stroke="#8E2115" stroke-width=".9"/><path d="M-1.8 -4.6 H1.8 M0 -4.6 V4.4 M-2 -1.6 L2 .6 M2 -1.6 L-2 .6 M-1.8 4.6 H1.8" stroke="#A3271A" stroke-width=".9" fill="none"/></g>', 20, 16, 5); save(np.asarray(Image.fromarray((s*255).astype("uint8")).resize((88, 70), Image.LANCZOS))/255., "letter-dark")
    for pig, col in PIG.items():                                  # đan dược thay đèn giấy: 38 x 34, chạm nước ở (19, 27)
        hi, lo = N.mix(col, "#FFFFFF", .75), N.mix(col, "#05060C", .45); o = N.svg(f'<defs><radialGradient id="o" cx=".36" cy=".3" r=".8"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".25" stop-color="{hi}"/><stop offset=".62" stop-color="{col}"/><stop offset="1" stop-color="{lo}"/></radialGradient></defs><ellipse cx="19" cy="27.6" rx="9" ry="1.8" fill="{hi}" opacity=".5"/><circle cx="19" cy="17.500" r="8.600" fill="url(#o)" stroke="#E9C672" stroke-width="1.1"/><path d="M13.500 20.500 C16 23.500 21 24 24 21 M15 12.500 C17 10.500 20 10.200 22.500 11.500" stroke="#FFF4D0" stroke-width=".9" fill="none" opacity=".75"/><ellipse cx="19" cy="18" rx="13.500" ry="4.200" fill="none" stroke="#F3D88E" stroke-width=".9" opacity=".9" stroke-dasharray="15 4" transform="rotate(-14 19 18)"/>', 38, 34, 6); im = Image.fromarray((o*255).astype("uint8"))
        for size in "ls": p = f"{OUT}/lantern-{pig}-dark-{size}.png"; im.resize(Image.open(p).size, Image.LANCZOS).save(p)
if __name__ == "__main__":
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(3) as p: [f.result() for f in [p.submit(land), p.submit(bits)]]
