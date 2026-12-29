"""Tiên nhân: mỗi trạng thái là một sprite RGBA riêng (app chỉ chồng được PNG có alpha, không có blend cộng sáng).
usage: tien_nhan.py <ra.png>   vẽ bảng so ba kiểu hào quang"""
import math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter, shift
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; U = 300; Q = 4; OX, OY = 34, 36      # khung 300 x 300, hình bắt đầu ở (-34, -36), vẽ ở 4x
hexa = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)/255
def mix(a, b, t): return "#"+"".join(f"{round((x+(y-x)*t)*255):02x}" for x, y in zip(hexa(a), hexa(b)))
def svg(body, w, h, scale=Q):
    with tempfile.TemporaryDirectory() as d:
        open(d+"/a.html", "w").write(f'<!doctype html><style>*{{margin:0}}html,body{{background:transparent;overflow:hidden}}svg{{display:block}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>')
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={d}/p", "--default-background-color=00000000", f"--force-device-scale-factor={scale}", f"--window-size={max(w,600)},{max(h,400)}", f"--screenshot={d}/a.png", "file://"+d+"/a.html"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        return np.asarray(Image.open(d+"/a.png").convert("RGBA")).astype(np.float32)[:h*scale, :w*scale]/255
def spline(P, n=22):
    P = np.array([P[0]]+list(P)+[P[-1]], float); out = []
    for i in range(1, len(P)-2):
        a, b, c, d = P[i-1:i+3]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out+[P[-2]])
def strip(P, w0, w1, fill, op=1, belly=.5, twist=0, extra=""):
    """Dải thuôn (lụa, lọn tóc) theo đường cong; twist làm dải lật mặt nên chỗ rộng chỗ hẹp."""
    c = spline(P); t = np.linspace(0, 1, len(c)); g = np.gradient(c, axis=0); g /= np.maximum(np.hypot(*g.T), 1e-6)[:, None]; n = np.stack([-g[:, 1], g[:, 0]], 1)
    w = (w0+(w1-w0)*t+belly*np.sin(np.pi*t)*w0)*(1 if not twist else .28+.72*np.abs(np.cos(np.pi*twist*t)))/2; pts = np.concatenate([c+n*w[:, None], (c-n*w[:, None])[::-1]])
    return f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}Z" fill="{fill}" opacity="{op}" {extra}/>'
def silk(P, w, col, u):
    """Dải lụa: thân mờ, một mép sáng."""
    return strip(P, w, w*.35, col, .78, .3, 2.6)+strip([(x, y-w*.2) for x, y in P], w*.22, .3, "#FFFFFF", .55, .3)

STEEL, INK = "#D5DCE8", "#05060C"
def grads(u, col):
    hi = mix(col, "#FFFFFF", .22); return f'''<defs><linearGradient id="r{u}" x1="1" x2="0" y2=".5"><stop offset="0" stop-color="{mix(col,INK,.35)}"/><stop offset=".45" stop-color="{col}"/><stop offset="1" stop-color="{hi}"/></linearGradient>
    <linearGradient id="s{u}" x2=".2" y2="1"><stop offset="0" stop-color="{mix('#3B4152',col,.20)}"/><stop offset=".6" stop-color="{mix('#232836',col,.16)}"/><stop offset="1" stop-color="{mix('#12151F',col,.14)}"/></linearGradient>
    <filter id="b3{u}" x="-.5" y="-1.5" width="2" height="4"><feGaussianBlur stdDeviation="3.5"/></filter></defs>''', INK
P_ = lambda d, fill, w=1.6, op=1: f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" opacity="{op}"/>'
SH = lambda d, op=.5: f'<path d="{d}" fill="{INK}" opacity="{op}"/>'                                    # bóng mảng cứng kiểu manhwa
LN = lambda d, c, w=1.4: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
HAIR, HAIR2 = "#12131C", "#4C5674"
def tail(x, y, k, col, f=1):
    """Tóc buộc cao, dày, quất theo gió, và dây buộc tóc cùng màu khí."""
    q = lambda P: [(x+f*k*a, y+k*b) for a, b in P]
    s = "".join(strip(q(P), w*k, .4, col, 1, .5, 1.3) for P, w in (([(-2, -30), (-22, -20), (-46, -26), (-70, -10), (-92, -14)], 4), ([(-2, -29), (-18, -8), (-40, -4), (-58, 14)], 3.4)))
    for P, w, b in (([(2, -24), (-14, -44), (-44, -44), (-78, -24), (-112, -26), (-138, -8)], 17, .9), ([(0, -26), (-20, -36), (-50, -26), (-78, 0), (-108, 8)], 15, .8), ([(0, -26), (-24, -26), (-48, -6), (-66, 22), (-90, 34)], 11, .7), ([(0, -28), (-22, -50), (-58, -56), (-92, -44), (-122, -48)], 7, .7)): s += strip(q(P), w*k, .4, HAIR, 1, b)
    return s+"".join(strip(q(P), 2.2*k, .3, HAIR2, .9) for P in ([(-6, -36), (-28, -46), (-56, -40), (-84, -24)], [(-14, -32), (-40, -28), (-64, -8), (-84, 4)]))
