"""Genera el vídeo del Circuito de Velocidad y Agilidad (pista de futsal 40x20 m)."""
import math, subprocess, sys, os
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
    k = (sz, bold)
    if k not in _fc: _fc[k] = ImageFont.truetype(FB if bold else FR, int(sz * SS))
    return _fc[k]

# ---------------- cámara ----------------
CAM = np.array([20.0, -9.0, 20.0]); TGT = np.array([20.0, 9.6, 0.0])
fwd = TGT - CAM; fwd /= np.linalg.norm(fwd)
rgt = np.cross(fwd, [0, 0, 1.0]); rgt /= np.linalg.norm(rgt)
upv = np.cross(rgt, fwd)
def _raw(x, y, z=0.0):
    d = np.array([x, y, z]) - CAM
    zc = d @ fwd
    return (d @ rgt) / zc, (d @ upv) / zc
_pts = [_raw(*p) for p in [(-1.8, -1.8, 0), (41.8, -1.8, 0), (-1.8, 22.6, 0), (41.8, 22.6, 0)]]
_xs = [p[0] for p in _pts]; _ys = [p[1] for p in _pts]
F = min((CW * 1.0) / (max(_xs) - min(_xs)), (CH * 0.80) / (max(_ys) - min(_ys)))
OX = CW / 2 - F * (max(_xs) + min(_xs)) / 2
OY = CH * 0.53 + F * (max(_ys) + min(_ys)) / 2
def P(x, y, z=0.0):
    a, b = _raw(x, y, z)
    return (OX + F * a, OY - F * b)

