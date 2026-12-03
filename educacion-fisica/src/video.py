"""Vídeo dinámico (~40 s) del Circuito de Velocidad y Agilidad con cámara 3D móvil."""
import math, subprocess, sys, os, random
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), "..")
W, H, SS, FPS = 1280, 720, 2, 25
CW, CH = W * SS, H * SS
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_fc = {}
def font(sz, bold=True):
    k = (int(sz * SS), bold)
    if k not in _fc: _fc[k] = ImageFont.truetype(FB if bold else FR, k[0])
    return _fc[k]
def lerp(a, b, u): return a + (b - a) * u
def smooth(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def mix(c1, c2, u): return tuple(int(lerp(a, b, u)) for a, b in zip(c1, c2))

# ---------------- cámara ----------------
NEAR = 0.3
CAMS = {}
def set_cam(pos, tgt, hfov=60.0, hum=1.9):
    p = np.array(pos, float); f = np.array(tgt, float) - p; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.0]);
    if np.linalg.norm(r) < 1e-6: r = np.array([1.0, 0, 0])
    r /= np.linalg.norm(r); u = np.cross(r, f)
    CAMS.update(p=tuple(p), f=tuple(f), r=tuple(r), u=tuple(u), F=(CW / 2) / math.tan(math.radians(hfov) / 2), hum=hum)
def cam(x, y, z=0.0):
    px, py, pz = CAMS["p"]; dx, dy, dz = x - px, y - py, z - pz
    r, u, f = CAMS["r"], CAMS["u"], CAMS["f"]
    return (dx * r[0] + dy * r[1] + dz * r[2], dx * u[0] + dy * u[1] + dz * u[2], dx * f[0] + dy * f[1] + dz * f[2])
def proj(c):
    F = CAMS["F"]; return (CW / 2 + F * c[0] / c[2], CH / 2 - F * c[1] / c[2])
def P(x, y, z=0.0):
    c = cam(x, y, z); return proj(c) if c[2] > NEAR else None
def poly(d, pts, fill):
    cs = [cam(*p) if len(p) == 3 else cam(p[0], p[1], 0) for p in pts]
    out = []
    for i in range(len(cs)):
        a, b = cs[i], cs[(i + 1) % len(cs)]
        ia, ib = a[2] > NEAR, b[2] > NEAR
        if ia: out.append(a)
        if ia != ib:
            t = (NEAR - a[2]) / (b[2] - a[2]); out.append(tuple(a[k] + (b[k] - a[k]) * t for k in range(3)))
    if len(out) >= 3: d.polygon([proj(c) for c in out], fill=fill)
def line3(d, a, b, fill, width):
    ca, cb = cam(*a), cam(*b)
    if ca[2] <= NEAR and cb[2] <= NEAR: return
    if ca[2] <= NEAR or cb[2] <= NEAR:
        t = (NEAR - ca[2]) / (cb[2] - ca[2]); m = tuple(ca[k] + (cb[k] - ca[k]) * t for k in range(3))
        if ca[2] <= NEAR: ca = m
        else: cb = m
    d.line([proj(ca), proj(cb)], fill=fill, width=max(1, int(width)))
def pxw(x, y, z, w):  # anchura en px de w metros a esa profundidad
    c = cam(x, y, z); return CAMS["F"] * w / c[2] if c[2] > NEAR else 0

# ---------------- circuito ----------------
def seg(a, b, n=40):
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
def arc(cx, cy, r, a0, a1, n=40):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
POLES = [(20.0, y) for y in (4, 6.5, 9, 11.5, 14, 16.5)]
sl = [(20 + 1.15 * math.cos(math.pi * (y - 4) / 2.5), y) for y in np.linspace(3, 17.5, 220)]
SECTIONS = [
    dict(n=1, name="Sprint 16 m", short="SPRINT", mode="run", col=(230, 57, 70), pts=seg((2, 2), (18, 2))),
    dict(n=2, name="Slalom 6 picas", short="SLALOM", mode="run", col=(247, 140, 30), pts=seg((18, 2), sl[0], 8)[:-1] + sl + seg(sl[-1], (20, 18), 4)[1:]),
    dict(n=3, name="Desplazamiento lateral 8 m", short="LATERAL", mode="shuffle", col=(250, 210, 40), pts=seg((20, 18), (28, 18))),
    dict(n=4, name="Diagonal + tocar cono", short="DIAGONAL + TOQUE", mode="run", col=(60, 190, 90), pts=seg((28, 18), (35, 11))),
    dict(n=5, name="Giro al cono + sprint final", short="GIRO + SPRINT FINAL", mode="run", col=(160, 90, 220),
         pts=seg((35, 11), (29.6, 11), 30)[:-1] + arc(29.0, 11.0, 0.6, 0, -math.pi * 0.75, 12) + seg((29.0 + 0.6 * math.cos(-math.pi * .75), 11.0 + 0.6 * math.sin(-math.pi * .75)), (38, 2), 50)[1:]),
]
REF = [3.1, 4.6, 2.4, 2.3, 3.6]
for s in SECTIONS:
    p = np.array(s["pts"]); dd = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s["arr"], s["cum"], s["L"] = p, dd, dd[-1]
TOTAL_M = sum(s["L"] for s in SECTIONS)
CONES = [(2, 0.8), (2, 3.2), (20, 18.9), (28, 18.9), (35.45, 11.05), (29, 11), (38, 0.7), (38, 3.3)]
def at(s, dist):
    dist = min(max(dist, 0), s["L"])
    i = max(1, min(np.searchsorted(s["cum"], dist), len(s["cum"]) - 1))
    a, b = s["arr"][i - 1], s["arr"][i]; sl_ = s["cum"][i] - s["cum"][i - 1]
    u = (dist - s["cum"][i - 1]) / sl_ if sl_ else 0
    return a + (b - a) * u, (b - a) / (sl_ or 1)