def head(x, y, k, col, shut=False):
    """Mặt nam manhwa: cằm sắc, mày kiếm xếch, mái rủ che một bên mắt, đồng tử ánh màu khí."""
    e = mix(col, "#FFFFFF", .6); s = f'<g transform="translate({x} {y}) scale({k})">'+P_("M-7 14 L-9 36 L11 36 L8 14Z", "#C99C86")+SH("M-7 18 L2 28 L9 20 L10 30 L-8 32Z", .38)
    s += P_("M-12.5 -8 L-12.5 7 L-9 17 L-1.5 26 L3.5 26 L10 17 L12.8 6 L12.5 -8Z", "#F3DDCB")+f'<path d="M-12.500 -8 L12.500 -8 L12.600 3 L7 -1 L3 5 L-3 1 L-8 8 L-9 17 L-12.500 7Z" fill="#C79A88"/><path d="M-9 17 L-1.500 26 L3.500 26 L1 22 L-5 17Z" fill="#C79A88"/>'
    s += f'<path d="M-10.500 1.500 L-1.500 5.200 L-1.800 7 L-10.500 4.200Z M11.500 .8 L3.600 5.200 L4 7 L11.500 3.600Z" fill="{HAIR}"/>'
    s += LN("M-9 9.5 L-2.5 10 M10 9 L4.6 10", INK, 1.8) if shut else f'<path d="M-9.600 7.800 L-2.300 9.400 L-3.600 11.800 L-8.600 10.800Z M10.800 7.200 L4.400 9.400 L5.500 11.800 L9.800 10.400Z" fill="#FFFFFF" stroke="{INK}" stroke-width=".9"/><circle cx="-5" cy="9.800" r="1.700" fill="{e}"/><circle cx="7" cy="9.500" r="1.700" fill="{e}"/>'
    s += LN("M2.2 10 L3.6 16 L1.4 16.6", "#9A6C5C", 1)+LN("M-1.6 21 L4.6 20.2", "#7A4238", 1.3)
    s += f'<path d="M-13 18 L-19 6 L-21 -8 L-18 -14 C-16 -27 -4 -33 4 -31 C15 -30 21 -20 19.500 -6 L21 5 L15 19 L14 4 L11 -7 L9.500 4 L6 -8 L3 5 L-.5 12 L-2 -3 L-5 8 L-9 14 L-8.500 -2 L-12 5Z" fill="{HAIR}" stroke="{INK}" stroke-width=".8" stroke-linejoin="round"/>'+LN("M-14 -14 C-9 -24 2 -27 11 -22 M-11 -8 C-8 -14 -3 -16 1 -16 M13 -15 C15 -12 16 -8 16 -4", HAIR2, 1.8)
    return s+P_("M-8 -29 L-7 -36 L7 -37 L8 -29Z", STEEL, 1)+f'<path d="M-7.500 -32 L7.500 -33" stroke="{col}" stroke-width="2"/></g>'