# ---------------- circuito ----------------
def seg(a, b, n=40):
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
POLES = [(20.0, y) for y in (4, 6.5, 9, 11.5, 14, 16.5)]
sl = [(20 + 1.15 * math.cos(math.pi * (y - 4) / 2.5), y) for y in np.linspace(3, 17.5, 220)]
SECTIONS = [
    dict(n=1, name="Sprint 16 m", mode="run", col=(230, 57, 70), pts=seg((2, 2), (18, 2))),
    dict(n=2, name="Slalom 6 picas", mode="run", col=(247, 140, 30), pts=seg((18, 2), sl[0], 8)[:-1] + sl + seg(sl[-1], (20, 18), 4)[1:]),
    dict(n=3, name="Desplazamiento lateral 8 m", mode="shuffle", col=(250, 210, 40), pts=seg((20, 18), (28, 18))),
    dict(n=4, name="Diagonal + tocar cono", mode="run", col=(60, 190, 90), pts=seg((28, 18), (35, 11))),
    dict(n=5, name="Carrera de espaldas 6 m", mode="back", col=(40, 160, 230), pts=seg((35, 11), (29, 11))),
    dict(n=6, name="Sprint final a META", mode="run", col=(160, 90, 220), pts=seg((29, 11), (38, 2))),
]
REF = [3.1, 4.6, 2.4, 2.3, 1.8, 1.8]  # tiempos de referencia (s) para un total de 16,0 s
for s in SECTIONS:
    p = np.array(s["pts"]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s["arr"], s["cum"], s["L"] = p, d, d[-1]
TOTAL_M = sum(s["L"] for s in SECTIONS)
CONES = [(2, 0.8), (2, 3.2), (20, 18.9), (28, 18.9), (35.45, 11.05), (29, 11.7), (38, 0.7), (38, 3.3)]

def at(s, dist):
    dist = min(max(dist, 0), s["L"])
    i = min(np.searchsorted(s["cum"], dist), len(s["cum"]) - 1); i = max(i, 1)
    a, b = s["arr"][i - 1], s["arr"][i]
    seglen = s["cum"][i] - s["cum"][i - 1]
    u = (dist - s["cum"][i - 1]) / seglen if seglen else 0
    return a + (b - a) * u, (b - a) / (seglen or 1)

# ---------------- baremos ----------------
BAR_M = [(15.0, 10), (15.6, 9), (16.3, 8), (17.0, 7), (17.8, 6), (18.7, 5), (19.8, 4), (21.0, 3), (22.5, 2)]
BAR_F = [(16.8, 10), (17.5, 9), (18.3, 8), (19.2, 7), (20.1, 6), (21.2, 5), (22.4, 4), (23.8, 3), (25.5, 2)]
def nota(t, sexo):
    for lim, n in (BAR_M if sexo == "M" else BAR_F):
        if t <= lim + 1e-9: return n
    return 1
def fs(x, d=2): return f"{x:.{d}f}".replace(".", ",")

RUNNERS = [
    dict(name="Marcos", sexo="M", T=15.4, shirt=(220, 40, 50), shorts=(30, 30, 40), skin=(236, 196, 160), hair=(60, 40, 25), pens=[]),
    dict(name="Lucía", sexo="F", T=18.0, shirt=(40, 120, 220), shorts=(25, 25, 35), skin=(225, 180, 140), hair=(110, 60, 30), pens=[]),
    dict(name="Dani", sexo="M", T=18.4, shirt=(30, 160, 90), shorts=(20, 20, 30), skin=(200, 150, 110), hair=(20, 15, 10),
         pens=[dict(sec=2, frac=0.48, pole=3, s=0.5, txt="+0,5 s  pica derribada")]),
]

# ---------------- dibujo ----------------
def poly_line(d, pts, w, col):
    """Línea en el suelo con anchura real w (metros)."""
    for (x1, y1), (x2, y2) in zip(pts[:-1], pts[1:]):
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * w / 2, dx / L * w / 2
        d.polygon([P(x1 + nx, y1 + ny), P(x2 + nx, y2 + ny), P(x2 - nx, y2 - ny), P(x1 - nx, y1 - ny)], fill=col)
def arc(cx, cy, r, a0, a1, n=40):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

def build_bg():
    im = Image.new("RGB", (CW, CH)); d = ImageDraw.Draw(im)
    for yy in range(CH):  # cielo
        t = yy / CH; d.line([(0, yy), (CW, yy)], fill=(int(150 + 60 * t), int(190 + 40 * t), int(230 + 15 * t)))
    d.polygon([P(-60, 34, 0), P(100, 34, 0), P(100, 34, 9), P(-60, 34, 9)], fill=(196, 120, 96))  # edificio
    for k in range(-50, 95, 6):
        d.polygon([P(k, 34, 3), P(k + 3, 34, 3), P(k + 3, 34, 5), P(k, 34, 5)], fill=(120, 150, 170))
    d.polygon([P(-60, -11), P(100, -11), P(100, 34), P(-60, 34)], fill=(186, 182, 172))  # hormigón
    for k in range(-60, 100, 5): poly_line(d, [(k, -11), (k, 34)], 0.03, (170, 166, 157))
    for k in range(-11, 34, 5): poly_line(d, [(-60, k), (100, k)], 0.03, (170, 166, 157))
    d.polygon([P(-1.6, -1.6), P(41.6, -1.6), P(41.6, 21.6), P(-1.6, 21.6)], fill=(182, 104, 92))  # pista
    d.polygon([P(0, 0), P(40, 0), P(40, 20), P(0, 20)], fill=(196, 112, 98))
    Wl, Wc = 0.09, (245, 240, 235)
    poly_line(d, [(0, 0), (40, 0), (40, 20), (0, 20), (0, 0)], Wl, Wc)
    poly_line(d, [(20, 0), (20, 20)], Wl, Wc)
    poly_line(d, arc(20, 10, 3, 0, 2 * math.pi, 80), Wl, Wc)
    for gx, sg in ((0, 1), (40, -1)):
        a1 = arc(gx, 8.5, 6, -math.pi / 2 if sg > 0 else math.pi * 1.5, 0 if sg > 0 else math.pi)
        a2 = arc(gx, 11.5, 6, 0 if sg > 0 else math.pi, math.pi / 2 if sg > 0 else math.pi / 2)
        if sg > 0:
            pts = arc(gx, 8.5, 6, -math.pi / 2, 0) + arc(gx, 11.5, 6, 0, math.pi / 2)
        else:
            pts = arc(gx, 8.5, 6, -math.pi / 2, -math.pi) + arc(gx, 11.5, 6, math.pi, math.pi / 2)
        poly_line(d, pts, Wl, Wc)
        for px in (6, 10):
            x = gx + sg * px; d.ellipse([*P(x - .15, 10 - .15)], fill=Wc) if False else poly_line(d, [(x - .12, 10), (x + .12, 10)], 0.22, Wc)
    poly_line(d, [(19.88, 10), (20.12, 10)], 0.24, Wc)
    for gx, sg in ((0, -1), (40, 1)):  # porterías
        b = gx + sg * 1.0
        for yy in np.linspace(8.5, 11.5, 9):
            d.line([P(gx, yy, 2), P(b, yy, 0)], fill=(225, 225, 225), width=2)
        for zz in np.linspace(0, 2, 6):
            d.line([P(gx + sg * (1 - zz / 2), 8.5, zz), P(gx + sg * (1 - zz / 2), 11.5, zz)], fill=(225, 225, 225), width=2)
        for yy in (8.5, 11.5):
            d.line([P(gx, yy, 0), P(gx, yy, 2)], fill=(250, 250, 250), width=int(F * .08 / 30) + 8)
        d.line([P(gx, 8.5, 2), P(gx, 11.5, 2)], fill=(250, 250, 250), width=10)
    # salida y meta
    poly_line(d, [(2, 0.8), (2, 3.2)], 0.12, (255, 255, 255))
    for i in range(8):
        for j in range(2):
            c = (20, 20, 20) if (i + j) % 2 else (250, 250, 250)
            y0 = 0.7 + i * 0.325; x0 = 37.85 + j * 0.15
            d.polygon([P(x0, y0), P(x0 + .15, y0), P(x0 + .15, y0 + .325), P(x0, y0 + .325)], fill=c)
    return im

def draw_path(d, upto=None, alpha_col=None, width=0.16):
    """Dibuja el recorrido. upto = distancia total recorrida (None = completo)."""
    acc = 0
    for s in SECTIONS:
        if upto is not None and upto <= acc: break
        L = s["L"] if upto is None else min(s["L"], upto - acc)
        pts = [tuple(p) for p, c in zip(s["arr"], s["cum"]) if c <= L]
        if len(pts) > 1:
            col = s["col"] if alpha_col is None else tuple(int(c * .45 + a * .55) for c, a in zip(s["col"], alpha_col))
            dashed = s["mode"] != "run"
            for i in range(len(pts) - 1):
                if dashed and (i // 3) % 2: continue
                poly_line(d, pts[i:i + 2], width, col)
            if L >= s["L"] - 1e-6:  # flecha
                (x2, y2), (x1, y1) = pts[-1], pts[-4]
                a = math.atan2(y2 - y1, x2 - x1)
                tip = (x2 + .35 * math.cos(a), y2 + .35 * math.sin(a))
                d.polygon([P(*tip), P(x2 + .5 * math.cos(a + 2.4), y2 + .5 * math.sin(a + 2.4)),
                           P(x2 + .5 * math.cos(a - 2.4), y2 + .5 * math.sin(a - 2.4))], fill=col)
        acc += s["L"]

def badge(d, s, r=26):
    x, y = s["arr"][len(s["arr"]) // 2] if s["n"] != 2 else (21.9, 9.5)
    off = {1: (0, -1.3), 3: (0, 1.3), 4: (1.6, 1.0), 5: (0, -1.4), 6: (1.4, 0.4)}.get(s["n"], (0, 0))
    sx, sy = P(x + off[0], y + off[1]); r *= SS
    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=s["col"], outline=(255, 255, 255), width=4)
    d.text((sx, sy), str(s["n"]), font=font(22), fill=(255, 255, 255), anchor="mm")

def cone(d, x, y, col=(255, 120, 20)):
    bx, by = P(x, y); tx, ty = P(x, y, 0.32); r = abs(P(x + .14, y)[0] - bx)
    d.ellipse([bx - r * 1.4, by - r * .5, bx + r * 1.4, by + r * .5], fill=(220, 90, 10))
    d.polygon([(bx - r, by), (bx + r, by), (tx, ty)], fill=col)
    d.line([(bx - r * .55, by - (by - ty) * .45), (bx + r * .55, by - (by - ty) * .45)], fill=(255, 255, 255), width=max(2, int(r * .35)))

def pole(d, x, y, fallen=0.0):
    b = P(x, y); h = 1.3
    ang = fallen * math.pi / 2
    top = P(x + h * math.sin(ang) * .7, y + h * math.sin(ang) * .7, h * math.cos(ang))
    r = abs(P(x + .2, y)[0] - b[0])
    d.ellipse([b[0] - r, b[1] - r * .4, b[0] + r, b[1] + r * .4], fill=(40, 40, 40))
    n = 6
    for i in range(n):
        p1 = (b[0] + (top[0] - b[0]) * i / n, b[1] + (top[1] - b[1]) * i / n)
        p2 = (b[0] + (top[0] - b[0]) * (i + 1) / n, b[1] + (top[1] - b[1]) * (i + 1) / n)
        d.line([p1, p2], fill=(250, 210, 30) if i % 2 == 0 else (20, 20, 20), width=max(4, int(r * .45)))

def person(d, x, y, phase=0.0, mv=(1, 0), mode="idle", c=None, t=0.0, arm_up=False):
    c = c or {}
    shirt, shorts = c.get("shirt", (90, 90, 100)), c.get("shorts", (40, 40, 50))
    skin, hair = c.get("skin", (230, 190, 150)), c.get("hair", (50, 35, 20))
    fx, fy = P(x, y); hx, hy = P(x, y, 3.1)
    h = fy - hy
    sx = P(x + mv[0], y + mv[1])[0] - fx; nrm = math.hypot(sx, P(x + mv[0], y + mv[1])[1] - fy) or 1
    cx = sx / nrm  # componente horizontal de la dirección en pantalla
    face = cx if abs(cx) > .25 else (1 if cx >= 0 else -1) * .25
    if mode == "back": face = -face
    crouch = 0.72 if mode == "crouch" else (0.94 if mode == "ready" else 1.0)
    bob = (abs(math.sin(phase)) * .025 * h) if mode in ("run", "back") else 0
    if mode == "idle": bob = math.sin(t * 2.2 + x) * .006 * h
    # sombra
    d.ellipse([fx - .22 * h, fy - .05 * h, fx + .22 * h, fy + .05 * h], fill=(0, 0, 0, 70) if False else tuple(int(v * .7) for v in (160, 120, 110)))
    hip = (fx, fy - .5 * h * crouch - bob)
    lean = {"run": .10, "back": -.05, "crouch": .18, "ready": .12}.get(mode, 0) * face * h
    sh = (hip[0] + lean, fy - .80 * h * crouch - bob)
    lw = max(3, int(h * .085)); aw = max(3, int(h * .065))
    def leg(ph, col):
        if mode in ("run", "back"):
            amp = (.28 if mode == "run" else .17) * h
            fxo = amp * math.sin(ph) * (abs(cx) * .9 + .1) * (1 if face > 0 else -1) * (1 if mode == "run" else -1)
            lift = max(0, math.cos(ph)) * .14 * h
            fwo = (.04 * h) * math.sin(ph) * (1 - abs(cx))
            foot = (fx + fxo + fwo, fy - lift)
            knee = ((hip[0] + foot[0]) / 2 + .08 * h * (1 if face > 0 else -1) * max(0, math.cos(ph)) * (1 if mode == "run" else -1),
                    (hip[1] + foot[1]) / 2 - lift * .3)
        elif mode == "shuffle":
            spread = (.10 + .12 * abs(math.sin(ph))) * h
            foot = (fx + spread * (1 if col == 0 else -1), fy - .03 * h * max(0, math.sin(ph * 2)))
            knee = ((hip[0] + foot[0]) / 2, (hip[1] + foot[1]) / 2 - .02 * h)
        elif mode == "crouch":
            foot = (fx + (.16 if col == 0 else -.12) * h * face, fy)
            knee = (foot[0] + .14 * h * face, (hip[1] + foot[1]) / 2 - .05 * h)
        elif mode == "ready":
            foot = (fx + (.14 if col == 0 else -.16) * h * (1 if face > 0 else -1), fy)
            knee = ((hip[0] + foot[0]) / 2 + .05 * h * face, (hip[1] + foot[1]) / 2)
        else:
            foot = (fx + (.06 if col == 0 else -.06) * h, fy); knee = ((hip[0] + foot[0]) / 2, (hip[1] + foot[1]) / 2)
        d.line([hip, knee], fill=shorts if True else skin, width=lw); d.line([knee, foot], fill=skin, width=lw)
        d.ellipse([foot[0] - lw * .9, foot[1] - lw * .6, foot[0] + lw * .9, foot[1] + lw * .5], fill=(245, 245, 245))
    def arm(ph, col):
        if mode in ("run", "back"):
            sw = (.20 if mode == "run" else .12) * h * math.sin(ph) * (1 if face > 0 else -1)
            hand = (sh[0] - sw, sh[1] + .26 * h - abs(math.sin(ph)) * .06 * h)
        elif mode == "shuffle":
            hand = (sh[0] + (.20 if col == 0 else -.20) * h, sh[1] + .20 * h)
        elif mode == "crouch":
            hand = (fx + .30 * h * face if col == 0 else sh[0] - .05 * h * face, fy - (0 if col == 0 else .30 * h))
        elif arm_up and col == 0:
            hand = (sh[0] + .12 * h, sh[1] - .22 * h)
        else:
            hand = (sh[0] + (.07 if col == 0 else -.07) * h, sh[1] + .30 * h)
        elb = ((sh[0] + hand[0]) / 2 - .03 * h * face, (sh[1] + hand[1]) / 2)
        d.line([sh, elb, hand], fill=skin, width=aw, joint="curve")
        if arm_up and col == 0 and mode == "idle":
            d.rectangle([hand[0] - aw, hand[1] - aw * 1.6, hand[0] + aw, hand[1]], fill=(20, 20, 20))
    arm(phase + math.pi, 1); leg(phase + math.pi, 1)
    # tronco
    tw = .13 * h
    d.polygon([(hip[0] - tw * .8, hip[1]), (hip[0] + tw * .8, hip[1]), (sh[0] + tw, sh[1]), (sh[0] - tw, sh[1])], fill=shirt)
    d.rectangle([hip[0] - tw * .85, hip[1] - .02 * h, hip[0] + tw * .85, hip[1] + .09 * h], fill=shorts)
    leg(phase, 0); arm(phase, 0)
    hr = .085 * h; hc = (sh[0] + .02 * h * face, sh[1] - .11 * h)
    d.ellipse([hc[0] - hr, hc[1] - hr, hc[0] + hr, hc[1] + hr], fill=skin)
    d.chord([hc[0] - hr * 1.05, hc[1] - hr * 1.1, hc[0] + hr * 1.05, hc[1] + hr * .5], 180, 360, fill=hair)

# ---------------- texto ----------------
def panel(d, box, fill=(15, 20, 35), r=18):
    d.rounded_rectangle([v * SS for v in box], radius=r * SS, fill=fill)
def txt(d, xy, s, sz, col=(255, 255, 255), bold=True, anchor="la"):
    d.text((xy[0] * SS, xy[1] * SS), s, font=font(sz, bold), fill=col, anchor=anchor)

def header(d):
    panel(d, (16, 14, 470, 54), (15, 20, 35))
    d.rectangle([16 * SS, 14 * SS, 24 * SS, 54 * SS], fill=(230, 57, 70))
    txt(d, (36, 34), "EF · Circuito de Velocidad y Agilidad", 18, anchor="lm")

# ---------------- timeline ----------------
T_TITLE, T_BUILD = 5.0, 12.0
INTRO, COUNT, AFTER = 2.0, 1.6, 4.0
segs = [("title", 0, T_TITLE), ("build", T_TITLE, T_TITLE + T_BUILD)]
t0 = T_TITLE + T_BUILD
for i, r in enumerate(RUNNERS):
    dur = INTRO + COUNT + r["T"] + AFTER
    segs.append(("run%d" % i, t0, t0 + dur)); t0 += dur
segs += [("table", t0, t0 + 10.0), ("end", t0 + 10.0, t0 + 14.0)]
DURATION = segs[-1][2]

BG = PATHBG = TITLEBG = None
def init():
    global BG, PATHBG, TITLEBG
    BG = build_bg()
    PATHBG = BG.copy(); d = ImageDraw.Draw(PATHBG); draw_path(d, alpha_col=(196, 112, 98), width=0.11)
    TITLEBG = BG.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .35))

