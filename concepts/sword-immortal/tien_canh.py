"""Tiên cảnh: dải tranh sơn mài / thanh lục sơn thuỷ. usage: tien_canh.py <thư mục ra> <ngoc|kim|ngay>
Lối rắc bụi vàng, nhiễu mịn và dãy núi phỏng theo mods/kite-herder/tools/{paint,lacquer}.py của Kite Herder (MIT, namht1st)."""
import math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, maximum_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene
from scene import PIG, mix as cmix

S = 2; W, H = 1440, 132; PW, PH = W*S, H*S
Y, X = np.mgrid[0:PH, 0:PW].astype(np.float32); X = (X+.5)/S; Y = (Y+.5)/S; XS = X[0]
MOON = (252, 57, 50)
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)/255
def step(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mix(a, b, k): return a+(b-a)*(k[..., None] if isinstance(k, np.ndarray) and k.ndim else k)
def noise(seed, sx, sy, beta=1.8, shape=None):
    h, w = shape or (PH, PW); f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((h, w)))
    k = np.sqrt((np.fft.rfftfreq(w)[None]*S*sx)**2+(np.fft.fftfreq(h)[:, None]*S*sy)**2); a = 1/(1+k**2)**(beta/2); a[0, 0] = 0
    n = np.fft.irfft2(f*a, (h, w)).astype(np.float32); return (n-n.mean())/n.std()
def ramp(stops): ys = [s[0] for s in stops]; cs = np.stack([rgb(s[1]) for s in stops]); return np.stack([np.interp(Y, ys, cs[:, i]) for i in range(3)], -1).astype(np.float32)
GOLD = np.stack([rgb(c) for c in ("#6E4A1C", "#B98533", "#E8BE63", "#FFF0B8")])
def dust(img, density, seed, bright=1., tint=None, amount=0.):
    r = np.random.default_rng(seed); ph, pw = img.shape[:2]; density = np.broadcast_to(density, (ph, pw))
    for size, share in ((1, .62), (2, .30), (3, .10)):
        h, w = ph//size+2, pw//size+2; up = lambda a: np.repeat(np.repeat(a, size, 0), size, 1)[:ph, :pw]
        hit = (up(r.random((h, w))) < density*share).astype(np.float32); k = np.clip(up(r.random((h, w))**1.5)*bright, 0, 1)*3
        i = np.clip(k.astype(int), 0, 2); col = GOLD[i]+(GOLD[i+1]-GOLD[i])*(k-i)[..., None]
        if tint: col = mix(col, rgb(tint)*(.5+.5*k[..., None]/3), amount)
        if size > 1: hit = gaussian_filter(hit, .45)
        img = img*(1-hit[..., None])+col*hit[..., None]
    return img