def hand_seal(x, y, k=1, rot=0):
    """Kiếm chỉ: hai ngón duỗi thẳng."""
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({k})">'+P_("M-4 6 L-5 -3 L-3.400 -19 L-.4 -19.500 L.2 -5 L1 -19.500 L4 -18.500 L4.600 -3 L6 1 L4 7Z", "#F3DDCB", 1.2)+'<path d="M-4 6 L-5 -3 L0 -2 L1 7Z" fill="#C79A88"/></g>'
def sword(x0, x1, y, u, col, w=5):
    e = mix(col, "#FFFFFF", .55); return f'<path d="M{x0+40} {y-w} L{x1} {y} L{x0+40} {y+w}Z" fill="{e}" filter="url(#b3{u})"/><path d="M{x0+46} {y-w*.55} L{x1-14} {y-w*.42} L{x1} {y} L{x1-14} {y+w*.42} L{x0+46} {y+w*.55}Z" fill="#FBFEFF"/><path d="M{x0+46} {y+.4} H{x1} L{x1-14} {y+w*.42} L{x0+46} {y+w*.55}Z" fill="{mix(col,"#FFFFFF",.35)}"/>'+P_(f"M{x0+38} {y-7.5} L{x0+48} {y-4} L{x0+48} {y+4} L{x0+38} {y+7.5} L{x0+42} {y}Z", "#C9A254", 1)+P_(f"M{x0+10} {y-2.4} H{x0+41} V{y+2.4} H{x0+10}Z", "#1A1C28", 1)+LN(f"M{x0+10} {y} C{x0} {y-3} {x0-6} {y+8} {x0-18} {y+5}", col, 2.4)
def sit(u, col):
    """Ngồi kiết già, một tay bắt kiếm chỉ trước ngực, tay áo rủ, kiếm lơ lửng trước gối."""
    d, _ = grads(u, col); D = f"url(#s{u})"; R = f"url(#r{u})"; e = mix(col, "#FFFFFF", .45); s = d
    s += tail(131, 46, .86, col, -1)
    s += P_("M118 104 C84 116 60 140 30 158 C8 170 -12 170 -31 184 C-8 180 6 186 14 194 C4 196 -6 202 -13 212 C20 206 40 214 60 214 L204 214 C226 214 244 207 264 211 C256 200 248 196 240 194 C248 188 256 184 264 181 C244 174 228 166 214 154 C192 134 172 114 144 104Z", R)+SH("M112 112 C84 134 62 158 26 176 C50 176 74 168 92 154Z M150 112 C176 134 198 158 232 180 C208 178 184 168 168 154Z", .42)
    s += P_("M130 156 C98 156 62 172 38 192 C26 204 42 214 64 210 C86 220 110 215 130 211 C150 215 174 220 196 210 C218 214 234 204 222 192 C198 172 162 156 130 156Z", D)+SH("M130 211 C110 215 86 220 64 210 C88 208 104 200 122 186 L138 186 C156 200 172 208 196 210 C174 220 150 215 130 211Z", .6)+LN("M38 192 C26 204 42 214 64 210 C86 220 110 215 130 211 C150 215 174 220 196 210 C218 214 234 204 222 192", e, 1.6)
    s += P_("M119 152 H143 L152 208 L131 222 L110 208Z", R)+SH("M131 156 L143 152 L152 208 L131 222Z", .35)
    s += P_("M118 78 C108 84 98 88 94 98 C98 120 106 138 108 158 H154 C156 138 164 120 168 98 C164 88 154 84 144 78Z", D)+SH("M140 100 L168 98 C164 120 156 138 154 158 H134Z", .42)
    s += P_("M121 78 L131 118 L142 78Z", "#EEF1F7", 1)+P_("M119 77 L112 84 L134 132 L141 126 L125 77Z", col, 1.2)+P_("M143 77 L151 84 L124 136 L116 130 L137 77Z", mix(col, "#FFFFFF", .15), 1.2)+P_("M107 142 H155 L153 155 H109Z", mix(col, INK, .35), 1.2)+LN("M108 146 H154", e, 1.2)
    # tay áo trái rủ xuống gối
    s += P_("M96 92 C82 104 72 126 58 148 C46 166 36 182 46 192 C64 200 92 194 106 180 C110 162 112 138 112 118Z", D)+SH("M112 118 C104 146 90 168 60 192 C78 197 96 190 106 180 C110 162 112 138 112 118Z", .5)+LN("M46 192 C64 200 92 194 106 180", e, 2)+LN("M92 104 C84 126 72 150 58 172", INK, 1.2)
    # tay phải bắt kiếm chỉ
    s += P_("M166 92 C182 106 192 128 198 150 C204 172 194 188 182 188 C168 184 158 166 150 150 L136 138 L142 124 C152 128 158 126 160 118Z", D)+SH("M160 118 C164 140 176 162 190 184 C184 189 170 184 158 164 L150 150 L138 138 L141 130 C152 136 160 130 160 118Z", .5)+LN("M136 138 L150 150 C158 166 168 184 182 188", e, 2)+P_("M133 137 L139 122 L150 127 L145 143Z", "#1A1C28", 1.2)+LN("M137 137 L143 125", e, 1.6)+hand_seal(134, 122, .95, -8)
    return s+sword(26, 256, 203, u, col, 6)+head(131, 46, .86, col, True), (131, 50)