SPECT = [(7, 22.6, (240, 200, 40)), (8.2, 23.1, (120, 70, 160)), (11.5, 22.5, (255, 255, 255)), (25.5, 22.8, (230, 100, 40)), (27, 22.4, (60, 60, 70)), (31, 23, (40, 170, 170))]
TEACH = dict(shirt=(25, 40, 80), shorts=(25, 40, 80), skin=(225, 185, 150), hair=(90, 90, 90))

def scene_objs(d, t, runner=None, rpos=None, rmv=(1, 0), rmode="idle", rphase=0, fallen=None, waiting=(), arm_up=False):
    objs = []
    for i, (x, y) in enumerate(POLES):
        f = fallen.get(i, 0) if fallen else 0
        objs.append((y, lambda d, x=x, y=y, f=f: pole(d, x, y, f)))
    for x, y in CONES: objs.append((y, lambda d, x=x, y=y: cone(d, x, y)))
    for x, y, col in SPECT: objs.append((y, lambda d, x=x, y=y, col=col: person(d, x, y, mode="idle", t=t, mv=(0, -1), c=dict(shirt=col))))
    objs.append((-1.3, lambda d: person(d, 38.8, -1.3, mode="idle", t=t, mv=(-1, 0), c=TEACH, arm_up=arm_up)))
    objs.append((-0.9, lambda d: person(d, 3.4, -0.9, mode="idle", t=t, mv=(-1, 0), c=dict(TEACH, shirt=(200, 200, 205)))))
    for k, r in enumerate(waiting):
        x, y = [(0.3, 0.6), (-0.6, 3.2), (-1.0, 1.4)][k]
        objs.append((y, lambda d, x=x, y=y, r=r: person(d, x, y, mode="idle", t=t, mv=(1, 0), c=r)))
    if runner is not None:
        objs.append((rpos[1], lambda d: person(d, rpos[0], rpos[1], phase=rphase, mv=rmv, mode=rmode, c=runner, t=t)))
    for _, f in sorted(objs, key=lambda o: -o[0]): f(d)