BAR_M = [(15.0, 10), (15.6, 9), (16.3, 8), (17.0, 7), (17.8, 6), (18.7, 5), (19.8, 4), (21.0, 3), (22.5, 2)]
BAR_F = [(16.8, 10), (17.5, 9), (18.3, 8), (19.2, 7), (20.1, 6), (21.2, 5), (22.4, 4), (23.8, 3), (25.5, 2)]
def nota(t, sexo):
    for lim, n in (BAR_M if sexo == "M" else BAR_F):
        if t <= lim + 1e-9: return n
    return 1
def fs(x, d=2): return f"{x:.{d}f}".replace(".", ",")

R = dict(name="Marcos", sexo="M", T=15.4, shirt=(220, 40, 50), shorts=(30, 30, 40), skin=(236, 196, 160), hair=(60, 40, 25))
K = R["T"] / sum(REF)
SPLITS = list(np.cumsum(REF) * K)

def runner_state(tr):
    acc_t, acc_d = 0, 0
    for i, s in enumerate(SECTIONS):
        dur = REF[i] * K; run_dur = dur - (0.3 * K if s["n"] == 4 else 0)
        if tr <= acc_t + dur:
            u = max(0, (tr - acc_t) / run_dur)
            if u > 1:
                p, v = at(s, s["L"]); return dict(pos=p, mv=v, mode="crouch", sec=i, dist=acc_d + s["L"])
            dist = s["L"] * (u ** 1.45 if i == 0 else u)
            p, v = at(s, dist)
            return dict(pos=p, mv=v, mode=s["mode"], sec=i, dist=acc_d + dist)
        acc_t += dur; acc_d += s["L"]
    ex = tr - R["T"]; dd = 3.6 * (1 - math.exp(-ex * 1.5))
    p = (38 + dd * .75, 2 - dd * .55)
    return dict(pos=p, mv=(1, -0.7), mode="run" if ex < 1.8 else "idle", sec=6, dist=TOTAL_M + dd)
def phase_of(st):
    cyc = {"run": 2.7, "shuffle": 1.3, "back": 1.5}.get(st["mode"], 2.7)
    return st["dist"] / cyc * 2 * math.pi

# ---------------- escena ----------------
COURT, RUNOFF, WL = (196, 112, 98), (182, 104, 92), (245, 240, 235)
BOX = (-35, 75, -35, 55)
TREES = [(x, 51, 0) for x in range(-30, 75, 8)] + [(-31, y, 0) for y in range(-28, 52, 9)] + [(71, y, 0) for y in range(-26, 52, 10)]
SPECT = [(6, 23.2, (240, 200, 40)), (7.3, 23.6, (120, 70, 160)), (10.5, 23.1, (255, 255, 255)), (29, 23.4, (230, 100, 40)), (30.4, 23.0, (60, 60, 70)), (33, 23.5, (40, 170, 170))]
TEACH = dict(shirt=(25, 40, 80), shorts=(25, 40, 80), skin=(225, 185, 150), hair=(90, 90, 90))
MATES = [((-0.9, 4.9), dict(shirt=(40, 120, 220), skin=(225, 180, 140), hair=(110, 60, 30))),
         ((0.1, 5.7), dict(shirt=(30, 160, 90), skin=(200, 150, 110), hair=(20, 15, 10)))]
SKY = None

def ground_line(d, pts, w, col):
    for (x1, y1), (x2, y2) in zip(pts[:-1], pts[1:]):
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * w / 2, dx / L * w / 2
        poly(d, [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], col)

def draw_world(im, d):
    im.paste(SKY)
    x0, x1, y0, y1 = BOX
    poly(d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (186, 182, 172))
    for k in range(x0, x1, 6): ground_line(d, [(k, y0), (k, y1)], 0.04, (172, 168, 159))
    for k in range(y0, y1, 6): ground_line(d, [(x0, k), (x1, k)], 0.04, (172, 168, 159))
    walls = [((x0, y1), (x1, y1)), ((x1, y0), (x1, y1)), ((x0, y0), (x0, y1)), ((x0, y0), (x1, y0))]
    walls.sort(key=lambda w: -cam((w[0][0] + w[1][0]) / 2, (w[0][1] + w[1][1]) / 2, 5)[2])
    for (ax, ay), (bx, by) in walls:
        poly(d, [(ax, ay, 0), (bx, by, 0), (bx, by, 11), (ax, ay, 11)], (196, 120, 96))
        L = math.hypot(bx - ax, by - ay); n = int(L / 6)
        for i in range(n):
            u0, u1 = (i * 6 + 1.5) / L, (i * 6 + 4.5) / L
            for z0 in (3, 7):
                poly(d, [(lerp(ax, bx, u0), lerp(ay, by, u0), z0), (lerp(ax, bx, u1), lerp(ay, by, u1), z0),
                         (lerp(ax, bx, u1), lerp(ay, by, u1), z0 + 2), (lerp(ax, bx, u0), lerp(ay, by, u0), z0 + 2)], (120, 150, 172))
    for tx, ty, _ in sorted(TREES, key=lambda t: -cam(t[0], t[1], 3)[2]):
        a, b = P(tx, ty, 0), P(tx, ty, 4.5)
        if a and b:
            d.line([a, b], fill=(110, 80, 50), width=max(2, int(pxw(tx, ty, 2, .4))))
            r = pxw(tx, ty, 5, 2.6)
            d.ellipse([b[0] - r, b[1] - r * 1.1, b[0] + r, b[1] + r * .7], fill=(70, 130, 60))
            d.ellipse([b[0] - r * .6, b[1] - r * 1.0, b[0] + r * .3, b[1] - r * .2], fill=(95, 155, 75))
    poly(d, [(-1.6, -1.6), (41.6, -1.6), (41.6, 21.6), (-1.6, 21.6)], RUNOFF)
    poly(d, [(0, 0), (40, 0), (40, 20), (0, 20)], COURT)
    w = 0.09
    ground_line(d, [(0, 0), (40, 0), (40, 20), (0, 20), (0, 0)], w, WL)
    ground_line(d, [(20, 0), (20, 20)], w, WL)
    ground_line(d, arc(20, 10, 3, 0, 2 * math.pi, 60), w, WL)
    ground_line(d, arc(0, 8.5, 6, -math.pi / 2, 0, 24) + arc(0, 11.5, 6, 0, math.pi / 2, 24), w, WL)
    ground_line(d, arc(40, 8.5, 6, -math.pi / 2, -math.pi, 24) + arc(40, 11.5, 6, math.pi, math.pi / 2, 24), w, WL)
    for x in (6, 10, 30, 34, 20): ground_line(d, [(x - .12, 10), (x + .12, 10)], .22, WL)
    ground_line(d, [(2, 0.8), (2, 3.2)], 0.12, (255, 255, 255))
    for i in range(8):
        for j in range(2):
            y0_ = 0.7 + i * 0.325; xx = 37.85 + j * 0.15
            poly(d, [(xx, y0_), (xx + .15, y0_), (xx + .15, y0_ + .325), (xx, y0_ + .325)], (20, 20, 20) if (i + j) % 2 else (250, 250, 250))