def ride(u, col):
    """Ngự kiếm: dáng cao, áo dài quất gió, một tay sau lưng, một tay bắt kiếm chỉ."""
    d, _ = grads(u, col); D = f"url(#s{u})"; R = f"url(#r{u})"; e = mix(col, "#FFFFFF", .45); s = d
    s += tail(163, 42, .86, col, 1)
    # lớp lót màu khí, rồi áo ngoài tối phủ lên
    s += P_("M156 104 C136 124 104 132 70 124 C40 118 4 102 -30 114 C-6 120 8 131 14 142 C-2 140 -16 146 -27 158 C0 153 24 160 40 173 C34 178 28 184 25 193 C54 182 78 184 94 196 C118 200 142 202 164 204 L182 126Z", R)+SH("M150 116 C124 142 82 146 40 142 C74 156 112 154 140 142Z M150 140 C130 166 106 176 72 176 C96 184 120 190 150 192Z", .40)
    s += P_("M156 100 C138 118 110 124 80 116 C56 110 28 102 0 110 C24 117 36 127 40 137 C28 137 16 143 8 152 C34 149 54 156 66 168 C60 172 56 177 54 183 C78 174 100 176 116 188 C136 194 150 194 164 194 L180 122Z", D)+SH("M152 112 C130 134 96 138 60 130 C88 146 122 146 146 132Z M150 138 C134 160 112 164 86 160 C104 168 114 178 118 188 C136 194 150 194 164 194 L166 140Z", .5)
    for a in ("M150 112 C126 130 92 132 52 126", "M150 128 C126 148 98 152 66 152"): s += LN(a, INK, 1.2)
    # chân
    s += P_("M150 128 L132 176 L128 206 H146 L150 178 L166 140Z", "#1B1E2A")+P_("M162 128 L172 176 L176 206 H194 L190 172 L182 128Z", "#232736")+P_("M131 178 L150 180 L147 208 L156 212 V215 H126Z", "#0C0E16")+P_("M171 178 L191 176 L194 206 L206 212 V215 H175Z", "#0C0E16")+LN("M131 182 L149 184 M130 190 L148 192 M172 182 L191 180 M173 190 L192 188", e, 1.3)
    s += P_("M158 124 L182 124 C188 144 184 164 176 186 C166 178 156 180 144 188 C156 168 160 146 158 124Z", R)+SH("M172 124 L182 124 C188 144 184 164 176 186 L168 181 C174 162 175 144 172 124Z", .4)
    # thân
    s += P_("M154 74 C144 78 136 82 133 92 C138 106 148 116 151 130 H184 C185 116 192 104 194 90 C190 80 182 78 174 74Z", D)+SH("M176 88 L194 90 C192 104 185 116 184 130 H170Z", .45)+P_("M155 74 L166 106 L175 74Z", "#EEF1F7", 1)+P_("M153 73 L147 78 L168 118 L174 112 L160 73Z", col, 1.2)+P_("M175 73 L182 79 L161 121 L154 115 L169 73Z", mix(col, "#FFFFFF", .15), 1.2)
    s += P_("M150 120 H185 L184 132 H151Z", mix(col, INK, .35), 1.2)+LN("M151 124 H184", e, 1.2)+strip([(152, 127), (124, 140), (96, 134), (66, 146), (38, 140)], 6, 1, col, 1, .3, 1.6)+strip([(152, 129), (128, 152), (104, 156), (82, 172)], 5, 1, e, 1, .3, 1.4)
    # tay trái chắp sau lưng, tay áo phồng gió
    s += P_("M138 82 C122 92 110 106 92 112 C78 116 64 110 48 116 C62 126 62 134 54 144 C80 148 110 146 128 134 C142 124 150 110 152 96Z", D)+SH("M152 96 C142 118 112 132 72 132 C92 138 72 142 54 144 C80 148 110 146 128 134 C142 124 150 110 152 96Z", .5)+LN("M48 116 C62 126 62 134 54 144", e, 2)+LN("M138 92 C124 108 102 118 78 120", INK, 1.2)
    # tay phải bắt kiếm chỉ
    s += P_("M188 80 C200 90 208 100 214 98 L224 88 L234 97 C232 114 224 134 210 142 C198 136 188 122 180 108Z", D)+SH("M182 106 C196 116 212 116 233 100 C230 116 222 134 210 142 C198 136 188 122 180 108Z", .5)+LN("M234 97 C232 114 224 134 210 142", e, 2)+P_("M218 95 L226 82 L236 89 L230 101Z", "#1A1C28", 1.2)+LN("M222 95 L230 85", e, 1.6)+hand_seal(232, 82, 1.02, 16)
    return s+sword(14, 264, 219, u, col, 7)+head(163, 42, .86, col), (163, 46)