def runner_state(r, tr):
    """Estado del corredor tras tr segundos de carrera."""
    k = r["T"] / sum(REF)
    acc_t, acc_d = 0, 0
    for i, s in enumerate(SECTIONS):
        dur = REF[i] * k
        run_dur = dur - (0.3 * k if s["n"] == 4 else 0)
        if tr <= acc_t + dur:
            u = (tr - acc_t) / run_dur
            if u > 1:
                p, v = at(s, s["L"]); return dict(pos=p, mv=v, mode="crouch", sec=i, dist=acc_d + s["L"], phase=(acc_d + s["L"]) / 2.6 * 2 * math.pi)
            f = u ** 1.45 if i == 0 else u
            dist = s["L"] * f
            p, v = at(s, dist)
            cyc = {"run": 2.7, "shuffle": 1.3, "back": 1.5}[s["mode"]]
            return dict(pos=p, mv=v, mode=s["mode"], sec=i, dist=acc_d + dist, phase=(acc_d + dist) / cyc * 2 * math.pi)
        acc_t += dur; acc_d += s["L"]
    # desaceleración tras meta
    ex = tr - r["T"]; dd = 3.2 * (1 - math.exp(-ex * 1.6))
    a = math.atan2(-9, 9); p = (38 + dd * math.cos(a) * .9 + dd * .3, 2 + dd * math.sin(a) * .5)
    return dict(pos=p, mv=(1, -0.3), mode="run" if ex < 1.6 else "idle", sec=6, dist=TOTAL_M + dd, phase=(TOTAL_M + dd) / 2.0 * 2 * math.pi)

