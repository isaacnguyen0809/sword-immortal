"""Ảnh mẫu tĩnh cho concept kiếm tiên: vẽ SVG, ghép thành HTML. usage: scene.py <thư mục ra>"""
import math, random, sys, os
OUT = sys.argv[1]
PIG = dict(azure="#3E93C2", ochre="#DD9A26", violet="#7650B8", vermilion="#C9432E", verdigris="#27877C", peach="#D65D86")
SKY = {
 "dark": dict(top="#070B1C", mid="#14274A", low="#2C5A68", moon="#F6E3A8", halo="#F3CE7A", far="#2F5C70", mids="#1B3B50", near="#0B1B28", rim="#D9B45C", mist="#A9D8D2", ink="#E9D9A8", chrome="#0C0D0F", star="#FFF3CF", crane="#EFE9D8", skin="#F3D9B8", hair="#0B0A10", line="#F0D491"),
 "light": dict(top="#A9CFCB", mid="#D5E6DB", low="#F4EEDC", moon="#E2563B", halo="#F2A27F", far="#A9C6C0", mids="#7BA39F", near="#476F70", rim="#2F5557", mist="#FFFFFF", ink="#27403F", chrome="#E9E7EF", star="#FFFFFF", crane="#FFFFFF", skin="#F6DEC2", hair="#1E1B26", line="#2A2A36"),
}
def mix(a, b, t):
    A, B = [[int(c[i:i+2], 16) for i in (1, 3, 5)] for c in (a, b)]
    return "#" + "".join(f"{round(x+(y-x)*t):02x}" for x, y in zip(A, B))