def goal(d, gx, sg):
    b = gx + sg * 1.0
    for yy in np.linspace(8.5, 11.5, 7): line3(d, (gx, yy, 2), (b, yy, 0), (225, 225, 225), 2)
    for zz in np.linspace(0, 2, 5): line3(d, (gx + sg * (1 - zz / 2), 8.5, zz), (gx + sg * (1 - zz / 2), 11.5, zz), (225, 225, 225), 2)
    pw = pxw(gx, 10, 1, .09)
    for yy in (8.5, 11.5): line3(d, (gx, yy, 0), (gx, yy, 2), (250, 250, 250), pw)
    line3(d, (gx, 8.5, 2), (gx, 11.5, 2), (250, 250, 250), pw)

def draw_path(d, upto=None, faint=False, width=0.16):
    acc = 0
    for s in SECTIONS:
        if upto is not None and upto <= acc: break
        L = s["L"] if upto is None else min(s["L"], upto - acc)
        pts = [tuple(p) for p, c in zip(s["arr"], s["cum"]) if c <= L]
        col = mix(s["col"], COURT, .5) if faint else s["col"]
        if len(pts) > 1:
            step = 3 if len(pts) > 60 else 1
            pts2 = pts[::step] + ([pts[-1]] if (len(pts) - 1) % step else [])
            for i in range(len(pts2) - 1):
                if s["mode"] != "run" and i % 2: continue
                ground_line(d, pts2[i:i + 2], width, col)
            if L >= s["L"] - 1e-6:
                (x2, y2), (x1, y1) = pts[-1], pts[-4]
                a = math.atan2(y2 - y1, x2 - x1)
                poly(d, [(x2 + .45 * math.cos(a), y2 + .45 * math.sin(a)), (x2 + .55 * math.cos(a + 2.4), y2 + .55 * math.sin(a + 2.4)),
                         (x2 + .55 * math.cos(a - 2.4), y2 + .55 * math.sin(a - 2.4))], col)
        acc += s["L"]

BADGE_POS = {1: (10, 3.4), 2: (22.3, 10.0), 3: (24, 16.7), 4: (33.1, 15.8), 5: (33.6, 6.0)}
def badge(d, s, k=1.0):
    p = P(*BADGE_POS[s["n"]], 0.0)
    if not p: return
    r = 26 * SS * k
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=s["col"], outline=(255, 255, 255), width=int(4 * k) + 1)
    d.text(p, str(s["n"]), font=font(22 * k), fill=(255, 255, 255), anchor="mm")

def cone(d, x, y):
    b, t = P(x, y), P(x, y, 0.32)
    if not (b and t): return
    r = pxw(x, y, 0, .15)
    d.ellipse([b[0] - r * 1.4, b[1] - r * .45, b[0] + r * 1.4, b[1] + r * .45], fill=(220, 90, 10))
    d.polygon([(b[0] - r, b[1]), (b[0] + r, b[1]), t], fill=(255, 120, 20))
    m = (lerp(b[1], t[1], .45)); d.line([(lerp(b[0] - r, t[0], .45), m), (lerp(b[0] + r, t[0], .45), m)], fill=(255, 255, 255), width=max(2, int(r * .35)))

def pole(d, x, y):
    b = P(x, y)
    if not b: return
    r = pxw(x, y, 0, .2)
    d.ellipse([b[0] - r, b[1] - r * .4, b[0] + r, b[1] + r * .4], fill=(40, 40, 40))
    for i in range(6):
        line3(d, (x, y, 1.3 * i / 6), (x, y, 1.3 * (i + 1) / 6), (250, 210, 30) if i % 2 == 0 else (20, 20, 20), max(3, pxw(x, y, .6, .05)))

