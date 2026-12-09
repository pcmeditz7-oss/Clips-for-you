"""The Treaty of Tordesillas - map story. One engraved paper map of the whole world that wraps at 180 degrees,
a keyframed camera, collage pieces pinned to places, the line drawn in ink."""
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
MIPS = YEL_L = None
PAPER = SPECKS = None
P = base.P
PL = A.PL
TL, POPE, ANTI, ZAR = -46.5, -36.0, 133.5, 144.5     # Tordesillas line, Pope's line (approx.), antimeridian, Zaragoza line
CH = [0, 9, 20, 31, 42, 51, 72, 79, 92, 100, 113, 135, 143, 162]
PADM = 1800                                          # horizontal wrap padding of every mip, in mip px


def chend(i): return STARTS[CH[i + 1]] if i + 1 < len(CH) else DUR + 1


def wrapd(d): return (d + MW / 2) % MW - MW / 2


# ------------------------------------------------------------------ camera
def C(lon, lat, z, sx=1160, sy=600):
    """Camera that puts lon/lat at screen (sx, sy) at zoom z."""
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
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z)


def SX(x, y, c, dx=0, dy=0):
    """Screen position of a map px, using the copy of the world nearest the camera."""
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
    """Screen points of a lon/lat path: unwrapped point to point, then shifted to the copy nearest the camera."""
    xy = unwrap(path)
    best = min(range(-2, 3), key=lambda k: np.abs(xy[:, 0] + k * MW - c[0]).min())
    xy[:, 0] += best * MW
    return [((x - c[0]) * c[2] + W / 2, (y - c[1]) * c[2] + H / 2) for x, y in xy]


def prep_path(path):
    sp = spline(unwrap(path), 30).astype(np.float64)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sp, axis=0).T))])
    return sp, L


def path_at(sp, L, p):
    s = p * L[-1]; i = int(np.clip(np.searchsorted(L, s), 1, len(sp) - 1))
    k = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
    return sp[i - 1] + (sp[i] - sp[i - 1]) * k, sp[i] - sp[i - 1]


def follow(f0, f1, path, z, sx=1060, sy=600, step=8):
    """Camera keys that keep a mover (same path and timing) at screen (sx, sy)."""
    sp, L = prep_path(path)
    for f in list(range(int(f0), int(f1), step)) + [int(f1)]:
        (x, y), _ = path_at(sp, L, ease((f - f0) / (f1 - f0)))
        key(f, (x - (sx - W / 2) / z, y - (sy - H / 2) / z, z), lin=True)


# ------------------------------------------------------------------ map + paint
def draw_map(cv, c, f):
    cx, cy, z = c
    L = int(min(3, max(0, math.floor(math.log2(1 / z) + 0.15))))
    sL = 0.5 ** L; Az = z / sL
    cxL = (cx % MW) * sL + PADM
    Mx = np.float32([[Az, 0, W / 2 - cxL * Az], [0, Az, H / 2 - cy * z]])
    g = cv2.warpAffine(MIPS[L], Mx, (W, H), flags=cv2.INTER_LINEAR, borderValue=255).astype(np.float32) / 255
    cv[:] = BOARD[None, None] * g[..., None] + INK[None, None] * (1 - g[..., None])
    for name, t0, t1 in YL:
        if t0 <= f < t1: paint(cv, c, name, f - t0)