def figure(kind, color, look, prop="none"):
    """Một tu sĩ trong khung 120 x 120, tâm (60, 60). kind: ride | sit"""
    p = SKY[look]; lo, hi = mix(color, "#000000", .35), mix(color, "#FFFFFF", .45); ln = p["line"]
    st = f'stroke="{ln}" stroke-width="1.1" stroke-linejoin="round" stroke-linecap="round"'
    if kind == "sit":
        s = f'''<path d="M53 34 C46 46 44 60 47 72 L74 72 C76 58 74 44 67 34Z" fill="{p['hair']}"/>
        <path d="M60 42 C50 43 45 51 43 63 C32 69 19 76 16 86 C15 93 34 95 60 95 C86 95 105 93 104 86 C101 76 88 69 77 63 C75 51 70 43 60 42Z" fill="{color}" {st}/>
        <path d="M43 63 C40 74 46 82 60 83 C74 82 80 74 77 63 C74 72 67 76 60 76 C53 76 46 72 43 63Z" fill="{lo}"/>
        <path d="M16 86 C30 80 46 83 60 89 C74 83 90 80 104 86 C101 92 86 95 60 95 C34 95 19 92 16 86Z" fill="{lo}" opacity=".75"/>
        <path d="M54 43 L60 58 L66 43" fill="#FFF8E6" stroke="{hi}" stroke-width="1.6"/>
        <path d="M46 62 C52 66 68 66 74 62" stroke="{hi}" stroke-width="2.6" fill="none"/><ellipse cx="60" cy="78" rx="6" ry="3.4" fill="{p['skin']}"/>'''
        hx, hy = 60, 32
    else:
        s = f'''<path d="M57 26 C42 30 30 28 16 36 C30 35 36 40 26 47 C42 45 52 42 60 34Z" fill="{p['hair']}"/>
        <path d="M58 40 C50 48 47 60 42 72 C34 84 20 86 6 84 C18 92 30 95 46 93 L74 93 C76 76 74 54 68 41Z" fill="{color}" {st}/>
        <path d="M42 72 C36 84 26 88 6 84 C20 92 34 95 46 93 C52 84 54 74 55 62Z" fill="{lo}" opacity=".85"/>
        <path d="M63 41 C70 50 82 52 95 49 L93 59 C80 65 68 62 60 55Z" fill="{color}" {st}/><path d="M92 50 L102 46.5 L101 50 L95 55Z" fill="{p['skin']}"/>
        <path d="M59 41 L66 54 L68 41" fill="#FFF8E6" stroke="{hi}" stroke-width="1.5"/>
        <path d="M50 65 C58 68 66 68 73 65" stroke="{hi}" stroke-width="2.8" fill="none"/><path d="M50 66 C38 66 30 62 20 66 C30 68 38 72 48 69Z" fill="{hi}"/>
        <path d="M54 93 l9 0 0 4 -9 0Z M66 93 l9 0 0 4 -9 0Z" fill="{p['hair']}"/>
        <g transform="translate(0 100)"><path d="M12 0 L98 -3.4 L114 0 L98 3.4Z" fill="#F4FBFF" stroke="{color}" stroke-width="1"/><path d="M12 0 L112 0" stroke="{hi}" stroke-width="1"/><path d="M12 -5.5 L16 -5.5 L16 5.5 L12 5.5Z" fill="#E7B84B"/><rect x="0" y="-2" width="12" height="4" rx="2" fill="{lo}"/></g>'''
        hx, hy = 62, 30
    s += f'<circle cx="{hx}" cy="{hy}" r="9.4" fill="{p["skin"]}"/><path d="M{hx-10} {hy+1} C{hx-11} {hy-13} {hx+11} {hy-13} {hx+10} {hy} C{hx+5} {hy-6} {hx-4} {hy-7} {hx-10} {hy+1}Z" fill="{p["hair"]}"/><circle cx="{hx-1}" cy="{hy-13}" r="4.4" fill="{p["hair"]}"/><path d="M{hx-9} {hy-12} L{hx+8} {hy-14}" stroke="#E7B84B" stroke-width="1.8" stroke-linecap="round"/>'
    if prop == "hat": s += f'<path d="M{hx-22} {hy-3} L{hx} {hy-19} L{hx+22} {hy-3} C{hx+10} {hy+1} {hx-10} {hy+1} {hx-22} {hy-3}Z" fill="#D9B06A" stroke="#6B4A1E" stroke-width="1"/><path d="M{hx} {hy-19} L{hx-8} {hy-1} M{hx} {hy-19} L{hx+8} {hy-1}" stroke="#6B4A1E" stroke-width=".7"/>'
    if prop == "umbrella": s += f'<path d="M{hx+12} {hy+30} L{hx+4} {hy-24}" stroke="#6B4A1E" stroke-width="1.8"/><path d="M{hx-26} {hy-14} C{hx-18} {hy-34} {hx+22} {hy-38} {hx+34} {hy-20} C{hx+22} {hy-23} {hx+14} {hy-20} {hx+8} {hy-17} C{hx-2} {hy-20} {hx-12} {hy-18} {hx-26} {hy-14}Z" fill="{hi}" {st}/>'
    if prop == "gourd": s += f'<g transform="translate({hx-19} {hy+20}) rotate(-18)"><circle cy="7" r="7.5" fill="#C98A2E" stroke="#5E3B10"/><circle cy="-4" r="4.8" fill="#DDA145" stroke="#5E3B10"/><rect x="-1.6" y="-11.5" width="3.2" height="4" fill="#B5402B"/></g>'
    if prop == "fan": s += (f'<g transform="translate({hx+37} {hy+17})">' if kind == "ride" else f'<g transform="translate({hx+17} {hy+44})">') + f'<path d="M0 0 L-9 -17 A20 20 0 0 1 15 -14Z" fill="#FFF8E6" stroke="{ln}" stroke-width="1"/><path d="M0 0L-3 -19M0 0L4 -19M0 0L10 -17" stroke="{ln}" stroke-width=".6"/></g>'
    return s

def talisman(x, y, s, sign, bad):
    a, b = ("#D8412F", "#FFF3D6") if bad else ("#F2B63A", "#8E2115")
    return f'<g transform="translate({x} {y}) scale({s}) rotate(7)"><rect x="-10" y="-16" width="20" height="32" rx="1.8" fill="{a}" stroke="{b}" stroke-width="1.4"/><path d="M-6 -12.5 H6 M-6 12.5 H6" stroke="{b}" stroke-width="1.4"/><text y="7" text-anchor="middle" font-family="Georgia" font-weight="700" font-size="20" fill="{b}">{sign}</text></g>'

def blade(x, y, s, color, rot=0):
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><path d="M-22 0 L12 -3 L22 0 L12 3Z" fill="#F4FBFF" stroke="{color}" stroke-width="1.6"/><path d="M-22 -5V5" stroke="#E7B84B" stroke-width="3"/><path d="M-32 0H-22" stroke="{color}" stroke-width="4"/></g>'

