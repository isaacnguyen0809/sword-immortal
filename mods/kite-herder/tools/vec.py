"""Small vector kit: smooth paths through points, and SVG -> RGBA arrays through headless Chromium."""
import ctypes, glob, os, subprocess, sys, tempfile, threading, time
import numpy as np
from PIL import Image

SHELL = sorted(glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/*headless*shell*')))
SHELL = [p for p in SHELL if os.access(p, os.X_OK) and os.path.isfile(p)][-1]

LIMIT = 2.0e9        # bytes: it stops itself long before it pushes other programs into swap


def footprint():
    buf = (ctypes.c_uint64 * 64)(); ctypes.CDLL(None).proc_pid_rusage(os.getpid(), 0, buf); return buf[9]


def guard():
    while True:
        if footprint() > LIMIT: sys.stderr.write(f'guard: {footprint()/1e9:.1f} GB, stopping\n'); sys.stderr.flush(); os._exit(9)
        time.sleep(.1)


threading.Thread(target=guard, daemon=True).start()


def path(points, closed=True, k=0.36):
    """A smooth curve through points. (x, y) is smooth, (x, y, 'c') a corner. k: handle length as a share of the segment."""
    n = len(points)
    P = [(p[0], p[1]) for p in points]
    C = [len(p) > 2 for p in points]
    def unit(dx, dy):
        m = (dx * dx + dy * dy) ** .5 or 1
        return dx / m, dy / m
    def tan(i):
        if C[i] or (not closed and i in (0, n - 1)): return None
        a, b, p = P[(i - 1) % n], P[(i + 1) % n], P[i]
        # weigh the two directions by the other side's length, so short segments don't kink
        la = ((p[0]-a[0])**2 + (p[1]-a[1])**2) ** .5 or 1; lb = ((b[0]-p[0])**2 + (b[1]-p[1])**2) ** .5 or 1
        ua, ub = ((p[0]-a[0])/la, (p[1]-a[1])/la), ((b[0]-p[0])/lb, (b[1]-p[1])/lb)
        return unit(ua[0]*lb + ub[0]*la, ua[1]*lb + ub[1]*la)
    T = [tan(i) for i in range(n)]
    out = [f'M{P[0][0]:.2f} {P[0][1]:.2f}']
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        a, b = P[i], P[j]
        d = ((b[0]-a[0])**2 + (b[1]-a[1])**2) ** .5
        c1 = (a[0] + T[i][0]*d*k, a[1] + T[i][1]*d*k) if T[i] else None
        c2 = (b[0] - T[j][0]*d*k, b[1] - T[j][1]*d*k) if T[j] else None
        # a corner aims its handle at the other end's handle: a clean arc, not a straight stub
        if c1 is None: q = c2 or b; c1 = (a[0] + (q[0]-a[0])*.4, a[1] + (q[1]-a[1])*.4)
        if c2 is None: q = c1; c2 = (b[0] + (q[0]-b[0])*.4, b[1] + (q[1]-b[1])*.4)
        out.append(f'C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {b[0]:.2f} {b[1]:.2f}')
    return ' '.join(out) + ('Z' if closed else '')


def raster(svg_body, w, h, scale, defs=''):
    """RGBA float array (h*scale, w*scale, 4), straight alpha, from SVG markup drawn on nothing."""
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'a.html'); o = os.path.join(d, 'a.png')
        open(f, 'w').write(f'<!doctype html><style>*{{margin:0}}html,body{{background:transparent;overflow:hidden}}svg{{display:block}}</style>'
                           f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{defs}</defs>{svg_body}</svg>')
        subprocess.run([SHELL, '--headless', '--disable-gpu', '--hide-scrollbars', '--default-background-color=00000000', f'--force-device-scale-factor={scale}',
                        f'--window-size={int(np.ceil(w))},{int(np.ceil(h))}', f'--screenshot={o}', 'file://' + f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        return np.asarray(Image.open(o).convert('RGBA')).astype(np.float32) / 255