def paint(cv, c, name, t, sweep=18):
    """A yellow layer, multiplied at 90%, sweeping south to north over `sweep` frames."""
    a2, s2, (x0, y0) = YEL_L[name]
    h2, w2 = a2.shape; cx, cy, z = c
    mid = x0 + w2
    x0s = x0 + wrapd(mid - cx) - (mid - cx)
    sx0, sy0 = (x0s - cx) * z + W / 2, (y0 - cy) * z + H / 2
    sx1, sy1 = sx0 + 2 * w2 * z, sy0 + 2 * h2 * z
    bx0, by0, bx1, by1 = int(max(0, sx0)), int(max(0, sy0)), int(min(W, sx1 + 1)), int(min(H, sy1 + 1))
    if bx1 <= bx0 or by1 <= by0: return
    Mx = np.float32([[2 * z, 0, sx0 - bx0], [0, 2 * z, sy0 - by0]])
    a = cv2.warpAffine(a2, Mx, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderValue=0)
    if a.max() <= 0: return
    sh = cv2.warpAffine(s2, Mx, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderValue=1)
    p = min(1, (t + 1) / sweep)
    if p < 1:
        thr = sy1 - (sy1 - sy0) * p
        ys = np.arange(by0, by1, dtype=np.float32)
        a = a * np.clip((ys[:, None] - thr) / (40 * z) + 0.5, 0, 1)
    a = (a * 0.9)[..., None]
    reg = cv[by0:by1, bx0:bx1]
    reg[:] = reg * (1 - a) + reg * (YEL[None, None] / 255 * sh[..., None]) * a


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
        if x < -500 or x > W + 500 or y < -500 or y > H + 500: return
        if k == "piece":
            img = P[el["name"]]["img"]
            if el.get("flip"): img = img[:, ::-1]
        elif k == "sheet": img = base.plain_sheet(el["w"], el["h"], el.get("seed", 3), el.get("color", "beige"))
        elif k == "clip": img = base.clipping(el["head"], el["dek"], el["body"], el.get("w", 400), el.get("seed", 4))
        else: img = plain_tag(el["text"], el.get("size", 24)) if el.get("plain") else base.fig_tag(el["text"], el.get("size", 24))
        sc = (slap(t) if el.get("slap", True) else 1.0) * el.get("scale", 1.0)
        ang = el.get("ang", ((sum(map(ord, el.get("text", "x"))) % 7) - 3) * 0.5 if k == "fig" else 0)
        place(cv, img, x + bx, y + by, ang + br, sc)
    elif k == "mover":
        p = ease(min(1, (f - at) / max(1, el["end"] - at)))
        if el.get("trail"):
            pts = Spath(el["path"], c)
            ink(cv, [spline(pts, 30)], p, f, weight=4, key=key_, dashed=True)
        (mx, my), d = path_at(el["sp"], el["L"], p)
        x, y = SX(mx, my, c)
        if x < -400 or x > W + 400 or y < -400 or y > H + 400: return
        img = P[el["name"]]["img"]
        if el.get("flip", True) and d[0] < -1e-6: img = img[:, ::-1]
        bob = math.sin(t / 3) * 4 if p < 1 else 0
        place(cv, img, x + bx, y + by - el.get("lift", 30), el.get("ang", 0) + bob, slap(t))
    elif k == "meridian":
        frac = min(1.0, (t + 1) / el.get("dur", 40))
        x, yt = S(el["lon"], el.get("lat0", 75), c); _, yb = S(el["lon"], el.get("lat1", -62), c)
        if el.get("ghost"):
            r = rng(key_, f // 4); x += r.uniform(-7, 7)
        if x < -20 or x > W + 20: return
        ye = yt + (yb - yt) * frac
        ya, yz = max(yt, -60.0), min(ye, H + 60.0)
        if el.get("dashed"): ya = yt + math.ceil((ya - yt) / 46) * 46
        if yz - ya < 2: return
        ink(cv, [np.array([(x, ya), (x, yz)])], 1.0, f, weight=el.get("w", 6), key=key_, dashed=el.get("dashed", False))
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
        elif "circle" in el:
            x, y = S(*el["circle"], c, el.get("dx", 0), el.get("dy", 0)); rx, ry = el["r"]
            st = [ellipse_pts(x, y, rx, ry, seed=el.get("seed", 1))]
        elif "cross" in el:
            x, y = S(*el["cross"], c, el.get("dx", 0), el.get("dy", 0)); r = el.get("r", 22)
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


# ---- shorthand
def tag(at, ll, text, dx=0, dy=0, size=26, **k): return E("fig", at, ll=ll, dx=dx, dy=dy, text=text, size=size, **k)
def stag(at, x, y, text, size=26, **k): return E("fig", at, x=x, y=y, text=text, size=size, **k)
def note(at, ll, text, dx=0, dy=0, size=64, ang=-4, **k): return E("note", at, ll=ll, dx=dx, dy=dy, text=text, size=size, ang=ang, **k)
def circ(at, ll, r, dx=0, dy=0, **k): return E("ink", at, circle=ll, r=r, dx=dx, dy=dy, w=k.pop("w", 5), dur=k.pop("dur", 10), seed=k.pop("seed", at % 17), **k)
def xmark(at, ll, r=22, dx=0, dy=0, **k): return E("ink", at, cross=ll, r=r, dx=dx, dy=dy, w=k.pop("w", 7), dur=6, **k)
def arrow(at, path, dur=14, **k): return E("ink", at, path=path, arrow=True, w=k.pop("w", 5), dur=dur, **k)
def trace(at, path, dur=30, dashed=True, **k): return E("ink", at, path=path, w=k.pop("w", 4), dur=dur, dashed=dashed, **k)
def piece(at, name, ll, dx=0, dy=0, ang=0, **k): return E("piece", at, name=name, ll=ll, dx=dx, dy=dy, ang=ang, **k)
def spiece(at, name, x, y, ang=0, **k): return E("piece", at, name=name, x=x, y=y, ang=ang, **k)
def meridian(at, lon, dur=40, **k): return E("meridian", at, lon=lon, dur=dur, layer=0, **k)


def mover(at, end, name, path, trail=True, **k):
    sp, L = prep_path(path)
    return E("mover", at, end=int(end), name=name, path=path, sp=sp, L=L, trail=trail, **k)


def bottom(at, text, size=110, until=None, every=3, y=950, seed=4):
    w = int(len(text) * size * 0.6 + 150); h = int(size * 1.75)
    u = until if until is not None else CH_END
    return [E("sheet", at - 4, x=1000, y=y, w=w, h=h, seed=seed + 50, ang=0.8, until=u),
            E("ransom", at, x=1000, y=y, text=text, size=size, seed=seed, every=every, until=u)]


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


def build():
    global MIPS, YEL_L, CH_END, YL
    pieces = [("king_m", fg.king("smug"), 0.3, {}), ("king_sad_m", fg.king("sad"), 0.3, {}),
              ("crown_m", fg.crown(), 0.45, {}), ("pope_m", fg.pope(), 0.34, {}),
              ("bull_m", fg.bull(), 0.42, dict(ht=False, tint=CREAM)), ("treaty_m", fg.declaration(), 0.3, dict(ht=False, tint=CREAM)),
              ("quill_m", fg.quill(), 0.42, {}), ("caravel_m", fg.caravel(), 0.42, {}), ("caravel_s", fg.caravel(), 0.27, {}),
              ("astro_m", fg.astrolabe(), 0.5, {}), ("clock_m", fg.clock(), 0.5, {}), ("clove_m", fg.clove(), 0.55, {}),
              ("sack_m", fg.money_bag(False), 0.5, {}), ("fort_m", fg.fort(), 0.42, {}), ("log_m", fg.log(), 0.5, {}),
              ("cross_m", fg.wood_cross(), 0.45, {}), ("pan_m", fg.gold_pan(), 0.45, {}), ("ducat_m", fg.ducat(), 0.55, {}),
              ("ingots_m", fg.ingots(), 0.4, {}), ("vase_m", fg.vase(), 0.34, {}), ("flag_m", fg.flag(), 0.42, {})]
    for i, (name, pic, sc, kw) in enumerate(pieces):
        P[name] = base.piece_from(pic, sc, seed=20 + i, **kw)
    mips, YEL_L = atlas.load()
    MIPS = [np.ascontiguousarray(np.hstack([m[:, -PADM:], m, m[:, :PADM]])) for m in mips]
    KEYS.clear(); SFX.clear()
    els = []
    WORLD = C(-30, 6, 0.26, sx=1010, sy=560)

    # ============================================================ FIG. 01 — THE LINE
    CH_END = chend(0)
    key(0, C(-4.5, 40, 1.0))
    els += card(0, [("Two kings.", 6), ("One line.", cue(1, "one", -4))], "FIG. 01")
    half = cue(0, "half", -10)
    go(half, WORLD, 36)
    YL.append(("iberia", cue(0, "tordesillas", -2), STARTS[9]))
    els += [E("ransom", cue(0, "1494", -4), x=1160, y=900, text="1494", size=130, seed=5, every=4, until=half),
            circ(cue(0, "tordesillas", 6), PL["tordesillas"], (34, 26), until=half),
            tag(cue(0, "tordesillas", 10), PL["tordesillas"], "TORDESILLAS", dy=-58, until=half)]
    els += [meridian(cue(1, "line", -4), TL, 45, w=6, until=STARTS[9])]
    els += [arrow(cue(2, "west", -4), [(-50, 22), (-78, 22)], w=6, until=STARTS[5]),
            tag(cue(2, "spain", -2), (-68, 14), "SPAIN", size=30, until=STARTS[5]),
            arrow(cue(3, "east", -4), [(-43, 22), (-20, 22)], w=6, until=STARTS[5]),
            tag(cue(3, "portugal", -2), (-28, 14), "PORTUGAL", size=30, until=STARTS[5])]
    els += [circ(cue(4, "millions", -2), (-78, 5), (250, 420), w=6, until=STARTS[6]),
            circ(cue(4, "millions", 6), (18, 3), (150, 200), w=6, until=STARTS[6]),
            note(cue(4, "lived", -2), (-20, -38), "nobody asked us.", size=60, until=STARTS[6])]
    go(STARTS[5], C(-25, 32, 0.36, sx=1010, sy=560), 30)
    els += [tag(cue(5, "england", -2), PL["london"], "ENGLAND?", dx=-70, dy=-40, until=STARTS[7]),
            tag(cue(5, "france", -2), PL["paris"], "FRANCE?", dx=80, dy=30, until=STARTS[7])]
    go(STARTS[6], C(-40, 18, 0.45), 24)
    els += [meridian(cue(6, "find", -4), -43.5, 16, w=3, dashed=True, ghost=True, until=STARTS[7]),
            meridian(cue(6, "find", 0), -49.5, 16, w=3, dashed=True, ghost=True, until=STARTS[7]),
            note(cue(6, "actually", -2), (-46.5, 30), "here? ...here?", dx=30, size=58, until=STARTS[7])]
    go(STARTS[7], C(-52, -10, 0.5), 24)
    els += [tag(cue(7, "500", -2), (-46.5, 4), "500 YEARS LATER", dx=10, until=STARTS[8])]
    els += bottom(cue(7, "200", -4), "200,000,000", 100, until=STARTS[8] + 6)
    go(STARTS[8], WORLD, 24)
    els += bottom(cue(8, "this", -4), "THE LINE NOBODY COULD FIND", 62, until=STARTS[9] + 50, every=2, y=920, seed=8)

    # ============================================================ FIG. 02 — A HEAD START
    CH_END = chend(1)
    els += card(1, [("Portugal:", STARTS[9] + 6), ("small, by the sea.", cue(9, "small", -2))], "FIG. 02")
    go(STARTS[9] + 30, C(-8, 39.5, 1.2), 30)
    els += [tag(cue(9, "portugal", -2), PL["lisbon"], "PORTUGAL", dx=120, dy=-70, until=STARTS[11]),
            arrow(cue(9, "ocean", -4), [(-9.6, 39.8), (-15.5, 39.8)], w=6, until=STARTS[11]),
            piece(cue(10, "sea", -4), "caravel_m", PL["lisbon"], dx=-260, dy=110, ang=-3, until=STARTS[11])]
    go(STARTS[11], C(-6, 20, 0.55), 26)
    AFR = [(-9.5, 38.5), (-10.5, 32), (-14, 27.5), (-17.5, 21), (-18, 15), (-16, 11), (-13.5, 8), (-9, 4.6), (-3, 4.2), (3, 5.6), (8, 4.0), (9.5, 0.5)]
    els += [mover(cue(11, "decade", 0), cue(12, "looking", 0), "caravel_s", AFR, until=STARTS[14])]
    go(cue(12, "gold", -4), C(18, 0, 0.38, sx=1060), 30)
    els += [piece(cue(12, "gold", -2) + i * 4, "ducat_m", (-1, 8), dx=-40 + i * 50, dy=-110 + (i % 2) * 24, ang=-8 + 9 * i, until=STARTS[14]) for i in range(3)]
    els += [arrow(cue(12, "road", -4), [(9, 0), (10, -18), (16, -38), (32, -38), (48, -22), (62, -4), (72, 10)], dur=26, dashed=True, until=STARTS[14]),
            tag(cue(12, "spices", -2), (60, 18), "SPICES OF ASIA", until=STARTS[14]),
            tag(cue(13, "enslaved", -4), (-14, 10.5), "ENSLAVED PEOPLE", dx=-150, plain=True, until=STARTS[14])]
    go(STARTS[14], C(-5, 39.5, 0.9), 30)
    els += [piece(cue(14, "castile", -2), "crown_m", (-3.5, 40.5), dx=40, dy=-170, ang=6, until=STARTS[16]),
            tag(cue(14, "largest", -2), (-3.5, 40.5), "CASTILE", dx=40, dy=-50, until=STARTS[16]),
            xmark(cue(15, "war", -2), (-7.3, 39.6), r=26, until=STARTS[16]),
            piece(cue(15, "peace", -4), "treaty_m", (-13.5, 37.5), ang=-6, until=STARTS[16]),
            circ(cue(15, "alcacovas", -4), PL["alcacovas"], (26, 20), until=STARTS[16]),
            tag(cue(15, "alcacovas", 0), (-13.5, 37.5), "ALCÁÇOVAS 1479", dy=160, until=STARTS[16])]
    go(STARTS[16], C(-12, 31, 0.6), 24)
    els += [circ(cue(16, "canary", -4), PL["canaries"], (110, 50), until=STARTS[18]),
            tag(cue(16, "canary", 2), PL["canaries"], "CASTILE", dy=-70, until=STARTS[18])]
    go(STARTS[17], C(-20, 20, 0.45), 26)
    els += [trace(cue(17, "right", -4), [(-45, 27.2), (-30, 27.2), (-19, 27.2)], dur=20, w=4, until=STARTS[18]),
            arrow(cue(17, "south", -4), [(-26, 25), (-26, 2)], w=6, until=STARTS[18]),
            tag(cue(17, "south", 2), (-26, 10), "PORTUGAL", dx=-110, until=STARTS[18])]
    go(STARTS[18], C(2, -10, 0.38, sx=1080), 26)
    DIAS = [(-9.5, 38.5), (-14, 28), (-19, 16), (-16, 5), (-4, -10), (6, -24), (14, -36), (21, -36), (26, -34)]
    els += [mover(cue(18, "1488", -2), cue(18, "turned", -6), "caravel_s", DIAS, until=STARTS[20]),
            tag(cue(18, "bartolomeu", -2), PL["goodhope"], "DIAS 1488", dx=-40, dy=70, until=STARTS[20]),
            arrow(cue(18, "home", -4), [(27, -31), (18, -28), (12, -20)], w=4, dur=10, until=STARTS[20])]
    go(STARTS[19], C(45, -8, 0.35), 28)
    els += [arrow(cue(19, "india", -6), [(26, -36), (38, -30), (45, -16), (55, -2), (63, 7)], dur=24, dashed=True, until=STARTS[20]),
            note(cue(19, "nearly", -2), (60, -14), "almost.", size=70, until=STARTS[20])]

    # ============================================================ FIG. 03 — THE VISITOR
    CH_END = chend(2)
    els += card(2, [("Lisbon,", STARTS[20] + 6), ("March 1493.", cue(20, "march", -2))], "FIG. 03")
    go(STARTS[20], C(-42, 30, 0.42, sx=1080), 26)
    COL = [(-72, 20.5), (-62, 28), (-46, 34), (-28, 38.4), (-16, 39.2), (-10.5, 38.6)]
    m_end = cue(20, "lisbon", -2)
    els += [mover(STARTS[20] + 8, m_end, "caravel_s", COL, until=STARTS[21]),
            tag(cue(20, "lisbon", 0), PL["lisbon"], "LISBON, MARCH 1493", dx=-40, dy=70, until=STARTS[22])]
    go(STARTS[21], C(-1, 41, 0.7), 26)
    els += [tag(cue(21, "genoa", -2), PL["genoa"], "GENOA", dy=-50, until=STARTS[23]),
            arrow(cue(21, "spanish", -4), [(8.6, 44.2), (4, 41.2), (-3.2, 40.6)], dashed=True, until=STARTS[23]),
            piece(STARTS[21], "caravel_m", PL["lisbon"], dx=-230, dy=30, ang=-3, slap=False, until=STARTS[23]),
            tag(cue(22, "christopher", -2), PL["lisbon"], "C. COLUMBUS", dx=-230, dy=150, until=STARTS[23])]
    go(STARTS[23], C(-72, 20, 0.6), 26)
    els += [circ(cue(23, "islands", -6), (-73, 19.5), (220, 90), until=STARTS[24]),
            tag(cue(23, "islands", 0), (-73, 19.5), "\"ISLANDS\"", dy=-120, until=STARTS[24])]
    go(STARTS[24], C(-20, 38, 0.6), 26)
    els += [E("ink", cue(24, "storm", -4), ll=PL["azores"], dx=60, dy=-40, scribble=(110, 70), turns=5, w=4, dur=12, until=STARTS[25]),
            arrow(cue(24, "pushed", -2), [(-27, 40.2), (-23, 37.6), (-19, 40.0), (-15, 37.8), (-10.2, 38.7)], dur=18, until=STARTS[25])]
    go(STARTS[25], C(-9.14, 38.72, 1.2), 26)
    els += [piece(cue(25, "king", -2), "king_m", PL["lisbon"], dx=-330, dy=20, until=STARTS[27]),
            tag(cue(25, "joao", 0), PL["lisbon"], "JOÃO II", dx=-330, dy=180, until=STARTS[27]),
            piece(cue(26, "law", -6), "treaty_m", PL["lisbon"], dx=-600, dy=200, ang=-5, until=STARTS[27]),
            tag(cue(26, "law", 2), PL["lisbon"], "ALCÁÇOVAS", dx=-600, dy=360, until=STARTS[27])]
    go(STARTS[27], C(-30, 28, 0.45), 26)
    els += [trace(cue(27, "alcacovas", -2), [(-50, 27.2), (-30, 27.2), (-19, 27.2)], dur=16, w=4, until=STARTS[28]),
            arrow(cue(27, "new", -2), [(-28, 25), (-45, 22), (-62, 20)], w=6, until=STARTS[28]),
            note(cue(27, "his", -4), (-50, 14), "mine.", size=74, until=STARTS[28])]
    go(STARTS[28], C(-9.14, 38.72, 1.0), 26)
    els += [piece(cue(28, "fleet", -6) + i * 5, "caravel_m", PL["lisbon"], dx=-200 - i * 170, dy=40 + (i % 2) * 70, ang=-4 + i * 3, until=STARTS[29]) for i in range(3)]
    go(STARTS[29], C(-3.7, 40.4, 1.0), 26)
    els += [piece(cue(29, "ferdinand", -2), "crown_m", PL["madrid"], dx=-80, dy=-170, ang=-8, until=STARTS[30]),
            piece(cue(29, "isabella", -2), "crown_m", PL["madrid"], dx=90, dy=-160, ang=7, until=STARTS[30]),
            tag(cue(29, "spanish", -2), PL["madrid"], "FERDINAND & ISABELLA", dy=-40, until=STARTS[30])]
    go(STARTS[30], C(4.5, 41.5, 0.8), 22)
    els += [arrow(cue(30, "pope", -6), [(-3.7, 40.4), (2, 43), (8, 43.3), (12.3, 42.1)], dashed=True, dur=16, until=STARTS[31] + 20)]

    # ============================================================ FIG. 04 — THE POPE'S PEN
    CH_END = chend(3)
    els += card(3, [("Rome,", STARTS[31] + 6), ("May 1493.", cue(32, "may", -2))], "FIG. 04")
    go(STARTS[31], C(8, 41, 0.9), 22)
    els += [piece(cue(31, "alexander", -4), "pope_m", PL["rome"], dx=240, dy=-60, until=STARTS[33]),
            tag(cue(31, "alexander", 2), PL["rome"], "ALEXANDER VI", dx=240, dy=120, until=STARTS[33]),
            circ(cue(31, "valencia", -4), PL["valencia"], (28, 22), until=STARTS[33]),
            tag(cue(31, "valencia", 0), PL["valencia"], "BORN IN VALENCIA", dy=55, until=STARTS[33]),
            piece(cue(32, "bull", -4), "bull_m", PL["rome"], dx=20, dy=260, ang=-4, until=STARTS[33]),
            tag(cue(32, "inter", -2), PL["rome"], "INTER CAETERA, 4 MAY 1493", dx=20, dy=440, until=STARTS[33])]
    go(STARTS[33], C(-33, 26, 0.42), 26)
    els += [meridian(cue(33, "line", -4), POPE, 36, w=4, dashed=True, until=STARTS[42]),
            trace(cue(33, "azores", -4), [(PL["azores"][0], 39), (POPE, 39)], dur=10, dashed=False, w=4, until=STARTS[35]),
            trace(cue(33, "cape", -4), [(PL["capeverde"][0], 15), (POPE, 15)], dur=10, dashed=False, w=4, until=STARTS[35]),
            tag(cue(33, "100", -2), (-32, 39), "100 LEAGUES", dy=-40, until=STARTS[35]),
            tag(cue(33, "cape", 4), (-30, 15), "100 LEAGUES", dy=-40, until=STARTS[35]),
            arrow(cue(34, "beyond", -4), [(-39, 30), (-62, 30)], w=6, until=STARTS[36]),
            tag(cue(34, "castile", -2), (-52, 30), "CASTILE", dy=-50, until=STARTS[36])]
    go(STARTS[35], C(10, 18, 0.3, sx=1060), 26)
    els += [arrow(cue(35, "east", -8), [(-4, 38), (12, 33), (35, 28), (55, 22), (70, 17)], dashed=True, dur=20, until=STARTS[36]),
            tag(cue(35, "september", -2), (25, 38), "SEPT. 1493", until=STARTS[36])]
    go(STARTS[36], C(-25, 26, 0.45), 26)
    els += [note(cue(36, "disaster", -4), PL["lisbon"], "disaster.", dx=-230, dy=-150, size=72, until=STARTS[38]),
            trace(cue(37, "100", -4), [(-23.5, 12.5), (-23.5, 10), (POPE, 10), (POPE, 12.5)], dur=12, dashed=False, w=4, until=STARTS[38]),
            tag(cue(37, "room", -4), (-30, 10), "NO ROOM", dy=40, until=STARTS[38])]
    go(STARTS[38], C(-18, 0, 0.38), 26)
    VOLTA = [(-9.5, 38.5), (-18, 25), (-27, 12), (-36.5, 0), (-34, -14), (-26, -28), (-10, -37), (17, -35)]
    els += [arrow(cue(38, "swung", -4), VOLTA, dur=40, dashed=True, until=STARTS[40]),
            circ(cue(39, "pope", -4), (-36.3, 0), (50, 60), until=STARTS[40]),
            note(cue(39, "spanish", -4), (-36.3, 0), "trespassing.", dx=-330, dy=60, size=62, until=STARTS[40])]
    go(STARTS[40], C(-9.14, 38.72, 1.0), 26)
    els += [piece(cue(40, "joao", -4), "king_m", PL["lisbon"], dx=-280, dy=40, until=STARTS[41]),
            piece(cue(40, "joao", 0), "bull_m", PL["lisbon"], dx=-560, dy=160, ang=4, until=STARTS[41]),
            xmark(cue(40, "accept", -4), PL["lisbon"], r=80, dx=-560, dy=160, w=9, until=STARTS[41])]
    go(STARTS[41], C(-5.5, 39.5, 1.0), 22)
    els += [arrow(cue(41, "deal", -4), [(-8.8, 39.9), (-6.5, 40.8), (-4.0, 40.8)], until=STARTS[42] + 10),
            arrow(cue(41, "deal", 4), [(-4.0, 39.6), (-6.5, 39.6), (-8.8, 38.9)], until=STARTS[42] + 10)]

    # ============================================================ FIG. 05 — MEANWHILE
    CH_END = chend(4)
    els += card(4, [("Meanwhile:", STARTS[42] + 6), ("Columbus, again.", cue(43, "columbus", -2))], "FIG. 05")
    go(STARTS[42], C(-38, 26, 0.42, sx=1080), 28)
    els += [tag(cue(43, "cadiz", -2), PL["cadiz"], "CÁDIZ, SEPT. 1493", dy=60, until=STARTS[46])]
    FLEET = [(-6.3, 36.5), (-12, 32), (-15.5, 28.1), (-30, 22), (-50, 17.5), (-62, 16)]
    m0 = cue(44, "this", 0)
    for i, d in enumerate((-1.4, 0, 1.4)):
        els += [mover(m0 + i * 6, STARTS[46] - 10 + i * 4, "caravel_s", [(lo, la + d) for lo, la in FLEET], trail=(i == 1), until=STARTS[46])]
    els += [tag(cue(44, "17", -2), (-22, 30), "17 SHIPS, 1,000+ MEN", dy=-60, until=STARTS[46]),
            piece(cue(45, "seed", -4), "sack_m", (-38, 20), dy=120, ang=5, until=STARTS[46])]
    go(STARTS[46], C(-71.3, 19.6, 1.4), 28)
    els += [circ(cue(46, "hispaniola", -2), PL["isabela"], (60, 36), until=STARTS[50]),
            tag(cue(47, "isabela", -2), PL["isabela"], "LA ISABELA", dy=-70, until=STARTS[50]),
            piece(cue(48, "first", -2), "flag_m", PL["isabela"], dx=230, dy=-150, until=STARTS[50]),
            note(cue(49, "harder", -4), PL["isabela"], "finders keepers.", dx=-60, dy=130, size=66, until=STARTS[50])]
    go(STARTS[50], C(-35, 28, 0.42), 28)

    # ============================================================ FIG. 06 — TORDESILLAS
    CH_END = chend(5)
    els += card(5, [("Tordesillas,", STARTS[51] + 6), ("7 June 1494.", cue(57, "7th", -4))], "FIG. 06")
    go(STARTS[51], C(-5, 41.5, 1.6), 30)
    els += [circ(cue(51, "tordesillas", -2), PL["tordesillas"], (40, 30), until=STARTS[55]),
            tag(cue(51, "tordesillas", 4), PL["tordesillas"], "TORDESILLAS", dy=-62, until=STARTS[55]),
            tag(cue(51, "duero", -2), PL["tordesillas"], "RIVER DUERO", dx=-190, dy=40, size=22, plain=True, until=STARTS[55]),
            tag(cue(52, "three", -4), PL["tordesillas"], "3 FOR CASTILE", dx=270, dy=-110, until=STARTS[55]),
            tag(cue(52, "three", 2), PL["tordesillas"], "3 FOR PORTUGAL", dx=-300, dy=-110, until=STARTS[55]),
            tag(cue(53, "rui", -2), PL["tordesillas"], "LED BY RUI DE SOUSA", dx=-300, dy=-60, until=STARTS[55]),
            piece(cue(54, "pilots", -4), "astro_m", PL["tordesillas"], dx=330, dy=170, ang=8, until=STARTS[55])]
    go(STARTS[55], C(-32, 26, 0.42), 26)
    els += [meridian(STARTS[55] + 20, POPE, 14, w=4, dashed=True, until=STARTS[60]),
            arrow(cue(55, "west", -6), [(-34, 33), (-50, 33)], w=9, dur=10, until=STARTS[57]),
            tag(cue(56, "asia", -4), (-73, 20), "\"ASIA\"", dy=-40, until=STARTS[57]),
            note(cue(56, "giving", -4), (-73, 20), "(it wasn't.)", dx=-120, dy=20, size=56, until=STARTS[57])]
    go(STARTS[57], C(-5, 41.5, 1.6), 22)
    els += [piece(cue(57, "signed", -6), "treaty_m", PL["tordesillas"], dx=290, dy=80, ang=-4, until=STARTS[58]),
            piece(cue(57, "signed", -2), "quill_m", PL["tordesillas"], dx=370, dy=160, ang=16, until=STARTS[58])]
    go(STARTS[58], C(-36, 22, 0.45), 26)
    els += [meridian(cue(58, "line", -4), TL, 40, w=6, until=DUR + 1)]
    els += bottom(cue(58, "370", -4), "370 LEAGUES", 104, until=STARTS[60])
    els += [trace(cue(59, "four", -6), [(-23.5, 17.5), (-23.5, 19), (POPE, 19), (POPE, 17.5)], dur=10, dashed=False, w=4, until=STARTS[62]),
            tag(cue(59, "four", -2), (-30, 19), "100", dy=-34, until=STARTS[62]),
            trace(cue(59, "further", -4), [(-23.5, 12.5), (-23.5, 11), (TL, 11), (TL, 12.5)], dur=12, dashed=False, w=4, until=STARTS[62]),
            tag(cue(59, "further", 2), (-35, 11), "370", dy=34, until=STARTS[62]),
            tag(cue(59, "pope", -2), (-35, 11), "×3.7", dx=130, dy=34, size=30, until=STARTS[62]),
            note(cue(60, "clean", -2), (-60, 36), "neat.", size=72, until=STARTS[62]),
            note(cue(61, "problem", -4), (-60, 30), "...but.", size=72, until=STARTS[64]),
            tag(cue(62, "league", -2), (-30, 36), "1 LEAGUE = ?", size=30, until=STARTS[64])]
    go(STARTS[63], C(-24, 16, 1.4), 22)
    for i, ll in enumerate([(-25.15, 17.05), (-22.93, 16.75), (-23.6, 15.08), (-24.4, 14.93)]):
        at = cue(63, "cape", -2) + i * 5
        els += [circ(at, ll, (28, 24), until=STARTS[64]), note(at + 2, ll, "?", dx=22, dy=-70, size=56, until=STARTS[64])]
    go(STARTS[64], C(-36, 20, 0.5), 22)
    els += [piece(cue(64, "longitude", -8), "clock_m", (-38, 32), ang=-6, until=STARTS[66]),
            note(cue(64, "longitude", 0), (-38, 32), "?", dx=90, dy=-90, size=90, until=STARTS[66])]
    els += [mover(cue(65, "joint", -4), cue(65, "joint", -4) + 50, "caravel_s", [(-24, 14.5), (-34, 13.5), (-43, 13.5)], until=STARTS[67]),
            xmark(cue(66, "never", -2), (-43, 13.5), r=60, dy=-30, w=9, until=STARTS[67])]
    go(STARTS[67], C(-50, -10, 0.45), 26)
    els += [E("band", cue(67, "42", -6), lon0=-48, lon1=-42, lat0=12, lat1=-36, dur=24, layer=-1, until=STARTS[69]),
            tag(cue(67, "42", 0), (-42, -38), "42° W", dx=40, until=STARTS[69]),
            tag(cue(67, "48", 0), (-48, 14), "48° W", dx=-50, until=STARTS[69]),
            trace(cue(68, "gap", -4), [(-48, 17), (-48, 19), (-42, 19), (-42, 17)], dur=8, dashed=False, w=4, until=STARTS[69]),
            tag(cue(68, "hundreds", -2), (-45, 19), "≈ 650 KM WIDE", dy=-40, until=STARTS[69])]
    go(STARTS[69], C(-5, 40, 0.9), 26)
    els += [tag(cue(69, "isabella", -2), PL["madrid"], "CASTILE: JULY 1494", dy=60, until=STARTS[72]),
            tag(cue(70, "setubal", -4), PL["setubal"], "SETÚBAL: SEPT. 1494", dx=-150, dy=70, until=STARTS[72])]
    go(STARTS[71], C(3, 40, 0.75), 22)
    els += [tag(cue(71, "1506", -4), PL["rome"], "ROME 1506", dy=-55, until=STARTS[72])]

    # ============================================================ FIG. 07 — THE ROAD EAST
    CH_END = chend(6)
    els += card(6, [("Spain:", STARTS[72] + 6), ("a win?", cue(72, "win", -4))], "FIG. 07")
    go(STARTS[72], C(-25, 10, 0.3, sx=1060), 28)
    els += [note(cue(72, "win", -2), PL["madrid"], "win!", dx=-20, dy=-120, size=72, until=STARTS[74]),
            circ(cue(73, "new", -4), (-80, 5), (300, 440), w=6, until=STARTS[75]),
            tag(cue(73, "world", -2), (-80, 5), "NEW WORLD", dy=-30, until=STARTS[75]),
            trace(cue(74, "africa", -4), [(-9.5, 38), (-18, 22), (-20, 8), (-8, -5), (5, -22), (18, -37), (35, -30), (45, -12), (55, 5), (68, 15)], dur=36, until=STARTS[75])]
    go(STARTS[75], C(22, 2, 0.35), 26)
    GAMA = [(-9.5, 38.5), (-18, 25), (-24, 10), (-15, -8), (0, -25), (15, -37), (30, -33), (40, -20), (45, -5), (58, 5), (75.2, 11.2)]
    gama_end = cue(76, "calicut", -4)
    els += [mover(cue(75, "left", -4), gama_end, "caravel_s", GAMA, until=STARTS[78]),
            tag(cue(75, "vasco", -2), PL["lisbon"], "DA GAMA 1497", dx=-40, dy=-60, until=STARTS[76])]
    go(gama_end - 4, C(74, 13, 0.7), 26)
    els += [circ(cue(76, "calicut", 2), PL["calicut"], (40, 32), until=STARTS[78]),
            tag(cue(76, "calicut", 6), PL["calicut"], "CALICUT 1498", dx=-30, dy=70, until=STARTS[78]),
            piece(cue(77, "spices", -6), "sack_m", PL["calicut"], dx=-290, dy=60, ang=-6, until=STARTS[78])]
    go(STARTS[78] + 10, C(-25, 10, 0.42), 36)

    # ============================================================ FIG. 08 — BRAZIL
    CH_END = chend(7)
    els += card(7, [("Cabral,", STARTS[79] + 6), ("1500.", cue(79, "march", -2))], "FIG. 08")
    CAB = [(-9.5, 38.5), (-16, 28), (-23, 15), (-30, 3), (-35.5, -9), (-38.6, -16.9)]
    cab_end = cue(82, "mountain", -8)
    els += [tag(cue(79, "13", -2), PL["lisbon"], "CABRAL, 13 SHIPS", dx=-60, dy=-60, until=STARTS[82]),
            mover(cue(79, "left", -2), cab_end, "caravel_s", CAB, until=STARTS[84]),
            note(cue(81, "further", -2), (-30, 0), "a bit further...", dx=60, dy=20, size=60, until=STARTS[82])]
    go(cue(82, "lookout", -6), C(-40.5, -15.5, 1.3), 26)
    els += [E("ink", cue(82, "mountain", -2), ll=PL["pascoal"], dx=-60, dy=-10, rel=[(-70, 0), (-30, -42), (0, -58), (30, -42), (70, 0)], w=6, dur=10, until=STARTS[85]),
            tag(cue(83, "monte", -2), PL["pascoal"], "MONTE PASCOAL, 22 APRIL 1500", dx=-250, dy=60, until=STARTS[85])]
    go(STARTS[84], C(-41, -15, 0.8), 22)
    els += [circ(cue(84, "coast", -4), (-39.2, -16.2), (60, 90), until=STARTS[87])]
    go(STARTS[85], C(-44, -14, 0.6), 22)
    els += [arrow(cue(85, "east", -4), [(-39.8, -19), (-46.2, -19)], w=6, until=STARTS[87]),
            tag(cue(85, "tordesillas", -2), (-42, -19), "EAST OF THE LINE", dx=30, dy=50, until=STARTS[87]),
            tag(cue(86, "portugal", -4), (-41, -10), "PORTUGAL", dx=60, until=STARTS[87])]
    go(STARTS[87], C(-15, 2, 0.4), 26)
    els += [arrow(cue(87, "home", -4), [(-38, -16), (-30, 0), (-22, 20), (-13, 35), (-10, 38.2)], dur=18, until=STARTS[89]),
            arrow(cue(87, "india", -4), [(-38, -18), (-24, -30), (0, -38), (17, -36)], dur=18, dashed=True, until=STARTS[89]),
            note(cue(88, "accident", -4), (-30, -5), "accident?", dx=-50, dy=20, size=66, until=STARTS[89])]
    go(STARTS[89], C(-41, -15.5, 1.0), 26)
    els += [piece(cue(89, "true", -4), "cross_m", PL["pascoal"], dx=-95, dy=-110, ang=-3, until=STARTS[91]),
            tag(cue(89, "cross", -2), PL["pascoal"], "TERRA DE VERA CRUZ", dx=-95, dy=80, until=STARTS[91]),
            piece(cue(90, "red", -4), "log_m", PL["pascoal"], dx=-470, dy=210, ang=-6, until=STARTS[91]),
            tag(cue(90, "pau", -2), PL["pascoal"], "PAU-BRASIL", dx=-470, dy=310, until=STARTS[91])]
    go(STARTS[91] - 4, C(-50, -12, 0.55), 18)
    YL.append(("brazil_east", cue(91, "brazil", -2), STARTS[92] + 12))

    # ============================================================ FIG. 09 — PORTS OF ASIA
    CH_END = chend(8)
    els += card(8, [("Asia:", STARTS[92] + 6), ("ports, not countries.", cue(93, "ports", -4))], "FIG. 09")
    go(STARTS[92] + 6, C(88, 8, 0.4), 34)
    els += [note(cue(93, "ports", -2), (75, -12), "just ports.", size=70, until=STARTS[95])]
    go(STARTS[94], C(76, 14, 0.8), 24)
    els += [piece(cue(94, "captured", -4), "fort_m", PL["goa"], dx=-210, dy=10, ang=-3, until=STARTS[98]),
            tag(cue(94, "goa", -2), PL["goa"], "GOA 1510", dx=-210, dy=130, until=STARTS[98])]
    go(STARTS[95], C(101, 4, 0.8), 26)
    els += [piece(cue(95, "malacca", -4), "fort_m", PL["malacca"], dx=230, dy=-40, ang=3, until=STARTS[98]),
            tag(cue(95, "malacca", 2), PL["malacca"], "MALACCA 1511", dx=230, dy=80, until=STARTS[98]),
            circ(cue(95, "strait", -4), (100.3, 3.2), (110, 46), until=STARTS[96])]
    go(STARTS[96], C(122, 26, 0.5), 26)
    els += [E("ink", cue(96, "storm", -4), ll=(124, 25), scribble=(120, 70), turns=5, w=4, dur=12, until=STARTS[97]),
            mover(cue(96, "storm", 2), cue(96, "japan", 2), "caravel_s", [(113.5, 21.5), (120, 22), (125.5, 25), (131, 30.4)], until=STARTS[97]),
            tag(cue(96, "japan", 2), PL["tanegashima"], "JAPAN 1543", dx=40, dy=-70, until=STARTS[97])]
    go(STARTS[97], C(113, 22, 0.8), 24)
    els += [piece(cue(97, "macau", -4), "fort_m", PL["macau"], dx=210, dy=60, ang=4, until=STARTS[98]),
            tag(cue(97, "macau", 2), PL["macau"], "MACAU C. 1557", dx=210, dy=180, until=STARTS[98])]
    go(STARTS[98], C(78, 6, 0.32), 26)
    FORTS = [(40.7, -15.0), (56.3, 27.1), PL["goa"], PL["calicut"], (79.9, 6.9), PL["malacca"], PL["macau"]]
    els += [trace(cue(98, "chain", -4), FORTS, dur=36, w=4, until=STARTS[99] + 20)]
    els += [circ(cue(98, "chain", -4) + i * 5, ll, (16, 16), w=4, until=STARTS[99] + 20) for i, ll in enumerate(FORTS)]
    go(STARTS[99], C(55, 8, 0.26, sx=960), 28)
    els += [arrow(cue(99, "east", -4), [(118, 8), (150, 8)], w=6, until=STARTS[100]),
            note(cue(99, "reach", -4), (122, 14), "how far?", size=66, until=STARTS[100])]

    # ============================================================ FIG. 10 — OVER THE TOP
    CH_END = chend(9)
    els += card(9, [("The other", STARTS[100] + 6), ("side.", cue(100, "far", -4))], "FIG. 10")
    go(STARTS[100], C(45, 6, 0.26, sx=1010, sy=560), 26)
    els += [arrow(cue(101, "over", -4), [(TL, 60), (TL + 5, 72), (TL + 20, 75.5)], w=5, dur=10, until=STARTS[103]),
            meridian(cue(101, "comes", -4), ANTI, 40, w=5, dashed=True, until=STARTS[135]),
            tag(cue(101, "asia", -2), (ANTI, 50), "THE OTHER SIDE", dx=10, until=STARTS[103]),
            note(cue(102, "where", -4), (ANTI, 22), "?", dx=24, size=110, until=STARTS[103])]
    go(STARTS[103], C(127.5, 0.5, 1.1), 26)
    els += [circ(cue(103, "moluccas", -4), (127.6, 0.0), (90, 130), until=STARTS[105]),
            tag(cue(103, "moluccas", 2), (127.6, 0.0), "MOLUCCAS", dx=-230, dy=-20, until=STARTS[105]),
            piece(cue(104, "cloves", -2), "clove_m", (127.6, 0.0), dx=280, dy=-60, ang=-8, until=STARTS[105])]
    YL.append(("moluccas", cue(104, "cloves", -2), STARTS[113]))
    go(STARTS[105], C(114, -1, 0.7), 24)
    els += [arrow(cue(105, "1512", -6), [(101.5, 2.5), (108, -4), (117, -6.5), (123.5, -3), (126.6, 0.2)], dur=18, until=STARTS[106]),
            tag(cue(105, "1512", -2), (113, -9), "1512", until=STARTS[106])]
    go(STARTS[106], C(-25, 20, 0.3, sx=1060), 28)
    MAG = [(-6.3, 36.9), (-16, 25), (-28, 5), (-36, -12), (-45, -25), (-60, -42), (-68.5, -52.6), (-77, -50), (-92, -35),
           (-118, -20), (-150, -8), (-185, 4), (-215, 13.4), (-236, 10.3)]
    m0, m1 = cue(107, "1519", -2), STARTS[108] + 18
    els += [arrow(cue(106, "west", -6), [(-8, 34), (-25, 31), (-42, 29)], w=6, until=STARTS[107] + 8)]
    go(m0 - 26, C(-6.3, 36.9, 0.34, sx=1060, sy=600), 22)
    follow(m0, m1, MAG, 0.34)
    els += [mover(m0, m1, "caravel_s", MAG, until=STARTS[109]),
            stag(cue(107, "magellan", 0), 1060, 430, "MAGELLAN 1519", until=STARTS[108]),
            stag(cue(107, "five", -2), 1060, 760, "5 SHIPS, ~270 MEN", until=STARTS[108])]
    go(m1, C(124, 10.3, 1.0), 20)
    els += [xmark(cue(108, "killed", 0), PL["mactan"], r=26, until=STARTS[109]),
            tag(cue(108, "1521", -4), PL["mactan"], "MACTAN 1521", dx=10, dy=70, until=STARTS[109])]
    go(STARTS[109], C(52, 2, 0.3, sx=960), 26)
    ELC = [(127.4, 0.8), (115, -8), (95, -16), (70, -28), (40, -38), (18, -37), (5, -25), (-12, -5), (-22, 15), (-18, 30), (-9, 36), (-6.3, 36.9)]
    el_end = cue(110, "victoria", -6)
    els += [mover(cue(109, "single", -6), el_end, "caravel_s", ELC, until=STARTS[113]),
            tag(cue(109, "elcano", -2), (60, -36), "ELCANO", until=STARTS[110])]
    go(el_end - 6, C(-6, 37.4, 1.0), 22)
    els += [tag(cue(110, "victoria", -2), PL["seville"], "VICTORIA", dx=-40, dy=-70, until=STARTS[112])]
    els += bottom(cue(110, "18", -4), "18 MEN", 110, until=STARTS[111] + 10)
    els += [piece(cue(111, "cloves", -4), "clove_m", PL["seville"], dx=280, dy=-60, ang=6, until=STARTS[112])]
    go(STARTS[112], C(132, 6, 0.42), 28)
    els += [arrow(cue(112, "side", -8), [(160, 9), (145, 5), (130.5, 1.5)], w=6, until=STARTS[113]),
            note(cue(112, "side", -2), (150, -6), "ours?", size=72, until=STARTS[113])]

    # ============================================================ FIG. 11 — A PRICE TAG
    CH_END = chend(10)
    els += card(10, [("Zaragoza,", STARTS[113] + 6), ("1529.", cue(117, "1529", -4))], "FIG. 11")
    go(STARTS[113], C(-6.5, 39, 1.4), 34)
    els += [circ(cue(113, "badajoz", -4), (-7.05, 38.88), (44, 26), until=STARTS[116]),
            tag(cue(113, "elvas", -2), PL["badajoz"], "BADAJOZ, ELVAS 1524", dy=60, until=STARTS[116]),
            piece(cue(114, "astronomers", -4), "astro_m", PL["badajoz"], dx=300, dy=-90, ang=6, until=STARTS[116]),
            piece(cue(114, "lawyers", -4), "treaty_m", PL["badajoz"], dx=-330, dy=60, ang=-5, until=STARTS[116]),
            note(cue(115, "argued", -2), PL["badajoz"], "blah blah.", dx=80, dy=140, size=66, until=STARTS[116])]
    go(STARTS[116], C(128, 6, 0.3, sx=1060), 28)
    els += [meridian(cue(116, "agree", -4), 128.5, 14, w=3, dashed=True, ghost=True, until=STARTS[117]),
            meridian(cue(116, "agree", 2), 139, 14, w=3, dashed=True, ghost=True, until=STARTS[117]),
            note(cue(116, "measure", -4), (133.5, 30), "?", dx=20, size=110, until=STARTS[117])]
    go(STARTS[117], C(-1.5, 41.3, 1.2), 30)
    els += [circ(cue(117, "zaragoza", -4), PL["zaragoza"], (34, 26), until=STARTS[121]),
            tag(cue(117, "zaragoza", 2), PL["zaragoza"], "ZARAGOZA 1529", dy=-60, until=STARTS[121]),
            stag(cue(118, "price", -4), 1500, 300, "FOR SALE: THE MOLUCCAS", size=34, plain=True, ang=-3, until=STARTS[121]),
            piece(cue(119, "charles", -4), "king_m", PL["zaragoza"], dx=-330, dy=110, until=STARTS[121]),
            tag(cue(119, "charles", 2), PL["zaragoza"], "CHARLES", dx=-330, dy=270, until=STARTS[121]),
            note(cue(119, "million", -2), PL["zaragoza"], "1,000,000?", dx=-150, dy=-200, size=62, until=STARTS[120])]
    els += bottom(cue(120, "350", -4), "350,000 DUCATS", 96, until=STARTS[121] + 10)
    els += [spiece(cue(120, "settled", -2), "sack_m", 1660, 760, ang=8, until=STARTS[121] + 10)]
    go(STARTS[121], C(135, 2, 0.45), 28)
    els += [meridian(cue(121, "line", -4), ZAR, 36, w=6, until=STARTS[135]),
            trace(cue(121, "17", -6), [(127.4, 5), (127.4, 7), (ZAR, 7), (ZAR, 5)], dur=10, dashed=False, w=4, until=STARTS[124]),
            tag(cue(121, "17", -2), (136, 7), "17° EAST", dy=-36, until=STARTS[124]),
            note(cue(122, "wars", -2), (150, -14), "wars cost money.", size=58, until=STARTS[123]),
            tag(cue(123, "never", -4), (136, -14), "BUY-BACK: NEVER USED", until=STARTS[124])]
    go(STARTS[124], C(128, 11, 0.6), 24)
    YL.append(("philippines", cue(125, "philippines", -2), STARTS[135]))
    els += [tag(cue(125, "legazpi", -2), (123.9, 10.3), "LEGAZPI 1565", dx=-280, dy=40, until=STARTS[130])]
    go(STARTS[126], C(134, 11, 0.5), 22)
    els += [arrow(cue(126, "portugal", -6), [(127, 13), (ZAR - 1, 13)], w=6, until=STARTS[128]),
            tag(cue(126, "portugal", -2), (ZAR, 13), "PORTUGAL'S SIDE (MOST READINGS)", dx=-200, dy=-50, until=STARTS[128]),
            tag(cue(127, "philip", -4), PL["manila"], "PHILIP II", dx=-150, dy=-40, until=STARTS[129]),
            note(cue(128, "cloves", -4), (130, -1), "no cloves,\nno war.", size=62, until=STARTS[129] + 10)]
    go(STARTS[130], C(190, 30, 0.33, sx=960, sy=580), 30)
    NORTH = [(121, 14.6), (130, 24), (145, 34), (165, 39.5), (190, 40.5), (215, 37), (235, 30), (250, 22), (260.1, 16.9)]
    SOUTH = [(260.1, 16.9), (240, 13), (210, 12.5), (180, 13), (155, 13.5), (144.8, 13.4), (124, 13.5), (121, 14.6)]
    els += [trace(cue(130, "back", -4), NORTH, dur=60, until=STARTS[134]),
            tag(cue(130, "urdaneta", -2), (175, 44), "URDANETA", dy=-30, until=STARTS[132]),
            tag(cue(131, "manila", -2), PL["manila"], "MANILA", dx=-40, dy=60, until=STARTS[134]),
            tag(cue(131, "acapulco", -2), PL["acapulco"], "ACAPULCO", dx=40, dy=60, until=STARTS[134]),
            stag(cue(131, "1815", -4), 960, 900, "1565–1815", size=34, until=STARTS[134]),
            mover(cue(131, "galleons", -4), cue(132, "silver", -4), "caravel_s", NORTH + SOUTH[1:], trail=False, until=cue(132, "silver", -4)),
            trace(cue(131, "every", -2), SOUTH, dur=40, until=STARTS[134]),
            mover(cue(132, "silver", -2), cue(133, "silk", -2), "ingots_m", SOUTH, trail=False, flip=False, until=STARTS[134]),
            mover(cue(133, "silk", -2), STARTS[134] + 16, "vase_m", NORTH, trail=False, flip=False, until=STARTS[134] + 16)]
    go(STARTS[134], C(43.5, 6, 0.26, sx=960, sy=560), 30)
    els += [note(cue(134, "round", -2), (43.5, -44), "full circle.", dx=-150, size=70, until=STARTS[135])]

    # ============================================================ FIG. 12 — EVERYONE ELSE
    CH_END = chend(11)
    els += card(11, [("Everyone", STARTS[135] + 6), ("else.", cue(135, "europe", -2))], "FIG. 12")
    go(STARTS[135], C(-3, 47, 0.6), 30)
    els += [piece(cue(136, "francis", -4), "king_m", PL["paris"], dx=60, dy=-150, until=STARTS[139]),
            tag(cue(136, "francis", 2), PL["paris"], "FRANCIS I", dx=60, dy=10, until=STARTS[139]),
            E("clip", cue(136, "adam", -6), x=1560, y=640, w=420, seed=73, ang=3, scale=1.2, head="Adam's will?",
              dek="A king asks to see the clause",
              body="The King of France is said to have asked to see the clause in Adam's will that split the world "
                   "between Spain and Portugal and left him out. Historians are not sure he ever said it.", until=STARTS[139]),
            stag(cue(137, "legend", -4), 1560, 880, "LEGEND?", size=30, until=STARTS[139])]
    go(STARTS[139], C(-28, 34, 0.4), 26)
    SHIPS = [[(-4.6, 48.3), (-20, 42), (-40, 34), (-62, 27)], [(-5.6, 50.0), (-22, 49), (-42, 45), (-60, 42)],
             [(3.5, 52.5), (1.3, 51), (-5.5, 49.3), (-25, 39), (-45, 28), (-60, 20)]]
    for i, path in enumerate(SHIPS):
        els += [mover(cue(139, ["french", "english", "dutch"][i], -4), STARTS[141] - 6, "caravel_s", path, until=STARTS[141])]
    els += [note(cue(140, "whole", -4), (-35, 16), "too big.", size=72, until=STARTS[141])]
    go(STARTS[141], C(-5, 40, 0.9), 26)
    els += [tag(cue(141, "1580", -2), (-5, 36.2), "1580–1640", dy=40, size=30, until=STARTS[143]),
            piece(cue(142, "one", -4), "crown_m", (-5.5, 40), dy=-200, until=STARTS[143])]
    YL.append(("iberia", cue(142, "one", -2), STARTS[143]))

    # ============================================================ FIG. 13 — PAST THE LINE
    CH_END = chend(12)
    els += card(12, [("Past", STARTS[143] + 6), ("the line.", cue(143, "coast", -4))], "FIG. 13")
    go(STARTS[143], C(-52, -16, 0.6), 30)
    SP = PL["saopaulo"]
    els += [tag(cue(144, "paulo", -2), SP, "SÃO PAULO", dx=70, dy=50, until=STARTS[146]),
            tag(cue(144, "bandeirantes", -2), SP, "BANDEIRANTES", dx=70, dy=100, plain=True, until=STARTS[146])]
    for i, p in enumerate([[SP, (-50, -20), (-53.5, -15.5)], [SP, (-51, -22.6), (-56, -21.8)], [SP, (-50.5, -25.2), (-55, -26.5)]]):
        els += [arrow(cue(144, "inland", -6) + i * 4, p, until=STARTS[147])]
    els += [tag(cue(145, "gold", -2), (-57, -12), "GOLD", plain=True, until=STARTS[147]),
            tag(cue(145, "enslave", -4), (-57, -12), "INDIGENOUS PEOPLE TO ENSLAVE", dy=50, plain=True, until=STARTS[147])]
    go(STARTS[146], C(-54, -14, 0.5), 22)
    els += [arrow(cue(146, "crossed", -4), [(-43.5, -12), (-50, -11), (-58, -9)], w=6, until=STARTS[148]),
            arrow(cue(146, "crossed", 0), [(-44, -19.5), (-52, -18.5), (-60, -17)], w=6, until=STARTS[148]),
            piece(cue(147, "forts", -4), "fort_m", (-58, -13), dx=-60, ang=-3, until=STARTS[148])]
    go(STARTS[148], C(-44.5, -20.5, 1.0), 26)
    els += [piece(cue(148, "gold", -4), "pan_m", PL["ouropreto"], dx=260, dy=-30, ang=-6, until=STARTS[151]),
            tag(cue(148, "1690s", -2), PL["ouropreto"], "1690s", dx=-140, dy=-40, until=STARTS[151]),
            tag(cue(149, "minas", -2), PL["ouropreto"], "MINAS GERAIS", dy=70, until=STARTS[151]),
            note(cue(150, "gold", -4), PL["ouropreto"], "gold!", dx=150, dy=-230, size=80, until=STARTS[151])]
    go(STARTS[151], C(-18, 6, 0.4), 28)
    RIO = PL["rio"]
    els += [arrow(cue(151, "poured", -4), [(-9.5, 38), (-20, 15), (-31, -8), RIO], dur=16, until=STARTS[154]),
            arrow(cue(151, "portugal", -4), [(-8.8, 37), (-18, 14), (-28, -9), (-41.5, -21.5)], dur=16, until=STARTS[154]),
            arrow(cue(152, "africans", -4), [(13.2, -8.8), (-5, -14), (-25, -19), (-41.5, -22.6)], dur=16, until=STARTS[154]),
            arrow(cue(152, "africans", 0), [(2.4, 6.3), (-12, -3), (-28, -11), (-38.4, -13.0)], dur=16, until=STARTS[154]),
            tag(cue(152, "enslaved", -2), (2, -4), "ENSLAVED AFRICANS", plain=True, until=STARTS[154]),
            arrow(cue(153, "800", -8), [(-42, -21.5), (-30, -4), (-21, 18), (-11.5, 36.5)], dur=16, w=6, until=STARTS[154]),
            tag(cue(153, "800", -2), (-24, 10), "≈ 800 TONS (ONE ESTIMATE)", dx=-40, until=STARTS[154])]
    go(STARTS[154], C(-55, -12, 0.45), 28)
    els += [circ(cue(154, "spanish", -6), (-60, -10), (250, 200), w=6, until=STARTS[155]),
            note(cue(154, "paper", -2), (-66, 4), "oops.", size=72, until=STARTS[155])]
    go(STARTS[155], C(-4, 40, 1.0), 26)
    els += [piece(cue(155, "treaty", -6), "treaty_m", PL["madrid"], dx=260, dy=60, ang=4, until=STARTS[156]),
            tag(cue(155, "madrid", -2), PL["madrid"], "MADRID 1750", dy=60, until=STARTS[156])]
    go(STARTS[156], C(-55, -14, 0.45), 22)
    els += [xmark(cue(156, "aside", -6) + i * 4, (TL, la), r=26, w=8, until=STARTS[159]) for i, la in enumerate((-4, -14, -24))]
    AMAZON = [(-50, -0.6), (-52.5, -1.6), (-55, -2.4), (-58, -3.1), (-61.5, -3.3), (-65, -3.4), (-68, -3.8), (-70.5, -4.2)]
    PARANA = [(-58.4, -34), (-60.5, -32.8), (-59.6, -29), (-58.6, -27.4), (-55.5, -25.8), (-54.3, -24.2), (-51.8, -20.4)]
    els += [trace(cue(157, "rivers", -4), AMAZON, dur=20, dashed=False, w=5, until=STARTS[159]),
            trace(cue(157, "rivers", 2), PARANA, dur=20, dashed=False, w=5, until=STARTS[159]),
            tag(cue(158, "uti", -2), (-62, -26), "UTI POSSIDETIS", dx=-80, until=STARTS[159]),
            note(cue(158, "keep", -2), (-62, -30), "keep what\nyou hold.", dx=-200, size=56, until=STARTS[159])]
    go(STARTS[159], C(-4, 40.5, 1.0), 24)
    els += [tag(cue(159, "canceled", -4), PL["madrid"], "EL PARDO 1761", dx=40, dy=60, until=STARTS[161]),
            tag(cue(160, "1777", -4), PL["madrid"], "SAN ILDEFONSO 1777", dx=-20, dy=-60, until=STARTS[161])]
    go(STARTS[161], C(-55, -14, 0.45), 24)

    # ============================================================ FIG. 14 — THE MAP TODAY
    CH_END = chend(13)
    els += card(13, [("Today.", STARTS[162] + 6)], "FIG. 14")
    go(STARTS[162], C(-60, -20, 0.42), 26)
    YL.append(("brazil", cue(163, "brazil", -2), STARTS[172]))
    els += [tag(cue(162, "south", -2), (-88, -22), "SOUTH AMERICA", until=STARTS[168]),
            tag(cue(163, "half", -2), (-52, -9), "≈ 47%", size=34, until=STARTS[166]),
            arrow(cue(164, "western", -4), [(TL, -6), (-60, -6), (-72, -6)], w=6, until=STARTS[166])]
    els += bottom(cue(165, "203", -4), "203,000,000", 100, until=STARTS[166] + 16)
    els += [tag(cue(166, "portuguese", -4), (-50, -14), "PORTUGUESE", size=30, until=STARTS[168])]
    for i, ll in enumerate([(-73.5, 4), (-66, 7.5), (-75, -10), (-64.5, -17), (-58.5, -23.3), (-64.5, -34), (-71, -30)]):
        els += [tag(cue(167, "neighbors", -4) + i * 3, ll, "ESPAÑOL", size=20, plain=True, until=STARTS[168])]
    go(STARTS[168] + 18, WORLD, 28)
    els += [circ(cue(168, "castile", -4), PL["tordesillas"], (24, 20), until=STARTS[169]),
            tag(cue(168, "7th", -2), PL["tordesillas"], "7 JUNE 1494", dy=-50, until=STARTS[169])]
    go(STARTS[169], C(-7, 38.5, 1.0), 26)
    els += [piece(cue(169, "copies", -6), "treaty_m", PL["seville"], dx=260, dy=150, ang=4, until=STARTS[172]),
            piece(cue(169, "copies", -2), "treaty_m", PL["lisbon"], dx=-280, dy=130, ang=-5, until=STARTS[172]),
            tag(cue(170, "seville", -2), PL["seville"], "SEVILLE", dx=260, dy=-20, until=STARTS[172]),
            tag(cue(170, "lisbon", -2), PL["lisbon"], "LISBON", dx=-280, dy=-40, until=STARTS[172]),
            stag(cue(171, "memory", -4), 1450, 300, "MEMORY OF THE WORLD 2007", size=30, until=STARTS[172])]
    go(STARTS[172], C(-30, 6, 0.26, sx=960, sy=500), 30)
    els += bottom(cue(172, "never", -4), "NEVER MARKED.", 96, until=DUR + 1, y=930)
    for e in els:   # nothing flashes: every element stays at least 1.5 s
        if e["kind"] not in ("title",) and e.get("layer", 1) != 2: e["until"] = max(e["until"], e["at"] + 45)
    for e in els:   # the line boils alone at the end
        if e["until"] > STARTS[172] and e["at"] < STARTS[172] and not (e["kind"] == "meridian" and e["lon"] == TL):
            e["until"] = STARTS[172]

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
        elif k in ("ink", "meridian"): sfx("scribble" if e.get("style") == "highlight" else "marker", at, 0.45)
        elif k == "band": sfx("scribble", at, 0.4)
        elif k == "mover": sfx("slide", at, 0.5)
        elif k == "ransom":
            for i, ch in enumerate(e["text"]):
                if ch not in " .,": sfx("slap", at + i * e.get("every", 3), 0.38)
    for name, t0, t1 in YL: sfx("scribble", t0, 0.4)
    for (f0, a, _), (f1, b, lin) in zip(KEYS, KEYS[1:]):
        if a != b and not lin and f1 - f0 <= 40: sfx("slide", f0, 0.3)
    return els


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