def person(d, x, y, phase=0.0, mv=(1, 0), mode="idle", c=None, t=0.0, arm_up=False):
    c = c or {}
    shirt, shorts = c.get("shirt", (90, 90, 100)), c.get("shorts", (40, 40, 50))
    skin, hair = c.get("skin", (230, 190, 150)), c.get("hair", (50, 35, 20))
    fp, hp = P(x, y), P(x, y, CAMS["hum"])
    if not (fp and hp): return
    fx, fy = fp; h = fy - hp[1]
    if h < 4: h = max(h, pxw(x, y, 0, .6))
    q = P(x + mv[0] * .5, y + mv[1] * .5)
    if q: sx, sy = q[0] - fx, q[1] - fy
    else: sx, sy = 1, 0
    cx = sx / (math.hypot(sx, sy) or 1)
    face = cx if abs(cx) > .25 else (1 if cx >= 0 else -1) * .25
    if mode == "back": face = -face
    crouch = 0.72 if mode == "crouch" else (0.92 if mode == "ready" else 1.0)
    bob = (abs(math.sin(phase)) * .025 * h) if mode in ("run", "back") else (math.sin(t * 2.2 + x) * .006 * h if mode == "idle" else 0)
    d.ellipse([fx - .22 * h, fy - .05 * h, fx + .22 * h, fy + .05 * h], fill=(150, 112, 104) if 0 <= x <= 40 and 0 <= y <= 20 else (150, 146, 138))
    hip = (fx, fy - .5 * h * crouch - bob)
    lean = {"run": .10, "back": -.05, "crouch": .18, "ready": .14}.get(mode, 0) * face * h
    sh = (hip[0] + lean, fy - .80 * h * crouch - bob)
    lw, aw = max(3, int(h * .085)), max(3, int(h * .065))
    sgn = 1 if face > 0 else -1
    def leg(ph, side):
        if mode in ("run", "back"):
            amp = (.28 if mode == "run" else .17) * h; dirm = 1 if mode == "run" else -1
            fxo = amp * math.sin(ph) * (abs(cx) * .9 + .1) * sgn * dirm
            lift = max(0, math.cos(ph)) * .14 * h
            foot = (fx + fxo + .04 * h * math.sin(ph) * (1 - abs(cx)), fy - lift)
            knee = ((hip[0] + foot[0]) / 2 + .08 * h * sgn * max(0, math.cos(ph)) * dirm, (hip[1] + foot[1]) / 2 - lift * .3)
        elif mode == "shuffle":
            spread = (.10 + .12 * abs(math.sin(ph))) * h
            foot = (fx + spread * (1 if side == 0 else -1), fy - .03 * h * max(0, math.sin(ph * 2)))
            knee = ((hip[0] + foot[0]) / 2, (hip[1] + foot[1]) / 2 - .02 * h)
        elif mode == "crouch":
            foot = (fx + (.16 if side == 0 else -.12) * h * face, fy); knee = (foot[0] + .14 * h * face, (hip[1] + foot[1]) / 2 - .05 * h)
        elif mode == "ready":
            foot = (fx + (.15 if side == 0 else -.17) * h * sgn, fy); knee = ((hip[0] + foot[0]) / 2 + .05 * h * face, (hip[1] + foot[1]) / 2)
        else:
            foot = (fx + (.06 if side == 0 else -.06) * h, fy); knee = ((hip[0] + foot[0]) / 2, (hip[1] + foot[1]) / 2)
        d.line([hip, knee], fill=shorts, width=lw); d.line([knee, foot], fill=skin, width=lw)
        d.ellipse([foot[0] - lw * .9, foot[1] - lw * .6, foot[0] + lw * .9, foot[1] + lw * .5], fill=(245, 245, 245))
    def arm(ph, side):
        if mode in ("run", "back"):
            sw = (.20 if mode == "run" else .12) * h * math.sin(ph) * sgn
            hand = (sh[0] - sw, sh[1] + .26 * h - abs(math.sin(ph)) * .06 * h)
        elif mode == "shuffle": hand = (sh[0] + (.20 if side == 0 else -.20) * h, sh[1] + .20 * h)
        elif mode == "crouch": hand = (fx + .30 * h * face, fy) if side == 0 else (sh[0] - .05 * h * face, sh[1] + .25 * h)
        elif arm_up and side == 0: hand = (sh[0] + .12 * h, sh[1] - .22 * h)
        elif mode == "celebrate": hand = (sh[0] + (.18 if side == 0 else -.18) * h, sh[1] - .28 * h)
        else: hand = (sh[0] + (.07 if side == 0 else -.07) * h, sh[1] + .30 * h)
        elb = ((sh[0] + hand[0]) / 2 - .03 * h * face, (sh[1] + hand[1]) / 2)
        d.line([sh, elb, hand], fill=skin, width=aw, joint="curve")
        if arm_up and side == 0: d.rectangle([hand[0] - aw, hand[1] - aw * 1.6, hand[0] + aw, hand[1]], fill=(20, 20, 20))
    arm(phase + math.pi, 1); leg(phase + math.pi, 1)
    tw = .13 * h
    d.polygon([(hip[0] - tw * .8, hip[1]), (hip[0] + tw * .8, hip[1]), (sh[0] + tw, sh[1]), (sh[0] - tw, sh[1])], fill=shirt)
    d.rectangle([hip[0] - tw * .85, hip[1] - .02 * h, hip[0] + tw * .85, hip[1] + .09 * h], fill=shorts)
    leg(phase, 0); arm(phase, 0)
    hr = .085 * h; hc = (sh[0] + .02 * h * face, sh[1] - .11 * h)
    d.ellipse([hc[0] - hr, hc[1] - hr, hc[0] + hr, hc[1] + hr], fill=skin)
    d.chord([hc[0] - hr * 1.05, hc[1] - hr * 1.1, hc[0] + hr * 1.05, hc[1] + hr * .5], 180, 360, fill=hair)

