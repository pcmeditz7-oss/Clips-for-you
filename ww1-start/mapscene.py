"""How the First World War started - map story. One projection, two engraved maps (the world, wrapping at 180°, and a
6x more detailed Europe of 1914 laid over it), a keyframed camera, collage pieces pinned to places, the line drawn in ink."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, functools
import numpy as np, cv2
from lib import *
import figures as fg
import atlas
import scene as base     # timing, cue(), pieces, sheets, tags

STARTS, DUR = base.STARTS, base.DUR
SFX = []
MISSES = []


def cue(b, word, off=0, nth=0):
    try:
        return base.cue(b, word, off, nth)
    except SystemExit:
        MISSES.append((b, word)); return STARTS[b] + 10 + off


def sfx(name, at, vol=1.0): SFX.append((name, int(at), vol))


A = atlas
MW = A.MW
MIPS = EMIPS = FEATHER = YEL_L = None
PAPER = SPECKS = None
P = base.P
PL = A.PL
CH = []
PADM = 1800                                          # horizontal wrap padding of every world mip, in mip px
ZE0, ZE1 = 0.42, 0.62                                # world -> Europe crossfade zoom range


def chend(i): return STARTS[CH[i + 1]] if i + 1 < len(CH) else DUR + 1


def wrapd(d): return (d + MW / 2) % MW - MW / 2


# ------------------------------------------------------------------ camera
def C(lon, lat, z, sx=1160, sy=600):
    """Camera that puts lon/lat at screen (sx, sy) at zoom z (screen px per world px)."""
    x, y = A.M(lon, lat); return (x - (sx - W / 2) / z, y - (sy - H / 2) / z, z)


KEYS = []    # (frame, (x, y, z), linear?)


def key(f, c, lin=False):
    f = int(f)
    if KEYS:
        pf, pc, _ = KEYS[-1]
        c = (pc[0] + wrapd(c[0] - pc[0]), c[1], c[2])
        f = max(f, pf + 1)
    KEYS.append((f, c, lin))


def go(f, c, dur=24):
    """Hold the current view until f, then move to c over dur frames (through a wider view if the jump is long)."""
    pf, pc, _ = KEYS[-1]
    f = max(int(f), pf)
    if f > pf: KEYS.append((f, pc, False))
    dx = wrapd(c[0] - pc[0]); d = math.hypot(dx, c[1] - pc[1])
    zmin = min(pc[2], c[2])
    if d * zmin > 2.2 * W:
        zm = min(zmin, 1.3 * W / d)
        mx, my = pc[0] + dx / 2, (pc[1] + c[1]) / 2
        key(f + dur * 0.75, (mx, my, zm)); key(f + dur * 1.5, c)
    else:
        key(f + dur, c)


def cam(f):
    if f <= KEYS[0][0]: return KEYS[0][1]
    lo, hi = 0, len(KEYS) - 1
    if f >= KEYS[-1][0]: return KEYS[-1][1]
    while hi - lo > 1:
        m = (lo + hi) // 2
        if KEYS[m][0] <= f: lo = m
        else: hi = m
    (f0, a, _), (f1, b, lin) = KEYS[lo], KEYS[hi]
    t = (f - f0) / max(1, f1 - f0)
    if not lin: t = ease(t)
    z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * t)
    # keep the point under the screen centre moving smoothly when zoom changes a lot
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z)


def SX(x, y, c, dx=0, dy=0):
    """Screen position of a world px, using the copy of the world nearest the camera."""
    return (wrapd(x - c[0]) * c[2] + W / 2 + dx, (y - c[1]) * c[2] + H / 2 + dy)


def S(lon, lat, c, dx=0, dy=0):
    x, y = A.M(lon, lat); return SX(x, y, c, dx, dy)


def unwrap(path):
    out, prev = [], None
    for lo, la in path:
        x, y = A.M(lo, la)
        if prev is not None: x = prev + wrapd(x - prev)
        prev = x; out.append((x, y))
    return np.array(out, np.float64)


def Spath(path, c):
    xy = unwrap(path)
    best = min(range(-2, 3), key=lambda k: np.abs(xy[:, 0] + k * MW - c[0]).min())
    xy[:, 0] += best * MW
    return [((x - c[0]) * c[2] + W / 2, (y - c[1]) * c[2] + H / 2) for x, y in xy]


def prep_path(path, screen=False):
    pts = np.array(path, np.float64) if screen else unwrap(path)
    sp = spline(pts, 30).astype(np.float64)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sp, axis=0).T))])
    return sp, L


def path_at(sp, L, p):
    s = p * L[-1]; i = int(np.clip(np.searchsorted(L, s), 1, len(sp) - 1))
    k = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
    return sp[i - 1] + (sp[i] - sp[i - 1]) * k, sp[i] - sp[i - 1]


# ------------------------------------------------------------------ map + paint + labels
def _warp(mips, z, cx, cy, ox, oy, scale, pad=0):
    """Warp the right mip of an atlas (whose px = (world px - (ox, oy)) * scale) to the screen."""
    za = z / scale
    L = int(min(3, max(0, math.floor(math.log2(1 / za) + 0.15))))
    sL = 0.5 ** L; Az = za / sL
    cxL = (cx - ox) * scale * sL + pad; cyL = (cy - oy) * scale * sL
    Mx = np.float32([[Az, 0, W / 2 - cxL * Az], [0, Az, H / 2 - cyL * Az]])
    return cv2.warpAffine(mips[L], Mx, (W, H), flags=cv2.INTER_LINEAR, borderValue=255).astype(np.float32) / 255


def draw_map(cv, c, f):
    cx, cy, z = c
    cxn = cx % MW
    we = 0.0 if z <= ZE0 else min(1.0, (z - ZE0) / (ZE1 - ZE0))
    we = we * we * (3 - 2 * we)
    g = None
    gw = _warp(MIPS, z, cxn, cy, 0, 0, 1.0, PADM)
    if we > 0:
        ge = _warp(EMIPS, z, cxn, cy, A.EX0, A.EY0, A.R)
        za = z / A.R * 8
        cfx = (cxn - A.EX0) * A.R / 8; cfy = (cy - A.EY0) * A.R / 8
        Mf = np.float32([[za, 0, W / 2 - cfx * za], [0, za, H / 2 - cfy * za]])
        a = cv2.warpAffine(FEATHER, Mf, (W, H), flags=cv2.INTER_LINEAR, borderValue=0) * we
        if a.max() > 0:
            g = gw * (1 - a) + ge * a
    if g is None: g = gw
    cv[:] = BOARD[None, None] * g[..., None] + INK[None, None] * (1 - g[..., None])
    for name, t0, t1 in YL:
        if t0 <= f < t1: paint(cv, c, name, f - t0, t1 - f)
    draw_labels(cv, c)


def paint(cv, c, name, t, left=99, sweep=18):
    """A yellow layer, multiplied at 90%, sweeping south to north over `sweep` frames (fades out over its last 8)."""
    a2, s2, (x0, y0), pix = YEL_L[name]
    h2, w2 = a2.shape; cx, cy, z = c
    mid = x0 + w2 * pix / 2
    x0s = x0 + wrapd(mid - cx) - (mid - cx)
    sc = pix * z
    sx0, sy0 = (x0s - cx) * z + W / 2, (y0 - cy) * z + H / 2
    sx1, sy1 = sx0 + w2 * sc, sy0 + h2 * sc
    bx0, by0, bx1, by1 = int(max(0, sx0)), int(max(0, sy0)), int(min(W, sx1 + 1)), int(min(H, sy1 + 1))
    if bx1 <= bx0 or by1 <= by0: return
    Mx = np.float32([[sc, 0, sx0 - bx0], [0, sc, sy0 - by0]])
    a = cv2.warpAffine(a2, Mx, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderValue=0)
    if a.max() <= 0: return
    sh = cv2.warpAffine(s2, Mx, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderValue=1)
    p = min(1, (t + 1) / sweep)
    if p < 1:
        thr = sy1 - (sy1 - sy0) * p
        ys = np.arange(by0, by1, dtype=np.float32)
        a = a * np.clip((ys[:, None] - thr) / max(20.0, 0.06 * (sy1 - sy0)) + 0.5, 0, 1)
    a = (a * 0.9 * min(1.0, left / 8))[..., None]
    reg = cv[by0:by1, bx0:bx1]
    reg[:] = reg * (1 - a) + reg * (YEL[None, None] / 255 * sh[..., None]) * a


# map labels in screen space: (text, lon, lat, size, zmin, zmax, font, spacing)
LABELS = [
    ("ATLANTIC  OCEAN", -38, 32, 40, 0.12, 0.9, "italic", 10), ("PACIFIC  OCEAN", -140, 0, 44, 0.12, 0.7, "italic", 12),
    ("PACIFIC  OCEAN", 175, 18, 40, 0.12, 0.7, "italic", 10), ("INDIAN  OCEAN", 78, -22, 42, 0.12, 0.7, "italic", 12),
    ("AFRICA", 20, 4, 46, 0.12, 0.62, "serif", 18), ("ASIA", 90, 45, 50, 0.12, 0.62, "serif", 22),
    ("EUROPE", 15, 55, 34, 0.12, 0.42, "serif", 14), ("NORTH  AMERICA", -100, 46, 40, 0.12, 0.62, "serif", 12),
    ("SOUTH  AMERICA", -60, -12, 36, 0.12, 0.62, "serif", 10), ("AUSTRALIA", 134, -25, 34, 0.12, 0.62, "serif", 10),
    # Europe, 1914
    ("GERMAN  EMPIRE", 10.6, 51.8, 30, 0.75, 5.0, "serif", 8), ("AUSTRIA-HUNGARY", 17.2, 48.3, 28, 0.75, 5.0, "serif", 7),
    ("RUSSIAN  EMPIRE", 36, 55.5, 34, 0.75, 5.0, "serif", 10), ("FRANCE", 2.4, 46.6, 30, 0.75, 6.0, "serif", 10),
    ("BRITAIN", -1.6, 53.6, 26, 0.75, 6.0, "serif", 8), ("ITALY", 13.5, 42.6, 24, 0.75, 5.0, "serif", 8),
    ("OTTOMAN  EMPIRE", 34, 39.2, 26, 0.75, 5.0, "serif", 7), ("SPAIN", -3.8, 40.0, 26, 0.75, 5.0, "serif", 8),
    ("SERBIA", 21.1, 43.6, 20, 1.6, 9.0, "serif", 5), ("BELGIUM", 4.5, 50.55, 18, 2.4, 12.0, "serif", 4),
    ("BULGARIA", 25.2, 42.7, 20, 1.6, 9.0, "serif", 5), ("ROMANIA", 25.0, 45.6, 22, 1.4, 9.0, "serif", 6),
    ("NETHERLANDS", 5.6, 52.5, 16, 2.4, 12.0, "serif", 4), ("SWITZ.", 8.2, 46.8, 16, 2.4, 12.0, "serif", 3),
    ("MONTENEGRO", 19.25, 42.85, 15, 3.0, 12.0, "serif", 3), ("GREECE", 22.0, 39.4, 20, 1.6, 9.0, "serif", 5),
    ("NORWAY", 9.0, 61.5, 22, 0.75, 6.0, "serif", 6), ("SWEDEN", 15.0, 61.0, 22, 0.75, 6.0, "serif", 6),
    ("BOSNIA", 17.9, 44.3, 16, 3.0, 14.0, "serif", 4), ("LUX.", 6.12, 49.8, 13, 5.0, 14.0, "serif", 2),
    ("NORTH  SEA", 3.5, 55.6, 24, 0.75, 6.0, "italic", 6), ("BALTIC  SEA", 19.0, 56.2, 20, 0.75, 6.0, "italic", 5),
    ("BLACK  SEA", 34.5, 43.2, 24, 0.75, 6.0, "italic", 6), ("MEDITERRANEAN  SEA", 17.0, 35.0, 24, 0.62, 5.0, "italic", 6),
    ("ENGLISH  CHANNEL", -2.0, 50.0, 16, 2.4, 12.0, "italic", 4), ("ADRIATIC", 15.5, 43.0, 16, 2.0, 12.0, "italic", 4),
]


def draw_labels(cv, c):
    z = c[2]
    for text, lo, la, size, z0, z1, fnt, sp in LABELS:
        if not (z0 * 0.85 < z < z1 * 1.15): continue
        op = 1.0
        if z < z0: op = (z - z0 * 0.85) / (z0 * 0.15)
        if z > z1: op = (z1 * 1.15 - z) / (z1 * 0.15)
        op = max(0.0, min(1.0, op)) * 0.8
        if op <= 0.02: continue
        x, y = S(lo, la, c)
        if x < -400 or x > W + 400 or y < -100 or y > H + 100: continue
        sz = int(size * min(1.8, max(1.0, (z / z0) ** 0.33)) / 2) * 2
        draw_text(cv, text, x, y - sz * 0.6, fnt, sz, spacing=sp * sz / size, anchor="mt", opacity=op)


@functools.lru_cache(None)
def streaks():
    r = np.random.default_rng(9)
    s = cv2.blur(r.normal(0, 1, (H, W)).astype(np.float32), (71, 3)); s /= s.std()
    return np.clip(1 + 0.06 * s, 0.85, 1.1)


@functools.lru_cache(None)
def plain_tag(text, size=24):
    t = text_img(text, "elite", size, (29, 28, 32), 3, False)
    th, tw = t.shape[:2]
    s = sheet(tw + 10, th - 4, BEIGE, len(text) * 5 + 1, shadow=True, deckle=1.2)
    blend_local(s, t, 26 + 5 - 6, 26 - 2 - 6 + 2)
    return s


# ------------------------------------------------------------------ elements
CH_END = 0


def E(kind, at, **k):
    k.setdefault("until", CH_END)
    k.update(kind=kind, at=int(at)); return k


def anchor(el, c):
    if "ll" in el: return S(*el["ll"], c, el.get("dx", 0), el.get("dy", 0))
    return el["x"], el["y"]


def draw_el(el, cv, f, c):
    at = el["at"]
    if f < at or f >= el["until"]: return
    t = f - at; key_ = el["id"]
    bx, by, br = boil(key_, f, el.get("boil", 1.3))
    k = el["kind"]
    if k in ("piece", "sheet", "fig", "clip"):
        x, y = anchor(el, c)
        if x < -700 or x > W + 700 or y < -700 or y > H + 700: return
        if k == "piece":
            img = P[el["name"]]["img"]
            if el.get("flip"): img = img[:, ::-1]
        elif k == "sheet": img = base.plain_sheet(el["w"], el["h"], el.get("seed", 3), el.get("color", "beige"))
        elif k == "clip": img = base.clipping(el["head"], el["dek"], el["body"], el.get("w", 400), el.get("seed", 4))
        else: img = plain_tag(el["text"], el.get("size", 24)) if el.get("plain") else base.fig_tag(el["text"], el.get("size", 24))
        sc = (slap(t) if el.get("slap", True) else 1.0) * el.get("scale", 1.0)
        ang = el.get("ang", ((sum(map(ord, el.get("text", "x"))) % 7) - 3) * 0.5 if k == "fig" else 0)
        if "fall" in el and f >= el["fall"]:      # topple (dominoes)
            ang += el.get("fall_ang", -75) * ease_out(min(1, (f - el["fall"]) / 10))
        if "shake" in el and el["shake"][0] <= f < el["shake"][1]:
            bx += rng(key_, f // 2).uniform(-9, 9); by += rng(key_, f // 2, 1).uniform(-6, 6)
        place(cv, img, x + bx, y + by, ang + br, sc)
    elif k == "mover":
        p = ease(min(1, (f - at) / max(1, el["end"] - at))) if not el.get("lin") else min(1, (f - at) / max(1, el["end"] - at))
        scr = el.get("screen", False)
        if el.get("trail"):
            pts = el["path"] if scr else Spath(el["path"], c)
            ink(cv, [spline(pts, 30)], p, f, weight=el.get("tw", 4), key=key_, dashed=el.get("dashed", True))
        (mx, my), d = path_at(el["sp"], el["L"], p)
        x, y = (mx, my) if scr else SX(mx, my, c)
        if x < -400 or x > W + 400 or y < -400 or y > H + 400: return
        img = P[el["name"]]["img"]
        if el.get("flip", True) and d[0] < -1e-6: img = img[:, ::-1]
        bob = math.sin(t / 3) * el.get("bob", 4) if p < 1 else 0
        place(cv, img, x + bx, y + by - el.get("lift", 30), el.get("ang", 0) + bob, slap(t))
    elif k == "band":
        x0, y0 = S(el["lon0"], el["lat0"], c); x1, y1 = S(el["lon1"], el["lat1"], c)
        p = min(1, (t + 1) / el.get("dur", 20)); ytop = y1 - (y1 - y0) * p
        X0, X1, Y0, Y1 = int(max(0, x0)), int(min(W, x1)), int(max(0, ytop)), int(min(H, y1))
        if X1 <= X0 or Y1 <= Y0: return
        a = 0.85 * np.ones((Y1 - Y0, X1 - X0, 1), np.float32)
        reg = cv[Y0:Y1, X0:X1]
        reg[:] = reg * (1 - a) + reg * (YEL[None, None] / 255 * streaks()[Y0:Y1, X0:X1, None]) * a
    elif k == "title":
        x, y = anchor(el, c); n = int(t * el.get("cps", 1.0)) + 1
        draw_text(cv, el["text"], x, y, el.get("font", "serif"), el["size"], n=n, spacing=el.get("sp", 0), anchor=el.get("anchor", "lt"))
    elif k == "note":
        x, y = anchor(el, c); lines = el["text"].split("\n"); n = int(t * 1.3) + 1
        for i, l in enumerate(lines):
            draw_text(cv, l, x + bx * .5, y + i * el["size"] * 1.05 + by * .5, "marker", el["size"], n=n, ang=el.get("ang", 0))
            n -= len(l)
            if n <= 0: break
    elif k == "ink":
        dur = el.get("dur", 12); frac = min(1.0, (t + 1) / dur)
        if "path" in el:
            st = [spline(Spath(el["path"], c), 30)]
            if el.get("arrow"): st = arrow_strokes(st[0], el.get("head", 26))
        elif "spts" in el:
            st = [spline(el["spts"], 20)]
            if el.get("arrow"): st = arrow_strokes(st[0], el.get("head", 26))
        elif "circle" in el:
            x, y = S(*el["circle"], c, el.get("dx", 0), el.get("dy", 0)) if "x" not in el else (el["x"], el["y"]); rx, ry = el["r"]
            st = [ellipse_pts(x, y, rx, ry, seed=el.get("seed", 1))]
        elif "cross" in el:
            x, y = S(*el["cross"], c, el.get("dx", 0), el.get("dy", 0)) if "x" not in el else (el["x"], el["y"]); r = el.get("r", 22)
            st = [np.array([(x - r, y - r), (x + r, y + r)]), np.array([(x + r, y - r), (x - r, y + r)])]
        elif "rel" in el:
            x, y = anchor(el, c); st = [spline([(x + a, y + b) for a, b in el["rel"]], 20)]
            if el.get("arrow"): st = arrow_strokes(st[0], el.get("head", 22))
        elif "scribble" in el:
            x, y = anchor(el, c); w_, h_ = el["scribble"]; st = [scribble_pts(x, y, w_, h_, turns=el.get("turns", 5), seed=el.get("seed", 1))]
        else:
            st = [spline(el["pts"], 20)]
        allp = np.vstack(st)
        if allp[:, 0].max() < -50 or allp[:, 0].min() > W + 50 or allp[:, 1].max() < -50 or allp[:, 1].min() > H + 50: return
        ink(cv, st, frac, f, weight=el.get("w", 5), key=key_, color=el.get("color", INK), kind=el.get("style", "marker"), dashed=el.get("dashed", False))
    elif k == "ransom":
        x, y = anchor(el, c)
        ransom(cv, el["text"], x, y, el["size"], f, at, seed=el.get("seed", 3), every=el.get("every", 3))
    elif k == "flash":     # a brief white-ish muzzle flash / explosion burst
        x, y = anchor(el, c); r = el.get("r", 60) * (1 + t * 0.15)
        if t < 8:
            pts = [(x + math.cos(a) * r * (1 if i % 2 else 0.45), y + math.sin(a) * r * (1 if i % 2 else 0.45))
                   for i, a in enumerate(np.linspace(0, 2 * math.pi, 17)[:-1])]
            ink(cv, [np.array(pts + pts[:1])], 1.0, f, weight=6, key=key_)


# ---- shorthand
def tag(at, ll, text, dx=0, dy=0, size=26, **k): return E("fig", at, ll=ll, dx=dx, dy=dy, text=text, size=size, **k)
def stag(at, x, y, text, size=26, **k): return E("fig", at, x=x, y=y, text=text, size=size, **k)
def note(at, ll, text, dx=0, dy=0, size=64, ang=-4, **k): return E("note", at, ll=ll, dx=dx, dy=dy, text=text, size=size, ang=ang, **k)
def snote(at, x, y, text, size=64, ang=-4, **k): return E("note", at, x=x, y=y, text=text, size=size, ang=ang, **k)
def circ(at, ll, r, dx=0, dy=0, **k): return E("ink", at, circle=ll, r=r, dx=dx, dy=dy, w=k.pop("w", 5), dur=k.pop("dur", 10), seed=k.pop("seed", at % 17), **k)
def scirc(at, x, y, r, **k): return E("ink", at, circle=(0, 0), x=x, y=y, r=r, w=k.pop("w", 5), dur=k.pop("dur", 10), seed=k.pop("seed", at % 17), **k)
def xmark(at, ll, r=22, dx=0, dy=0, **k): return E("ink", at, cross=ll, r=r, dx=dx, dy=dy, w=k.pop("w", 7), dur=6, **k)
def sxmark(at, x, y, r=22, **k): return E("ink", at, cross=(0, 0), x=x, y=y, r=r, w=k.pop("w", 7), dur=6, **k)
def arrow(at, path, dur=14, **k): return E("ink", at, path=path, arrow=True, w=k.pop("w", 5), dur=dur, **k)
def sarrow(at, pts, dur=14, **k): return E("ink", at, spts=pts, arrow=True, w=k.pop("w", 5), dur=dur, **k)
def trace(at, path, dur=30, dashed=True, **k): return E("ink", at, path=path, w=k.pop("w", 4), dur=dur, dashed=dashed, **k)
def piece(at, name, ll, dx=0, dy=0, ang=0, **k): return E("piece", at, name=name, ll=ll, dx=dx, dy=dy, ang=ang, **k)
def spiece(at, name, x, y, ang=0, **k): return E("piece", at, name=name, x=x, y=y, ang=ang, **k)


def mover(at, end, name, path, trail=True, **k):
    sp, L = prep_path(path, k.get("screen", False))
    return E("mover", at, end=int(end), name=name, path=path, sp=sp, L=L, trail=trail, **k)


def bottom(at, text, size=110, until=None, every=3, y=950, seed=4, x=1000):
    w = int(len(text) * size * 0.6 + 150); h = int(size * 1.75)
    u = until if until is not None else CH_END
    return [E("sheet", at - 4, x=x, y=y, w=w, h=h, seed=seed + 50, ang=0.8, until=u),
            E("ransom", at, x=x, y=y, text=text, size=size, seed=seed, every=every, until=u)]


def card(i, lines, fig):
    b = CH[i]; s = STARTS[b]; until = chend(i)
    tw = max(text_w(t, "serif", 68) for t, _ in lines)
    w = int(max(560, tw + 150)); h = 90 + len(lines) * 78
    els = [E("sheet", s, x=50 + w / 2, y=40 + h / 2, w=w, h=h, seed=80 + b, ang=-1.2, until=until, layer=2),
           E("fig", s + 2, x=110, y=72, text=fig, until=until, layer=2, ang=0)]
    for k, (text, at) in enumerate(lines):
        els.append(E("title", max(at, s + 4), x=78, y=100 + k * 78, text=text, size=68, until=until, layer=2))
    return els


YL = []


def load_assets():
    global MIPS, EMIPS, FEATHER, YEL_L
    wm, em, FEATHER, YEL_L = atlas.load()
    MIPS = [np.ascontiguousarray(np.hstack([m[:, -PADM:], m, m[:, :PADM]])) for m in wm]
    EMIPS = em


ELS = []
_last = [None, None]


def frame(f):
    global PAPER, SPECKS
    if PAPER is None:
        PAPER = make_paper(); SPECKS = [make_specks(s) for s in (1, 2, 3)]
    sf = (f // 2) * 2
    k = (sf, (f // 8) % 3)
    if _last[0] == k: return _last[1]
    c = cam(sf)
    cv = np.empty((H, W, 3), np.float32)
    draw_map(cv, c, sf)
    for el in ELS: draw_el(el, cv, sf, c)
    cv *= PAPER[..., None]
    cv *= SPECKS[(f // 8) % 3][..., None] * 0.35 + 0.65
    out = np.clip(cv, 0, 255).astype(np.uint8)
    _last[0], _last[1] = k, out
    return out


def setup():
    global ELS
    YL.clear()
    ELS = build()


# ================================================================== the story
WFL = [(2.75, 51.13), (2.86, 51.03), (2.95, 50.85), (2.88, 50.69), (2.81, 50.53), (2.85, 50.29), (2.65, 50.0), (2.79, 49.70), (3.0, 49.58),
       (3.32, 49.38), (3.79, 49.44), (4.1, 49.3), (4.6, 49.2), (4.95, 49.2), (5.3, 49.25), (5.6, 49.2), (5.55, 48.9), (6.06, 48.9), (6.6, 48.65),
       (7.0, 48.3), (7.1, 47.9), (7.15, 47.48)]
SCHLIEFFEN = [(6.6, 51.0), (5.57, 50.63), (4.35, 50.85), (3.95, 50.45), (3.0, 49.9), (2.1, 49.2), (2.0, 48.5)]
MARNE = [(2.47, 48.81), (2.7, 48.95), (3.0, 48.95), (3.4, 49.04), (3.75, 49.05), (4.03, 49.0), (4.37, 48.96), (4.6, 48.75), (4.9, 48.6)]


def PS(x, y):
    """Screen position of a point on the Sarajevo street plan (placed centred at 960, 560, scale 1)."""
    return (110 + x, 120 + y)


def build():
    global CH_END, CH
    CH[:] = [0, 8, 16, 24, 33, 41, 54, 68, 79, 91, 100, 112, 123, 137, 145, 158, 171, 186, 195, 203, 213]
    load_assets()
    pieces = [("car_s", fg.car(), 0.21, {}), ("car2_s", fg.car(), 0.2, {}), ("car_m", fg.car(), 0.42, {}),
              ("taxi_s", fg.taxi(), 0.16, {}), ("pistol_m", fg.pistol(), 0.42, {}), ("bomb_s", fg.bomb(), 0.16, {}),
              ("bomb_m", fg.bomb(), 0.36, {}), ("poison_m", fg.poison(), 0.36, {}),
              ("tel_willy", fg.telegram("WILLY"), 0.34, {}), ("tel_nicky", fg.telegram("NICKY"), 0.34, {}),
              ("tel_m", fg.telegram("STOP"), 0.34, {}), ("cheque_m", fg.cheque(), 0.62, {}),
              ("loco_s", fg.locomotive(), 0.17, {}), ("loco_m", fg.locomotive(), 0.36, {}),
              ("dread_s", fg.dreadnought(), 0.2, {}), ("dread_m", fg.dreadnought(), 0.42, {}), ("yacht_s", fg.yacht(), 0.3, {}),
              ("siege_m", fg.siege_gun(), 0.38, {}), ("mg_m", fg.machine_gun(), 0.38, {}), ("plane_m", fg.biplane(), 0.36, {}),
              ("sol_fr", fg.soldier("fr"), 0.36, {}), ("sol_de", fg.soldier("de"), 0.36, {}), ("sol_gb", fg.soldier("gb"), 0.36, {}),
              ("sol_ru", fg.soldier("ru"), 0.36, {}),
              ("archduke_m", fg.officer("plume"), 0.42, {}), ("kaiser_m", fg.officer("spike"), 0.4, {}),
              ("tsar_m", fg.officer("cap"), 0.4, {}), ("general_m", fg.officer("cap", True), 0.36, {}),
              ("young_m", fg.officer("none", False, True), 0.36, {}), ("civil_m", fg.officer("top"), 0.36, {}),
              ("books_m", fg.books(), 0.42, {}), ("lamp_m", fg.lamp(), 0.42, {}), ("wire_m", fg.wire(), 0.42, {}),
              ("domino", fg.domino(), 0.55, {}), ("suitcase_m", fg.suitcase(), 0.42, {}), ("bars_m", fg.bars(), 0.36, {}),
              ("tree_m", fg.xmas_tree(), 0.36, {}), ("museum_m", fg.museum(), 0.5, {}),
              ("clock11", fg.clock(11, 0), 0.5, {}), ("clock48", fg.clock(6, 0), 0.5, {}), ("clock12", fg.clock(12, 0), 0.5, {}),
              ("clock_m", fg.clock(4, 0), 0.5, {}), ("crown_m", fg.crown(), 0.42, {}), ("fort_m", fg.fort(), 0.34, {}),
              ("flag_m", fg.flag(), 0.4, {}),
              ("decl_m", fg.declaration(), 0.3, dict(ht=False, tint=CREAM)), ("plan", fg.sarajevo_plan(), 1.0, dict(ht=False, tint=CREAM))]
    for i, (name, pic, sc, kw) in enumerate(pieces):
        P[name] = base.piece_from(pic, sc, seed=20 + i, **kw)
    KEYS.clear(); SFX.clear(); MISSES.clear()
    els = []
    WORLD = C(10, 10, 0.21, sx=960, sy=540)
    EUR = C(15, 50, 1.1, sx=1040, sy=560)
    BALK = C(19.5, 44, 3.6, sx=1060, sy=580)
    SARA = C(18.41, 43.86, 9, sx=1060, sy=580)
    WEST = C(4.2, 49.6, 3.6, sx=1060, sy=580)
    BELG = C(4.6, 50.5, 7, sx=1060, sy=560)
    CENT = C(17, 48, 2.0, sx=1060, sy=580)
    EAST = C(16, 52, 2.0, sx=1000, sy=560)
    MARNEV = C(3.2, 49.0, 5.5, sx=1040, sy=600)
    SA = PL["sarajevo"]

    # ============================================================ FIG. 01 — THE SPARK
    CH_END = chend(0)
    key(0, SARA)
    els += card(0, [("28 June 1914.", 6), ("Sarajevo.", cue(0, "sarajevo", -4))], "FIG. 01")
    els += [piece(cue(0, "car", -4), "car_m", SA, dx=-260, dy=90, ang=-2, until=STARTS[2]),
            circ(cue(0, "sarajevo", 0), SA, (40, 34), until=STARTS[3]),
            tag(cue(0, "sarajevo", 4), SA, "SARAJEVO", dy=-70, until=STARTS[3]),
            piece(cue(1, "pistol", -6), "pistol_m", SA, dx=260, dy=60, ang=8, until=STARTS[3]),
            E("flash", cue(2, "two", 0), ll=SA, dx=160, dy=30, r=50, until=STARTS[3]),
            E("flash", cue(2, "shots", 0), ll=SA, dx=170, dy=40, r=60, until=STARTS[3])]
    go(STARTS[3], EUR, 36)
    YL.append(("central", cue(3, "every", -2), STARTS[4]))
    YL.append(("france", cue(3, "great", 0), STARTS[4])); YL.append(("russia_e", cue(3, "great", 4), STARTS[4]))
    YL.append(("britain", cue(3, "europe", 0), STARTS[4]))
    els += bottom(cue(3, "five", -2), "5 WEEKS", 110, until=STARTS[4] + 10)
    go(STARTS[4], WEST, 30)
    els += [trace(cue(4, "line", -6), WFL, dur=40, dashed=False, w=8, until=STARTS[8]),
            tag(cue(4, "north", -2), (2.0, 51.6), "NORTH SEA", dx=-60, until=STARTS[8]),
            tag(cue(4, "swiss", -2), (7.2, 47.3), "SWITZERLAND", dx=120, dy=40, until=STARTS[8]),
            piece(cue(4, "christmas", -4), "tree_m", (0.0, 47.7), ang=-4, until=STARTS[6])]
    els += [note(cue(5, "planned", -4), (-0.5, 50.4), "nobody\nplanned this.", size=58, until=STARTS[7]),
            E("ink", cue(6, "across", -6), path=[(1.8, 49.9), (3.6, 49.9)], arrow=True, w=6, dur=10, until=STARTS[8]),
            xmark(cue(6, "across", 4), (2.75, 49.9), r=30, w=8, until=STARTS[8])]
    els += bottom(cue(7, "one", -4), "ONE WRONG TURN", 92, until=STARTS[8] + 20, every=2, seed=7)

    # ============================================================ FIG. 02 — A CONTINENT OF EMPIRES
    CH_END = chend(1)
    go(STARTS[8], EUR, 30)
    els += card(1, [("Europe, 1914.", STARTS[8] + 6), ("A club of empires.", cue(9, "empires", -4))], "FIG. 02")
    for i, ll in enumerate([(12, 52.6), (17, 47.6), (38, 56), (2.6, 46.4), (-2, 53.6), (33, 39.4)]):
        els += [piece(cue(9, "handful", -2) + i * 4, "crown_m", ll, dy=-60, ang=-6 + 3 * i, scale=0.55, until=STARTS[10])]
    YL.append(("germany", cue(10, "germany", -2), STARTS[11]))
    els += [tag(cue(10, "1871", -2), PL["berlin"], "UNITED 1871", dx=40, dy=-60, until=STARTS[11]),
            note(cue(10, "young", -2), (5.8, 55.4), "young, rich,\nfast-growing.", size=52, until=STARTS[11])]
    YL.append(("ah", cue(11, "austriahungary", -2), STARTS[12]))
    els += [circ(cue(11, "vienna", -6), PL["vienna"], (24, 20), until=STARTS[12]),
            tag(cue(11, "dozen", -2), (19, 46.2), "≈ 12 PEOPLES", dy=40, until=STARTS[12])]
    YL.append(("russia_e", cue(12, "russia", -2), STARTS[13]))
    els += [tag(cue(12, "largest", -2), (33, 53.5), "LARGEST COUNTRY", until=STARTS[13]),
            piece(cue(12, "army", -4), "sol_ru", (34, 50.0), ang=3, until=STARTS[13])]
    YL.append(("france", cue(13, "france", -2), STARTS[14]))
    YL.append(("alsace", cue(13, "lost", -2), STARTS[14]))
    els += [arrow(cue(13, "lost", 0), [(3.0, 47.6), (5.4, 48.3), (7.0, 48.5)], w=5, until=STARTS[14]),
            tag(cue(13, "1871", -2), (7.4, 48.5), "ALSACE-LORRAINE", dx=110, dy=60, until=STARTS[14])]
    YL.append(("britain", cue(14, "britain", -2), STARTS[15]))
    els += [piece(cue(14, "navy", -4), "dread_m", (-6, 49.4), dx=-60, ang=-2, until=STARTS[15]),
            tag(cue(14, "continent", -2), (-8, 51.5), "EMPIRE ON EVERY CONTINENT", until=STARTS[15])]
    els += [tag(cue(15, "ottoman", -2), (33, 39.4), "OTTOMAN EMPIRE", dy=60, until=STARTS[16]),
            circ(cue(15, "balkans", -4), (22, 42.5), (120, 90), until=STARTS[16]),
            arrow(cue(15, "grip", -4), [(26, 41.4), (29, 40.6), (31, 40)], w=5, until=STARTS[16])]

    # ============================================================ FIG. 03 — TWO TEAMS
    CH_END = chend(2)
    els += card(2, [("Two teams.", STARTS[16] + 6)], "FIG. 03")
    go(STARTS[16], C(14, 49, 1.15, sx=1040, sy=580), 24)
    YL.append(("central", cue(17, "allies", -4), STARTS[18] + 6))
    YL.append(("central", STARTS[22], STARTS[24]))
    els += [tag(cue(17, "italy", -2), (12.6, 42.4), "ITALY (STAYED OUT)", dy=50, plain=True, until=STARTS[22]),
            E("ink", cue(17, "italy", 2), path=[(12.5, 44.8), (12.5, 41.5)], w=4, dashed=True, dur=10, until=STARTS[22])]
    YL.append(("france", cue(18, "france", -2), STARTS[22]))
    YL.append(("russia_e", cue(18, "russia", -2), STARTS[22]))
    els += [arrow(cue(18, "both", -6), [(4.0, 48.5), (7.6, 49.6)], w=7, until=STARTS[24]),
            arrow(cue(18, "both", -2), [(30, 52.5), (21, 52.4)], w=7, until=STARTS[24]),
            note(cue(18, "enemy", -2), (11, 56.5), "two fronts.", size=58, until=STARTS[22])]
    YL.append(("britain", cue(19, "britain", -2), STARTS[22]))
    els += [tag(cue(19, "1904", -2), (-1.0, 50.0), "1904", dx=-80, dy=40, until=STARTS[22]),
            arrow(cue(19, "1904", 0), [(-1.2, 51.2), (1.8, 48.8)], w=4, dur=10, until=STARTS[22]),
            tag(cue(19, "1907", -2), (22, 57.5), "1907", until=STARTS[22]),
            E("ink", cue(19, "1907", 0), path=[(1.5, 54.5), (12, 57.2), (25, 58.3)], w=4, dashed=True, dur=14, until=STARTS[22])]
    els += [note(cue(20, "formally", -2), (-7, 56.5), "no promise...", size=54, until=STARTS[22]),
            note(cue(21, "leaned", -4), (-7, 54.6), "...but.", size=54, until=STARTS[22])]
    els += bottom(cue(22, "balanced", -2), "TOO SCARY TO FIGHT?", 76, until=STARTS[23], every=2, seed=11)
    els += bottom(cue(23, "everybody", -6), "PULL ONE, PULL ALL", 76, until=STARTS[24] + 6, every=2, seed=12)

    # ============================================================ FIG. 04 — THE ARMS RACE
    CH_END = chend(3)
    els += card(3, [("Everyone arming.", STARTS[24] + 6)], "FIG. 04")
    els += [piece(cue(24, "arming", -4), "siege_m", (10, 48.5), ang=-3, until=STARTS[25] + 10)]
    go(STARTS[25], C(3, 54, 2.2, sx=1060, sy=600), 28)
    els += [mover(cue(25, "dreadnought", -8), cue(25, "battleship", 20), "dread_s", [PL["portsmouth"], (0.8, 50.6), (2.2, 52.2), (2.6, 54.2)], trail=False, lift=10, until=STARTS[27]),
            tag(cue(25, "1906", -2), PL["portsmouth"], "HMS DREADNOUGHT 1906", dx=-60, dy=60, until=STARTS[27]),
            mover(cue(26, "answered", -2), cue(26, "own", 30), "dread_s", [PL["wilhelmshaven"], (7, 54.3), (5.2, 54.6)], trail=False, lift=10, until=STARTS[27])]
    els += bottom(cue(26, "race", -4), "NAVAL RACE", 100, until=STARTS[27] + 8)
    go(STARTS[27], C(15, 50, 1.4, sx=1060, sy=600), 26)
    for i, (nm, ll) in enumerate([("sol_fr", (2, 47.3)), ("sol_de", (11, 51.0)), ("sol_ru", (32, 53.5))]):
        els += [piece(cue(28, ["france", "germany", "russia"][i], -2), nm, ll, ang=-2 + 2 * i, until=STARTS[29])]
    els += [tag(cue(28, "hundreds", -2), (17, 46), "+ HUNDREDS OF THOUSANDS", until=STARTS[29])]
    els += [mover(cue(29, "railway", -6), cue(29, "soldiers", 10), "loco_s", [PL["berlin"], (10.2, 51.6), (7.4, 51.0), (6.2, 50.6)], until=STARTS[31]),
            mover(cue(29, "railway", 6), cue(29, "border", 10), "loco_s", [PL["berlin"], (16, 52.6), (19, 52.7)], until=STARTS[31]),
            piece(cue(29, "timetables", -2), "clock_m", (13.4, 55.5), ang=4, until=STARTS[31])]
    els += [tag(cue(30, "reserves", -2), (-3, 49.6), "1. CALL UP", plain=True, until=STARTS[32]),
            tag(cue(30, "trains", -2), (-3, 49.0), "2. FILL THE TRAINS", plain=True, until=STARTS[32]),
            tag(cue(30, "frontier", -2), (-3, 48.4), "3. TO THE FRONTIER", plain=True, until=STARTS[32])]
    els += bottom(cue(31, "stop", -6), "HARD TO STOP", 100, until=STARTS[32] + 6, seed=13)
    els += [arrow(cue(32, "longer", -4), [(26, 56.5), (31, 56.5), (36, 56.5)], w=7, until=STARTS[33]),
            note(cue(32, "stronger", -4), (31, 58.2), "stronger every year", size=50, until=STARTS[33])]

    # ============================================================ FIG. 05 — THE TINDERBOX
    CH_END = chend(4)
    els += card(4, [("The Balkans.", STARTS[33] + 6)], "FIG. 05")
    go(STARTS[33], C(21.5, 43.5, 2.4, sx=1080, sy=580), 28)
    els += [circ(cue(33, "balkans", -4), (21.5, 42.6), (260, 190), w=6, until=STARTS[35]),
            arrow(cue(34, "retreated", -4), [(23.5, 41.8), (26.5, 41.4), (28.5, 41.1)], w=6, until=STARTS[35])]
    for i, (t, ll) in enumerate([("SERBIA", (21.0, 44.0)), ("BULGARIA", (25.3, 42.7)), ("GREECE", (22, 39.6)), ("MONTENEGRO", (19.3, 42.6))]):
        els += [tag(cue(34, "countries", -2) + i * 4, ll, t, size=22, plain=True, until=STARTS[35])]
    go(STARTS[35], BALK, 26)
    YL.append(("bosnia", cue(35, "annexed", -2), STARTS[41]))
    els += [tag(cue(35, "1908", -2), (17.9, 44.3), "ANNEXED 1908", dy=-70, until=STARTS[38])]
    YL.append(("serbia", cue(36, "serbia", -2), STARTS[41]))
    els += [note(cue(36, "furious", -4), (21.4, 45.4), "!!", dx=60, size=90, until=STARTS[38]),
            arrow(cue(37, "serbs", -2), [(20.6, 44.2), (19.6, 44.2), (18.6, 44.2)], w=5, until=STARTS[38]),
            tag(cue(37, "slavs", -2), (19.5, 45.6), "ALL SOUTH SLAVS", until=STARTS[38])]
    go(STARTS[38], C(21, 43, 3.0, sx=1080, sy=600), 22)
    els += [tag(cue(38, "1912", -2), (21.2, 42.1), "1912-13", dy=60, until=STARTS[39]),
            arrow(cue(38, "doubled", -6), [(21.2, 43.0), (21.5, 41.8)], w=6, until=STARTS[39]),
            note(cue(38, "doubled", -2), (23.5, 41.0), "x2", size=90, until=STARTS[39])]
    go(STARTS[39], CENT, 26)
    els += [circ(cue(39, "vienna", -2), PL["vienna"], (26, 22), until=STARTS[40]),
            arrow(cue(39, "threat", -6), [(20.5, 44.6), (18.5, 46.5), (16.8, 47.8)], w=6, until=STARTS[40])]
    go(STARTS[40], C(26, 49, 1.3, sx=1060, sy=580), 24)
    YL.append(("russia_e", cue(40, "russia", -2), STARTS[41]))
    els += [arrow(cue(40, "behind", 0), [(30, 52), (26, 48), (22, 45)], w=7, until=STARTS[41]),
            tag(cue(40, "protector", -2), (30, 52), "PROTECTOR OF THE SLAVS", dy=-50, until=STARTS[41])]

    # ============================================================ FIG. 06 — SARAJEVO
    CH_END = chend(5)
    els += card(5, [("Sarajevo,", STARTS[41] + 6), ("Sunday morning.", cue(42, "sunday", -2))], "FIG. 06")
    go(STARTS[41], C(18.41, 43.86, 4.5, sx=1060, sy=580), 26)
    els += [piece(cue(41, "franz", -4), "archduke_m", SA, dx=-340, dy=-20, ang=-3, until=STARTS[42] + 20),
            tag(cue(41, "heir", -2), SA, "ARCHDUKE FRANZ FERDINAND", dx=-340, dy=170, until=STARTS[42] + 20),
            circ(cue(41, "bosnia", -2), SA, (36, 30), until=STARTS[42] + 20)]
    go(STARTS[42], SARA, 20)
    PLAN_END = STARTS[68]
    els += [spiece(cue(42, "sunday", -4), "plan", 960, 560, ang=0.4, until=PLAN_END)]
    Q = 520 - 10    # car centre y on the quay (plan px)
    C1 = [PS(-80, Q), PS(300, Q), PS(640, Q)]
    C2 = [PS(-300, Q), PS(80, Q), PS(420, Q)]
    t_go, t_stop = cue(42, "drove", 0), STARTS[44] + 10
    t_bomb = cue(47, "threw", -4); t_boom = cue(48, "exploded", 0)
    els += [mover(t_go, t_stop, "car_s", C1, trail=False, screen=True, lift=0, bob=1, until=t_bomb),
            mover(t_go, t_stop, "car2_s", C2, trail=False, screen=True, lift=0, bob=1, until=t_bomb),
            mover(t_bomb, t_boom + 4, "car_s", [PS(640, Q), PS(780, Q), PS(940, Q)], trail=False, screen=True, lift=0, bob=1, lin=True, until=cue(52, "sped", -2)),
            mover(t_bomb, t_boom - 2, "car2_s", [PS(420, Q), PS(560, Q), PS(690, Q)], trail=False, screen=True, lift=0, bob=1, lin=True, until=PLAN_END),
            stag(cue(42, "sophie", -2), *PS(640, 420), "FRANZ FERDINAND & SOPHIE", size=22, until=STARTS[44])]
    els += [stag(cue(43, "vidovdan", -2), *PS(1350, 760), "VIDOVDAN, A SERBIAN HOLIDAY", size=24, until=STARTS[45])]
    CONS = [(470, 470), (790, 470), (880, 470), (1160, 470), (1205, 470), (1330, 470)]
    for i, (x, y) in enumerate(CONS):
        els += [scirc(cue(44, "six", -2) + i * 3, *PS(x, y), (16, 16), w=4, until=STARTS[54] if i == 4 else STARTS[47])]
    els += [snote(cue(44, "conspirators", -2), *PS(560, 300), "six of them.", size=60, ang=-6, until=STARTS[45])]
    els += [stag(cue(45, "young", -2), *PS(1360, 140), "YOUNG BOSNIA", size=24, until=STARTS[47]),
            stag(cue(45, "black", -2), *PS(1360, 200), "+ THE BLACK HAND (SERBIA)", size=22, plain=True, until=STARTS[47]),
            spiece(cue(45, "armed", -4), "pistol_m", *PS(1080, 150), ang=6, until=STARTS[47]),
            spiece(cue(45, "armed", 2), "bomb_m", *PS(920, 150), ang=-8, until=STARTS[47])]
    els += [snote(cue(46, "nerve", -4), *PS(380, 400), "...no.", size=54, until=STARTS[48]),
            sxmark(cue(46, "nerve", 0), *PS(470, 470), r=18, w=6, until=STARTS[48])]
    els += [stag(cue(47, "nedeljko", -2), *PS(790, 400), "NEDELJKO ČABRINOVIĆ", size=22, until=STARTS[50]),
            mover(t_bomb + 4, t_boom - 2, "bomb_s", [PS(790, 470), PS(860, 430), PS(900, 495), PS(760, 470), PS(700, 505)], trail=False, screen=True, lift=0, bob=0, lin=True, until=t_boom + 2),
            E("flash", t_boom, x=PS(690, 505)[0], y=PS(690, 505)[1], r=70, until=t_boom + 45),
            E("flash", t_boom + 4, x=PS(700, 500)[0], y=PS(700, 500)[1], r=95, until=t_boom + 45),
            snote(cue(48, "wounding", -2), *PS(520, 300), "wounded", size=50, until=STARTS[50])]
    els += [spiece(cue(49, "poison", -4), "poison_m", *PS(960, 700), ang=8, until=STARTS[51]),
            sarrow(cue(49, "jumped", -6), [PS(800, 470), PS(830, 540), PS(820, 600)], w=5, until=STARTS[52])]
    els += [snote(cue(50, "old", -2), *PS(1050, 770), "old poison.", size=48, until=STARTS[52]),
            snote(cue(50, "inches", -4), *PS(150, 770), "a few inches deep.", size=48, until=STARTS[52])]
    els += [spiece(cue(51, "arrested", -4), "bars_m", *PS(620, 760), ang=-4, until=STARTS[53])]
    els += [mover(cue(52, "sped", -2), cue(52, "town", 16), "car_s", [PS(940, Q), PS(1300, Q), PS(1590, Q)], trail=False, screen=True, lift=0, bob=1, until=cue(56, "corner", -24)),
            scirc(cue(52, "hall", -2), *PS(1625, 400), (90, 90), until=STARTS[54])]
    els += [snote(cue(53, "failed", -4), *PS(1380, 140), "phew.", size=64, until=STARTS[54])]

    # ============================================================ FIG. 07 — THE WRONG TURN
    CH_END = chend(6)
    els += card(6, [("The wrong turn.", STARTS[54] + 6)], "FIG. 07")
    els += [stag(cue(54, "hospital", -2), *PS(250, 440), "← TO THE HOSPITAL", size=24, until=STARTS[56])]
    els += [E("ink", cue(55, "changed", -4), spts=[PS(1540, 560), PS(900, 560), PS(200, 560)], arrow=True, w=4, dur=18, dashed=True, until=STARTS[57]),
            stag(cue(55, "changed", 4), *PS(780, 470), "NEW ROUTE: STRAIGHT ON", size=20, plain=True, until=STARTS[57]),
            snote(cue(55, "driver", -6), *PS(1300, 760), "nobody told\nthe driver.", size=52, until=STARTS[57])]
    T56a, T56b = cue(56, "corner", -24), cue(56, "right", 14)
    els += [mover(T56a, T56b, "car_s", [PS(1590, Q), PS(1400, Q), PS(1270, Q), PS(1246, Q - 40), PS(1241, Q - 90)], trail=False, screen=True, lift=0, bob=1, until=PLAN_END),
            scirc(cue(56, "latin", -2), *PS(1241, 590), (40, 34), until=STARTS[58])]
    els += [snote(cue(57, "wrong", -4), *PS(1300, 330), "wrong way!", size=58, until=STARTS[59])]
    els += [snote(cue(58, "braked", -2), *PS(1300, 260), "STOP.", size=58, until=STARTS[59])]
    els += [spiece(cue(59, "gavrilo", -6), "young_m", *PS(1040, 330), ang=-3, until=STARTS[66]),
            stag(cue(59, "princip", -2), *PS(1040, 470), "GAVRILO PRINCIP, 19", size=22, until=STARTS[66])]
    els += [spiece(cue(60, "stepped", -2), "pistol_m", *PS(1120, 400), ang=-10, scale=0.7, until=STARTS[63]),
            E("flash", cue(60, "fired", 0), x=PS(1225, 440)[0], y=PS(1225, 440)[1], r=50, until=STARTS[63]),
            E("flash", cue(60, "twice", 0), x=PS(1230, 420)[0], y=PS(1230, 420)[1], r=60, until=STARTS[63])]
    els += [stag(cue(61, "sophie", -2), *PS(1420, 400), "SOPHIE", size=24, until=STARTS[63]),
            stag(cue(62, "franz", -2), *PS(1420, 460), "FRANZ FERDINAND", size=24, until=STARTS[63])]
    els += [spiece(cue(63, "hour", -4), "clock11", *PS(1460, 180), ang=4, until=STARTS[64] + 10),
            stag(cue(63, "dead", -2), *PS(1460, 320), "BOTH DEAD", size=26, until=STARTS[64] + 10)]
    els += [snote(cue(64, "live", -4), *PS(1300, 760), "\"live for\nour children.\"", size=54, ang=-3, until=STARTS[66]),
            stag(cue(65, "14", -2), *PS(1460, 200), "MARRIED 14 YEARS", size=24, until=STARTS[66])]
    els += [spiece(cue(66, "executed", -6), "bars_m", *PS(1040, 330), ang=-4, until=PLAN_END),
            stag(cue(66, "young", -2), *PS(1040, 470), "TOO YOUNG TO HANG", size=22, until=PLAN_END),
            stag(cue(67, "1918", -2), *PS(1040, 520), "DIED IN PRISON, 1918", size=22, until=PLAN_END)]

    # ============================================================ FIG. 08 — A BLANK CHEQUE
    CH_END = chend(7)
    els += card(7, [("A blank cheque.", STARTS[68] + 6)], "FIG. 08")
    go(STARTS[68], CENT, 30)
    els += [arrow(cue(68, "blamed", -4), [(16.5, 47.9), (18.8, 46.2), (20.3, 44.9)], w=7, until=STARTS[71]),
            tag(cue(68, "serbia", -2), PL["belgrade"], "SERBIA", dx=40, dy=50, until=STARTS[71]),
            note(cue(68, "crush", -4), (21.5, 46.3), "crush it.", size=58, until=STARTS[71])]
    els += [piece(cue(69, "conrad", -6), "general_m", PL["vienna"], dx=-300, dy=-40, ang=-3, until=STARTS[71]),
            tag(cue(69, "conrad", 2), PL["vienna"], "CONRAD, ARMY CHIEF", dx=-300, dy=140, until=STARTS[71]),
            note(cue(69, "again", -2), (11.5, 45.6), "war! war!\nwar!", size=50, until=STARTS[71])]
    go(STARTS[71], C(20, 50, 1.3, sx=1060, sy=580), 26)
    YL.append(("russia_e", cue(71, "russia", -2), STARTS[72] + 20))
    els += [arrow(cue(71, "russia", 2), [(30, 52), (25, 48), (21.5, 45)], w=6, until=STARTS[73])]
    els += [arrow(cue(72, "berlin", -6), [PL["vienna"], (15, 50.6), PL["berlin"]], w=6, until=STARTS[76]),
            tag(cue(72, "berlin", 2), PL["berlin"], "BERLIN?", dy=-60, until=STARTS[73])]
    YL.append(("central", cue(73, "promised", -4), STARTS[76]))
    els += [tag(cue(73, "5th", -2), PL["berlin"], "5-6 JULY", dy=-60, until=STARTS[76]),
            piece(cue(74, "blank", -6), "cheque_m", (8, 46.0), ang=-4, until=STARTS[76])]
    els += bottom(cue(74, "blank", 0), "THE BLANK CHEQUE", 86, until=STARTS[75] + 20, every=2, seed=14)
    els += [note(cue(75, "small", -4), (28, 55.2), "small & fast?", size=54, until=STARTS[76]),
            note(cue(75, "1908", -4), (28, 53.6), "Russia will back down.", size=44, until=STARTS[76])]
    els += [piece(cue(76, "three", -6), "clock_m", (24, 47.5), ang=4, until=STARTS[77]),
            tag(cue(76, "weeks", -2), (24, 47.5), "3 QUIET WEEKS", dy=110, until=STARTS[77])]
    go(STARTS[77], C(8, 58, 1.6, sx=1060, sy=600), 24)
    els += [mover(cue(77, "cruise", -6), cue(77, "norway", 30), "yacht_s", [(10.4, 54.6), (10.6, 56.8), (8.0, 58.0), (5.5, 59.4), PL["bergen"]], until=STARTS[79]),
            tag(cue(77, "kaiser", -2), PL["bergen"], "THE KAISER, ON HOLIDAY", dx=-30, dy=-90, until=STARTS[79])]
    go(STARTS[78], C(16, 53, 1.0, sx=1060, sy=580), 24)
    els += [arrow(cue(78, "french", -4), [PL["paris"], (12, 56.5), (24, 59.5), PL["petersburg"]], dur=22, dashed=True, w=5, until=STARTS[79]),
            tag(cue(78, "president", -2), PL["petersburg"], "FRENCH PRESIDENT IN RUSSIA", dy=60, dx=-100, until=STARTS[79]),
            piece(cue(78, "drafting", -4), "decl_m", PL["vienna"], dy=100, ang=-4, until=STARTS[79])]

    # ============================================================ FIG. 09 — THE ULTIMATUM
    CH_END = chend(8)
    els += card(8, [("48 hours.", STARTS[79] + 6)], "FIG. 09")
    go(STARTS[79], C(19.5, 46, 2.6, sx=1060, sy=580), 26)
    els += [arrow(cue(79, "ultimatum", -10), [PL["vienna"], (18.8, 46.4), PL["belgrade"]], w=6, until=STARTS[83]),
            piece(cue(79, "ultimatum", -2), "decl_m", PL["belgrade"], dx=280, dy=-20, ang=4, until=STARTS[83]),
            tag(cue(79, "23rd", -2), PL["belgrade"], "23 JULY, EVENING", dx=280, dy=170, until=STARTS[83])]
    els += bottom(cue(80, "48", -4), "48 HOURS", 110, until=STARTS[81] + 10)
    els += [note(cue(81, "refused", -6), (14.5, 44.5), "written to\nbe refused.", size=56, until=STARTS[83])]
    for i, (w_, t) in enumerate([("suppress", "SUPPRESS ANTI-AUSTRIAN GROUPS"), ("sack", "SACK OFFICIALS"), ("investigate", "AUSTRIAN POLICE IN SERBIA")]):
        els += [tag(cue(82, w_, -2), (24.5, 48.8 - i * 0.6), t, size=22, plain=True, until=STARTS[83])]
    els += [piece(cue(83, "deadline", -6), "clock48", PL["belgrade"], dx=-280, dy=-60, ang=-4, until=STARTS[86])]
    for i, w_ in enumerate(["accepted", "nearly", "everything"]):
        els += [note(cue(84, w_, -2), (11.0, 48.4 - i * 0.65), "yes.", size=56, until=STARTS[86])]
    els += [note(cue(85, "refused", -2), (11.0, 46.4), "no.", size=56, until=STARTS[86]),
            tag(cue(85, "investigation", -2), (15.2, 46.2), "AUSTRIAN OFFICIALS INSIDE SERBIA", size=20, plain=True, until=STARTS[86])]
    els += [piece(cue(86, "kaiser", -4), "kaiser_m", (14, 48.5), ang=-3, until=STARTS[87]),
            note(cue(86, "gone", -6), (14, 45.6), "\"every reason\nfor war is gone.\"", size=46, until=STARTS[87])]
    go(STARTS[87], C(20.46, 44.82, 5.0, sx=1060, sy=580), 24)
    els += [piece(cue(87, "packed", -4), "suitcase_m", PL["belgrade"], dx=-240, dy=60, ang=-5, until=STARTS[89]),
            tag(cue(87, "ambassador", -2), PL["belgrade"], "AUSTRIAN AMBASSADOR", dx=-240, dy=190, until=STARTS[89])]
    els += [xmark(cue(88, "broke", -2), PL["belgrade"], r=26, until=STARTS[89]),
            mover(cue(88, "train", -10), cue(88, "train", 30), "loco_s", [PL["belgrade"], (20.0, 45.3), (19.6, 46.0)], until=STARTS[89] + 10)]
    go(STARTS[89], C(19, 45.5, 2.8, sx=1060, sy=580), 20)
    YL.append(("ah", cue(89, "declared", -4), STARTS[91])); YL.append(("serbia", cue(89, "serbia", -2), STARTS[91]))
    els += [piece(cue(89, "declared", -2), "decl_m", PL["vienna"], dy=140, ang=-4, until=STARTS[91])]
    els += bottom(cue(89, "28th", -4), "28 JULY 1914", 100, until=STARTS[90] + 20, seed=15)
    for i in range(3):
        els += [E("flash", cue(90, "shelled", -4) + i * 6, ll=PL["belgrade"], dx=-20 + i * 24, dy=-10 + (i % 2) * 20, r=40 + 10 * i, until=STARTS[91])]
    els += [tag(cue(90, "danube", -2), PL["belgrade"], "BELGRADE SHELLED", dx=150, dy=-60, until=STARTS[91])]

    # ============================================================ FIG. 10 — ONE LAST WEEK
    CH_END = chend(9)
    els += card(9, [("One last week.", STARTS[91] + 6)], "FIG. 10")
    els += [note(cue(91, "ways", -4), (-8, 48.4), "still ways out...", size=54, until=STARTS[92] + 20)]
    go(STARTS[91], EUR, 26)
    els += [tag(cue(92, "grey", -2), PL["london"], "SIR EDWARD GREY", dx=-60, dy=-60, until=STARTS[94]),
            note(cue(92, "conference", -4), (-8, 46.5), "let's talk?", size=58, until=STARTS[94])]
    for i, nm in enumerate(["berlin", "vienna", "petersburg", "paris"]):
        els += [E("ink", cue(92, "powers", -4) + i * 3, path=[PL["london"], PL[nm]], w=3, dashed=True, dur=12, until=STARTS[94])]
    els += [xmark(cue(93, "down", -4), PL["berlin"], r=28, until=STARTS[94])]
    go(STARTS[94], C(19, 46, 2.4, sx=1060, sy=580), 24)
    els += [circ(cue(94, "belgrade", -2), PL["belgrade"], (60, 50), until=STARTS[96]),
            note(cue(94, "stop", -6), (22, 46.8), "take Belgrade,\nthen stop.", size=52, until=STARTS[96]),
            note(cue(95, "already", -4), (14.5, 44.5), "too late.", size=60, until=STARTS[96])]
    go(STARTS[96], C(18, 54, 1.15, sx=1060, sy=580), 26)
    els += [circ(cue(96, "saint", -2), PL["petersburg"], (40, 34), until=STARTS[98]),
            note(cue(96, "seriously", -6), (33, 56.5), "we can't\nback down.", size=52, until=STARTS[98]),
            arrow(cue(97, "paris", 0), [PL["paris"], (14, 55), PL["petersburg"]], w=6, dur=18, until=STARTS[98]),
            tag(cue(97, "russian", -2), PL["paris"], "WE STAND WITH YOU", dy=60, until=STARTS[98])]
    els += [note(cue(98, "safest", -4), (-8, 50.5), "each step: safe.", size=54, until=STARTS[100])]
    els += bottom(cue(99, "together", -4), "STRAIGHT TO WAR", 90, until=STARTS[100] + 30, every=2, seed=17)

    # ============================================================ FIG. 11 — THE DOMINOES
    CH_END = chend(10)
    els += card(10, [("The dominoes.", STARTS[100] + 6)], "FIG. 11")
    go(STARTS[100], C(16, 52.5, 1.15, sx=1060, sy=420), 24)
    DOM = ["SERBIA", "RUSSIA", "GERMANY", "FRANCE", "BELGIUM", "BRITAIN"]
    falls = [cue(100, "move", 0), cue(101, "mobilize", 0), cue(108, "declared", 2), cue(110, "declared", 2), None, None]
    for i, (t, fa) in enumerate(zip(DOM, falls)):
        x = 520 + i * 170; at = STARTS[100] + 10 + i * 4
        d = dict(fall=fa) if fa else {}
        els += [spiece(at, "domino", x, 820, ang=0, layer=1, **d),
                stag(at + 2, x, 980, t, size=22, plain=True)]
    YL.append(("russia_e", cue(101, "mobilize", -2), STARTS[104]))
    els += [tag(cue(101, "30th", -2), (33, 57), "30 JULY: FULL MOBILISATION", until=STARTS[104]),
            arrow(cue(102, "slow", -4), [(40, 58), (36, 55.8), (31, 54)], dur=24, w=5, until=STARTS[104]),
            note(cue(102, "weeks", -2), (34, 49.6), "weeks.", size=56, until=STARTS[104]),
            note(cue(103, "feared", -4), (10, 55.6), "...", size=80, until=STARTS[104])]
    els += [spiece(cue(104, "kaiser", -4), "kaiser_m", 1180, 330, ang=-3, until=STARTS[107]),
            spiece(cue(104, "tsar", -4), "tsar_m", 1760, 330, ang=3, flip=True, until=STARTS[107]),
            stag(cue(104, "cousins", -2), 1475, 560, "COUSINS", size=26, until=STARTS[107])]
    T105 = cue(105, "wired", -2)
    els += [mover(T105, T105 + 30, "tel_willy", [(1280, 300), (1470, 210), (1660, 300)], trail=False, screen=True, lift=0, until=STARTS[106]),
            mover(T105 + 36, T105 + 66, "tel_nicky", [(1660, 370), (1470, 290), (1280, 370)], trail=False, screen=True, lift=0, flip=False, until=STARTS[106])]
    els += [snote(cue(106, "neither", -2), 1475, 160, "neither did.", size=58, until=STARTS[107])]
    els += [tag(cue(107, "31st", -2), PL["berlin"], "31 JULY: STOP MOBILISING", dy=-60, until=STARTS[108])]
    els += [arrow(cue(108, "declared", -4), [PL["berlin"], (22, 53.8), (28, 55.6)], w=7, until=STARTS[111]),
            tag(cue(108, "1st", -2), (24, 54.0), "1 AUG", dy=50, until=STARTS[111])]
    YL.append(("france", cue(109, "france", -2), STARTS[112]))
    els += [arrow(cue(110, "declared", -4), [PL["berlin"], (8, 51.2), (3.5, 49.2)], w=7, until=STARTS[112]),
            tag(cue(110, "3rd", -2), (5.0, 49.6), "3 AUG", dy=-50, until=STARTS[112])]
    els += [snote(cue(111, "six", -6), 1100, 580, "6 days.", size=72, until=STARTS[112] + 4)]

    # ============================================================ FIG. 12 — THE ONLY PLAN
    CH_END = chend(11)
    els += card(11, [("The only plan.", STARTS[112] + 6)], "FIG. 12")
    go(STARTS[112], C(12, 51, 1.6, sx=1060, sy=580), 26)
    els += [arrow(cue(112, "russia", -6), [(9, 51.5), (4, 50)], w=7, dur=12, until=STARTS[114]),
            note(cue(112, "point", -2), (19, 54.5), "not this way.", size=52, until=STARTS[114]),
            piece(cue(113, "alfred", -4), "general_m", (17, 49.5), ang=-3, until=STARTS[114]),
            tag(cue(113, "schlieffen", -2), (17, 49.5), "THE SCHLIEFFEN PLAN", dy=150, until=STARTS[114])]
    els += [arrow(cue(114, "france", -2), [(10, 50), (4, 49)], w=6, until=STARTS[116]),
            arrow(cue(114, "russia", -2), [(14, 52.5), (21, 52.6)], w=6, until=STARTS[116]),
            note(cue(115, "slow", -2), (23, 55), "slow.", size=58, until=STARTS[116])]
    go(STARTS[116], WEST, 26)
    els += [arrow(cue(116, "france", -4), SCHLIEFFEN, dur=36, w=7, until=STARTS[123]),
            tag(cue(116, "six", -2), PL["paris"], "6 WEEKS", dx=-160, dy=40, until=STARTS[117]),
            mover(cue(116, "east", -2), cue(116, "train", 20), "loco_s", [(3.0, 49.0), (6.0, 49.6), (9.4, 50.0)], until=STARTS[117] + 20)]
    for i, (lo, la) in enumerate([(5.38, 49.16), (5.9, 48.68), (6.45, 48.17), (6.86, 47.64)]):
        els += [piece(cue(117, "fortresses", -4) + i * 4, "fort_m", (lo, la), dx=-30, ang=-4 + 3 * i, scale=0.55, until=STARTS[119])]
    YL.append(("belgium", cue(118, "belgium", -2), STARTS[145]))
    els += [note(cue(118, "quick", -4), (0.5, 52.0), "the quick way.", size=54, until=STARTS[119])]
    els += [piece(cue(119, "treaty", -4), "decl_m", (0.2, 51.5), ang=-5, until=STARTS[120]),
            tag(cue(119, "1839", -2), (0.2, 51.5), "NEUTRAL SINCE 1839", dy=150, until=STARTS[120])]
    els += [piece(cue(120, "kaiser", -4), "kaiser_m", (7.2, 51.9), ang=-3, until=STARTS[122]),
            piece(cue(120, "moltke", -4), "general_m", (7.6, 48.3), ang=3, until=STARTS[122]),
            tag(cue(120, "moltke", 2), (7.6, 48.3), "MOLTKE", dy=140, until=STARTS[122]),
            note(cue(120, "russia", -2), (2.6, 53.0), "just Russia?", size=50, until=STARTS[122]),
            note(cue(121, "changed", -6), (9.2, 49.0), "impossible.", size=50, until=STARTS[122])]
    T122 = cue(122, "trains", -6)
    for i in range(4):
        els += [mover(T122 + i * 8, T122 + 40 + i * 8, "loco_s", [(12.5, 52.6 - i * 0.9), (9.5, 52.0 - i * 0.9), (7.2, 51.4 - i * 0.9)], until=STARTS[123] + 10)]
    els += [piece(cue(122, "minute", -4), "clock_m", (10.5, 48.4), ang=4, until=STARTS[123])]

    # ============================================================ FIG. 13 — A SCRAP OF PAPER
    CH_END = chend(12)
    els += card(12, [("A scrap of paper.", STARTS[123] + 6)], "FIG. 13")
    go(STARTS[123], C(5.2, 50.2, 5.0, sx=1060, sy=600), 24)
    els += [circ(cue(123, "luxembourg", -2), PL["luxembourg"], (40, 34), until=STARTS[126]),
            arrow(cue(123, "luxembourg", 0), [(7.2, 49.8), (6.2, 49.65)], w=6, dur=10, until=STARTS[126]),
            piece(cue(123, "ultimatum", -4), "decl_m", PL["brussels"], dx=-300, dy=120, ang=-4, until=STARTS[126])]
    els += [note(cue(124, "through", -6), (1.6, 51.8), "\"let us through.\"", size=50, until=STARTS[126]),
            piece(cue(125, "12", -4), "clock12", PL["brussels"], dx=240, dy=-60, ang=4, until=STARTS[127]),
            tag(cue(125, "hours", -2), PL["brussels"], "12 HOURS", dx=240, dy=60, until=STARTS[127])]
    els += [note(cue(126, "no", -4), (4.35, 50.85), "NO.", dx=-40, dy=-90, size=110, ang=-6, until=STARTS[128])]
    els += bottom(cue(127, "nation", -4), "A NATION, NOT A ROAD", 76, until=STARTS[128] + 10, every=2, seed=18)
    for i, (a, b) in enumerate([((6.6, 50.9), (5.7, 50.7)), ((6.4, 50.4), (5.6, 50.2)), ((6.3, 50.0), (5.7, 49.9))]):
        els += [arrow(cue(128, "crossed", -6) + i * 3, [a, b], w=7, dur=10, until=STARTS[129])]
    els += [tag(cue(128, "4th", -2), (6.1, 50.7), "4 AUG", dx=60, dy=-50, until=STARTS[129])]
    go(STARTS[129], C(2, 51.2, 3.0, sx=1060, sy=580), 26)
    els += [circ(cue(129, "london", -2), PL["london"], (40, 34), until=STARTS[131]),
            piece(cue(130, "lamps", -6), "lamp_m", PL["london"], dx=-300, dy=20, ang=-3, until=STARTS[131]),
            note(cue(130, "out", -6), (-0.6, 49.6), "\"the lamps are\ngoing out...\"", size=48, until=STARTS[131])]
    go(STARTS[131], C(6.5, 52, 2.0, sx=1060, sy=580), 24)
    els += [mover(cue(131, "ultimatum", -6), cue(131, "war", 0), "tel_m", [PL["london"], (6.0, 53.2), PL["berlin"]], until=STARTS[133])]
    els += [piece(cue(132, "scrap", -6), "decl_m", PL["berlin"], dx=-120, dy=140, ang=5, until=STARTS[133]),
            tag(cue(132, "chancellor", -2), PL["berlin"], "GERMAN CHANCELLOR", dy=-60, until=STARTS[133]),
            note(cue(132, "paper", 0), (8.0, 50.0), "\"a scrap\nof paper.\"", size=52, until=STARTS[133])]
    els += [piece(cue(133, "11", -4), "clock11", PL["london"], dx=-180, dy=-40, ang=-4, until=STARTS[134]),
            tag(cue(133, "london", -2), PL["london"], "11 PM, LONDON TIME", dx=-180, dy=90, until=STARTS[134])]
    go(STARTS[134], WORLD, 32)
    YL.append(("britain", cue(134, "britain", -4), STARTS[137]))
    for i, (nm, t) in enumerate([("ottawa", "CANADA"), ("delhi", "INDIA"), ("sydney", "AUSTRALIA")]):
        els += [tag(cue(134, t.lower(), -2), PL[nm], t, dy=50, until=STARTS[137]),
                circ(cue(134, t.lower(), -4), PL[nm], (30, 26), until=STARTS[137])]
    els += [tag(cue(135, "japan", -2), PL["tokyo"], "JAPAN, AUG 1914", dy=-50, until=STARTS[137]),
            tag(cue(136, "ottoman", -2), PL["constantinople"], "OTTOMANS, NOV 1914", dy=60, until=STARTS[137])]

    # ============================================================ FIG. 14 — BELGIUM
    CH_END = chend(13)
    els += card(13, [("Belgium.", STARTS[137] + 6)], "FIG. 14")
    go(STARTS[137], BELG, 30)
    els += [piece(cue(137, "fought", -6), "flag_m", (3.0, 51.2), ang=-4, until=STARTS[139])]
    els += [note(cue(138, "brutal", -4), (6.4, 49.3), "brutal.", size=60, until=STARTS[140])]
    for i, ll in enumerate([(5.0, 50.5), (5.3, 50.7), (4.6, 50.3), (4.8, 50.9)]):
        els += [xmark(cue(139, "burned", -2) + i * 4, ll, r=16, w=5, until=STARTS[142])]
    els += [circ(cue(140, "dinant", -2), PL["dinant"], (34, 28), until=STARTS[142]),
            tag(cue(140, "600", -2), PL["dinant"], "DINANT: 600+ SHOT", dx=40, dy=60, until=STARTS[142])]
    els += [circ(cue(141, "leuven", -2), PL["leuven"], (34, 28), until=STARTS[142]),
            piece(cue(141, "library", -4), "books_m", PL["leuven"], dx=-220, dy=-80, ang=-4, until=STARTS[142]),
            tag(cue(141, "library", 4), PL["leuven"], "LEUVEN LIBRARY", dx=-220, dy=60, until=STARTS[142])]
    els += bottom(cue(142, "six", -4), "6,500 CIVILIANS", 92, until=STARTS[143] + 10, seed=19)
    go(STARTS[143], C(2.5, 51.5, 2.6, sx=1060, sy=580), 24)
    els += [arrow(cue(143, "fled", -4), [(4.4, 51.0), (2.5, 51.4), (0.4, 51.4)], w=6, until=STARTS[145]),
            arrow(cue(143, "netherlands", -4), [(4.6, 51.1), (5.0, 51.8), (5.2, 52.3)], w=6, until=STARTS[145]),
            tag(cue(143, "hundreds", -2), (2.5, 51.6), "REFUGEES", dy=-40, until=STARTS[145])]
    els += [note(cue(144, "propaganda", -6), (-3, 53), "propaganda.", size=58, until=STARTS[145])]

    # ============================================================ FIG. 15 — THE FRONTIERS
    CH_END = chend(14)
    els += card(14, [("Over by Christmas?", STARTS[145] + 6)], "FIG. 15")
    go(STARTS[145], C(4, 50.5, 1.7, sx=1060, sy=600), 24)
    els += [note(cue(145, "short", -4), (-6, 47), "home by\nChristmas!", size=58, until=STARTS[147])]
    for i, (nm, sol) in enumerate([("berlin", "sol_de"), ("paris", "sol_fr"), ("london", "sol_gb")]):
        els += [piece(cue(146, nm, -4), sol, PL[nm], dy=-110, ang=-3 + 3 * i, until=STARTS[147])]
    go(STARTS[147], C(5.57, 50.63, 6, sx=1060, sy=580), 24)
    els += [circ(cue(147, "liege", -2), PL["liege"], (40, 34), until=STARTS[149])]
    els += [piece(cue(148, "siege", -4), "siege_m", PL["liege"], dx=260, dy=40, ang=3, until=STARTS[149]),
            E("flash", cue(148, "smashed", -2), ll=PL["liege"], r=50, until=STARTS[149]),
            E("flash", cue(148, "smashed", 6), ll=PL["liege"], dx=20, r=70, until=STARTS[149]),
            tag(cue(148, "16th", -2), PL["liege"], "LAST FORT: 16 AUG", dy=-70, until=STARTS[149])]
    go(STARTS[149], C(5.5, 48.8, 3.6, sx=1060, sy=580), 26)
    YL.append(("alsace", cue(149, "alsace", -2), STARTS[154]))
    els += [tag(cue(149, "17", -2), (2.8, 48.0), "PLAN XVII", until=STARTS[154]),
            arrow(cue(149, "attack", -4), [(5.4, 48.3), (6.6, 48.3), (7.4, 48.4)], w=7, until=STARTS[154]),
            arrow(cue(149, "attack", 0), [(5.4, 49.0), (6.2, 49.0), (6.9, 49.0)], w=7, until=STARTS[154])]
    els += [piece(cue(150, "blue", -4), "sol_fr", (4.0, 48.4), ang=-3, until=STARTS[154]),
            piece(cue(151, "machine", -4), "mg_m", (8.4, 48.4), ang=3, flip=True, until=STARTS[154])]
    els += bottom(cue(152, "27000", -4), "27,000", 120, until=STARTS[153] + 30, seed=20)
    els += [tag(cue(152, "22nd", -2), (3.5, 49.6), "22 AUG, ONE DAY", until=STARTS[154]),
            note(cue(153, "deadliest", -4), (3.0, 47.4), "deadliest day.", size=52, until=STARTS[154])]
    go(STARTS[154], C(3.6, 50.0, 4.0, sx=1060, sy=580), 24)
    els += [circ(cue(154, "mons", -2), PL["mons"], (34, 28), until=STARTS[157]),
            piece(cue(154, "army", -4), "sol_gb", PL["mons"], dx=-220, dy=-40, ang=-3, until=STARTS[157]),
            tag(cue(154, "mons", 2), PL["mons"], "MONS, 23 AUG", dy=-60, until=STARTS[157]),
            note(cue(155, "fast", -4), (5.3, 51.1), "machine guns?", size=48, until=STARTS[157]),
            arrow(cue(156, "retreat", -6), [PL["mons"], (3.4, 49.6), (2.9, 49.0)], w=7, dur=18, until=STARTS[158])]
    go(STARTS[157], C(3.4, 49.6, 3.2, sx=1060, sy=580), 24)
    for i, (a, b) in enumerate([((4.4, 50.3), (3.4, 49.4)), ((5.0, 50.0), (4.0, 49.1)), ((3.6, 50.6), (2.8, 49.5))]):
        els += [arrow(cue(157, "pouring", -6) + i * 4, [a, b], w=7, until=STARTS[158])]
    els += [circ(cue(157, "paris", -2), PL["paris"], (40, 34), until=STARTS[158])]

    # ============================================================ FIG. 16 — THE EAST
    CH_END = chend(15)
    els += card(15, [("The East.", STARTS[158] + 6)], "FIG. 16")
    go(STARTS[158], C(21, 53, 2.6, sx=1060, sy=580), 28)
    YL.append(("eprussia", cue(160, "prussia", -2), STARTS[165]))
    els += [note(cue(159, "early", -4), (25, 51), "early!", size=72, until=STARTS[161]),
            arrow(cue(160, "two", -2), [(25.0, 55.0), (23.4, 54.6), (21.8, 54.5)], w=7, until=STARTS[162]),
            arrow(cue(160, "armies", -2), [(21.5, 51.8), (20.8, 52.7), (20.3, 53.4)], w=7, until=STARTS[162]),
            tag(cue(160, "prussia", 2), (20.5, 54.8), "EAST PRUSSIA", dy=-50, until=STARTS[162])]
    go(STARTS[161], EAST, 24)
    els += [mover(cue(161, "rushed", -4), cue(161, "east", 40), "loco_s", [(6.5, 50.0), (10, 51.2), (15, 52.6), (19, 53.6)], until=STARTS[162] + 10),
            note(cue(161, "missed", -4), (3.0, 47.5), "missed.", size=54, until=STARTS[162] + 10)]
    go(STARTS[162], C(20.5, 53.6, 4.0, sx=1060, sy=580), 24)
    els += [circ(cue(162, "tannenberg", -2), PL["tannenberg"], (110, 80), w=6, until=STARTS[165]),
            tag(cue(162, "tannenberg", 2), PL["tannenberg"], "TANNENBERG", dy=-100, until=STARTS[165])]
    els += bottom(cue(163, "90000", -4), "90,000 PRISONERS", 90, until=STARTS[164] + 20, seed=21)
    els += [tag(cue(164, "samsonov", -2), PL["tannenberg"], "GEN. SAMSONOV", dx=220, dy=60, plain=True, until=STARTS[165])]
    go(STARTS[165], C(21, 47.5, 2.4, sx=1060, sy=580), 26)
    YL.append(("ah", cue(165, "austriahungary", -2), STARTS[169]))
    els += [arrow(cue(166, "galicia", -2), [(27.0, 50.2), (25.6, 50.0), (24.3, 49.9)], w=7, until=STARTS[169]),
            circ(cue(166, "lemberg", -2), PL["lemberg"], (34, 28), until=STARTS[169]),
            tag(cue(166, "lviv", -2), PL["lemberg"], "LEMBERG (LVIV)", dy=-60, until=STARTS[169]),
            note(cue(167, "hundreds", -4), (17, 51.0), "hundreds of\nthousands lost.", size=48, until=STARTS[169])]
    YL.append(("serbia", cue(168, "serbia", -2), STARTS[169] + 20))
    els += [circ(cue(168, "cer", -2), PL["cer"], (40, 34), until=STARTS[169] + 20),
            tag(cue(168, "cer", 2), PL["cer"], "CER: FIRST ALLIED WIN", dx=-40, dy=70, until=STARTS[169] + 20),
            arrow(cue(168, "threw", -2), [(20.0, 44.4), (19.3, 45.0)], w=6, dur=10, until=STARTS[169] + 20)]
    go(STARTS[169], C(14, 51, 1.3, sx=1060, sy=580), 26)
    els += [tag(cue(169, "east", -2), PL["tannenberg"], "VICTORY", dy=-60, until=STARTS[171])]
    els += [arrow(cue(170, "two", -4), [(10.5, 51.0), (4.5, 49.8)], w=8, until=STARTS[171]),
            arrow(cue(170, "fronts", -4), [(14.5, 52.0), (21, 53)], w=8, until=STARTS[171])]
    els += bottom(cue(170, "fronts", 0), "TWO FRONTS", 104, until=STARTS[171] + 6, seed=22)

    # ============================================================ FIG. 17 — THE MARNE
    CH_END = chend(16)
    els += card(16, [("The Marne.", STARTS[171] + 6)], "FIG. 17")
    go(STARTS[171], C(2.8, 48.6, 2.6, sx=1060, sy=560), 26)
    for i, (a, b) in enumerate([((3.2, 49.9), (2.9, 49.25)), ((4.0, 49.6), (3.6, 49.1)), ((4.8, 49.4), (4.4, 49.0))]):
        els += [arrow(cue(171, "german", -4) + i * 3, [a, b], w=7, until=STARTS[173])]
    els += [arrow(cue(172, "bordeaux", -6), [PL["paris"], (1.0, 46.8), PL["bordeaux"]], w=5, dashed=True, dur=18, until=STARTS[173] + 20),
            tag(cue(172, "bordeaux", 0), PL["bordeaux"], "GOVERNMENT TO BORDEAUX", dy=-50, until=STARTS[173] + 20)]
    go(STARTS[173], MARNEV, 26)
    els += [arrow(cue(173, "swung", -4), [(2.6, 49.7), (2.85, 49.3), (3.15, 49.0), (3.35, 48.75)], w=8, dur=18, until=STARTS[176]),
            circ(cue(173, "city", -2), PL["paris"], (60, 50), until=STARTS[176])]
    els += [piece(cue(174, "aircraft", -4), "plane_m", (2.0, 49.55), ang=-4, until=STARTS[176]),
            piece(cue(175, "joffre", -4), "general_m", (1.2, 48.4), ang=-3, until=STARTS[177]),
            tag(cue(175, "joffre", 2), (1.2, 48.4), "JOFFRE", dy=130, until=STARTS[177])]
    els += [trace(cue(176, "marne", -6), MARNE, dur=24, dashed=False, w=7, until=STARTS[184]),
            tag(cue(176, "6th", -2), (3.7, 48.85), "6 SEPT", dy=50, until=STARTS[178])]
    for i, (a, b) in enumerate([((3.0, 48.7), (3.0, 49.05)), ((3.8, 48.65), (3.8, 49.0)), ((4.6, 48.5), (4.6, 48.85))]):
        els += [arrow(cue(176, "attacked", -2) + i * 3, [a, b], w=7, until=STARTS[178])]
    els += bottom(cue(177, "2", -4), "2,000,000 MEN", 92, until=STARTS[178] + 10, seed=23)
    T179 = cue(179, "taxis", -4)
    for i in range(3):
        els += [mover(T179 + i * 8, T179 + 50 + i * 8, "taxi_s", [PL["paris"], (2.55, 49.0 + i * 0.03), (2.8, 49.14 + i * 0.03)], trail=i == 0, until=STARTS[180] + 10)]
    els += [tag(cue(179, "600", -2), PL["paris"], "600 TAXIS", dx=-100, dy=60, until=STARTS[180] + 10),
            note(cue(179, "legend", -4), (1.0, 49.6), "a legend.", size=54, until=STARTS[180] + 10)]
    els += [circ(cue(180, "gap", -2), (3.5, 49.05), (70, 50), until=STARTS[182]),
            arrow(cue(180, "pushed", -4), [(3.5, 48.55), (3.5, 48.85), (3.55, 49.15)], w=8, until=STARTS[182])]
    els += [piece(cue(181, "hentsch", -4), "general_m", (5.6, 49.6), ang=3, until=STARTS[183]),
            tag(cue(181, "hentsch", 2), (5.6, 49.6), "LT. COL. HENTSCH", dy=130, until=STARTS[183])]
    go(STARTS[182], C(3.6, 49.2, 4.6, sx=1060, sy=600), 24)
    for i, (a, b) in enumerate([((2.9, 49.05), (3.0, 49.38)), ((3.6, 49.05), (3.7, 49.38)), ((4.3, 49.0), (4.3, 49.4))]):
        els += [arrow(cue(182, "fall", -4) + i * 3, [a, b], w=7, until=STARTS[186])]
    els += [tag(cue(182, "9th", -2), (3.6, 48.8), "9 SEPT", until=STARTS[184]),
            trace(cue(183, "aisne", -6), A.AISNE, dur=24, dashed=False, w=7, until=STARTS[186]),
            tag(cue(183, "aisne", 2), (3.6, 49.6), "THE AISNE: DIG", dy=-50, until=STARTS[186])]
    els += [note(cue(184, "failed", -6), (1.4, 49.9), "6 weeks? no.", size=56, until=STARTS[186]),
            tag(cue(185, "moltke", -2), (6.4, 50.4), "MOLTKE REPLACED", plain=True, until=STARTS[186])]

    # ============================================================ FIG. 18 — THE RACE TO THE SEA
    CH_END = chend(17)
    els += card(17, [("The race to the sea.", STARTS[186] + 6)], "FIG. 18")
    go(STARTS[186], C(3.4, 50.0, 3.6, sx=1100, sy=560), 26)
    els += [trace(cue(186, "trenches", -6), WFL[8:], dur=20, dashed=False, w=7, until=STARTS[195]),
            note(cue(186, "headon", -4), (6.8, 50.8), "no way through.", size=50, until=STARTS[187])]
    els += [arrow(cue(187, "northern", -6), [(3.6, 49.6), (3.0, 50.1), (3.2, 50.6)], w=6, until=STARTS[189]),
            arrow(cue(187, "around", -2), [(2.2, 49.6), (2.4, 50.2), (2.6, 50.7)], w=6, until=STARTS[189])]
    els += [trace(cue(188, "first", -6), WFL[5:9][::-1], dur=16, dashed=False, w=7, until=STARTS[195])]
    els += [trace(cue(189, "north", -6), WFL[:6][::-1], dur=26, dashed=False, w=7, until=STARTS[195]),
            arrow(cue(189, "sea", -4), [(1.6, 50.4), (1.9, 50.8), (2.2, 51.2)], w=5, until=STARTS[190])]
    go(STARTS[190], C(2.8, 50.9, 7.5, sx=1060, sy=560), 24)
    els += [circ(cue(190, "nieuwpoort", -2), PL["nieuwpoort"], (40, 34), until=STARTS[195]),
            E("band", cue(190, "flooded", -4), lon0=2.78, lat0=50.95, lon1=2.98, lat1=51.13, dur=24, until=STARTS[195]),
            tag(cue(190, "flooded", 2), (2.9, 51.0), "FLOODED", dx=-190, dy=-40, until=STARTS[195])]
    els += [circ(cue(191, "ypres", -2), PL["ypres"], (60, 50), w=6, until=STARTS[195]),
            tag(cue(191, "ypres", 2), PL["ypres"], "YPRES, OCT-NOV", dy=80, until=STARTS[195]),
            note(cue(192, "students", -4), (4.0, 50.5), "students.", size=54, until=STARTS[194]),
            piece(cue(192, "volunteers", -4), "sol_de", (3.9, 50.95), ang=3, flip=True, until=STARTS[194]),
            tag(cue(193, "used", -2), (1.2, 50.0), "BRITISH REGULARS: NEARLY GONE", plain=True, size=22, until=STARTS[195])]
    go(STARTS[194], C(4.5, 49.6, 3.2, sx=1060, sy=580), 26)
    els += [tag(cue(194, "coast", -2), PL["nieuwpoort"], "THE COAST", dx=-80, dy=-50, until=STARTS[195])]

    # ============================================================ FIG. 19 — A WORLD WAR
    CH_END = chend(18)
    els += card(18, [("A world war.", STARTS[195] + 6)], "FIG. 19")
    go(STARTS[195], WORLD, 34)
    YL.append(("colonies", cue(195, "beyond", -2), STARTS[200]))
    YL.append(("gng", cue(197, "guinea", -2), STARTS[200]))
    els += [circ(cue(196, "togoland", -2), PL["lome"], (30, 26), until=STARTS[201]),
            tag(cue(196, "togoland", 2), PL["lome"], "TOGOLAND", dy=50, until=STARTS[201]),
            tag(cue(197, "samoa", -2), PL["apia"], "GERMAN SAMOA", dy=50, until=STARTS[201]),
            tag(cue(197, "guinea", 0), PL["rabaul"], "GERMAN NEW GUINEA", dx=-170, dy=-60, until=STARTS[201]),
            arrow(cue(197, "australia", -2), [(151, -30), (152, -14), (152, -6)], w=4, until=STARTS[201]),
            arrow(cue(197, "zealand", -2), [(174.8, -41), (-176, -26), (-172.5, -15.5)], w=4, until=STARTS[201]),
            circ(cue(198, "tsingtao", -2), PL["tsingtao"], (30, 26), until=STARTS[201]),
            tag(cue(198, "tsingtao", 2), PL["tsingtao"], "TSINGTAO", dx=-40, dy=-50, until=STARTS[201]),
            arrow(cue(198, "japan", -2), [PL["tokyo"], (130, 36), (121.5, 36.2)], w=4, until=STARTS[201]),
            tag(cue(199, "east", -2), PL["dar"], "EAST AFRICA", dy=50, until=STARTS[201])]
    els += [xmark(cue(200, "straits", -2), PL["constantinople"], r=24, until=STARTS[202]),
            tag(cue(200, "constantinople", 0), PL["constantinople"], "STRAITS CLOSED", dy=-50, until=STARTS[202]),
            E("ink", cue(200, "cutting", -4), path=[(40, 43), (30, 41.5), (20, 37)], w=4, dashed=True, dur=12, until=STARTS[202])]
    TGT = (2.5, 49.5)
    for i, (nm, t) in enumerate([("delhi", "india"), ("ottawa", "canada"), ("sydney", "australia"), ("algiers", "algeria"), ("dakar", "senegal")]):
        via = {"delhi": [(60, 20), (32, 32), (10, 40)], "ottawa": [(-50, 50)], "sydney": [(110, -10), (60, 10), (32, 32), (10, 40)],
               "algiers": [], "dakar": [(-15, 30)]}[nm]
        els += [arrow(cue(201, t, -4), [PL[nm]] + via + [TGT], w=5, dur=18, until=STARTS[203])]
    els += bottom(cue(202, "world", -4), "A WORLD WAR", 104, until=STARTS[203] + 6, seed=24)

    # ============================================================ FIG. 20 — THE LINE
    CH_END = chend(19)
    els += card(19, [("The line.", STARTS[203] + 6)], "FIG. 20")
    go(STARTS[203], C(4.6, 49.5, 3.0, sx=1060, sy=560), 34)
    els += [trace(cue(203, "continuous", -6), WFL, dur=50, dashed=False, w=8, until=STARTS[212] + 10),
            tag(cue(203, "north", -2), PL["nieuwpoort"], "NORTH SEA", dx=-60, dy=-50, until=STARTS[205]),
            tag(cue(203, "swiss", -2), (7.15, 47.48), "SWISS BORDER", dx=120, dy=40, until=STARTS[205])]
    els += bottom(cue(203, "700", -4), "700 KM", 120, until=STARTS[204] + 20, seed=25)
    els += [note(cue(204, "hear", -6), (0.6, 47.6), "close enough\nto hear.", size=52, until=STARTS[205])]
    IN0 = STARTS[205]; IN1 = STARTS[211]
    els += [E("sheet", IN0 - 2, x=1150, y=570, w=1220, h=740, seed=91, ang=0.6, until=IN1)]
    def zig(y, x0=600, x1=1700, a=22, n=10):
        return [(x0 + (x1 - x0) * k / (2 * n), y + (a if k % 2 else -a)) for k in range(2 * n + 1)]
    els += [E("ink", cue(205, "zigzagged", -4), pts=zig(470), w=7, dur=20, until=IN1),
            stag(cue(205, "zigzagged", 2), 1600, 420, "FRONT LINE", size=20, plain=True, until=IN1),
            E("ink", cue(205, "zigzagged", 6), pts=zig(290, a=18), w=6, dur=20, until=IN1),
            stag(cue(205, "zigzagged", 10), 1600, 240, "ENEMY LINE", size=20, plain=True, until=IN1)]
    els += [E("ink", cue(206, "support", -4), pts=zig(620, a=14, n=8), w=5, dur=16, until=IN1),
            stag(cue(206, "support", 2), 1600, 660, "SUPPORT", size=20, plain=True, until=IN1),
            E("ink", cue(206, "dugouts", -4), pts=zig(770, a=10, n=7), w=4, dur=16, until=IN1)]
    for i, x in enumerate([780, 1150, 1500]):
        els += [E("ink", cue(206, "communication", -4) + i * 3, pts=[(x, 480), (x + 30, 560), (x - 20, 650), (x + 20, 770)], w=4, dur=12, until=IN1)]
    els += [spiece(cue(207, "wire", -4), "wire_m", 900, 380, ang=-2, until=IN1),
            spiece(cue(207, "wire", 2), "wire_m", 1380, 375, ang=2, until=IN1),
            stag(cue(207, "man", -2), 1150, 330, "NO MAN'S LAND", size=24, until=IN1)]
    els += [spiece(cue(208, "christmas", -4), "tree_m", 1150, 560, ang=-3, until=IN1),
            snote(cue(208, "stopped", -4), 700, 850, "24 Dec: silence.", size=48, until=IN1),
            snote(cue(209, "cigarettes", -4), 1250, 850, "cigarettes.", size=48, until=IN1)]
    els += [snote(cue(210, "again", -4), 760, 200, "never again like that.", size=46, until=IN1)]
    els += bottom(cue(211, "trenches", -4), "A WAR OF TRENCHES", 86, until=STARTS[212] + 10, every=2, seed=26)
    els += [note(cue(212, "hardly", -4), (0.4, 50.8), "3 years.\nbarely moved.", size=52, until=STARTS[213])]

    # ============================================================ FIG. 21 — WHAT IT STARTED
    CH_END = chend(20)
    els += card(20, [("What it started.", STARTS[213] + 6)], "FIG. 21")
    els += bottom(cue(213, "1918", -6), "1914 - 1918", 110, until=STARTS[214] + 10, seed=27)
    go(STARTS[214], WORLD, 30)
    els += [arrow(cue(214, "united", -4), [PL["washington"], (-40, 45), TGT], w=6, dur=18, until=STARTS[216]),
            tag(cue(214, "1917", -2), PL["washington"], "USA 1917", dy=50, until=STARTS[216]),
            tag(cue(214, "30", -2), (-30, 15), "30+ COUNTRIES", until=STARTS[216])]
    els += bottom(cue(215, "nine", -4), "9,000,000", 110, until=STARTS[216] + 10, seed=28)
    go(STARTS[216], C(20, 48, 0.9, sx=1000, sy=560), 30)
    YL.append(("empires4", cue(216, "four", -2), STARTS[217] + 30))
    for i, (w_, ll, t) in enumerate([("germany", (11, 52), "GERMAN"), ("austriahungary", (18, 47.5), "AUSTRO-HUNGARIAN"),
                                     ("russia", (40, 57), "RUSSIAN"), ("ottoman", (36, 38.5), "OTTOMAN")]):
        els += [xmark(cue(216, w_, 0), ll, r=30, w=8, until=STARTS[217] + 30), tag(cue(216, w_, 2), ll, t, dy=50, until=STARTS[217] + 30)]
    for i, (w_, ll, t) in enumerate([("poland", (19.5, 52.3), "POLAND"), ("czechoslovakia", (16.5, 49.6), "CZECHOSLOVAKIA"),
                                     ("yugoslavia", (18.5, 44.4), "YUGOSLAVIA"), ("finland", (26, 62.3), "FINLAND"), ("baltic", (24.5, 57.5), "BALTIC STATES")]):
        els += [tag(cue(217, w_, -2), ll, t, size=22, plain=True, until=STARTS[219])]
    els += [note(cue(218, "still", -4), (35, 33), "still on the map.", size=54, until=STARTS[219])]
    go(STARTS[219], EUR, 26)
    els += [note(cue(219, "blame", -4), (-8, 46), "who's to blame?", size=58, until=STARTS[223])]
    els += [note(cue(220, "wanted", -4), (-8, 44.2), "nobody wanted this war...", size=44, until=STARTS[223]),
            note(cue(221, "risk", -4), (-8, 42.6), "...several risked a small one.", size=44, until=STARTS[223])]
    els += [mover(cue(222, "trains", -6), cue(222, "stop", 10), "loco_s", [PL["berlin"], (9, 51.2), (6.3, 50.6)], until=STARTS[223]),
            mover(cue(222, "trains", 0), cue(222, "stop", 16), "loco_s", [PL["petersburg"], (28, 55.5), (24, 52.8)], until=STARTS[223]),
            mover(cue(222, "trains", 6), cue(222, "stop", 20), "loco_s", [PL["paris"], (4.4, 48.8), (6.0, 48.7)], until=STARTS[223])]
    go(STARTS[223], C(18.41, 43.86, 9, sx=960, sy=520), 34)
    els += [piece(cue(223, "museum", -4), "museum_m", SA, dx=-20, dy=-190, ang=-2, until=DUR + 1),
            circ(cue(223, "corner", -2), SA, (40, 34), until=DUR + 1),
            tag(cue(223, "latin", -2), SA, "THE LATIN BRIDGE CORNER", dy=70, until=DUR + 1)]
    els += bottom(cue(224, "wrong", -8), "ONE WRONG TURN.", 96, until=DUR + 1, y=930, every=2, seed=29)
    END0 = STARTS[223]

    for e in els:   # nothing flashes: every element stays at least 1.5 s
        if e["kind"] not in ("title", "flash") and e.get("layer", 1) != 2: e["until"] = max(e["until"], e["at"] + 45)
    for e in els:   # calm ending
        if e["until"] > END0 and e["at"] < END0 - 10: e["until"] = END0

    if MISSES: print("cue misses:", MISSES)
    els = [e for e in els if e["until"] > e["at"]]
    for i, e in enumerate(els): e["id"] = ("m", i)
    els.sort(key=lambda e: e.get("layer", 1))
    for e in els:
        k, at = e["kind"], e["at"]
        if k in ("piece", "clip") and e.get("slap", True): sfx("slap", at, 0.45)
        elif k in ("sheet", "fig"): sfx("slap", at, 0.35)
        elif k == "title": sfx("type", at, 0.45)
        elif k == "note": sfx("marker", at, 0.55)
        elif k == "ink": sfx("marker", at, 0.45)
        elif k == "band": sfx("scribble", at, 0.4)
        elif k == "mover": sfx("slide", at, 0.5)
        elif k == "flash": sfx("slap", at, 0.6)
        elif k == "ransom":
            for i, ch in enumerate(e["text"]):
                if ch not in " .,": sfx("slap", at + i * e.get("every", 3), 0.38)
        if "fall" in e: sfx("slap", e["fall"] + 6, 0.5)
    for name, t0, t1 in YL: sfx("scribble", t0, 0.4)
    for (f0, a, _), (f1, b, lin) in zip(KEYS, KEYS[1:]):
        if a != b and not lin and f1 - f0 <= 40: sfx("slide", f0, 0.3)
    return els
