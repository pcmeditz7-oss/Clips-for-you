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