HALO = dict(asks="#FFD36E", blocked="#FF5A3C", finished="#8CF2BC", working="#F4E3B4", idle="#C9CFE0")
def star(x, y, r, col, op=1): k = r*.16; return f'<path d="M{x} {y-r} Q{x+k} {y-k} {x+r} {y} Q{x+k} {y+k} {x} {y+r} Q{x-k} {y+k} {x-r} {y} Q{x-k} {y-k} {x} {y-r}Z" fill="{col}" opacity="{op}"/>'
def halo(c, st, style, R=47):
    """style A: vòng sao (ảnh ref 2) · B: vòng mảnh + sao + quầng trong · C: đĩa nguyệt luân. Trả (nét, quầng)."""
    x, y = c; g = HALO[st]; w = mix(g, "#FFFFFF", .55); s = f'<defs><radialGradient id="i{st}{style}"><stop offset="0" stop-color="{g}" stop-opacity=".62"/><stop offset=".72" stop-color="{g}" stop-opacity=".26"/><stop offset="1" stop-color="{g}" stop-opacity=".05"/></radialGradient></defs>'
    n, big, dot = (24, 6, 1.6) if style == "A" else (16, 6.4, 1.5)
    if style == "C": s += f'<circle cx="{x}" cy="{y}" r="{R}" fill="{mix(g,"#FFF6DC",.5)}" opacity=".5"/><circle cx="{x}" cy="{y}" r="{R}" fill="none" stroke="{w}" stroke-width="2.2"/>'; return s, s
    s += f'<circle cx="{x}" cy="{y}" r="{R}" fill="url(#i{st}{style})"/>'
    if st == "idle": s += f'<circle cx="{x}" cy="{y}" r="{R}" fill="none" stroke="{w}" stroke-width="1.6" opacity=".75"/>'; return s, s
    if style == "B":
        if st == "blocked":
            for a0, a1 in ((-160, -112), (-102, -62), (-50, -8), (4, 40), (142, 186)):
                p0, p1 = [(x+R*math.cos(math.radians(a)), y+R*math.sin(math.radians(a))) for a in (a0, a1)]; s += f'<path d="M{p0[0]} {p0[1]} A{R} {R} 0 0 1 {p1[0]} {p1[1]}" fill="none" stroke="{w}" stroke-width="3.6"/>'
            for a in (-107, -56, -2): q = math.radians(a); s += f'<path d="M{x+(R-8)*math.cos(q)} {y+(R-8)*math.sin(q)} l{5*math.cos(q+.7)} {5*math.sin(q+.7)} l{5*math.cos(q-.7)} {5*math.sin(q-.7)} l{6*math.cos(q+.5)} {6*math.sin(q+.5)}" stroke="{g}" stroke-width="1.6" fill="none"/>'
            return s, s
        s += f'<circle cx="{x}" cy="{y}" r="{R}" fill="none" stroke="{w}" stroke-width="2.1"/>'
        if st == "finished": s += f'<circle cx="{x}" cy="{y}" r="{R+9}" fill="none" stroke="{g}" stroke-width="1.3" opacity=".8"/>'
    for i in range(n):
        a = 2*math.pi*i/n-math.pi/2; px, py = x+R*math.cos(a), y+R*math.sin(a)
        if i % 2 == 0: s += star(px, py, big*(1.35 if i % 4 == 0 else 1), w)
        else: s += f'<circle cx="{px}" cy="{py}" r="{dot}" fill="{w}"/>'
    return s, s