def draw_objects(d, t, st=None, ready=False, arm_up=False):
    objs = []
    def add(x, y, z, f): objs.append((cam(x, y, z)[2], f))
    for x, y in POLES: add(x, y, .5, lambda x=x, y=y: pole(d, x, y))
    for x, y in CONES: add(x, y, 0, lambda x=x, y=y: cone(d, x, y))
    for gx, sg in ((0, -1), (40, 1)): add(gx + sg * .5, 10, 1, lambda gx=gx, sg=sg: goal(d, gx, sg))
    for x, y, col in SPECT: add(x, y, 1, lambda x=x, y=y, col=col: person(d, x, y, mode="idle", t=t, mv=(0, -1), c=dict(shirt=col)))
    add(39.0, -1.2, 1, lambda: person(d, 39.0, -1.2, mode="idle", t=t, mv=(-1, 0), c=TEACH, arm_up=arm_up))
    add(3.4, -0.9, 1, lambda: person(d, 3.4, -0.9, mode="idle", t=t, mv=(-1, 0), c=dict(TEACH, shirt=(200, 200, 205))))
    for (x, y), c in MATES: add(x, y, 1, lambda x=x, y=y, c=c: person(d, x, y, mode="idle", t=t, mv=(1, 0), c=c))
    if st is None: st = dict(pos=(1.6, 2.0), mv=(1, 0), mode="ready" if ready else "idle", dist=0)
    px, py = st["pos"]
    add(px, py, 1, lambda: person(d, px, py, phase=phase_of(st), mv=st["mv"], mode=st["mode"], c=R, t=t))
    for _, f in sorted(objs, key=lambda o: -o[0]): f()

def trail(d, tr):
    pts = []
    for i in range(14):
        tt = tr - i * 0.035
        if tt < 0: break
        pts.append(runner_state(tt)["pos"])
    for i in range(len(pts) - 1):
        u = i / 14; s = SECTIONS[min(runner_state(tr)["sec"], 4)]
        ground_line(d, [tuple(pts[i]), tuple(pts[i + 1])], 0.55 * (1 - u), mix(s["col"], COURT, .25 + .7 * u))

# ---------------- HUD ----------------
def panel(d, box, fill=(15, 20, 35), r=16):
    d.rounded_rectangle([v * SS for v in box], radius=r * SS, fill=fill)
def txt(d, xy, s, sz, col=(255, 255, 255), bold=True, anchor="la"):
    d.text((xy[0] * SS, xy[1] * SS), s, font=font(sz, bold), fill=col, anchor=anchor)
def header(d):
    panel(d, (16, 14, 420, 50)); d.rectangle([16 * SS, 14 * SS, 23 * SS, 50 * SS], fill=(230, 57, 70))
    txt(d, (34, 32), "EF · Circuito de Velocidad y Agilidad", 16, anchor="lm")
def minimap(d, tr=None, upto=None):
    x0, y0, s = W - 16 - 220, H - 16 - 120, 5.2
    panel(d, (x0 - 10, y0 - 10, x0 + 218, y0 + 114), (15, 20, 35, 255), 12)
    M = lambda x, y: ((x0 + 4 + x * s) * SS, (y0 + 2 + (20 - y) * s) * SS)
    d.rectangle([*M(0, 20), *M(40, 0)], fill=COURT, outline=WL, width=2)
    d.line([M(20, 0), M(20, 20)], fill=WL, width=2)
    for sct in SECTIONS:
        pts = [M(*p) for p in sct["arr"][::4]] + [M(*sct["arr"][-1])]
        d.line(pts, fill=sct["col"], width=5)
    if tr is not None:
        p = runner_state(tr)["pos"]; c = M(*p); r = 7 * SS
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(255, 255, 255), outline=(20, 20, 20), width=4)
def banner(d, s, u):
    """Rótulo de tramo que entra desde la izquierda (u = segundos desde que empieza)."""
    if u < 0 or u > 1.6: return
    k = smooth(u / 0.25) * (1 - smooth((u - 1.3) / 0.3))
    x = -520 + 536 * k
    panel(d, (x, H - 136, x + 500, H - 64), (15, 20, 35))
    d.rectangle([x * SS, (H - 136) * SS, (x + 14) * SS, (H - 64) * SS], fill=s["col"])
    txt(d, (x + 32, H - 116), f"TRAMO {s['n']}/5", 16, s["col"], anchor="lm")
    txt(d, (x + 32, H - 88), s["short"], 30, anchor="lm")