def over(img, lay, a=1.): k = lay[..., 3:]*a; return img*(1-k)+lay[..., :3]*k
def svg(body, w=W, h=H, defs=""):
    with tempfile.TemporaryDirectory() as d:
        open(d+"/a.html", "w").write(f'<!doctype html><style>*{{margin:0}}html,body{{background:transparent;overflow:hidden}}svg{{display:block}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{defs}</defs>{body}</svg>')
        # cửa sổ Chrome có cỡ nhỏ nhất, nên chụp rộng rồi cắt
        subprocess.run([CHROME_BIN, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={d}/p", "--default-background-color=00000000", f"--force-device-scale-factor={S}", f"--window-size={max(w,600)},{max(h,400)}", f"--screenshot={d}/a.png", "file://"+d+"/a.html"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        return np.asarray(Image.open(d+"/a.png").convert("RGBA")).astype(np.float32)[:h*S, :w*S]/255

# ---- bảng màu ----
LOOK = {
 "ngoc": dict(ui="dark", sky=[(0, "#050914"), (24, "#0A1A2B"), (50, "#0F3A46"), (72, "#1F5E5C"), (90, "#5E7A5A"), (104, "#A8854A"), (118, "#2A2A24"), (132, "#0C0D0F")], wear=[("#1D6E68", .42), ("#43306E", .34), ("#C08A3A", .17)], stars=1., haze=("#E9C878", .46), moon=("#FFF6D6", "#E9C46A"),
   cols=[("#1D4F55", .55, 34, .34), ("#123A44", .78, 30, .52), ("#0B2531", .92, 26, .72), ("#07141C", .97, 24, .95)], cloud=("#BFE3D6", "#2B6B6A", .74), fall="#E8FFF6", gold=1., tint=("#BFF0DC", .16)),
 "kim": dict(ui="dark", sky=[(0, "#160A12"), (24, "#3A1216"), (48, "#7A2A18"), (70, "#B9541E"), (88, "#E08B36"), (102, "#E9AE58"), (118, "#4A2114"), (132, "#0C0D0F")], wear=[("#C2461E", .36), ("#4A1238", .40), ("#E3AE4C", .24)], stars=.35, haze=("#FFC766", .55), moon=("#FFF1BE", "#F0B84A"),
   cols=[("#6E2E1E", .55, 34, .42), ("#47191A", .78, 30, .58), ("#271014", .92, 26, .78), ("#12090C", .97, 24, .98)], cloud=("#FFD9A0", "#9C4522", .72), fall="#FFF3D2", gold=1.1, tint=(None, 0)),
 "ngay": dict(ui="light", sky=[(0, "#9CCBD3"), (28, "#BFE0DC"), (56, "#E3EEDC"), (80, "#F9EBCB"), (98, "#FBDDC4"), (116, "#F1E7E6"), (132, "#E9E7EF")], wear=[("#8FC7C9", .30), ("#F2B8B0", .30), ("#FFFFFF", .40)], stars=0, haze=("#FFD9A0", .60), moon=("#FF9A6A", "#E4532F"),
   cols=[("#9CCFCB", .62, 30, .10), ("#5FB0A6", .76, 28, .16), ("#2F8C86", .86, 26, .24), ("#1F6674", .92, 24, .34)], cloud=("#FFFFFF", "#CFE3E4", .90), fall="#FFFFFF", gold=.8, tint=(None, 0)),
}
def pillars(seed, clusters):
    """Cột đá cao, đầu tròn, vách dựng."""
    r = np.random.default_rng(seed); h = np.zeros(PW, np.float32)
    for cx, spread, count, top in clusters:
        for _ in range(count):
            u = r.normal(0, .45); c = cx+u*spread; hh = top*np.exp(-u*u*1.3)*r.uniform(.5, 1); w = hh*r.uniform(.17, .36)+3.2
            d = np.abs(XS-c)/w*np.where(XS < c, 1, r.uniform(.8, 1.25)); h = np.maximum(h, hh*np.clip(1-np.clip(d, 0, 1)**r.uniform(2.6, 5), 0, 1)**r.uniform(.45, .8))
        h = np.maximum(h, top*.2*np.exp(-((XS-cx)/(spread*1.3))**2))
    n = gaussian_filter1d(r.standard_normal(PW), 1.4*S)*2.4+gaussian_filter1d(r.standard_normal(PW), 4*S)*6
    return h+n*np.clip(h/12, .1, 1)
RANGES = [(102, 11, [(40, 80, 9, 44), (430, 80, 10, 50), (690, 100, 12, 62), (1010, 100, 12, 54), (1300, 110, 13, 70)]), (110, 23, [(110, 50, 7, 54), (560, 50, 7, 56), (850, 60, 8, 48), (1130, 60, 9, 64), (1410, 60, 8, 78)]), (119, 41, [(10, 40, 5, 58), (440, 36, 5, 36), (740, 44, 6, 40), (1010, 40, 5, 34), (1240, 44, 6, 44), (1430, 30, 4, 60)])]
def rock(img, q, top, bottom, col, dens, fade, gold, seed):
    """Một khối đá giữa hai đường biên, bụi vàng rắc dọc sống trên, sáng bên hướng trăng."""
    d = Y-top[None]; inside = step(-.45, .45, d)*(step(-.6, .6, bottom[None]-Y) if bottom is not None else 1); d0 = np.clip(d, 0, None)
    body = np.broadcast_to(rgb(col), (PH, PW, 3))*(1+.12*noise(seed+7, 9, 16, 2))[..., None]
    k = np.clip(dens*np.exp(-d0/(fade*1.9)), 0, 1) if bottom is None else dens*np.ones_like(Y)
    img = mix(img, body, k*inside)
    side = gaussian_filter1d(np.clip(np.gradient(top)*S*np.sign(XS-MOON[0])*-1, -.5, 1.2), 3); lean = np.clip(.6+.55*side, .22, 1.2)[None]
    strata = .5+.5*np.sin(d0*1.15+2.2*noise(seed+9, 26, 9, 2)); strata = step(.72, 1, strata)*.3
    if q["ui"] == "light": img = mix(img, rgb("#FFF3CF"), np.exp(-d0/6)*lean*.42*inside)
    img = dust(img, np.clip(gold*lean*(np.exp(-d0/(fade*.26))*.95+(.16+strata)*np.exp(-d0/fade)), 0, .97)*inside, seed+100, .75+.3*gold, *q["tint"])
    return mix(img, GOLD[2] if q["ui"] == "dark" else rgb("#C9973C"), np.exp(-((d-.3)/.55)**2)*np.clip(.3+.7*lean, 0, 1)*min(1, .25+gold)*.9*(inside > .2))
def cloudsea(img, q, base, seed, n, rmin, rmax, alpha, x0=-30, x1=W+30, thick=16):
    """Biển mây: các búi tròn chồng nhau, viền vàng, tan dần xuống dưới."""
    r = np.random.default_rng(seed); light, shade, a0 = q["cloud"]
    for row in range(3):
        for _ in range(n):
            c, R = r.uniform(x0, x1), r.uniform(rmin, rmax); b = base+row*3.4+r.uniform(-2, 2); lobes = [(c+u*R*1.55, b+abs(u)*R*.32, R*(1-.42*abs(u))*r.uniform(.8, 1.05)) for u in (-1, -.55, 0, .5, 1)]
            x = np.clip([int((c-3*R)*S), int((c+3*R)*S)], 0, PW); 
            if x[1]-x[0] < 4: continue
            sl = np.s_[:, x[0]:x[1]]; xx, yy = X[sl], Y[sl]; f = np.max([lr-np.hypot(xx-lx, (yy-ly)*1.45) for lx, ly, lr in lobes], 0); d = np.clip(f, 0, None)
            cov = step(-.4, .6, f)*np.exp(-np.clip(yy-(b-R*.35), 0, None)/thick)*alpha*a0; col = mix(rgb(light), rgb(shade), np.clip(d/(R*.62)*.55+(yy-b+R*.6)/(R*2.4), 0, 1)); img[sl] = mix(img[sl], col, np.clip(cov, 0, 1))
            line = np.exp(-((f-.45)/.42)**2)*np.clip(1-(yy-b)/6, 0, 1)*alpha; curl = np.zeros_like(xx)
            for lx, ly, lr in lobes[1:4]:
                rr = np.hypot(xx-lx, (yy-ly)*1.45); th = np.arctan2(yy-ly, xx-lx); sp = (rr/lr*2.2-th/(2*np.pi)) % 1; curl = np.maximum(curl, np.exp(-((sp-.5)/.055)**2)*(rr < lr*.62)*(rr > lr*.12))
            img[sl] = mix(img[sl], GOLD[2] if q["ui"] == "dark" else rgb("#D2A24A"), np.clip(line*.85+curl*np.clip(cov*1.2, 0, 1)*.42, 0, 1))
    return img
def waterfall(img, q, x, y0, y1, w, seed):
    r = np.random.default_rng(seed); n = gaussian_filter(r.standard_normal((PH, PW)), (14, .7)); n /= n.std(); ww = w*(1+.5*np.clip((Y-y0)/(y1-y0), 0, 1)); sway = x+.8*np.sin((Y-y0)*.12)
    k = step(-ww/2-.5, -ww/2+.5, X-sway)*(1-step(ww/2-.5, ww/2+.5, X-sway))*step(y0-1, y0+1, Y)*(1-step(y1-7, y1, Y)); img = mix(img, rgb(q["fall"]), np.clip(k*(.62+.26*n), 0, .96)); 
    return mix(img, rgb(q["fall"]), np.exp(-(((X-x)/(w*2.6))**2+((Y-y1+2)/4.5)**2))*.62)
def island(img, q, cx, y, w, top, deep, seed, col):
    """Đảo bay: mặt trên là núi nhỏ, đáy nhọn như rễ đá."""
    r = np.random.default_rng(seed); u = (XS-cx)/(w/2); inside = np.abs(u) < 1; jag = gaussian_filter1d(r.standard_normal(PW), 1.5*S)*2.8+gaussian_filter1d(r.standard_normal(PW), 4*S)*7
    t = y-np.where(inside, top*np.clip(1-np.abs(u-.12)**1.7, 0, 1)**.9+jag*.35, -999); b = np.where(inside, y+deep*np.clip(1-np.abs(u)**.85, 0, 1)*(1+.22*jag)+1.2, -999)
    img = mix(img, rgb(q["haze"][0]), np.exp(-(((X-cx)/(w*.75))**2+((Y-y-4)/(deep*1.3))**2))*.26); return rock(img, q, t.astype(np.float32), b.astype(np.float32), col, .97, 15, .72, seed)

# ---- lầu các, tùng cổ, hạc: SVG rồi thếp vàng ----
def pagoda(x, y, s, tiers, look, a=1):
    roof, wall, e, glow = ("#7E231B", "#1A0F10", "#F0C767", "#FFDF8E") if look == "dark" else ("#C2452F", "#F9EFD8", "#C08A34", "#FFC861"); g = ""; yy = 0
    for i in range(tiers):
        w = 17*(1-.17*i); h = 8.5-.5*i; g += f'<rect x="{-w*.66}" y="{yy-h}" width="{w*1.32}" height="{h}" fill="{wall}"/>'+"".join(f'<rect x="{k*w*.36-1.7}" y="{yy-h+2.4}" width="3.4" height="{h-3}" fill="{glow}"/>' for k in (-1, 0, 1)); yy -= h
        g += f'<path d="M{-w*1.42} {yy-2.6} C{-w*1.05} {yy+1} {-w*.6} {yy-2} {-w*.4} {yy-7.4} H{w*.4} C{w*.6} {yy-2} {w*1.05} {yy+1} {w*1.42} {yy-2.6} C{w*1.1} {yy+3} {w*.5} {yy+2.4} 0 {yy+2.4} C{-w*.5} {yy+2.4} {-w*1.1} {yy+3} {-w*1.42} {yy-2.6}Z" fill="{roof}" stroke="{e}" stroke-width=".9"/>'; yy -= 6.6
    return f'<g transform="translate({x} {y}) scale({s})" opacity="{a}">{g}<path d="M0 {yy+1} V{yy-9}" stroke="{e}" stroke-width="1.5"/><circle cy="{yy-6}" r="1.9" fill="{e}"/></g>'
def pine(x, y, s, look, flip=1):
    t, a, b, e = ("#1A0F0C", "#12352F", "#1E5A4C", "#D9AE52") if look == "dark" else ("#5A3A2C", "#1F6B5C", "#3E9A80", "#C9973C"); pads = ((14, -25, 13, 4.6), (-6, -31, 12, 4.2), (6, -39, 10, 3.8), (22, -16, 10, 3.6))
    return f'<g transform="translate({x} {y}) scale({s*flip} {s})"><path d="M0 0 C-3 -10 7 -14 3 -24 C1 -30 5 -34 5 -39 M4 -14 C10 -15 15 -14 20 -17 M3 -24 C-1 -27 -4 -28 -7 -30" stroke="{t}" stroke-width="3" fill="none" stroke-linecap="round"/>'+"".join(f'<ellipse cx="{px}" cy="{py}" rx="{rx}" ry="{ry}" fill="{a}"/><path d="M{px-rx} {py} A{rx} {ry} 0 0 1 {px+rx} {py} Q{px} {py-1} {px-rx} {py}Z" fill="{b}" stroke="{e}" stroke-width=".8"/>' for px, py, rx, ry in pads)+'</g>'
def gild(lay, seed, density=.2, rim=.95, w=3, light=False):
    """Viền vàng quanh hình và một lớp bụi vàng mỏng trên mình nó."""
    a = lay[..., 3]; edge = np.clip(gaussian_filter(maximum_filter(a, w), .5)-a, 0, 1)*rim; n = noise(seed, 10, 10, 1.8, a.shape); body = dust(lay[..., :3], np.clip(density*(.6+.7*n), 0, .6)*(a > .5), seed, 1.0)
    out = a+edge*(1-a); g = rgb("#8A6426") if light else GOLD[2]; return np.dstack([(body*a[..., None]+g*(edge*(1-a))[..., None])/np.maximum(out, 1e-4)[..., None], out])

def robe(kind, color, look, prop):
    """Tu sĩ của scene.py, thêm dải lụa bay (phi bạch), áo chuyển màu và ngọc quang."""
    base = scene.figure(kind, color, look, prop); hi, lo = cmix(color, "#FFFFFF", .55), cmix(color, "#000000", .45); u = f"r{color[1:]}{kind}"
    base = base.replace(f'fill="{color}"', f'fill="url(#{u})"'); d = f'<linearGradient id="{u}" x1=".5" x2=".3" y2="1"><stop offset="0" stop-color="{cmix(color,"#FFFFFF",.3)}"/><stop offset=".5" stop-color="{color}"/><stop offset="1" stop-color="{lo}"/></linearGradient>'
    if kind == "ride":
        silk = f'<path d="M94 50 C112 34 92 14 66 12 C38 10 26 20 8 12 C-6 6 -16 14 -26 8 C-18 22 -4 18 8 21 C28 26 42 17 64 19 C86 21 98 34 86 48Z M50 64 C30 58 18 66 2 60 C-12 55 -20 62 -32 58 C-24 70 -10 67 2 70 C20 74 34 68 50 70Z" fill="{hi}" fill-opacity=".72" stroke="{hi}" stroke-width=".8"/>'
    else:                                                   # một dải lụa vòng qua đầu, hai đuôi bay ngang
        arc = "M30 74 C-6 58 6 -4 60 -5 C114 -4 126 58 90 74"; tails = "M30 74 C16 82 4 72 -14 80 M90 74 C104 82 116 72 134 80"
        silk = f'<g fill="none" stroke-linecap="round"><path d="{arc} {tails}" stroke="{hi}" stroke-opacity=".62" stroke-width="5.5"/><path d="{arc} {tails}" stroke="#FFFFFF" stroke-opacity=".5" stroke-width="1" transform="translate(0 -1.6)"/></g>'
    return silk+base, d
def cast(img, q, people, w=W, h=H):
    look, light = q["ui"], q["ui"] == "light"; bodies = signs = defs = ""; gy, gx = np.mgrid[0:h*S, 0:w*S].astype(np.float32); gx = (gx+.5)/S; gy = (gy+.5)/S
    aura = dict(asks="#FFC447", blocked="#FF4B33", finished="#8DF5B8", idle="#DDEBDD")
    for i, (x, y, k, st, col, prop, subs) in enumerate(people):
        c = PIG[col]; g = rgb(aura.get(st, cmix(c, "#FFFFFF", .35))); d = np.hypot(gx-x, gy-y); s = dict(asks=.62, blocked=.62, finished=.6, working=.42, idle=.12)[st]*(.75 if light else 1); img = mix(img, g, np.exp(-(d/(k*.46))**2)*s)
        halo = np.exp(-((d-k*.6)/(k*.035))**2)*(st != "idle"); th = np.arctan2(gy-y, gx-x)
        if st == "finished": beam = np.exp(-((gx-x)/(k*.16+.05*np.clip(y-gy, 0, None)))**2)*(gy < y+k*.36); img = mix(img, g, beam*.55); img = dust(img, beam*.2, 300+i, 1.3, "#E9FFE9", .4)
        if st == "blocked": halo = halo*(np.sin(th*10) > -.35)
        img = dust(img, np.clip(halo*.75+np.exp(-(d/(k*.62))**2)*.1*(st != "idle"), 0, .9), 320+i, 1.25, aura.get(st), .55 if st in aura else 0)
        if st == "working":
            for n, (dy, l) in enumerate(((.34, 1.9), (.28, 1.2), (.4, 1.3))): u = (x-k*.42-gx)/(k*l); img = dust(img, np.exp(-((gy-y-k*dy)/(1.5-.3*n))**2)*(u > 0)*np.clip(1-u, 0, 1)*.85, 340+i*3+n, 1.35)
        kind = "ride" if st in ("working", "asks") else "sit"; b, df = robe(kind, c, look, prop); defs += df
        if kind == "sit": bodies += scene.cloud(x, y+k*.31, k/90, look, .96 if st != "idle" else .75)
        bodies += f'<g transform="translate({x} {y}) scale({k/120}) translate(-60 -60)" opacity="{.72 if st=="idle" else 1}">{b}</g>'+"".join(scene.blade(x-k*.86-n*17, y+k*(.02+.1*(n % 2))-2+n*2.5, .44, c, -6) for n in range(subs))
        if st in ("asks", "blocked"): signs += scene.talisman(x+k*.5, y-k*.3, k/80, "?" if st == "asks" else "!", st == "blocked")
        if st == "finished": signs += f'<circle cx="{x+k*.38}" cy="{y-k*.34}" r="4.6" fill="#7DB95B" stroke="{"#0C0D0F" if not light else "#FFFFFF"}" stroke-width="1.4"/>'
    img = over(img, gild(svg(bodies, w, h, defs), 77, .13, .9 if not light else .6, 3, light)); return over(img, svg(signs, w, h))

def paint(name, people=scene.CAST):
    q = LOOK[name]; look = q["ui"]; light = look == "light"; img = ramp(q["sky"])*(1+.10*noise(5, 200, 26, 2.2)+.04*noise(3, 1.6, 1.6, 1.3))[..., None]
    for seed, (c, a) in zip((31, 32, 33), q["wear"]): n = noise(seed, 60, 15, 2.5); img = mix(img, rgb(c), step(.7, 1.3, n)*(1-step(1.9, 2.4, n))*a*step(4, 34, Y)*(1-step(88, 108, Y)))
    if q["stars"]:                                          # ngân hà vắt qua trời
        river = 26+17*np.sin(XS/210+.9); band = np.exp(-((Y-river[None])/13)**2)*(.55+.45*np.clip(noise(15, 60, 9, 2), -1, 1))*step(330, 560, X); img = mix(img, rgb("#BFD9F2" if name == "ngoc" else "#FFD9A6"), band*.22*q["stars"]); img = dust(img, band*.085*q["stars"]+.006*q["stars"]*(1-step(50, 90, Y)), 41, 1.4, "#EAF4FF", .5)
    c = noise(6, 150, 11, 2.3)+.35*noise(7, 40, 7, 2); band = step(.5, 2.1, c)*step(-4, 24, Y)*(1-step(74, 104, Y)); img = mix(img, rgb("#FFFFFF"), band*.55) if light else dust(img, band*.34*q["gold"], 42, 1.0, *q["tint"])
    x0, y0, R = MOON; d = np.hypot(X-x0, Y-y0); img = mix(img, rgb(q["haze"][0]), np.exp(-np.clip(d-R, 0, None)/42)*q["haze"][1]); img = dust(img, (np.exp(-np.clip(d-R, 0, None)/60)*.13+np.exp(-((d-R-13)/.7)**2)*.4+np.exp(-((d-R-25)/.6)**2)*.22)*(d > R)*(.35 if light else 1), 45, 1.25)
    face = mix(rgb(q["moon"][0]), rgb(q["moon"][1]), np.clip(.35+.3*noise(8, 16, 12, 2.2)+.35*(d/R)**3, 0, 1)); img = mix(img, face, 1-step(R-.5, R+.5, d))
    img = dust(img, (d < R)*np.clip(.05+.07*noise(12, 12, 12, 2), 0, .3)*(0 if light else 1), 46, 1.2)
    mist = noise(9, 170, 9, 2.2); far = pagoda(700, 47, .42, 3, look, .85)+pagoda(1306, 40, .46, 3, look, .85)
    for i, ((base, seed, cl), (col, dens, fade, gold)) in enumerate(zip(RANGES, q["cols"])):
        ridge = (base-pillars(seed, cl)).astype(np.float32); img = rock(img, q, ridge, None, col, dens, fade, gold*q["gold"], seed)
        tops = [int(np.argmin(np.where(np.abs(XS-cx) < 40, ridge, 999))) for cx, *_ in cl]
        if i < 2: img = over(img, gild(svg("".join(pagoda(XS[t], ridge[t]+3, (.26, .33)[i], 2+k % 2, look) if (k+i) % 2 == 0 else pine(XS[t], ridge[t]+2, (.2, .3)[i], look, 1 if k % 3 else -1) for k, t in enumerate(tops))), 60+i, .1, .5, 3, light), (.8, .95)[i])
        for k, t in enumerate(tops[i % 2::2]):
            if i == 1 and abs(XS[t]-MOON[0]) > 90: img = waterfall(img, q, XS[t]+5, ridge[t]+9, base+1, 2.2, 90+k)
        m = np.exp(-((Y-base-1)/8)**2)*np.clip(.6+.4*mist, 0, 1); img = mix(img, rgb(q["cloud"][0]), m*(.34 if not light else .6)); img = cloudsea(img, q, base+3, 500+i, 7, 6+i*2, 11+i*3, .45+.12*i)
    # hai đảo bay, thác đổ xuống mây
    for cx, y, w, t, dp, sd, body in ((428, 45, 92, 13, 27, 71, pagoda(436, 35.5, .5, 3, look)+pine(404, 42, .4, look, -1)+pine(462, 43, .34, look)), (1058, 88, 74, 10, 22, 72, pagoda(1064, 80.5, .4, 2, look)+pine(1038, 86, .34, look, -1))):
        img = waterfall(img, q, cx-w*.27, y+1, y+44 if sd == 71 else y+30, 2.6, sd); img = island(img, q, cx, y, w, t, dp, sd, q["cols"][2][0]); img = over(img, gild(svg(body), sd, .12, .7, 3, light))
    # chủ phong trước vầng trăng, cung điện trên đỉnh
    col, dens, fade, gold = q["cols"][3]; r = np.random.default_rng(5); jag = gaussian_filter1d(r.standard_normal(PW), 1.3*S)*2.6+gaussian_filter1d(r.standard_normal(PW), 5*S)*7
    pk = np.max([hh*np.clip(1-(np.abs(XS-c)/w)**p, 0, 1)**e for c, hh, w, p, e in ((252, 43, 40, 3, .7), (205, 27, 34, 2.4, .8), (302, 31, 32, 2.6, .8), (160, 15, 46, 2, .9), (345, 17, 44, 2, .9))], 0); ridge = (127-pk+jag*np.clip(pk/14, 0, 1)*.8).astype(np.float32)
    y = lambda x: float(ridge[int(x*S)]); img = rock(img, q, ridge, None, col, dens, fade*1.6, gold*q["gold"], 53)
    img = over(img, gild(svg(pagoda(208, y(208)+2, .5, 2, look)+pagoda(300, y(300)+2, .54, 2, look)+pagoda(252, y(252)+2.5, .86, 4, look)+pine(178, y(178)+2, .5, look, -1)+pine(330, y(330)+2, .52, look)+pine(226, y(226)+2, .36, look, -1)), 58, .1, .9, 3, light)); img = waterfall(img, q, 276, y(276)+3, 122, 3, 97)
    img = cloudsea(img, q, 118, 600, 9, 9, 17, .82); img = cloudsea(img, q, 124, 601, 9, 10, 18, .85)
    img = over(img, svg("".join(scene.crane(cx, cy, k, look) for cx, cy, k in ((1366, 26, .66), (1396, 38, .5), (1340, 41, .5), (150, 30, .4), (128, 38, .34)))))
    img = mix(img, rgb("#E9E7EF" if light else "#0C0D0F"), step(108, 131, Y)); return cast(img, q, people) if people else img

def alchemy(name):
    """Chân sidebar: lò đan trên mây, mỗi viên đan là một phiên xong hôm nay."""
    global W, H, PW, PH, X, Y, XS
    q = LOOK[name]; look, light = q["ui"], q["ui"] == "light"; keep = (W, H, PW, PH, X, Y, XS); W, H = 330, 96; PW, PH = W*S, H*S; Y, X = np.mgrid[0:PH, 0:PW].astype(np.float32); X = (X+.5)/S; Y = (Y+.5)/S; XS = X[0]
    chrome = rgb("#E9E7EF" if light else "#0C0D0F"); img = np.broadcast_to(chrome, (PH, PW, 3)).copy(); img = mix(img, rgb(q["sky"][2][1]), step(20, 96, Y)*.75); img = mix(img, rgb("#FFB04A"), np.exp(-(((X-72)/62)**2+((Y-62)/40)**2))*.42); img = dust(img, np.exp(-(((X-72)/70)**2+((Y-50)/46)**2))*.14+step(40, 96, Y)*.03, 5, 1.3)
    img = cloudsea(img, q, 84, 21, 7, 12, 22, .75, 60, 340, 22); f = scene.furnace(look); i = f.index("<g stroke="); j = f.index("</svg>"); body = f[i:f.index("<circle", f.index("FFE08A"))]; pills = f[f.index("<circle", f.index("FFE08A")):j]
    img = over(img, gild(svg(f'<g transform="translate(4 2)">{body}</g>', W, H), 6, .34, .9, 3, light)); img = cloudsea(img, q, 95, 22, 5, 9, 15, .9, -10, 150, 20); smoke = np.exp(-((X-72-7*np.sin(Y*.17))/(3+(40-Y)*.16))**2)*(Y < 30)*step(-2, 26, Y); img = dust(mix(img, rgb(q["cloud"][0]), smoke*.35), smoke*.4, 8, 1.3)
    for n, (x, y, c) in enumerate(((150, 66, "azure"), (182, 52, "violet"), (212, 68, "ochre"), (246, 50, "azure"), (278, 64, "peach"))):
        c = rgb(PIG[c]); d = np.hypot(X-x, Y-y); img = mix(img, c+(1-c)*.4, np.exp(-(d/12)**2)*.7); img = dust(img, np.exp(-((d-10.5)/.7)**2)*.8, 700+n, 1.4); img = mix(img, c, 1-step(5.2, 6, d)); img = mix(img, np.ones(3, np.float32), np.exp(-(np.hypot(X-x+1.9, Y-y+2.1)/1.9)**2)*.95)
    img = mix(img, chrome, 1-step(0, 26, Y)); W, H, PW, PH, X, Y, XS = keep; return img

if __name__ == "__main__":
    out, name = sys.argv[1:3]; os.makedirs(out, exist_ok=True); save = lambda a, n: Image.fromarray((np.clip(a, 0, 1)*255+.5).astype("uint8")).save(f"{out}/{n}.png")
    save(paint(name), f"dai-{name}"); save(alchemy(name), f"lo-{name}"); q = LOOK[name]["ui"]
    scene.band = lambda look: f'<img src="dai-{name}.png" width="1440" height="132" style="display:block">'; scene.furnace = lambda look: f'<img src="lo-{name}.png" width="330" height="96" style="display:block">'
    open(f"{out}/app-{name}.html", "w", encoding="utf-8").write(scene.app(q))