def cloud(x, y, s, look, a=1):
    c = SKY[look]["mist"]; e = SKY[look]["rim"]
    return f'<g transform="translate({x} {y}) scale({s})" opacity="{a}"><path d="M-46 8 C-54 8 -54 -3 -44 -3 C-44 -13 -28 -15 -23 -7 C-17 -19 4 -18 7 -7 C14 -14 28 -11 28 -2 C40 -5 48 8 36 8Z" fill="{c}"/><path d="M-36 3 C-40 -3 -30 -7 -28 -1 C-27 3 -32 3 -32 0 M-10 3 C-16 -5 -2 -11 1 -3 C2 3 -6 3 -5 -1 M18 4 C15 -2 23 -6 25 -1" fill="none" stroke="{e}" stroke-width="1.3" stroke-linecap="round" opacity=".75"/></g>'

def person(x, y, k, state, color, look, prop="none", subs=0):
    """k: chiều cao thật tính theo px cho khung 120."""
    p = SKY[look]; g = f'<g transform="translate({x} {y})">'; c = k/120
    glow = {"asks": "#F2B63A", "blocked": "#E5452F", "finished": "#7FE0A4", "working": color, "idle": color}[state]
    a = {"asks": .75, "blocked": .85, "finished": .95, "working": .5, "idle": .14}[state] * (1 if look == "dark" else .75)
    g += f'<circle r="{k*.62}" fill="url(#g-{glow[1:]})" opacity="{a}"/>'
    if state == "finished": g += f'<path d="M{-k*.2} {k*.36} L{-k*.13} {-k*1.6} H{k*.13} L{k*.2} {k*.36}Z" fill="url(#pillar-{look})"/>' + "".join(f'<ellipse cy="{k*.32}" rx="{k*r}" ry="{k*r*.24}" fill="none" stroke="#7FE0A4" stroke-width="1.1" opacity="{o}"/>' for r, o in ((.5, .9), (.66, .45)))
    if state == "working":
        for i, (dy, l) in enumerate(((.33, 1.5), (.27, .9), (.39, 1.1))): g += f'<path d="M{-k*.46} {k*dy} h{-k*l}" stroke="url(#trail-{look})" stroke-width="{2.2-.6*i}" stroke-linecap="round"/>'
    if state == "blocked": g += f'<ellipse rx="{k*.56}" ry="{k*.2}" cy="{k*.12}" fill="none" stroke="#E5452F" stroke-width="1.6" stroke-dasharray="7 4"/>'
    kind = "ride" if state in ("working", "asks") else "sit"
    if state in ("idle", "finished", "blocked"): g += cloud(0, k*.31, k/96, look, .95 if state != "idle" else .7)
    g += f'<g transform="scale({c}) translate(-60 -60)" opacity="{.62 if state=="idle" else 1}">{figure(kind, color, look, prop)}</g>'
    if state == "asks": g += talisman(k*.5, -k*.3, k/82, "?", False)
    if state == "blocked": g += talisman(k*.46, -k*.28, k/82, "!", True)
    if state == "finished": g += f'<circle cx="{k*.36}" cy="{-k*.32}" r="4.6" fill="#7DB95B" stroke="{p["chrome"]}" stroke-width="1.4"/>'
    for i in range(subs): g += blade(-k*.8-i*17, k*(.02+.1*(i % 2)) - 2 + i*2.5, .42, color, -6)
    return g + '</g>'