def race_hud(d, tr, slow=False):
    header(d)
    tv = min(max(tr, 0), R["T"])
    panel(d, (W - 290, 14, W - 16, 112))
    txt(d, (W - 274, 32), "CRONO", 15, (250, 210, 40), anchor="lm")
    txt(d, (W - 30, 62), f"00:{fs(tv).zfill(5)}", 42, anchor="rm")
    if 0 < tr < R["T"]:
        v = (runner_state(tr)["dist"] - runner_state(max(0, tr - .1))["dist"]) / .1 * 3.6
        txt(d, (W - 274, 98), f"{fs(v, 1)} km/h", 15, (200, 205, 220), False, "lm")
    if not slow: panel(d, (W - 290, 120, W - 16, 120 + 5 * 30 + 12), (15, 20, 35))
    for i, (s, sp) in enumerate(zip(SECTIONS, SPLITS) if not slow else []):
        y = 138 + i * 30; done = tr >= sp; cur = (not done) and (i == 0 or tr >= SPLITS[i - 1])
        d.ellipse([(W - 276) * SS, (y - 7) * SS, (W - 262) * SS, (y + 7) * SS], fill=s["col"] if done or cur else (70, 75, 90))
        txt(d, (W - 252, y), s["short"].title()[:14], 15, (255, 255, 255) if done or cur else (120, 125, 140), done or cur, "lm")
        if done: txt(d, (W - 30, y), fs(sp), 15, (250, 210, 40), True, "rm")
        elif cur: txt(d, (W - 30, y), "•••", 15, (255, 255, 255), True, "rm")
    panel(d, (16, 58, 330, 92)); txt(d, (30, 75), "Marcos · 4º ESO · Intento 1", 16, anchor="lm")
    if slow:
        panel(d, (W / 2 - 140, 18, W / 2 + 140, 56), (200, 30, 40))
        txt(d, (W / 2, 37), "● CÁMARA LENTA ×0,25", 17, anchor="mm")
    minimap(d, tr)

# ---------------- guion y cámaras ----------------
R0 = 12.0                 # inicio de la carrera (s de vídeo)
S0, S1, SLOW = 14.75, 15.65, 0.25
RACE_END_TR = 17.0
def tr_of(vt):
    u = vt - R0
    if u < S0: return u
    if u < S0 + (S1 - S0) / SLOW: return S0 + (u - S0) * SLOW
    return S1 + (u - S0 - (S1 - S0) / SLOW)
V_RACE_END = R0 + S0 + (S1 - S0) / SLOW + (RACE_END_TR - S1)
V_RES_END = V_RACE_END + 4.5
V_TAB_END = V_RES_END + 4.5
DURATION = V_TAB_END + 3.0
CUTS = [R0 + c for c in (SPLITS[0], SPLITS[1], SPLITS[2], SPLITS[3], S0)] + [V_RACE_END]

def orbit(ang, rad, z, tgt=(20, 10, 0)):
    return (tgt[0] + rad * math.cos(ang), tgt[1] + rad * math.sin(ang), z), tgt
def shot(vt):
    """Devuelve (pos, tgt, hfov, hum) para cada instante."""
    if vt < 5.0:  # dron
        u = vt / 5.0; a = math.radians(lerp(-130, -75, u))
        p, t = orbit(a, lerp(36, 30, u), lerp(24, 19, u)); A = (p, t, 62, 2.6)
        if vt < 3.8: return A
        B = ((20, 3.5, 42), (20, 10.6, 0), 62, 2.4)
        k = smooth((vt - 3.8) / 1.2); return tuple(lerp_v(A[i], B[i], k) for i in range(4))
    if vt < 10.0:
        return ((20, 3.5 + (vt - 5) * .15, 42 - (vt - 5) * .4), (20, 10.6, 0), 62, 2.4)
    if vt < R0:  # bajada a la salida
        A = ((20, 4.25, 40), (20, 10.6, 0), 62, 2.4)
        B = ((-4.0, -0.8, 1.7), (6, 2.8, 0.7), 58, 1.9)
        k = smooth((vt - 10.0) / 1.4); return tuple(lerp_v(A[i], B[i], k) for i in range(4))
    tr = tr_of(vt)
    if vt >= V_RACE_END:  # órbita final alrededor del corredor
        p0 = runner_state(RACE_END_TR)["pos"]; u = vt - V_RACE_END
        p, t = orbit(math.radians(-150 + u * 18), 7.5, 3.2, (p0[0], p0[1], 0.9))
        dx, dy = t[0] - p[0], t[1] - p[1]; L = math.hypot(dx, dy); rx_, ry_ = dy / L, -dx / L
        return (p, (t[0] - rx_ * 2.6, t[1] - ry_ * 2.6, 0.9), 55, 1.9)
    st = runner_state(tr); rx, ry = st["pos"]
    if tr < SPLITS[0]:  # travelling lateral
        return ((rx - 1.5, -6.5, 2.0), (rx + 2.5, 2.2, 0.7), 55, 1.9)
    if tr < SPLITS[1]:  # frontal del slalom
        u = (tr - SPLITS[0]) / (SPLITS[1] - SPLITS[0])
        return ((22.5, lerp(23.5, 20.5, u), 3.8), (20, lerp(7, 13, u), 0.3), 46, 1.9)
    if tr < SPLITS[2]:  # lateral visto de frente
        return ((rx - 1, 11.5, 2.4), (rx + .5, 18.5, 0.8), 55, 1.9)
    if tr < SPLITS[3]:  # panorámica que sigue al corredor
        return ((25.5, 2.0, 7.5), (rx, ry, 0.6), 34, 1.9)
    if tr < S0:  # travelling por delante
        return ((rx + 4.2, ry - 4.2, 1.6), (rx, ry, 0.9), 55, 1.9)
    return ((42.3, 6.6, 1.2), (37.0, 2.4, 0.9), 56, 1.9)  # photo-finish
def lerp_v(a, b, k):
    if isinstance(a, tuple): return tuple(lerp(x, y, k) for x, y in zip(a, b))
    return lerp(a, b, k)

def confetti(d, u):
    rnd = random.Random(7)
    for i in range(110):
        x = rnd.uniform(0, W); sp = rnd.uniform(140, 260); y = -20 + u * sp - rnd.uniform(0, 200)
        if y < -10 or y > H: continue
        col = rnd.choice([(230, 57, 70), (250, 210, 40), (60, 190, 90), (40, 160, 230), (160, 90, 220), (255, 255, 255)])
        x += math.sin(u * 3 + i) * 18; s = rnd.uniform(4, 8)
        d.rectangle([(x - s) * SS, (y - s * .5) * SS, (x + s) * SS, (y + s * .5) * SS], fill=col)

