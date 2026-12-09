"""Collage primitives: textures, halftone cut-outs, paint blocks, ink, type, ransom letters, compositing."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
BOARD = np.array([239, 235, 227], np.float32)
INK = np.array([29, 28, 32], np.float32)
YEL = np.array([237, 189, 46], np.float32)
BEIGE = np.array([241, 237, 228], np.float32)
CREAM = np.array([236, 228, 210], np.float32)
PAPERW = np.array([246, 244, 238], np.float32)
F = os.path.join(HERE, "fonts") + "/"


def rng(*key):
    return np.random.default_rng(abs(hash(key)) % (2 ** 32))


def hrand(*key):
    return float(rng(*key).random())


# ------------------------------------------------------------------ textures
def make_paper():
    r = np.random.default_rng(7); h, w = H, W
    low = cv2.resize(r.normal(0, 1, (h // 90 + 1, w // 90 + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    mid = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 9); mid /= mid.std()
    g = 1.0 + 0.012 * low / low.std() + 0.007 * mid
    fib = np.zeros((h, w), np.float32)
    for _ in range(9000):
        x, y = r.integers(0, w), r.integers(0, h); a = r.uniform(0, np.pi); l = r.uniform(4, 22)
        cv2.line(fib, (int(x), int(y)), (int(x + np.cos(a) * l), int(y + np.sin(a) * l)), float(r.choice([-1, 1]) * r.uniform(.2, 1)), 1)
    g += 0.02 * cv2.GaussianBlur(fib, (0, 0), .7)
    cr = np.zeros((h, w), np.float32)
    for _ in range(5):
        p0 = r.integers(0, [w, h]); p1 = r.integers(0, [w, h])
        cv2.line(cr, tuple(int(v) for v in p0), tuple(int(v) for v in p1), 1.0, 2)
    g -= 0.035 * cv2.GaussianBlur(cr, (0, 0), 2.5)
    g += r.normal(0, .014, (h, w)).astype(np.float32)
    # vignette, very soft
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    g *= 1 - 0.045 * v
    return np.clip(g, 0.8, 1.04).astype(np.float32)


def make_specks(seed):
    r = np.random.default_rng(seed); s = np.ones((H, W), np.float32)
    for _ in range(900):
        x, y = r.integers(0, W), r.integers(0, H)
        cv2.circle(s, (int(x), int(y)), int(r.choice([0, 1, 1, 2])), float(r.uniform(.35, .8)), -1)
    for _ in range(35):
        pts = [r.integers(0, [W, H])]
        for _ in range(6): pts.append(pts[-1] + r.integers(-14, 15, 2))
        cv2.polylines(s, [np.array(pts, np.int32)], False, float(r.uniform(.45, .8)), 1)
    return cv2.GaussianBlur(s, (0, 0), .6)


# ------------------------------------------------------------------ compositing (canvas: float32 HxWx3)
def blend(canvas, rgba, x, y, mode="normal", opacity=1.0):
    """Alpha-blend an RGBA float image (0..255 rgb, 0..1 alpha) with its top-left at (x, y)."""
    h, w = rgba.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1: return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = src[..., 3:4] * opacity; dst = canvas[y0:y1, x0:x1]
    if mode == "multiply":
        dst[:] = dst * (1 - a) + dst * src[..., :3] / 255 * a
    else:
        dst[:] = dst * (1 - a) + src[..., :3] * a


def transform(rgba, ang=0.0, sc=1.0):
    """Rotate (deg) + scale around the centre; returns (img, dx, dy) where dx,dy shift the top-left."""
    if abs(ang) < 1e-3 and abs(sc - 1) < 1e-3: return rgba, 0, 0
    h, w = rgba.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, sc)
    c, s = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(h * s + w * c) + 2, int(h * c + w * s) + 2
    M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
    out = cv2.warpAffine(rgba, M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return out, (w - nw) / 2, (h - nh) / 2


def place(canvas, rgba, cx, cy, ang=0.0, sc=1.0, mode="normal", opacity=1.0):
    """Place an RGBA piece by its centre."""
    img, dx, dy = transform(rgba, ang, sc)
    h, w = rgba.shape[:2]
    blend(canvas, img, cx - w / 2 + dx, cy - h / 2 + dy, mode, opacity)


def to_rgba(rgb, alpha):
    return np.dstack([rgb.astype(np.float32), alpha.astype(np.float32)])


def solid(h, w, color, alpha=None):
    a = np.ones((h, w), np.float32) if alpha is None else alpha
    return to_rgba(np.broadcast_to(np.asarray(color, np.float32), (h, w, 3)), a)


# ------------------------------------------------------------------ cut-outs
def halftone(gray, pitch=5.0, mix=0.34, contrast=1.25, seed=11):
    g = np.clip((gray - 0.5) * contrast + 0.5, 0, 1)
    h, w = g.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(45); u = (xx * math.cos(a) + yy * math.sin(a)) / pitch; v = (-xx * math.sin(a) + yy * math.cos(a)) / pitch
    d = np.hypot(u - np.round(u), v - np.round(v))
    dark = 1 - g; r = 0.72 * np.sqrt(dark)
    ht = np.clip((d - r) * pitch * 1.2 + 0.5, 0, 1)
    out = g * (1 - mix) + ht * mix
    out += np.random.default_rng(seed).normal(0, 0.035, g.shape)
    return np.clip(out, 0, 1)


def cutout(gray, mask, edge=7, shadow=True, ht=True, seed=1, tint=None):
    """gray/mask float 0..1 -> RGBA piece with halftone print, a scissor-cut white edge and a soft shadow."""
    pad = edge + 24
    g = np.pad(gray, pad, constant_values=1.0); m = np.pad(mask, pad).astype(np.float32)
    if ht: g = halftone(g, seed=seed)
    ink, white = INK, PAPERW if tint is None else tint
    rgb = white[None, None] * g[..., None] + ink[None, None] * (1 - g[..., None])
    # rough scissor edge: dilate, then wobble the threshold with low-freq noise
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (edge * 2 + 1, edge * 2 + 1))
    dil = cv2.dilate((m > 0.5).astype(np.uint8), k).astype(np.float32)
    n = cv2.GaussianBlur(np.random.default_rng(seed + 5).normal(0, 1, m.shape).astype(np.float32), (0, 0), 6)
    dil = cv2.GaussianBlur(dil, (0, 0), 2.2) + n * 0.6
    dil = np.clip((dil - 0.5) * 6 + 0.5, 0, 1)
    edge_rgb = PAPERW
    body_a = np.clip(cv2.GaussianBlur(m, (0, 0), 0.8), 0, 1)
    out_rgb = edge_rgb[None, None] * (1 - body_a[..., None]) + rgb * body_a[..., None]
    out_a = np.maximum(dil, body_a)
    if shadow:
        sh = cv2.GaussianBlur(np.roll(np.roll(out_a, 7, 0), 5, 1), (0, 0), 6) * 0.32
        a = out_a + sh * (1 - out_a)
        rgb2 = (out_rgb * out_a[..., None] + np.array([40, 36, 30], np.float32) * (sh * (1 - out_a))[..., None]) / np.maximum(a, 1e-4)[..., None]
        return to_rgba(rgb2, a)
    return to_rgba(out_rgb, out_a)


# ------------------------------------------------------------------ paint blocks / paper sheets
def rough_poly(pts, seed, amp=6, n=14):
    r = np.random.default_rng(seed); out = []
    for i in range(len(pts)):
        a, b = np.array(pts[i], float), np.array(pts[(i + 1) % len(pts)], float)
        for t in np.linspace(0, 1, n, endpoint=False):
            p = a + (b - a) * t; nrm = np.array([-(b - a)[1], (b - a)[0]]); nrm /= (np.linalg.norm(nrm) + 1e-6)
            out.append(p + nrm * r.normal(0, amp * 0.5))
    return np.array(out)


def paint_block(w, h, seed, color=YEL, shape="rect", amp=9):
    """Poster-paint block: rough edge, dry-brush streaks, broken border."""
    pad = 30; Wd, Hd = w + pad * 2, h + pad * 2
    m = np.zeros((Hd, Wd), np.uint8)
    if shape == "disc":
        th = np.linspace(0, 2 * np.pi, 80, endpoint=False)
        pts = np.stack([Wd / 2 + w / 2 * np.cos(th), Hd / 2 + h / 2 * np.sin(th)], 1)
        r = np.random.default_rng(seed); pts += r.normal(0, amp * 0.4, pts.shape)
    else:
        pts = rough_poly([(pad, pad), (pad + w, pad), (pad + w, pad + h), (pad, pad + h)], seed, amp)
    cv2.fillPoly(m, [pts.astype(np.int32)], 1)
    m = m.astype(np.float32)
    r = np.random.default_rng(seed + 1)
    # streaks: noise smeared along a slightly tilted direction
    st = r.normal(0, 1, (Hd, Wd)).astype(np.float32)
    st = cv2.blur(st, (71, 3)); st /= st.std() + 1e-6
    ang = r.uniform(-8, 8); M = cv2.getRotationMatrix2D((Wd / 2, Hd / 2), ang, 1.15)
    st = cv2.warpAffine(st, M, (Wd, Hd), borderMode=cv2.BORDER_REFLECT)
    shade = 1 + 0.045 * st + 0.02 * cv2.GaussianBlur(r.normal(0, 1, (Hd, Wd)).astype(np.float32), (0, 0), 25) * 4
    rgb = np.asarray(color, np.float32)[None, None] * shade[..., None]
    # broken edge: erode alpha with streak noise near the border
    dist = cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 5)
    a = np.clip(dist / 5, 0, 1)
    nb = cv2.blur(r.normal(0, 1, (Hd, Wd)).astype(np.float32), (25, 2))
    a = np.where(dist < 14, np.clip(a * (1 + 0.9 * nb) - 0.15 * (nb < -0.6), 0, 1), a)
    # dry-brush specks of bare paper inside
    holes = (cv2.GaussianBlur(r.normal(0, 1, (Hd, Wd)).astype(np.float32), (0, 0), 1.2) > 0.62).astype(np.float32)
    a = a * (1 - holes * 0.55)
    return to_rgba(np.clip(rgb, 0, 255), np.clip(a, 0, 1))


def sheet(w, h, color, seed, shadow=True, deckle=2.5):
    pad = 26; Wd, Hd = w + pad * 2, h + pad * 2
    m = np.zeros((Hd, Wd), np.uint8)
    pts = rough_poly([(pad, pad), (pad + w, pad), (pad + w, pad + h), (pad, pad + h)], seed, deckle, 20)
    cv2.fillPoly(m, [pts.astype(np.int32)], 1); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.7)
    r = np.random.default_rng(seed)
    tex = 1 + 0.02 * cv2.GaussianBlur(r.normal(0, 1, (Hd, Wd)).astype(np.float32), (0, 0), 3) * 3 + r.normal(0, 0.01, (Hd, Wd))
    rgb = np.asarray(color, np.float32)[None, None] * tex[..., None]
    if not shadow: return to_rgba(rgb, m)
    sh = cv2.GaussianBlur(np.roll(np.roll(m, 8, 0), 6, 1), (0, 0), 7) * 0.3
    a = m + sh * (1 - m)
    rgb2 = (rgb * m[..., None] + np.array([40, 36, 30], np.float32) * (sh * (1 - m))[..., None]) / np.maximum(a, 1e-4)[..., None]
    return to_rgba(rgb2, a)


def grid_panel(w, h, seed, step=34):
    s = sheet(w, h, PAPERW, seed)
    pad = 26; ov = np.zeros(s.shape[:2], np.float32)
    for x in range(pad + 10, pad + w - 4, step): cv2.line(ov, (x, pad + 4), (x, pad + h - 4), 1.0 if (x - pad - 10) % (step * 5) == 0 else 0.5, 1)
    for y in range(pad + 10, pad + h - 4, step): cv2.line(ov, (pad + 4, y), (pad + w - 4, y), 1.0 if (y - pad - 10) % (step * 5) == 0 else 0.5, 1)
    ov *= 0.28 * (s[..., 3] > 0.9)
    s[..., :3] = s[..., :3] * (1 - ov[..., None]) + np.array([120, 112, 100], np.float32) * ov[..., None]
    return s


# ------------------------------------------------------------------ type
@functools.lru_cache(None)
def font(name, size):
    path = {"serif": "caslon.ttf", "serifb": "caslon.ttf", "italic": "caslon_i.ttf", "marker": "marker.ttf",
            "elite": "elite.ttf", "anton": "anton.ttf"}[name]
    f = ImageFont.truetype(F + path, size)
    if name == "serifb":
        try: f.set_variation_by_axes([700])
        except Exception: pass
    return f


@functools.lru_cache(4096)
def text_img(text, fname, size, color=(29, 28, 32), spacing=0, rough=True):
    """RGBA float image of a single line (letter-spaced if spacing)."""
    f = font(fname, size)
    if not text: return np.zeros((1, 1, 4), np.float32)
    widths = [f.getlength(c) for c in text] if spacing else None
    tw = int(sum(widths) + spacing * (len(text) - 1)) if spacing else int(f.getlength(text))
    asc, desc = f.getmetrics(); hh = asc + desc
    im = Image.new("L", (tw + 12, hh + 12), 0); d = ImageDraw.Draw(im)
    if spacing:
        x = 6
        for c, cw in zip(text, widths): d.text((x, 6), c, font=f, fill=255); x += cw + spacing
    else:
        d.text((6, 6), text, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255
    if rough:   # slight ink-on-paper roughness
        n = np.random.default_rng(len(text) * 31 + size).normal(0, 1, a.shape).astype(np.float32)
        a = np.clip(a * (1 - 0.12 * (cv2.GaussianBlur(n, (0, 0), 0.8) > 0.9)), 0, 1)
    return to_rgba(np.broadcast_to(np.asarray(color, np.float32), a.shape + (3,)), a)


def text_w(text, fname, size, spacing=0):
    f = font(fname, size)
    return f.getlength(text) + (spacing * (len(text) - 1) if spacing else 0)


def draw_text(canvas, text, x, y, fname, size, color=(29, 28, 32), spacing=0, n=None, anchor="lt", ang=0.0, opacity=1.0):
    """Draw text with its top-left at (x,y) (anchor 'mt' = centred). n = characters typed so far."""
    full = text_img(text, fname, size, tuple(color), spacing)
    if n is not None and n < len(text):
        if n <= 0: return
        part = text_img(text[:n], fname, size, tuple(color), spacing)
    else:
        part = full
    if anchor == "mt": x = x - full.shape[1] / 2
    if ang:
        img, dx, dy = transform(part, ang, 1)
        blend(canvas, img, x + dx - 6, y + dy - 6, opacity=opacity)
    else:
        blend(canvas, part, x - 6, y - 6, opacity=opacity)


RANSOM_STYLES = [("serifb", INK, BEIGE), ("anton", BEIGE, INK), ("serifb", YEL, INK), ("elite", BEIGE, INK), ("anton", INK, YEL)]


@functools.lru_cache(512)
def ransom_char(ch, size, idx, seed):
    r = np.random.default_rng(seed * 97 + idx)
    fname, bg, fg = RANSOM_STYLES[(idx * 3 + seed) % len(RANSOM_STYLES)]
    s = int(size * (0.88 + r.random() * 0.24))
    t = text_img(ch, fname, s, tuple(fg.tolist()), 0, False)
    th, tw = t.shape[:2]; px, py = int(s * 0.14), int(s * 0.04)
    w, h = tw + px * 2 - 12, th + py * 2 - 12
    piece = sheet(w, h, bg, seed * 13 + idx, shadow=True, deckle=2.0)
    blend_local(piece, t, 26 + px - 6, 26 + py - 6)
    return piece, float(r.uniform(-7, 7)), float(r.uniform(-8, 8))


def blend_local(dst, src, x, y):
    """Blend src onto an RGBA dst (keeps dst alpha max)."""
    h, w = src.shape[:2]; x, y = int(x), int(y)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x0 >= x1 or y0 >= y1: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]; d = dst[y0:y1, x0:x1]; a = s[..., 3:4]
    d[..., :3] = d[..., :3] * (1 - a) + s[..., :3] * a
    d[..., 3:4] = np.maximum(d[..., 3:4], a)


def ransom(canvas, text, x, y, size, f, start, seed=3, every=3, center=True):
    """Ransom-note word: one cut paper letter slapped down every `every` frames from `start`."""
    pieces = [ransom_char(c, size, i, seed) if c != " " else None for i, c in enumerate(text)]
    widths = [(p[0].shape[1] - 40) if p else size * 0.35 for p in pieces]
    total = sum(widths) + 4 * (len(text) - 1)
    cx = x - total / 2 if center else x
    for i, p in enumerate(pieces):
        at = start + i * every
        if p and f >= at:
            img, ang, dy = p
            sc = slap(f - at)
            place(canvas, img, cx + widths[i] / 2, y + dy, ang, sc)
        cx += widths[i] + 4


# ------------------------------------------------------------------ motion helpers
def slap(t):
    """Scale for a piece slapped down t frames ago (on twos)."""
    t = (t // 2) * 2
    return {0: 1.1, 2: 0.98}.get(t, 1.0) if t >= 0 else 0


def boil(key, f, amp=1.5, every=8):
    st = f // every; r = rng(key, st)
    return r.uniform(-amp, amp), r.uniform(-amp, amp), r.uniform(-amp * 0.25, amp * 0.25)


def ease(t):
    t = min(1, max(0, t)); return t * t * (3 - 2 * t)


def ease_out(t):
    t = min(1, max(0, t)); return 1 - (1 - t) ** 3


# ------------------------------------------------------------------ ink
def resample(pts, step=1.6):
    pts = np.asarray(pts, np.float32)
    seg = np.hypot(*np.diff(pts, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
    if L[-1] < 1: return pts[:1], L
    s = np.arange(0, L[-1], step)
    return np.stack([np.interp(s, L, pts[:, 0]), np.interp(s, L, pts[:, 1])], 1), s


def spline(ctrl, n=24):
    """Catmull-Rom through control points."""
    p = np.asarray(ctrl, np.float32)
    if len(p) == 2: return np.stack([np.linspace(p[0, 0], p[1, 0], n), np.linspace(p[0, 1], p[1, 1], n)], 1)
    p = np.vstack([p[0] * 2 - p[1], p, p[-1] * 2 - p[-2]]); out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(p[-2]); return np.array(out)


def ellipse_pts(cx, cy, rx, ry, start=-100, turns=1.12, rot=-6, n=90, wobble=0.05, seed=1):
    r = np.random.default_rng(seed); t = np.linspace(0, turns * 2 * np.pi, n) + math.radians(start)
    k = 1 + wobble * np.sin(t * 1.7 + r.uniform(0, 6)) + np.linspace(0, 0.08, n)
    x, y = rx * k * np.cos(t), ry * k * np.sin(t); a = math.radians(rot)
    return np.stack([cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)], 1)


def arrow_strokes(body, head=28, spread=0.48):
    """Body path + two short head strokes at the end."""
    b = np.asarray(body, np.float32); tip = b[-1]
    k = len(b) - 1
    while k > 0 and np.hypot(*(b[k] - tip)) < 22: k -= 1
    d = tip - b[k]; d /= np.linalg.norm(d) + 1e-6; ang = math.atan2(d[1], d[0])
    hs = []
    for s in (spread, -spread):
        a = ang + math.pi + s; hs.append(np.array([tip + np.array([math.cos(a), math.sin(a)]) * head, tip]))
    return [b] + hs


def ink(canvas, strokes, frac, f, weight=5.0, key="ink", color=INK, kind="marker", opacity=1.0, dashed=False, solid=False):
    """Draw felt-marker strokes revealed up to `frac` of their total length. Boils every 8 frames (3 variants)."""
    if frac <= 0: return
    seed = (f // 8) % 3
    res = [resample(s) for s in strokes]
    total = sum(r[1][-1] if len(r[1]) else 0 for r in res); budget = frac * total
    allp = np.vstack([r[0] for r in res]); x0, y0 = allp.min(0) - weight * 3 - 8; x1, y1 = allp.max(0) + weight * 3 + 8
    x0, y0 = int(max(0, x0)), int(max(0, y0)); x1, y1 = int(min(W, x1)), int(min(H, y1))
    if x1 <= x0 or y1 <= y0: return
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    for si, (pts, L) in enumerate(res):
        if budget <= 0: break
        n = int(np.searchsorted(L, budget)); budget -= (L[-1] if len(L) else 0)
        if n < 2: continue
        r = rng(key, si, seed)
        N = len(pts)
        ph = r.uniform(0, 6, 3)
        tt = np.arange(N) / 40.0
        jx = 1.3 * np.sin(tt * 1.3 + ph[0]) + 0.6 * np.sin(tt * 3.1 + ph[1])
        jy = 1.3 * np.sin(tt * 1.1 + ph[2]) + 0.6 * np.cos(tt * 2.7 + ph[0])
        wv = weight * (0.85 + 0.15 * np.sin(tt * 0.9 + ph[1]) + 0.08 * np.sin(tt * 4 + ph[2]))
        # taper the ends
        ramp = np.minimum(1, np.minimum(np.arange(N) + 3, N - np.arange(N) + 3) / 10.0)
        wv = wv * (0.55 + 0.45 * ramp)
        dash_on = np.ones(N, bool)
        if dashed:
            dash_on = (L % 46) < 27
        for k in range(n):
            if not dash_on[k]: continue
            cv2.circle(m, (int(pts[k, 0] + jx[k] - x0), int(pts[k, 1] + jy[k] - y0)), max(1, int(wv[k] / 2)), 1.0, -1, cv2.LINE_AA)
        # dry crayon pass with dropouts, slightly offset
        drop = r.random(N); m2 = np.zeros_like(m)
        for k in range(0, n, 2):
            if not dash_on[k] or drop[k] < 0.35: continue
            cv2.circle(m2, (int(pts[k, 0] - jx[k] * 1.6 - x0 + 1), int(pts[k, 1] - jy[k] * 1.6 - y0)), max(1, int(wv[k] * 0.32)), 0.85, -1, cv2.LINE_AA)
        m = np.maximum(m, m2)
    if kind == "highlight":
        m = cv2.GaussianBlur(m, (0, 0), 1.2)
        tex = 0.78 + 0.22 * cv2.blur(rng(key, "t").normal(0, 1, m.shape).astype(np.float32), (15, 2))
        a = np.clip(m * tex, 0, 1) * 0.85 * opacity
        rgba = to_rgba(np.broadcast_to(np.asarray(color, np.float32), m.shape + (3,)), a)
        blend(canvas, rgba, x0, y0, mode="multiply")
        return
    tex = 1.0 if solid else 1 - 0.18 * (rng(key, "g", seed).random(m.shape) > 0.86)
    a = np.clip(m, 0, 1) * tex * opacity
    rgba = to_rgba(np.broadcast_to(np.asarray(color, np.float32), m.shape + (3,)), a)
    blend(canvas, rgba, x0, y0)


def scribble_pts(cx, cy, w, h, turns=6, seed=1):
    r = np.random.default_rng(seed); pts = []
    for i in range(turns * 2 + 1):
        x = cx - w / 2 + (i % 2) * w + r.uniform(-w * .1, w * .1)
        y = cy - h / 2 + h * i / (turns * 2) + r.uniform(-4, 4)
        pts.append((x, y))
    return spline(pts, 10)