def sprite_sheet(items, style="B"):
    """items: (trạng thái, màu áo). Trả list RGBA ở Q x."""
    n = len(items); body = lay = ""
    for i, (st, col) in enumerate(items):
        b, c = (ride if st in ("working", "asks") else sit)(f"{i}{style}", col); h, _ = halo(c, st, style); body += f'<svg x="{i*U}" width="{U}" height="{U}" viewBox="{-OX} {-OY} {U} {U}">{b}</svg>'; lay += f'<svg x="{i*U}" width="{U}" height="{U}" viewBox="{-OX} {-OY} {U} {U}">{h}</svg>'
    B, L = svg(body, U*n, U), svg(lay, U*n, U); out = []
    for i, (st, col) in enumerate(items):
        f, h = B[:, i*U*Q:(i+1)*U*Q].copy(), L[:, i*U*Q:(i+1)*U*Q]; g = hexa(HALO[st]); a = f[..., 3]; k = .35 if st == "idle" else 1
        rim = np.clip(a-gaussian_filter(shift(a, (5*Q/4*1.6, 0), order=1), 2.2), 0, 1)*a; glow_in = np.exp(-((np.mgrid[0:U*Q, 0:U*Q][0]/Q-60-OY)/70)**2)          # sáng viền hắt từ hào quang
        f[..., :3] = f[..., :3]*(.88+.12*glow_in[..., None]); t = np.clip(rim*1.1*k*(.35+.65*glow_in), 0, .9)[..., None]; f[..., :3] = f[..., :3]*(1-t)+(g*.55+.45)*t
        bloom = np.clip(gaussian_filter(h[..., 3], 5*Q/2)*1.05+gaussian_filter(h[..., 3], 15*Q/2)*.75, 0, .8)*k; body_glow = gaussian_filter(a, 9*Q)*.30*k
        A = np.zeros_like(f); col3 = np.broadcast_to(g, f[..., :3].shape)
        def put(rgb_, al): nonlocal A; o = al+A[..., 3]*(1-al); A[..., :3] = np.where(o[..., None] > 1e-4, (rgb_*al[..., None]+A[..., :3]*(A[..., 3]*(1-al))[..., None])/np.maximum(o, 1e-4)[..., None], 0); A[..., 3] = o
        put(col3, np.clip(body_glow, 0, .5)); put(col3, bloom); put(h[..., :3], h[..., 3]*(1 if st != "idle" else .6)); o = hexa(mix(col, "#FFFFFF", .42)); line = np.clip(gaussian_filter(maximum_filter(a, 9), 1)-a, 0, 1)     # viền khí theo màu áo
        put(np.broadcast_to(o, col3.shape), gaussian_filter(line, 7)*(1.1 if st != "idle" else .3)); put(np.broadcast_to(o, col3.shape), line*(.95 if st != "idle" else .45)); put(f[..., :3], a*(1 if st != "idle" else .85)); out.append(A)
    return out
def size(a, px): 
    p = a.copy(); p[..., :3] *= p[..., 3:]; im = [Image.fromarray(p[..., i]).resize((px, px), Image.LANCZOS) for i in range(4)]; r = np.stack([np.asarray(x) for x in im], -1); r[..., :3] = np.where(r[..., 3:] > 1e-3, r[..., :3]/np.maximum(r[..., 3:], 1e-3), 0); return np.clip(r, 0, 1)
def lay(img, a, x, y):
    H, W = img.shape[:2]; h, w = a.shape[:2]; y0, x0, y1, x1 = max(y, 0), max(x, 0), min(y+h, H), min(x+w, W); a = a[y0-y:y1-y, x0-x:x1-x]; img[y0:y1, x0:x1] = img[y0:y1, x0:x1]*(1-a[..., 3:])+a[..., :3]*a[..., 3:]
if __name__ == "__main__":
    import concurrent.futures as cf
    IT = [("asks", "#3E93C2"), ("blocked", "#DD9A26"), ("working", "#7650B8"), ("finished", "#27877C"), ("idle", "#D65D86")]
    with cf.ThreadPoolExecutor(3) as p: S = list(p.map(lambda s: sprite_sheet(IT, s), "ABC"))
    W, H = 2300, 3*470; yy = np.linspace(0, 1, 470)[:, None, None]; bg = (hexa("#0B0D14")*(1-yy)+hexa("#12283a")*yy)*np.ones((470, W, 3), np.float32); img = np.concatenate([bg]*3).astype(np.float32)
    for r, row in enumerate(S):
        for i, a in enumerate(row):
            lay(img, size(a, 300), 10+i*310, 20+r*470); lay(img, size(a, 184), 1580+(i % 3)*220, 20+(i//3)*200+r*470); lay(img, size(a, 92), 60+i*310, 350+r*470)
    Image.fromarray((np.clip(img, 0, 1)*255).astype("uint8")).save(sys.argv[1])