DARK = None
def init():
    global SKY, DARK
    SKY = Image.new("RGB", (CW, CH)); d = ImageDraw.Draw(SKY)
    for yy in range(CH):
        t = yy / CH; d.line([(0, yy), (CW, yy)], fill=(int(120 + 90 * t), int(170 + 60 * t), int(225 + 25 * t)))
    set_cam((20, 3.5, 42), (20, 10.6, 0), 62, 2.4)
    im = Image.new("RGB", (CW, CH)); d = ImageDraw.Draw(im); draw_world(im, d); draw_path(d); draw_objects(d, 0)
    DARK = im.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .3))

def frame(fi):
    vt = fi / FPS
    if vt >= V_RES_END:
        im = DARK.copy(); d = ImageDraw.Draw(im)
        if vt < V_TAB_END:
            lt = vt - V_RES_END
            txt(d, (W / 2, 62), "BAREMO DE CALIFICACIÓN", 34, anchor="mm")
            txt(d, (W / 2, 100), "4º ESO – 1º Bachillerato · mejor de 2 intentos · tiempo + penalizaciones", 18, (200, 200, 210), False, "mm")
            for col, (title, bar, cc) in enumerate((("CHICOS", BAR_M, (230, 57, 70)), ("CHICAS", BAR_F, (40, 160, 230)))):
                x0 = 200 + col * 470 + (1 - smooth(lt / .5)) * (-300 if col == 0 else 300)
                panel(d, (x0, 130, x0 + 410, 650), (20, 26, 45))
                d.rounded_rectangle([x0 * SS, 130 * SS, (x0 + 410) * SS, 178 * SS], radius=16 * SS, fill=cc)
                txt(d, (x0 + 205, 154), title, 24, anchor="mm")
                rows = [(n, f"≤ {fs(lim, 1)} s" if i == 0 else f"{fs(bar[i - 1][0] + .1, 1)} – {fs(lim, 1)} s") for i, (lim, n) in enumerate(bar)] + [(1, f"> {fs(bar[-1][0], 1)} s")]
                for i, (n, rng) in enumerate(rows):
                    if lt < 0.4 + 0.12 * i: continue
                    y = 202 + i * 44
                    if n == 10: d.rounded_rectangle([(x0 + 10) * SS, (y - 18) * SS, (x0 + 400) * SS, (y + 18) * SS], radius=8 * SS, fill=(80, 68, 20))
                    if col == 0 and n == 9: d.rounded_rectangle([(x0 + 10) * SS, (y - 18) * SS, (x0 + 400) * SS, (y + 18) * SS], radius=8 * SS, outline=(60, 190, 90), width=3 * SS)
                    txt(d, (x0 + 40, y), str(n), 24, (250, 210, 40) if n == 10 else (255, 255, 255), anchor="lm")
                    txt(d, (x0 + 370, y), rng, 22, (230, 230, 235), False, "rm")
            if lt > 2.0: txt(d, (440, 680), "← Marcos: 15,40 s = 9", 18, (60, 190, 90), anchor="mm")
        else:
            lt = vt - V_TAB_END; k = smooth(lt / .6)
            txt(d, (W / 2, 260 - 30 * (1 - k)), "¿Te atreves con el 10?", 60, anchor="mm")
            txt(d, (W / 2, 340), "Chicos ≤ 15,0 s  ·  Chicas ≤ 16,8 s", 32, (250, 210, 40), anchor="mm")
            txt(d, (W / 2, 470), "José Ángel Arce  ·  Alejandro Bermejo  ·  Jia Xiang Chen", 24, anchor="mm")
            txt(d, (W / 2, 512), "Educación Física", 20, (200, 200, 210), False, "mm")
        return im
    pos, tgt, hfov, hum = shot(vt); set_cam(pos, tgt, hfov, hum)
    im = Image.new("RGB", (CW, CH)); d = ImageDraw.Draw(im)
    draw_world(im, d)
    if vt < R0:
        prog = smooth((vt - 5.4) / 4.4) * TOTAL_M if vt >= 5.4 else 0
        draw_path(d, upto=prog if vt < 10 else None, faint=vt >= 10.6)
        acc = 0; cur = None
        if vt < 10.6:
            for s in SECTIONS:
                if prog > acc + .5: badge(d, s, min(1, (prog - acc) / 3)); cur = s
                acc += s["L"]
        draw_objects(d, vt, ready=vt > R0 - 1.4)
        if vt < 4.6:  # títulos sobre el dron con bandas de cine
            bar = 70 * smooth(1 - (vt - 3.8) / .8) if vt > 3.8 else 70
            d.rectangle([0, 0, CW, bar * SS], fill=(0, 0, 0)); d.rectangle([0, CH - bar * SS, CW, CH], fill=(0, 0, 0))
            k = smooth((vt - .2) / .8); a = 1 - smooth((vt - 3.6) / .6)
            if a > 0:
                box = (0, 215 * SS, CW, 495 * SS); reg = im.crop(box).point(lambda v: int(v * (1 - .55 * a))); im.paste(reg, box[:2])
                c = lambda col: mix((40, 45, 60), col, a)
                txt(d, (W / 2 - 400 * (1 - k), 250), "EDUCACIÓN FÍSICA · PRUEBA DE EVALUACIÓN", 22, c((250, 210, 40)), anchor="mm")
                txt(d, (W / 2, 318), "CIRCUITO DE VELOCIDAD", 62 * (0.8 + .2 * k), c((255, 255, 255)), anchor="mm")
                txt(d, (W / 2, 392), "Y AGILIDAD", 62 * (0.8 + .2 * k), c((230, 57, 70)), anchor="mm")
                if vt > 1.2: txt(d, (W / 2, 470), "José Ángel Arce · Alejandro Bermejo · Jia Xiang Chen", 24, c((255, 255, 255)), anchor="mm")
        else:
            header(d)
        if 5.4 <= vt < 10.6:
            minimap(d)
            if cur:
                panel(d, (16, H - 76, 560, H - 16)); d.rectangle([16 * SS, (H - 76) * SS, 26 * SS, (H - 16) * SS], fill=cur["col"])
                txt(d, (40, H - 46), f"Tramo {cur['n']} · {cur['name']}", 24, anchor="lm")
            if vt > 9.6:
                panel(d, (W / 2 - 330, 70, W / 2 + 330, 126))
                txt(d, (W / 2, 98), f"≈ {TOTAL_M:.0f} m · 5 tramos · 5 cambios de dirección", 24, anchor="mm")
        if vt >= R0 - 1.4:
            c = R0 - vt
            w = "PREPARADOS…" if c > .85 else "LISTOS…"
            txt(d, (W / 2, 650), w, 64, (250, 210, 40), anchor="mm")
            race_hud(d, 0)
    else:
        tr = tr_of(vt); st = runner_state(tr)
        if tr <= R["T"] + .3: trail(d, tr)
        if vt > V_RACE_END + .5: st = dict(st, mode="celebrate")
        draw_objects(d, vt, st, arm_up=0 <= tr <= R["T"])
        if vt < V_RACE_END:
            race_hud(d, tr, S0 <= tr < S1)
            for i, s in enumerate(SECTIONS): banner(d, s, tr - ([0] + SPLITS)[i])
            if tr < .5: txt(d, (W / 2, 640), "¡YA!", 80, (250, 210, 40), anchor="mm")
            if R["T"] <= tr < R["T"] + 1.2:
                k = smooth((tr - R["T"]) / .15)
                panel(d, (W / 2 - 230, 250, W / 2 + 230, 350), (250, 210, 40))
                txt(d, (W / 2, 300), "¡META! " + fs(R["T"]) + " s", 44 * (1.3 - .3 * k), (15, 20, 35), anchor="mm")
        else:
            u = vt - V_RACE_END
            if u > 0.6: confetti(d, u - 0.6)
            header(d)
            k = smooth(u / .4); y0 = 210 + 40 * (1 - k); OXR = -250
            panel(d, (W / 2 - 330 + OXR, y0, W / 2 + 330 + OXR, y0 + 240))
            rows = [("Tiempo cronometrado", fs(R["T"]) + " s", (255, 255, 255)), ("Penalizaciones", "+0,00 s", (255, 255, 255))]
            for i, (a, b, c) in enumerate(rows):
                txt(d, ((W / 2 + OXR) - 300, y0 + 40 + i * 40), a, 22, (200, 200, 210), False, "lm"); txt(d, ((W / 2 + OXR) + 120, y0 + 40 + i * 40), b, 24, c, anchor="rm")
            d.line([(((W / 2 + OXR) - 300) * SS, (y0 + 105) * SS), (((W / 2 + OXR) + 120) * SS, (y0 + 105) * SS)], fill=(90, 90, 110), width=3)
            txt(d, ((W / 2 + OXR) - 300, y0 + 132), "TIEMPO FINAL", 24, anchor="lm"); txt(d, ((W / 2 + OXR) + 120, y0 + 132), fs(R["T"]) + " s", 30, (250, 210, 40), anchor="rm")
            n = nota(R["T"], R["sexo"])
            if u > .5:
                sc = 1 + 1.2 * (1 - smooth((u - .5) / .25))
                cx, cy, hw, hh = (W / 2 + OXR) + 230, y0 + 95, 80 * sc, 75 * sc
                d.rounded_rectangle([(cx - hw) * SS, (cy - hh) * SS, (cx + hw) * SS, (cy + hh) * SS], radius=16 * SS, fill=(60, 190, 90))
                txt(d, (cx, cy - 40 * sc), "NOTA", 22 * sc, anchor="mm"); txt(d, (cx, cy + 18 * sc), str(n), 72 * sc, anchor="mm")
            if u > 1.2: txt(d, ((W / 2 + OXR), y0 + 205), "A solo 0,40 s del 10  ·  el 10 exige ≤ 15,0 s", 20, (220, 220, 230), False, "mm")
    for c in CUTS + [R0]:  # destello en los cortes de cámara
        if 0 <= vt - c < 0.16:
            im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), 0.55 * (1 - (vt - c) / 0.16))
    return im

def render(fi): return frame(fi).reduce(SS).tobytes()

if __name__ == "__main__":
    init()
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        os.makedirs(os.path.join(OUT, "src", "frames"), exist_ok=True)
        for tt in map(float, sys.argv[2:]):
            frame(int(tt * FPS)).reduce(SS).save(os.path.join(OUT, "src", "frames", f"still_{tt:05.1f}.png"))
        sys.exit()
    n = int(DURATION * FPS)
    out = os.path.join(OUT, "video_circuito_velocidad.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(4, initializer=init) as pool:
        for i, buf in enumerate(pool.imap(render, range(n), chunksize=6)):
            ff.stdin.write(buf)
            if i % 200 == 0: print(f"{i}/{n}", flush=True)
    ff.stdin.close(); ff.wait()
    print("OK", out, round(DURATION, 1))