def frame(fi):
    t = fi / FPS
    name, a, b = next(s for s in segs if s[1] <= t < s[2]) if t < DURATION else segs[-1]
    lt = t - a
    if name == "title":
        im = TITLEBG.copy(); d = ImageDraw.Draw(im)
        k = min(1, lt / 0.8)
        d.rectangle([0, 210 * SS, CW * k, 216 * SS], fill=(230, 57, 70))
        txt(d, (W / 2, 160), "EDUCACIÓN FÍSICA · PRUEBA DE EVALUACIÓN", 24, (250, 210, 40), anchor="mm")
        txt(d, (W / 2, 270), "CIRCUITO DE VELOCIDAD", 64, anchor="mm")
        txt(d, (W / 2, 345), "Y AGILIDAD", 64, (230, 57, 70), anchor="mm")
        txt(d, (W / 2, 430), "Una alternativa al sprint en línea recta: quien lo complete más rápido, más nota.", 22, (220, 220, 230), False, "mm")
        if lt > 1.5:
            txt(d, (W / 2, 560), "José Ángel Arce  ·  Alejandro Bermejo  ·  Jia Xiang Chen", 26, anchor="mm")
        return im
    if name in ("table", "end"):
        im = TITLEBG.copy(); d = ImageDraw.Draw(im)
        if name == "end":
            txt(d, (W / 2, 250), "¿Te atreves con el 10?", 60, anchor="mm")
            txt(d, (W / 2, 330), "Chicos ≤ 15,0 s  ·  Chicas ≤ 16,8 s", 34, (250, 210, 40), anchor="mm")
            txt(d, (W / 2, 470), "José Ángel Arce  ·  Alejandro Bermejo  ·  Jia Xiang Chen", 26, anchor="mm")
            txt(d, (W / 2, 515), "Educación Física", 22, (200, 200, 210), False, "mm")
            return im
        txt(d, (W / 2, 60), "BAREMO DE CALIFICACIÓN (4º ESO – 1º Bachillerato)", 30, anchor="mm")
        txt(d, (W / 2, 100), "Mejor de 2 intentos · tiempo final = tiempo + penalizaciones", 20, (200, 200, 210), False, "mm")
        for col, (title, bar, cc) in enumerate((("CHICOS", BAR_M, (230, 57, 70)), ("CHICAS", BAR_F, (40, 160, 230)))):
            x0 = 200 + col * 470; panel(d, (x0, 130, x0 + 410, 660), (20, 26, 45))
            d.rounded_rectangle([x0 * SS, 130 * SS, (x0 + 410) * SS, 180 * SS], radius=18 * SS, fill=cc)
            txt(d, (x0 + 205, 155), title, 26, anchor="mm")
            prev = None
            rows = [(n, ("≤ " + fs(lim, 1)) if prev is None else "") for lim, n in bar]
            for i, (lim, n) in enumerate(bar):
                rng = f"≤ {fs(lim, 1)} s" if i == 0 else f"{fs(bar[i - 1][0] + .1, 1)} – {fs(lim, 1)} s"
                y = 205 + i * 44
                show = lt > 0.25 * i
                if not show: continue
                if n == 10: d.rounded_rectangle([(x0 + 10) * SS, (y - 18) * SS, (x0 + 400) * SS, (y + 18) * SS], radius=8 * SS, fill=(70, 60, 20))
                txt(d, (x0 + 40, y), str(n), 26, (250, 210, 40) if n == 10 else (255, 255, 255), anchor="lm")
                txt(d, (x0 + 370, y), rng, 24, (230, 230, 235), False, "rm")
            y = 205 + 9 * 44
            if lt > 2.5:
                txt(d, (x0 + 40, y), "1", 26, anchor="lm"); txt(d, (x0 + 370, y), f"> {fs(bar[-1][0], 1)} s", 24, (230, 230, 235), False, "rm")
                txt(d, (x0 + 40, y + 44), "0", 26, (180, 180, 190), anchor="lm"); txt(d, (x0 + 370, y + 44), "No completa", 24, (180, 180, 190), False, "rm")
        return im
    if name == "build":
        im = BG.copy(); d = ImageDraw.Draw(im)
        prog = min(1, lt / 9.0) * TOTAL_M
        draw_path(d, upto=prog)
        acc = 0; cur = None
        for s in SECTIONS:
            if prog > acc + .5: badge(d, s); cur = s
            acc += s["L"]
        scene_objs(d, t, waiting=RUNNERS)
        header(d)
        if cur and lt < 9.4:
            panel(d, (16, 640, 520, 700)); d.rectangle([16 * SS, 640 * SS, 26 * SS, 700 * SS], fill=cur["col"])
            txt(d, (40, 670), f"Tramo {cur['n']} · {cur['name']}", 24, anchor="lm")
        if lt >= 9.4:
            panel(d, (W / 2 - 360, 630, W / 2 + 360, 702))
            txt(d, (W / 2, 666), f"≈ {TOTAL_M:.0f} m · 6 tramos · 5 cambios de dirección", 26, anchor="mm")
        return im
    # carreras
    ri = int(name[3:]); r = RUNNERS[ri]; waiting = RUNNERS[ri + 1:]
    im = PATHBG.copy(); d = ImageDraw.Draw(im)
    tr = lt - INTRO - COUNT
    pen_total = sum(p["s"] for p in r["pens"])
    fallen = {}
    if tr < 0:
        st = dict(pos=(1.6, 2.0), mv=(1, 0), mode="ready" if lt > INTRO else "idle", phase=0, sec=0)
    else:
        st = runner_state(r, tr)
    for p in r["pens"]:
        k = r["T"] / sum(REF); tp = sum(REF[:p["sec"] - 1]) * k + REF[p["sec"] - 1] * k * p["frac"]
        if tr > tp: fallen[p["pole"] - 1] = min(1, (tr - tp) / 0.4)
    scene_objs(d, t, r, st["pos"], st["mv"], st["mode"], st["phase"], fallen, waiting, arm_up=0 <= tr <= r["T"])
    header(d)
    # crono
    tv = min(max(tr, 0), r["T"])
    panel(d, (W - 300, 14, W - 16, 110))
    txt(d, (W - 284, 34), "CRONO", 16, (250, 210, 40), anchor="lm")
    txt(d, (W - 30, 78), f"{int(tv // 60):02d}:{fs(tv % 60).zfill(5)}", 46, anchor="rm")
    # ficha alumno
    panel(d, (16, 64, 400, 104))
    txt(d, (32, 84), f"{r['name']} · {'Chico' if r['sexo'] == 'M' else 'Chica'} · Intento 1", 20, anchor="lm")
    if lt < INTRO:
        panel(d, (W / 2 - 330, 300, W / 2 + 330, 420), (15, 20, 35))
        txt(d, (W / 2, 340), f"Ejemplo {ri + 1}: {r['name']}", 40, anchor="mm")
        txt(d, (W / 2, 390), "Baremo " + ("chicos" if r["sexo"] == "M" else "chicas"), 24, (200, 200, 210), False, "mm")
    elif tr < 0:
        c = INTRO + COUNT - lt
        w = "¡PREPARADOS!" if c > 1.0 else ("¡LISTOS!" if c > 0.4 else "¡YA!")
        txt(d, (W / 2, 330), w, 70, (250, 210, 40), anchor="mm")
    elif tr <= r["T"]:
        s = SECTIONS[min(st["sec"], 5)]
        panel(d, (16, 640, 560, 700)); d.rectangle([16 * SS, 640 * SS, 26 * SS, 700 * SS], fill=s["col"])
        txt(d, (40, 670), f"Tramo {s['n']}/6 · {s['name']}", 24, anchor="lm")
        if tr < 0.5: txt(d, (W / 2, 330), "¡YA!", 70, (250, 210, 40), anchor="mm")
    for p in r["pens"]:
        k = r["T"] / sum(REF); tp = sum(REF[:p["sec"] - 1]) * k + REF[p["sec"] - 1] * k * p["frac"]
        if tp < tr < tp + 2.5:
            px, py = P(*POLES[p["pole"] - 1], 2.2)
            d.rounded_rectangle([px - 200 * SS, py - 26 * SS, px + 200 * SS, py + 26 * SS], radius=12 * SS, fill=(200, 30, 40))
            d.text((px, py), p["txt"], font=font(22), fill=(255, 255, 255), anchor="mm")
    if tr > r["T"] + 0.3:
        fin = round(r["T"] + pen_total, 2); n = nota(fin, r["sexo"])
        panel(d, (W / 2 - 330, 230, W / 2 + 330, 470))
        txt(d, (W / 2 - 300, 270), "Tiempo cronometrado", 22, (200, 200, 210), False, "lm"); txt(d, (W / 2 + 120, 270), fs(r["T"]) + " s", 24, anchor="rm")
        txt(d, (W / 2 - 300, 310), "Penalizaciones", 22, (200, 200, 210), False, "lm"); txt(d, (W / 2 + 120, 310), "+" + fs(pen_total) + " s", 24, (255, 120, 120) if pen_total else (255, 255, 255), anchor="rm")
        d.line([((W / 2 - 300) * SS, 335 * SS), ((W / 2 + 120) * SS, 335 * SS)], fill=(90, 90, 110), width=3)
        txt(d, (W / 2 - 300, 362), "TIEMPO FINAL", 24, anchor="lm"); txt(d, (W / 2 + 120, 362), fs(fin) + " s", 30, (250, 210, 40), anchor="rm")
        nc = (60, 190, 90) if n >= 7 else ((250, 210, 40) if n >= 5 else (230, 57, 70))
        d.rounded_rectangle([(W / 2 + 150) * SS, 250 * SS, (W / 2 + 310) * SS, 400 * SS], radius=16 * SS, fill=nc)
        txt(d, (W / 2 + 230, 285), "NOTA", 22, anchor="mm"); txt(d, (W / 2 + 230, 350), str(n), 72, anchor="mm")
        bar = BAR_M if r["sexo"] == "M" else BAR_F
        if n < 10:
            nxt = next(lim for lim, nn in bar if nn == n + 1)
            msg = f"Le faltan {fs(fin - nxt)} s para el {n + 1}  ·  el 10 exige ≤ {fs(bar[0][0], 1)} s"
        else:
            msg = "¡Matrícula de velocidad!"
        txt(d, (W / 2, 440), msg, 20, (220, 220, 230), False, "mm")
    return im

def render(fi):
    return frame(fi).reduce(SS).tobytes()

if __name__ == "__main__":
    init()
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(int(tt * FPS)).reduce(SS).save(os.path.join(OUT, f"still_{tt:05.1f}.png"))
        sys.exit()
    n = int(DURATION * FPS)
    out = os.path.join(OUT, "video_circuito_velocidad.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(4, initializer=init) as pool:
        for i, buf in enumerate(pool.imap(render, range(n), chunksize=8)):
            ff.stdin.write(buf)
            if i % 250 == 0: print(f"{i}/{n}", flush=True)
    ff.stdin.close(); ff.wait()
    print("OK", out, DURATION)