def ridge(seed, w, base, n, hmin, hmax, wmin, wmax):
    r = random.Random(seed); H = [0]*(w//2+2)
    for _ in range(n):
        c, h, d = r.uniform(-20, w+20), r.uniform(hmin, hmax), r.uniform(wmin, wmax); sk = r.uniform(.75, 1.3)
        for i in range(len(H)):
            t = (i*2-c)/d; t *= sk if t > 0 else 1/sk; v = h*math.exp(-abs(t)**2.6); H[i] = max(H[i], v)
    ph = [r.uniform(0, 6.3) for _ in range(4)]
    pts = [(i*2, base-H[i]-1.6*math.sin(i*.21+ph[0])-1.1*math.sin(i*.53+ph[1])-.7*math.sin(i*1.27+ph[2])) for i in range(len(H))]
    return "M" + " L".join(f"{x:.0f} {y:.1f}" for x, y in pts)

def crane(x, y, s, look):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M-3 0 C-10 -8 -18 -9 -25 -5 C-17 -5 -10 0 -5 3Z M2 0 C5 -10 12 -15 20 -15 C13 -11 9 -4 6 2Z" fill="{SKY[look]["crane"]}"/><path d="M-9 4 C-2 1 6 0 12 -1 L21 -5" stroke="{SKY[look]["crane"]}" stroke-width="2.6" fill="none" stroke-linecap="round"/><path d="M-9 4 L-19 7" stroke="#333" stroke-width="1.6"/><circle cx="21" cy="-5" r="1.7" fill="#D8412F"/></g>'

def pavilion(x, y, s, look):
    p = SKY[look]; d = p["near"]; r = "#B5402B" if look == "light" else "#7A2A22"; e = "#E7B84B"
    roof = lambda y, w: f'<path d="M{-w} {y} C{-w*.6} {y-2} {-w*.42} {y-7} {-w*.34} {y-11} H{w*.34} C{w*.42} {y-7} {w*.6} {y-2} {w} {y} C{w*.5} {y+2.4} {-w*.5} {y+2.4} {-w} {y}Z" fill="{r}" stroke="{e}" stroke-width=".9"/>'
    body = lambda y, w, h: f'<rect x="{-w}" y="{y}" width="{2*w}" height="{h}" fill="{d}"/>' + "".join(f'<rect x="{i*w*.62-2}" y="{y+2.6}" width="4" height="{h-3.6}" fill="#FFD27A"/>' for i in (-1, 0, 1))
    return f'<g transform="translate({x} {y}) scale({s})">' + body(-12, 12, 12) + roof(-11, 23) + body(-31, 9, 10) + roof(-30, 18) + body(-48, 6, 8) + roof(-47, 13) + f'<path d="M0 -58 V-66" stroke="{e}" stroke-width="1.6"/><circle cy="-67" r="2" fill="{e}"/></g>'

def defs(look):
    p = SKY[look]; cols = set(PIG.values()) | {"#F2B63A", "#E5452F", "#7FE0A4"}
    return "<defs>" + "".join(f'<radialGradient id="g-{c[1:]}"><stop offset="0" stop-color="{mix(c,"#FFFFFF",.35)}" stop-opacity=".9"/><stop offset=".45" stop-color="{c}" stop-opacity=".38"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for c in cols) + f'''
    <linearGradient id="sky-{look}" x2="0" y2="1"><stop offset="0" stop-color="{p['top']}"/><stop offset=".55" stop-color="{p['mid']}"/><stop offset="1" stop-color="{p['low']}"/></linearGradient>
    <radialGradient id="halo-{look}"><stop offset=".3" stop-color="{p['halo']}" stop-opacity=".6"/><stop offset="1" stop-color="{p['halo']}" stop-opacity="0"/></radialGradient>
    <linearGradient id="pillar-{look}" x2="0" y2="1"><stop offset="0" stop-color="#9DF0BE" stop-opacity="0"/><stop offset="1" stop-color="{'#C9FFDB' if look=='dark' else '#4FB57C'}" stop-opacity=".62"/></linearGradient>
    <linearGradient id="trail-{look}"><stop offset="0" stop-color="{p['ink']}" stop-opacity="0"/><stop offset="1" stop-color="{p['ink']}" stop-opacity=".9"/></linearGradient>
    <linearGradient id="end-{look}" x2="0" y2="1"><stop offset="0" stop-color="{p['chrome']}" stop-opacity="0"/><stop offset="1" stop-color="{p['chrome']}"/></linearGradient>
    <filter id="soft"><feGaussianBlur stdDeviation="7 2.6"/></filter>
    <filter id="grain" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 {'.95' if look=='dark' else '.25'}  0 0 0 0 {'.8' if look=='dark' else '.3'}  0 0 0 0 {'.45' if look=='dark' else '.3'}  0 0 0 {'2.6 -1.75' if look=='dark' else '1.2 -.72'}"/></filter></defs>'''

CAST = [(520, 62, 90, "asks", "azure", "none", 0), (648, 66, 66, "finished", "azure", "gourd", 0), (838, 40, 66, "working", "ochre", "hat", 3), (968, 65, 88, "blocked", "ochre", "fan", 0), (1140, 38, 66, "working", "violet", "umbrella", 0), (1236, 82, 42, "idle", "violet", "none", 0)]
def band(look, w=1440, h=132):
    p = SKY[look]; r = random.Random(7); s = defs(look) + f'<rect width="{w}" height="{h}" fill="url(#sky-{look})"/>'
    if look == "dark": s += "".join(f'<circle cx="{r.uniform(0,w):.0f}" cy="{r.uniform(0,70):.0f}" r="{r.choice((.5,.6,.9,1.2))}" fill="{p["star"]}" opacity="{r.uniform(.3,.95):.2f}"/>' for _ in range(150))
    s += f'<circle cx="246" cy="58" r="104" fill="url(#halo-{look})"/><circle cx="246" cy="58" r="47" fill="{p["moon"]}"/>'
    if look == "dark": s += f'<g fill="#D9BC74" opacity=".38"><circle cx="230" cy="46" r="9"/><circle cx="262" cy="66" r="12"/><circle cx="252" cy="34" r="5"/></g>'
    for seed, fill, base, n, a, b, c, d, o in ((11, "far", 130, 24, 28, 74, 18, 40, .62), (23, "mids", 134, 15, 20, 56, 16, 40, .88)):
        s += f'<path d="{ridge(seed,w,base,n,a,b,c,d)} L{w} {h} L0 {h}Z" fill="{p[fill]}" opacity="{o}"/>'
        s += f'<g filter="url(#soft)" opacity=".34">' + "".join(f'<ellipse cx="{r.uniform(0,w):.0f}" cy="{r.uniform(92,116):.0f}" rx="{r.uniform(60,150):.0f}" ry="{r.uniform(3,7):.0f}" fill="{p["mist"]}"/>' for _ in range(13)) + '</g>'
    s += f'<path d="M150 {h} C168 118 176 104 190 96 C204 90 214 86 226 86 L268 86 C282 88 288 98 300 104 C318 112 330 122 344 {h}Z" fill="{p["near"]}" stroke="{p["rim"]}" stroke-width="1"/>' + pavilion(247, 87, .94, look)
    s += f'<path d="M196 95 q-12 -9 -21 -5 q9 -8 20 -2 M289 98 q11 -9 21 -4 q-9 -8 -20 -1" stroke="{p["rim"]}" stroke-width="2" fill="none"/>'
    s += "".join(crane(x, y, k, look) for x, y, k in ((1366, 30, .66), (1396, 44, .5), (1338, 46, .5)))
    s += cloud(404, 98, .8, look, .5) + cloud(742, 100, .95, look, .42) + cloud(1070, 104, .8, look, .42) + cloud(92, 92, .8, look, .5)
    s += f'<rect width="{w}" height="{h}" filter="url(#grain)" opacity="{.2 if look=="dark" else .3}"/><rect y="98" width="{w}" height="34" fill="url(#end-{look})"/>'
    s += "".join(person(x, y, k, st, PIG[c], look, pr, sb) for x, y, k, st, c, pr, sb in CAST)
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" style="display:block">{s}</svg>'

def furnace(look):
    p = SKY[look]; w, h = 320, 92; b, e = "#6E4A22" if look == "dark" else "#8C6434", "#E7B84B"
    pills = "".join(f'<circle cx="{x}" cy="{y}" r="11" fill="url(#g-{c[1:]})"/><circle cx="{x}" cy="{y}" r="5" fill="{c}" stroke="#FFF1C9" stroke-width=".9"/><circle cx="{x-1.6}" cy="{y-1.8}" r="1.5" fill="#fff" opacity=".85"/>' for x, y, c in ((150, 70, PIG["azure"]), (176, 62, PIG["violet"]), (201, 72, PIG["ochre"]), (227, 60, PIG["azure"]), (252, 71, PIG["peach"])))
    s = defs(look) + cloud(250, 84, 1.5, look, .2) + cloud(170, 90, 1.7, look, .16) + f'<circle cx="68" cy="64" r="50" fill="url(#g-F2B63A)" opacity=".55"/><path d="M60 24 C52 14 70 12 62 1 M75 25 C84 16 70 11 79 4" stroke="{p["mist"]}" stroke-width="2" fill="none" opacity=".6" stroke-linecap="round"/>'
    s += f'<g stroke="{e}" stroke-width="1.1"><path d="M46 76 L41 90 M90 76 L95 90 M68 80 V90" stroke-width="5"/><path d="M40 46 C34 62 46 80 68 80 C90 80 102 62 96 46Z" fill="{b}"/><rect x="36" y="41" width="64" height="6" rx="3" fill="{b}"/><path d="M46 41 C48 30 88 30 90 41Z" fill="{b}"/><circle cx="68" cy="29" r="3.6" fill="{e}"/><path d="M38 52 C26 48 28 62 40 62 M98 52 C110 48 108 62 96 62" fill="none" stroke-width="2.6"/></g><path d="M56 70 C52 60 62 60 62 51 C70 56 68 60 73 57 C82 64 80 72 74 74 H62 C58 74 57 72 56 70Z" fill="#F08A2C"/><path d="M63 73 C61 67 67 66 68 61 C74 66 73 73 70 74Z" fill="#FFE08A"/>'
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="display:block">{s}{pills}</svg>'

UI = {"dark": dict(bg="#171513", card="#1E1C19", text="#EAE3D5", mut="#A39C8E", dim="#77716A", sel="#2C3340", amber="#E0A83E", jade="#7DB95B", work="#6FB6D9"), "light": dict(bg="#FAF9FB", card="#FFFFFF", text="#2B2838", mut="#6E6A7B", dim="#918DA0", sel="#E3E6F3", amber="#99600A", jade="#3F7A2A", work="#2F7DA5")}
def ring(n, label, u):
    c = 2*math.pi*17
    return f'<div class="g"><svg width="42" height="42"><circle cx="21" cy="21" r="17" fill="none" stroke="{u["sel"]}" stroke-width="4"/><circle cx="21" cy="21" r="17" fill="none" stroke="{u["mut"]}" stroke-width="4" stroke-dasharray="{c*n/100} {c}" transform="rotate(-90 21 21)" stroke-linecap="round"/><text x="21" y="25" text-anchor="middle" font-size="11.5" font-weight="600" fill="{u["text"]}">{n}</text></svg>{label}</div>'
def app(look):
    u, p = UI[look], SKY[look]
    mk = {"asks": f'<b style="background:{u["amber"]}">?</b>', "blocked": f'<b style="background:{u["amber"]}">!</b>', "finished": f'<b style="background:{u["jade"]}">✓</b>', "working": f'<i style="border-color:{u["work"]} {u["sel"]} {u["sel"]} {u["work"]}"></i>', "idle": ""}
    def head(st, col, pr, k=30): return f'<svg width="{k}" height="{k}" viewBox="0 0 120 120">{figure("ride" if st in ("working","asks") else "sit", PIG[col], look, pr)}</svg>'
    def row(st, t, s, a, sel=False): return f'<div class="r{" on" if sel else ""}"><span class="m">{mk[st]}</span><div><div class="t"><span>{t}</span><em>{a}</em></div>{f"<p>{s}</p>" if s else ""}</div></div>'
    def card(n, col, rows): return f'<div class="c"><div class="h"><svg width="24" height="24" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10.5" fill="{PIG[col]}" stroke="#E7B84B" stroke-width="1.4"/><path d="M12 5 A7 7 0 0 1 12 19 A3.5 3.5 0 0 1 12 12 A3.5 3.5 0 0 0 12 5Z" fill="#fff" opacity=".85"/></svg>{n}<span class="x">＋ &nbsp;⌄</span></div>{rows}</div>'
    side = card("thu-vien", "azure", row("asks", "Import 3.000 đầu sách", "Bạn muốn bỏ qua hay để trống tác giả?", "2m", True)+row("finished", "Đọc lại README", "README vẫn đúng với code hiện tại.", "9m")) + card("ban-do", "ochre", row("working", "Vẽ tuyến buýt lên bản đồ", "3 phi kiếm · Trúc Cơ", "now")+row("blocked", "Deploy bản đồ lên staging", "Đang chờ bạn cho phép", "4m")) + card("shop-hoa", "violet", row("working", "Tính phí giao hàng", "So sánh ba đơn vị vận chuyển", "now")+row("idle", "Thêm giỏ hàng", "", "1h"))
    return f'''<meta charset="utf-8"><style>*{{box-sizing:border-box;margin:0}}body{{width:1440px;height:900px;background:{p['chrome']};color:{u['text']};font:13px -apple-system,sans-serif;overflow:hidden}}
    .w{{display:flex;height:768px}}.s{{width:330px;padding:2px 5px 0 10px;position:relative}}.big{{font-size:23px;font-weight:650;padding:4px 2px 0}}.big span{{color:{u['amber']}}}.sub{{color:{u['mut']};font-size:12px;padding:4px 3px 8px}}
    .c{{background:{u['card']};border-radius:12px;padding:4px;margin-bottom:8px}}.h{{display:flex;gap:9px;align-items:center;font-weight:600;padding:4px 8px}}.x{{margin-left:auto;color:{u['dim']};font-weight:400}}.r{{display:flex;gap:8px;padding:5px 8px 6px;border-radius:9px}}.on{{background:{u['sel']}}}.m{{width:24px;display:flex;justify-content:center;padding-top:1px}}.m b{{width:15px;height:15px;border-radius:9px;color:{u['card']};font-size:10.5px;text-align:center;line-height:15px}}.m i{{width:13px;height:13px;border-radius:9px;border:2.4px solid}}.r>div{{flex:1;min-width:0}}.t{{display:flex;justify-content:space-between}}.t span{{font-weight:600}}em{{font-style:normal;color:{u['dim']};font-size:11px}}.r p{{color:{u['mut']};font-size:12px;padding-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
    .f{{position:absolute;left:0;bottom:0;width:330px}}.gs{{display:flex;justify-content:space-around;background:{u['card']};border-radius:12px;margin:0 5px 4px 10px;padding:8px 6px}}.g{{display:flex;flex-direction:column;align-items:center;font-size:11px;color:{u['mut']};gap:2px}}
    .k{{flex:1;display:flex;flex-direction:column;padding:0 8px 8px 5px}}.hd{{height:42px;display:flex;align-items:center;gap:10px;font-weight:600}}.hd small{{font-weight:400;color:{u['mut']};font-size:12px}}.tm{{flex:1;background:{u['bg']};border-radius:11px;padding:26px;font:14px/1.75 ui-monospace,Menlo,monospace;white-space:pre-wrap}}.tm u{{text-decoration:none;color:{u['dim']}}}</style>
    {band(look)}<div class="w"><div class="s"><div class="big"><span>2</span> đạo hữu cần bạn</div><div class="sub">1 đã đột phá, 2 đang tu luyện</div>{side}<div class="f"><div class="gs">{ring(34,"5h",u)}{ring(41,"Tuần",u)}{ring(20,"CPU",u)}{ring(75,"RAM",u)}{ring(66,"Disk",u)}</div>{furnace(look)}</div></div>
    <div class="k"><div class="hd">{head("asks","azure","none",34)}Import 3.000 đầu sách <small>thu-vien &nbsp; main</small></div><div class="tm"><u>[ảnh mẫu, chưa phải app thật]</u>\n\n&gt; Import 3.000 đầu sách\n\n* Đã import 2.940 cuốn.\n\n  60 cuốn thiếu tên tác giả. Bạn muốn bỏ qua hay để trống tác giả?\n\n&gt; ▋</div></div></div>'''

def legend():
    look = "dark"; p = SKY[look]
    L = [("asks", "azure", "none", 0, "Có câu hỏi", "Bay xuống thấp, to, giơ truyền âm phù"), ("blocked", "ochre", "fan", 0, "Bị chặn, chờ cho phép", "Gặp bình cảnh, bị phù đỏ phong ấn"), ("working", "violet", "umbrella", 3, "Đang chạy", "Ngự kiếm bay cao, phi kiếm là sub-agent"), ("finished", "verdigris", "gourd", 0, "Xong, bạn chưa xem", "Đột phá, cột sáng ngọc"), ("idle", "peach", "hat", 0, "Đang nghỉ", "Ngồi thiền trên mây, nhỏ và mờ")]
    cells = "".join(f'<div class="q"><svg width="270" height="230" viewBox="-135 -125 270 230">{person(38 if s=="working" else 0,0,{"idle":104,"working":124}.get(s,150),s,PIG[c],look,pr,n)}</svg><h3>{a}</h3><p>{b}</p></div>' for s, c, pr, n, a, b in L)
    return f'<meta charset="utf-8"><style>*{{margin:0;box-sizing:border-box}}body{{width:1440px;height:400px;background:linear-gradient(#0B1430,#1B3A50);color:#F4EAD2;font:15px -apple-system,sans-serif;display:flex;padding:34px 24px}}.q{{flex:1;text-align:center}}h3{{font-size:18px;margin:8px 0 6px}}p{{color:#B9C8C6;padding:0 14px;line-height:1.4}}</style><svg width="0" height="0" style="position:absolute">{defs(look)}</svg>{cells}'

for n, html in (("mau-toi", app("dark")), ("mau-sang", app("light")), ("trang-thai", legend())): open(os.path.join(OUT, n + ".html"), "w", encoding="utf-8").write(html)
