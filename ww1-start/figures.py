"""Code-drawn pictures. Photos return (gray, mask, points); engravings return (gray, mask, points) on paper."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math
import numpy as np, cv2
from PIL import Image, ImageDraw

S = 2   # supersample


class Pic:
    """Grayscale painter: shapes are filled with a value field (constant or gradient), drawn in order."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = np.ones((h * S, w * S), np.float32); self.m = np.zeros((h * S, w * S), np.float32)
        yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32); self.xx, self.yy = xx / S, yy / S

    def shape(self, draw_fn, value, blur=0.6, into_mask=True, opacity=1.0):
        im = Image.new("L", (self.w * S, self.h * S), 0); d = ImageDraw.Draw(im)
        draw_fn(d, S)
        m = np.asarray(im, np.float32) / 255
        if blur: m = cv2.GaussianBlur(m, (0, 0), blur * S)
        v = value(self.xx, self.yy) if callable(value) else value
        m = m * opacity
        self.g = self.g * (1 - m) + v * m
        if into_mask: self.m = np.maximum(self.m, m)
        return m

    def poly(self, pts, value, **k):
        return self.shape(lambda d, s: d.polygon([(x * s, y * s) for x, y in pts], fill=255), value, **k)

    def ell(self, cx, cy, rx, ry, value, **k):
        return self.shape(lambda d, s: d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=255), value, **k)

    def line(self, pts, width, value, **k):
        k.setdefault("into_mask", False)
        return self.shape(lambda d, s: d.line([(x * s, y * s) for x, y in pts], fill=255, width=int(width * s), joint="curve"), value, **k)

    def shade(self, mask, field, amt):
        """Darken (amt>0) inside mask by a field 0..1."""
        self.g = np.clip(self.g - amt * field * mask, 0, 1)

    def grain_strokes(self, mask, n, length, value, width=1, seed=1, ang=None):
        r = np.random.default_rng(seed); im = Image.new("L", (self.w * S, self.h * S), 0); d = ImageDraw.Draw(im)
        ys, xs = np.nonzero(mask > 0.5)
        if not len(xs): return
        for i in r.integers(0, len(xs), n):
            x, y = xs[i] / S, ys[i] / S; a = r.uniform(0, math.pi) if ang is None else ang + r.normal(0, 0.25)
            l = r.uniform(.5, 1) * length
            d.line([(x * S, y * S), ((x + math.cos(a) * l) * S, (y + math.sin(a) * l) * S)], fill=255, width=int(width * S))
        m = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 0.5 * S) * mask
        self.g = self.g * (1 - m) + value * m

    def done(self):
        g = cv2.resize(self.g, (self.w, self.h), interpolation=cv2.INTER_AREA)
        m = cv2.resize(self.m, (self.w, self.h), interpolation=cv2.INTER_AREA)
        return np.clip(g, 0, 1), np.clip(m, 0, 1)


def lin(x0, y0, x1, y1, v0, v1):
    """Linear gradient value field from point 0 (v0) to point 1 (v1)."""
    def f(xx, yy):
        dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy
        t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / L2, 0, 1)
        return v0 + (v1 - v0) * t
    return f


def rad(cx, cy, r, v0, v1):
    def f(xx, yy):
        t = np.clip(np.hypot(xx - cx, yy - cy) / r, 0, 1)
        return v0 + (v1 - v0) * t
    return f


# =============================================================== the king (photo)
def king(mood="smug"):
    w, h = 760, 860; p = Pic(w, h)
    cx, hy = 380, 318
    # robe body with rounded shoulders
    p.poly([(60, 860), (95, 610), (150, 540), (250, 500), (510, 500), (610, 540), (665, 610), (700, 860)], lin(0, 500, 0, 860, 0.34, 0.2))
    p.ell(170, 600, 95, 85, lin(0, 520, 0, 690, 0.36, 0.28)); p.ell(590, 600, 95, 85, lin(0, 520, 0, 690, 0.36, 0.28))
    for x0 in (180, 260, 500, 590):
        p.line([(x0, 660), (x0 + 10, 760), (x0 - 6, 860)], 14, 0.12, blur=6)
    # inner tunic + buttons
    p.poly([(330, 540), (430, 540), (452, 860), (308, 860)], lin(0, 540, 0, 860, 0.55, 0.42))
    for y in range(620, 860, 60): p.ell(380, y, 9, 9, 0.85)
    # ermine cape draped over the shoulders, scalloped hem
    hem = [(130, 585)]
    for k in range(13):
        x = 130 + k * 38.5; hem += [(x + 19, 612 + (8 if k % 2 else 0)), (x + 38.5, 590)]
    cape = [(150, 540), (240, 492), (330, 470), (430, 470), (520, 492), (610, 540), (630, 588)] + hem[::-1]
    p.poly(cape, lin(0, 470, 0, 610, 0.95, 0.78))
    p.poly([(320, 476), (440, 476), (420, 545), (380, 560), (340, 545)], lin(0, 476, 0, 560, 0.45, 0.3))
    r = np.random.default_rng(3)
    for _ in range(30):
        x, y = r.uniform(165, 600), r.uniform(505, 585)
        if 315 < x < 445 and y < 560: continue
        p.poly([(x - 4, y - 6), (x + 4, y - 6), (x, y + 10)], 0.08)
    # neck
    p.poly([(335, 400), (425, 400), (420, 480), (340, 480)], 0.55)
    # hair sides (curls)
    for side in (-1, 1):
        for i, (dx, dy, rr) in enumerate([(112, -40, 34), (122, 0, 36), (118, 42, 34), (104, 82, 30), (86, 116, 26)]):
            p.ell(cx + side * dx, hy + dy, rr, rr * 1.05, rad(cx + side * dx - 8, hy + dy - 10, rr * 1.3, 0.62, 0.35))
    # face
    face = p.ell(cx, hy, 104, 128, lambda xx, yy: 0.74 - 0.16 * np.clip((xx - cx + 30) / 140, 0, 1) - 0.06 * np.clip((yy - hy) / 128, 0, 1))
    # beard
    beard = p.poly([(282, 330), (300, 420), (340, 470), (380, 486), (420, 470), (460, 420), (478, 330), (452, 360), (420, 395), (380, 402), (340, 395), (308, 360)],
                   lin(0, 340, 0, 486, 0.42, 0.28))
    p.grain_strokes(beard, 260, 14, 0.15, 1, seed=4, ang=math.pi / 2)
    # mustache
    p.poly([(338, 380), (360, 368), (380, 374), (400, 368), (424, 380), (412, 392), (380, 386), (348, 392)], 0.22)
    # mouth
    if mood == "smug":
        p.line([(352, 403), (372, 408), (396, 404), (414, 394)], 4, 0.1)
    else:
        p.line([(350, 412), (366, 403), (394, 403), (412, 413)], 4, 0.1)
    # nose
    p.poly([(372, 300), (366, 352), (380, 362), (396, 352), (388, 300)], lambda xx, yy: 0.68 - 0.12 * np.clip((xx - 372) / 24, 0, 1))
    p.line([(366, 352), (374, 358)], 3, 0.25); p.line([(386, 358), (396, 352)], 3, 0.25)
    # eyes
    for side in (-1, 1):
        ex, ey = cx + side * 42, 290
        p.ell(ex, ey, 17, 8, 0.93)
        look = 0 if mood == "smug" else 5
        p.ell(ex + side * 2, ey + 1 + look * 0.4, 6.5, 6.5, 0.08)
        if mood == "smug":   # heavy lid
            p.poly([(ex - 19, ey - 1), (ex + 19, ey - 1), (ex + 19, ey - 12), (ex - 19, ey - 12)], 0.6, blur=1)
            p.line([(ex - 19, ey - 1), (ex + 19, ey - 1)], 3, 0.18)
        else:
            p.line([(ex - 18, ey - 7), (ex, ey - 10), (ex + 18, ey - 7)], 3, 0.2)
        # brows
        if mood == "smug":
            by = 258 if side == -1 else 252
            p.line([(ex - 24, by + 4), (ex, by - 4 - (6 if side == 1 else 0)), (ex + 24, by + 2)], 9, 0.25)
        else:
            p.line([(ex - side * 24, 246), (ex + side * 22, 258)], 9, 0.25)
        p.ell(ex, ey + 22, 18, 6, 0.6, opacity=0.4, blur=4, into_mask=False)
    # crown
    band = p.poly([(282, 168), (478, 168), (472, 214), (288, 214)], lin(282, 0, 478, 0, 0.88, 0.55))
    for i, x in enumerate([295, 338, 380, 422, 465]):
        top = 92 if i == 2 else 112
        p.poly([(x - 20, 172), (x, top), (x + 20, 172)], lin(x - 20, 0, x + 20, 0, 0.9, 0.55))
        p.ell(x, top - 4, 9, 9, 0.92)
        p.ell(x - 2, top - 6, 3, 3, 1.0, into_mask=False)
    p.poly([(372, 92), (388, 92), (388, 76), (372, 76)], 0.85); p.poly([(366, 80), (394, 80), (394, 88), (366, 88)], 0.85)
    for x in (305, 345, 380, 415, 455):
        p.ell(x, 191, 10, 12, 0.15); p.ell(x - 3, 187, 3, 3, 0.8, into_mask=False)
    p.line([(286, 206), (474, 206)], 2, 0.4)
    g, m = p.done()
    return g, m, {"face": (380, 318), "crown": (380, 150), "mouth": (382, 404), "chest": (380, 650)}


# =============================================================== fish (photo)
def fish():
    w, h = 640, 400; p = Pic(w, h)
    # tail
    p.poly([(470, 200), (620, 80), (590, 200), (625, 320)], lin(470, 0, 625, 0, 0.5, 0.3))
    for k in range(6): p.line([(490, 200), (600, 95 + k * 42)], 2, 0.25)
    # fins
    p.poly([(230, 92), (300, 30), (380, 50), (400, 100)], lin(0, 30, 0, 100, 0.35, 0.55))
    p.poly([(260, 300), (300, 360), (360, 345), (360, 300)], 0.45)
    body = p.ell(285, 200, 225, 118, lambda xx, yy: 0.35 + 0.5 * np.clip((yy - 90) / 220, 0, 1))
    # scales
    r = np.random.default_rng(2)
    for row in range(-3, 4):
        for col in range(0, 9):
            x = 170 + col * 38 + (row % 2) * 19; y = 200 + row * 30
            if ((x - 285) / 225) ** 2 + ((y - 200) / 118) ** 2 < 0.8:
                p.shape(lambda d, s, x=x, y=y: d.arc([(x - 18) * s, (y - 18) * s, (x + 18) * s, (y + 18) * s], 300, 60, fill=255, width=int(2.4 * s)), 0.2, into_mask=False)
    # gill
    p.shape(lambda d, s: d.arc([110 * s, 120 * s, 200 * s, 290 * s], 290, 70, fill=255, width=int(5 * s)), 0.2, into_mask=False)
    # eye
    p.ell(118, 165, 30, 30, 0.95); p.ell(124, 166, 15, 15, 0.05); p.ell(119, 159, 5, 5, 1.0, into_mask=False)
    # happy mouth
    p.shape(lambda d, s: d.arc([66 * s, 186 * s, 116 * s, 232 * s], 20, 160, fill=255, width=int(5 * s)), 0.08, into_mask=False)
    # pectoral fin
    p.poly([(215, 215), (275, 250), (250, 280), (205, 245)], 0.6)
    g, m = p.done()
    return g, m, {"face": (115, 185), "body": (300, 200)}


# =============================================================== small props (photos)
def tea_chest():
    w, h = 380, 330; p = Pic(w, h)
    front = p.poly([(30, 120), (250, 120), (250, 315), (30, 315)], lin(30, 0, 250, 0, 0.72, 0.58))
    top = p.poly([(30, 120), (130, 40), (350, 40), (250, 120)], lin(0, 40, 0, 120, 0.9, 0.8))
    side = p.poly([(250, 120), (350, 40), (350, 235), (250, 315)], lin(250, 0, 350, 0, 0.45, 0.32))
    for y in (168, 216, 264): p.line([(32, y), (248, y)], 2, 0.35)
    for t in (0.33, 0.66): p.line([(30 + 100 * t, 120 - 80 * t), (250 + 100 * t, 120 - 80 * t)], 2, 0.6)
    p.grain_strokes(front, 160, 30, 0.5, 1, seed=8, ang=0)
    for (a, b) in [((30, 130), (250, 130)), ((30, 305), (250, 305))]: p.line([a, b], 10, 0.25)
    for x, y in [(42, 130), (238, 130), (42, 305), (238, 305), (140, 130), (140, 305)]: p.ell(x, y, 4, 4, 0.9, into_mask=False)
    # stencilled diamond mark (no letters)
    p.poly([(140, 180), (185, 218), (140, 256), (95, 218)], 0.42, opacity=0.8, into_mask=False)
    p.poly([(140, 196), (166, 218), (140, 240), (114, 218)], 0.66, into_mask=False)
    g, m = p.done(); return g, m, {"c": (190, 180)}


def teacup():
    w, h = 320, 220; p = Pic(w, h)
    p.ell(160, 185, 150, 30, lin(0, 160, 0, 215, 0.9, 0.6))
    p.ell(160, 180, 100, 16, 0.55, into_mask=False)
    p.shape(lambda d, s: d.ellipse([228 * s, 70 * s, 300 * s, 150 * s], outline=255, width=int(14 * s)), 0.7)
    p.shape(lambda d, s: d.chord([60 * s, -10 * s, 260 * s, 190 * s], 0, 180, fill=255), lin(60, 0, 260, 0, 0.92, 0.62))
    p.poly([(60, 82), (260, 82), (260, 92), (60, 92)], 0.92)
    p.ell(160, 88, 100, 20, 0.95); p.ell(160, 90, 88, 14, 0.25)
    for x in range(85, 245, 32): p.ell(x, 130, 9, 9, 0.35, into_mask=False)
    p.line([(72, 112), (248, 112)], 3, 0.45)
    g, m = p.done(); return g, m, {}


def quill():
    w, h = 460, 170; p = Pic(w, h)
    pts = [(30, 150), (120, 105), (240, 55), (360, 20), (440, 10), (400, 40), (300, 95), (180, 140), (60, 160)]
    v = p.poly(pts, lin(30, 150, 440, 10, 0.55, 0.9))
    for k in range(30):
        t = k / 30; x, y = 60 + 370 * t, 150 - 135 * t
        p.line([(x, y), (x + 30 - 10 * t, y - 26 + 10 * t)], 1.4, 0.3)
        p.line([(x, y), (x + 14, y + 20 - 8 * t)], 1.4, 0.35)
    p.line([(20, 160), (440, 12)], 3, 0.25)
    p.poly([(4, 168), (30, 150), (40, 162)], 0.1)
    g, m = p.done(); return g, m, {}


def drum():
    w, h = 300, 300; p = Pic(w, h)
    p.poly([(40, 90), (260, 90), (260, 250), (40, 250)], lin(40, 0, 260, 0, 0.7, 0.4))
    p.ell(150, 250, 110, 28, 0.4)
    p.ell(150, 90, 110, 28, lin(0, 62, 0, 118, 0.95, 0.82))
    p.line([(42, 104), (258, 104)], 10, 0.3); p.line([(42, 238), (258, 238)], 10, 0.3)
    for k in range(7):
        x = 50 + k * 32; p.line([(x, 108), (x + 16, 234), (x + 32, 108)], 3, 0.92)
    for a, b in [((70, 20), (200, 120)), ((240, 12), (120, 116))]:
        p.line([a, b], 9, 0.55, into_mask=True); p.ell(a[0], a[1], 10, 10, 0.75)
    g, m = p.done(); return g, m, {}


# =============================================================== engraving: the 13 colonies
LON0, LON1, LAT0, LAT1 = -85.5, -63.5, 29.0, 47.5
MW, MH = 820, 840


def proj(lon, lat):
    return ((lon - LON0) / (LON1 - LON0) * MW, (LAT1 - lat) / (LAT1 - LAT0) * MH)


COAST = [(-66.9, 44.8), (-68.0, 44.4), (-69.1, 44.0), (-70.2, 43.6), (-70.7, 43.1), (-70.6, 42.65), (-71.0, 42.35), (-70.6, 42.0),
         (-70.0, 42.05), (-69.95, 41.7), (-70.5, 41.55), (-71.2, 41.5), (-71.9, 41.3), (-72.9, 41.25), (-73.7, 40.95), (-74.0, 40.6),
         (-74.05, 40.1), (-74.4, 39.4), (-74.95, 38.95), (-75.5, 39.35), (-75.3, 38.75), (-75.05, 38.4), (-75.4, 37.9), (-75.95, 37.15),
         (-76.3, 37.0), (-75.95, 36.6), (-75.5, 35.5), (-75.6, 35.2), (-76.5, 34.7), (-77.9, 33.9), (-78.6, 33.8), (-79.2, 33.2),
         (-79.95, 32.7), (-80.9, 32.05), (-81.2, 31.5), (-81.45, 30.7), (-81.45, 30.0), (-81.2, 29.2)]
WEST = [(-81.2, 29.2), (-85.5, 29.2), (-85.5, 47.5), (-66.9, 47.5)]
COLONY_W = [(-81.45, 30.6), (-83.1, 34.9), (-83.6, 36.5), (-80.5, 39.7), (-80.5, 42.0), (-79.8, 42.3), (-79.0, 43.3), (-76.5, 43.5),
            (-74.7, 45.0), (-71.5, 45.0), (-70.9, 45.3), (-69.2, 47.3), (-67.8, 47.1), (-66.9, 44.8)]
BORDERS = [
    [(-70.8, 42.85), (-71.3, 42.7), (-72.5, 42.73)], [(-72.5, 42.73), (-72.5, 45.0)],          # NH
    [(-71.4, 41.9), (-71.8, 42.0), (-73.5, 42.05)], [(-71.8, 41.35), (-71.8, 42.0)],           # MA/CT, RI/CT
    [(-73.65, 41.0), (-73.5, 42.05)], [(-75.3, 42.0), (-79.8, 42.0)],                          # CT/NY, NY/PA
    [(-74.7, 41.35), (-75.1, 40.6), (-75.55, 39.75)], [(-75.8, 39.72), (-80.5, 39.72)],        # NJ/PA, Mason-Dixon
    [(-75.75, 39.72), (-75.7, 38.45), (-75.05, 38.45)], [(-76.3, 38.0), (-77.2, 38.6), (-77.5, 38.9), (-79.5, 39.5)],   # DE/MD, Potomac
    [(-75.9, 36.55), (-83.6, 36.55)], [(-78.55, 33.85), (-80.8, 35.1), (-83.1, 35.2)],         # VA/NC, NC/SC
    [(-80.9, 32.05), (-82.0, 33.2), (-82.6, 34.1), (-83.1, 35.0)], [(-73.5, 42.05), (-73.3, 45.0)],   # SC/GA, NY/NH grants
]
CITIES = {"boston": (-71.06, 42.36), "newyork": (-74.0, 40.71), "philly": (-75.16, 39.95), "charleston": (-79.93, 32.78)}


def colonies_map():
    w, h = MW, MH; S2 = 2
    land = np.zeros((h * S2, w * S2), np.uint8)
    cv2.fillPoly(land, [(np.array([proj(*p) for p in COAST + WEST]) * S2).astype(np.int32)], 1)
    col = np.zeros_like(land)
    cv2.fillPoly(col, [(np.array([proj(*p) for p in COAST[:-2] + [(-81.45, 30.6)] + COLONY_W[1:]]) * S2).astype(np.int32)], 1)
    col &= land
    ink = np.zeros((h * S2, w * S2), np.float32)
    # sea: coast-parallel engraved lines + horizontal wavy lines
    dist = cv2.distanceTransform((1 - land).astype(np.uint8), cv2.DIST_L2, 5) / S2
    for d0, wd in [(4, 1.3), (9, 1.0), (15, 0.8), (23, 0.6)]:
        ink = np.maximum(ink, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * (dist > 0) * 0.9)
    yy, xx = np.mgrid[0:h * S2, 0:w * S2].astype(np.float32) / S2
    wav = np.abs(((yy + 2.2 * np.sin(xx / 23)) % 11) - 5.5) < 0.55
    ink = np.maximum(ink, wav * (dist > 30) * 0.6)
    # colonies: dense cross-hatch; other land: light single hatch
    h1 = (np.abs(((xx + yy) % 7) - 3.5) < 0.65); h2 = (np.abs(((xx - yy) % 7) - 3.5) < 0.6)
    ink = np.maximum(ink, col * (h1 | h2) * 0.75)
    other = land * (1 - col)
    ink = np.maximum(ink, other * (np.abs(((xx + yy * 0.3) % 12) - 6) < 0.5) * 0.35)
    im = Image.fromarray((ink * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    def pl(pts, wd, dashed=False):
        q = [(x * S2, y * S2) for x, y in (proj(*p) for p in pts)]
        if not dashed: d.line(q, fill=255, width=int(wd * S2), joint="curve"); return
        res = np.array(q); seg = np.hypot(*np.diff(res, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
        s = np.arange(0, L[-1], 1.0); px, py = np.interp(s, L, res[:, 0]), np.interp(s, L, res[:, 1]); on = (s % 22) < 12
        for i in range(1, len(s)):
            if on[i]: d.line([(px[i - 1], py[i - 1]), (px[i], py[i])], fill=255, width=int(wd * S2))
    pl(COAST, 3.2)
    for b in BORDERS: pl(b, 2.0, dashed=True)
    pl(COLONY_W, 2.2, dashed=True)
    # compass rose in the ocean
    cx, cy, R = 650 * S2, 640 * S2, 70 * S2
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=255, width=2 * S2)
    d.ellipse([cx - R * .8, cy - R * .8, cx + R * .8, cy + R * .8], outline=255, width=S2)
    for k in range(8):
        a = k * math.pi / 4; rr = R * (1.25 if k % 2 == 0 else 0.8)
        tip = (cx + math.cos(a) * rr, cy + math.sin(a) * rr)
        l = (cx + math.cos(a + 0.35) * R * .2, cy + math.sin(a + 0.35) * R * .2); r_ = (cx + math.cos(a - 0.35) * R * .2, cy + math.sin(a - 0.35) * R * .2)
        d.polygon([tip, l, (cx, cy)], fill=255); d.line([tip, r_, (cx, cy)], fill=255, width=S2)
    for c in CITIES.values():
        x, y = proj(*c); d.ellipse([(x - 6) * S2, (y - 6) * S2, (x + 6) * S2, (y + 6) * S2], fill=255)
    # frame border
    d.rectangle([10 * S2, 10 * S2, (w - 10) * S2, (h - 10) * S2], outline=255, width=3 * S2)
    d.rectangle([18 * S2, 18 * S2, (w - 18) * S2, (h - 18) * S2], outline=255, width=1 * S2)
    ink = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    gray = 1 - ink * 0.92
    pts = {k: proj(*v) for k, v in CITIES.items()}
    return gray, np.ones((h, w), np.float32), pts


# =============================================================== engraving: the breakup letter
def squiggle_line(d, x0, x1, y, size, r, S2, width=1.6, gaps=True):
    x = x0; pts = []
    while x < x1:
        wl = r.uniform(25, 70) * size / 10 if gaps else (x1 - x0)
        xe = min(x1, x + wl); n = max(3, int((xe - x) / (size * 0.45)))
        xs = np.linspace(x, xe, n)
        ys = y + np.sin(np.linspace(0, n * 2.1, n) + r.uniform(0, 6)) * size * 0.32 + r.normal(0, size * 0.08, n)
        for k in range(n):
            if r.random() < 0.18: ys[k] = y - size * 0.8   # ascenders
        d.line([(a * S2, b * S2) for a, b in zip(xs, ys)], fill=255, width=max(1, int(width * S2)), joint="curve")
        x = xe + size * 0.7


def declaration():
    w, h = 700, 860; S2 = 2
    im = Image.new("L", (w * S2, h * S2), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(12)
    # heading: two big ornate lines
    for i, (y, sz) in enumerate([(70, 26), (120, 30)]):
        squiggle_line(d, 90 + i * 20, w - 90 - i * 20, y, sz, r, S2, width=3.2)
    # body text block
    for k in range(26):
        y = 190 + k * 17.5
        squiggle_line(d, 56, w - 56 - (r.uniform(0, 200) if k % 7 == 6 else 0), y, 7.5, r, S2, width=1.2)
    # signatures in columns, with one big signature in the middle
    sig_y = 680
    big = [(240, 668), (262, 640), (280, 676), (300, 642), (318, 680), (342, 646), (360, 682), (392, 650), (420, 686), (450, 660), (470, 672), (430, 700), (260, 698)]
    d.line([(x * S2, y * S2) for x, y in big], fill=255, width=int(4 * S2), joint="curve")
    for col in range(5):
        for row in range(5):
            x = 60 + col * 128; y = sig_y + 40 + row * 24
            if 210 < x < 480 and row < 1: continue
            squiggle_line(d, x, x + r.uniform(60, 100), y, 8, r, S2, width=1.3, gaps=False)
    ink = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    # aged paper: stains, darker edges, rolled top/bottom shading
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = np.minimum.reduce([xx, w - xx, yy, h - yy])
    stain = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 40); stain /= stain.std()
    tone = 0.97 - 0.10 * np.clip(1 - edge / 60, 0, 1) - 0.035 * np.clip(stain, -1, 2)
    roll = 0.12 * (np.clip(1 - yy / 26, 0, 1) + np.clip(1 - (h - yy) / 26, 0, 1))
    gray = np.clip(tone - roll - ink * 0.85, 0, 1)
    # hatch shading on the rolls (engraving style)
    hat = (np.abs((xx % 6) - 3) < 0.7) & ((yy < 26) | (yy > h - 26))
    gray = np.where(hat, gray * 0.55, gray)
    return gray, np.ones((h, w), np.float32), {"sig": (355, 668), "head": (350, 95), "body": (350, 400)}


# =============================================================== Alaska story props (photos)
def crown():
    w, h = 360, 260; p = Pic(w, h)
    band = p.poly([(50, 170), (310, 170), (300, 236), (60, 236)], lin(50, 0, 310, 0, 0.88, 0.5))
    for i, x in enumerate([60, 120, 180, 240, 300]):
        top = 30 if i == 2 else 62
        p.poly([(x - 30, 176), (x, top), (x + 30, 176)], lin(x - 30, 0, x + 30, 0, 0.92, 0.5))
        p.ell(x, top - 6, 13, 13, 0.95); p.ell(x - 3, top - 9, 4, 4, 1.0, into_mask=False)
    p.poly([(60, 150), (300, 150), (304, 178), (56, 178)], lin(0, 150, 0, 178, 0.35, 0.22))
    for x in (85, 135, 180, 225, 275):
        p.ell(x, 203, 14, 17, 0.15); p.ell(x - 4, 197, 4, 4, 0.85, into_mask=False)
    p.line([(58, 226), (302, 226)], 3, 0.35)
    g, m = p.done(); return g, m, {}


def money_bag(empty=True):
    w, h = 300, 340; p = Pic(w, h)
    if empty:   # limp, nearly flat sack
        body = p.poly([(40, 330), (30, 250), (70, 190), (120, 160), (180, 160), (235, 195), (270, 260), (262, 330)], lin(30, 0, 270, 0, 0.78, 0.45))
    else:
        body = p.ell(150, 230, 125, 105, lin(30, 0, 270, 0, 0.8, 0.45))
    p.poly([(115, 165), (100, 90), (130, 110), (150, 80), (172, 110), (200, 88), (186, 165)], lin(0, 80, 0, 165, 0.82, 0.55))
    p.line([(108, 160), (194, 160)], 12, 0.22)
    p.grain_strokes(body, 120, 26, 0.55, 1, seed=6, ang=1.4)
    p.line([(70, 300), (120, 290), (180, 296), (240, 305)], 3, 0.35)
    g, m = p.done(); return g, m, {}


def flag(down=False):
    """A plain three-band flag on a pole (no emblem)."""
    w, h = 380, 520; p = Pic(w, h)
    p.poly([(40, 20), (52, 20), (52, 520), (40, 520)], lin(40, 0, 52, 0, 0.75, 0.35))
    p.ell(46, 16, 12, 12, 0.85)
    y0 = 300 if down else 40
    for k, v in enumerate([0.94, 0.5, 0.26]):
        y = y0 + k * 62
        wave = [(52, y), (180, y - 10), (330, y + 6), (330, y + 62 + 6), (180, y + 62 - 10), (52, y + 62)]
        p.poly(wave, v)
    p.line([(52, y0), (180, y0 - 10), (330, y0 + 6), (330, y0 + 192), (180, y0 + 176), (52, y0 + 186)], 3, 0.2)
    g, m = p.done(); return g, m, {}


def gold_pan():
    w, h = 380, 230; p = Pic(w, h)
    p.ell(190, 120, 180, 100, lin(0, 20, 0, 220, 0.55, 0.3))
    p.ell(190, 112, 150, 78, lin(0, 40, 0, 190, 0.35, 0.6))
    r = np.random.default_rng(9)
    for _ in range(9):
        x, y = r.uniform(110, 270), r.uniform(85, 150); rr = r.uniform(9, 17)
        pts = [(x + math.cos(a) * rr * r.uniform(.7, 1.2), y + math.sin(a) * rr * r.uniform(.7, 1.1)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
        p.poly(pts, rad(x - 4, y - 4, rr * 1.4, 0.95, 0.55))
    g, m = p.done(); return g, m, {}


def derrick():
    w, h = 300, 520; p = Pic(w, h)
    L, R, T = (30, 510), (270, 510), (150, 30)
    for a, b in [(L, T), (R, T)]: p.line([a, b], 12, 0.25, into_mask=True)
    for k in range(1, 7):
        y = 510 - k * 70; t = (510 - y) / 480
        xl, xr = 30 + 120 * t, 270 - 120 * t
        p.line([(xl, y), (xr, y)], 6, 0.3, into_mask=True)
        y2 = y + 70; t2 = (510 - y2) / 480; xl2, xr2 = 30 + 120 * t2, 270 - 120 * t2
        p.line([(xl, y), (xr2, y2)], 4, 0.4, into_mask=True); p.line([(xr, y), (xl2, y2)], 4, 0.4, into_mask=True)
    p.poly([(120, 20), (180, 20), (180, 46), (120, 46)], 0.2)
    # oil gusher
    p.poly([(140, 30), (110, -20), (150, 0), (190, -20), (160, 30)], 0.1)
    p.poly([(10, 500), (290, 500), (290, 520), (10, 520)], 0.3)
    g, m = p.done(); return g, m, {}


def coin(seed=1):
    w, h = 170, 170; p = Pic(w, h)
    p.ell(85, 85, 78, 78, lin(0, 0, 170, 170, 0.92, 0.5))
    p.ell(85, 85, 62, 62, lin(0, 0, 170, 170, 0.75, 0.55))
    p.shape(lambda d, s: d.ellipse([30 * s, 30 * s, 140 * s, 140 * s], outline=255, width=int(3 * s)), 0.4, into_mask=False)
    p.shape(lambda d, s: d.text((62 * s, 52 * s), "2", fill=255, font=__import__("lib").font("serifb", 64 * s)), 0.3, into_mask=False)
    g, m = p.done(); return g, m, {}


def clock(hour=4, minute=0):
    w, h = 260, 260; p = Pic(w, h)
    p.ell(130, 130, 120, 120, lin(0, 0, 260, 260, 0.5, 0.25))
    p.ell(130, 130, 100, 100, 0.95)
    for k in range(12):
        a = k * math.pi / 6; r0 = 82 if k % 3 else 72
        p.line([(130 + math.cos(a) * r0, 130 + math.sin(a) * r0), (130 + math.cos(a) * 94, 130 + math.sin(a) * 94)], 5 if k % 3 == 0 else 3, 0.2)
    a4 = math.radians((hour + minute / 60) * 30 - 90); am = math.radians(minute * 6 - 90)
    p.line([(130, 130), (130 + math.cos(a4) * 55, 130 + math.sin(a4) * 55)], 11, 0.1)   # hour hand
    p.line([(130, 130), (130 + math.cos(am) * 80, 130 + math.sin(am) * 80)], 7, 0.1)   # minute hand
    p.ell(130, 130, 10, 10, 0.1)
    g, m = p.done(); return g, m, {}


# =============================================================== Tordesillas story props (photos)
def caravel():
    """A small three-masted caravel, side view, bow to the right."""
    w, h = 520, 480; p = Pic(w, h)
    hull = [(40, 330), (480, 318), (455, 370), (410, 410), (110, 412), (70, 380)]
    p.poly(hull, lin(0, 318, 0, 412, 0.42, 0.18))
    p.poly([(40, 330), (130, 328), (128, 296), (36, 300)], 0.35)        # stern castle
    for k in range(4): p.line([(70, 345 + k * 16), (440, 338 + k * 16)], 2, 0.12)
    for x, top in [(150, 70), (270, 40), (390, 110)]:
        p.line([(x, 330), (x, top)], 8, 0.15, into_mask=True)
    # square sails on the first two masts, a lateen on the third
    p.poly([(95, 95), (205, 95), (215, 170), (198, 250), (102, 250), (85, 170)], lin(85, 0, 215, 0, 0.95, 0.7))
    p.poly([(205, 70), (335, 70), (348, 160), (330, 260), (210, 260), (192, 160)], lin(192, 0, 348, 0, 0.97, 0.72))
    p.poly([(390, 112), (470, 300), (300, 300)], lin(300, 0, 470, 0, 0.92, 0.66))
    for y in (130, 190): p.line([(200, y), (340, y)], 2, 0.55)
    p.line([(480, 318), (515, 250)], 5, 0.2, into_mask=True)            # bowsprit
    p.ell(270, 34, 10, 10, 0.2)
    p.poly([(270, 30), (300, 38), (270, 46)], 0.3)                       # pennant
    g, m = p.done(); return g, m, {"bow": (480, 320)}


def pope():
    """A generic pope: white robe, red-less cape (gray), three-tier tiara."""
    w, h = 700, 900; p = Pic(w, h); cx, hy = 350, 400
    p.poly([(50, 900), (90, 660), (160, 590), (540, 590), (610, 660), (650, 900)], lin(0, 590, 0, 900, 0.9, 0.7))
    p.poly([(120, 640), (220, 560), (480, 560), (580, 640), (560, 760), (140, 760)], lin(0, 560, 0, 760, 0.45, 0.3))   # mozzetta
    p.poly([(320, 600), (380, 600), (372, 900), (328, 900)], 0.62)                                                      # stole
    for y in range(640, 900, 52): p.ell(350, y, 8, 8, 0.25)
    p.poly([(310, 480), (390, 480), (385, 570), (315, 570)], 0.6)
    p.ell(cx, hy, 100, 122, lambda xx, yy: 0.76 - 0.16 * np.clip((xx - cx + 30) / 140, 0, 1))
    p.poly([(332, 380), (326, 432), (350, 444), (372, 432), (366, 380)], lambda xx, yy: 0.68 - 0.12 * np.clip((xx - 330) / 40, 0, 1))
    p.line([(318, 476), (350, 482), (384, 474)], 4, 0.15)
    for side in (-1, 1):
        ex = cx + side * 40
        p.ell(ex, 372, 16, 8, 0.93); p.ell(ex, 374, 6, 6, 0.08)
        p.line([(ex - 20, 350), (ex + 20, 348)], 7, 0.35)
        p.ell(cx + side * 98, 410, 16, 28, 0.66)
    # tiara: beehive with three crowns
    p.poly([(262, 300), (438, 300), (420, 160), (390, 90), (350, 70), (310, 90), (280, 160)], lin(262, 0, 438, 0, 0.95, 0.6))
    for y, hw in [(292, 90), (230, 80), (165, 66)]:
        p.poly([(350 - hw, y), (350 + hw, y), (350 + hw - 4, y - 22), (350 - hw + 4, y - 22)], lin(0, y - 22, 0, y, 0.4, 0.22))
        for k in range(-3, 4): p.ell(350 + k * hw / 3.5, y - 28, 7, 9, 0.35)
    p.ell(350, 58, 14, 14, 0.5); p.line([(350, 44), (350, 6)], 7, 0.3, into_mask=True); p.line([(334, 22), (366, 22)], 7, 0.3, into_mask=True)
    g, m = p.done(); return g, m, {"face": (350, 400), "hat": (350, 120)}


def bull():
    """A papal bull: a written sheet with a lead seal hanging on cords."""
    w, h = 560, 700; S2 = 2
    im = Image.new("L", (w * S2, h * S2), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(31)
    squiggle_line(d, 70, w - 70, 70, 30, r, S2, width=3.4)
    for k in range(18): squiggle_line(d, 50, w - 50 - (r.uniform(0, 160) if k % 6 == 5 else 0), 130 + k * 17, 7.5, r, S2, width=1.2)
    for x in (250, 310): d.line([(x * S2, 440 * S2), (280 * S2, 560 * S2)], fill=255, width=int(3 * S2))
    ink = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sheet = (yy < 450).astype(np.float32)
    edge = np.minimum.reduce([xx, w - xx, yy, 450 - yy])
    stain = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 30); stain /= stain.std()
    tone = 0.96 - 0.10 * np.clip(1 - edge / 50, 0, 1) - 0.035 * np.clip(stain, -1, 2)
    fold = (np.abs(yy - 410) < 2) * 0.15
    gray = np.where(sheet > 0, np.clip(tone - fold - ink * 0.85, 0, 1), 1.0)
    seal = np.hypot(xx - 280, yy - 600) < 70
    rim = np.abs(np.hypot(xx - 280, yy - 600) - 56) < 3
    sg = 0.55 - 0.25 * np.clip((xx - 220) / 120, 0, 1) - 0.25 * rim
    gray = np.where(seal, sg, gray)
    cord = ink * (yy >= 440)
    gray = np.where((yy >= 450) & ~seal, 1 - cord * 0.8, gray)
    mask = np.clip(sheet + seal + cord * (yy >= 450), 0, 1).astype(np.float32)
    return gray, mask, {"seal": (280, 600), "body": (280, 220)}


def astrolabe():
    w, h = 320, 380; p = Pic(w, h)
    p.ell(160, 210, 150, 150, lin(0, 60, 320, 360, 0.82, 0.4))
    p.ell(160, 210, 122, 122, lin(0, 60, 320, 360, 0.55, 0.75))
    p.shape(lambda d, s: d.ellipse([60 * s, 110 * s, 260 * s, 310 * s], outline=255, width=int(4 * s)), 0.25, into_mask=False)
    for k in range(24):
        a = k * math.pi / 12
        p.line([(160 + math.cos(a) * 128, 210 + math.sin(a) * 128), (160 + math.cos(a) * 146, 210 + math.sin(a) * 146)], 3, 0.25)
    p.line([(40, 300), (280, 120)], 12, 0.3)
    p.ell(160, 210, 12, 12, 0.2)
    p.poly([(140, 70), (180, 70), (176, 50), (144, 50)], 0.6)
    p.shape(lambda d, s: d.ellipse([136 * s, 6 * s, 184 * s, 54 * s], outline=255, width=int(8 * s)), 0.5)
    g, m = p.done(); return g, m, {}


def clove():
    """A sprig of dried cloves (nail-shaped buds)."""
    w, h = 340, 300; p = Pic(w, h); r = np.random.default_rng(4)
    p.line([(40, 280), (130, 200), (170, 160)], 9, 0.3, into_mask=True)
    for k in range(9):
        a = -math.pi / 2 + (k - 4) * 0.33 + r.normal(0, 0.06)
        bx, by = 170 + math.cos(a + math.pi) * 6, 160 + math.sin(a + math.pi) * 6
        L = r.uniform(85, 120); tx, ty = 170 + math.cos(a) * L, 160 + math.sin(a) * L
        p.line([(bx, by), (tx, ty)], 10, lin(bx, by, tx, ty, 0.35, 0.2), into_mask=True)
        p.ell(tx, ty, 17, 17, rad(tx - 5, ty - 5, 22, 0.55, 0.22))
        for b in range(4):
            aa = a + (b - 1.5) * 0.7
            p.ell(tx + math.cos(aa) * 13, ty + math.sin(aa) * 13, 6, 6, 0.3)
    g, m = p.done(); return g, m, {}


def fort():
    w, h = 340, 400; p = Pic(w, h)
    p.poly([(70, 390), (90, 120), (250, 120), (270, 390)], lin(70, 0, 270, 0, 0.82, 0.48))
    for k in range(5):
        x = 80 + k * 38; p.poly([(x, 120), (x + 24, 120), (x + 24, 80), (x, 80)], lin(x, 0, x + 24, 0, 0.85, 0.5))
    p.poly([(60, 120), (280, 120), (280, 136), (60, 136)], 0.35)
    for y in range(170, 390, 36):
        p.line([(84 - (y - 120) * 0.07, y), (256 + (y - 120) * 0.07, y)], 2, 0.4)
    p.poly([(140, 390), (140, 310), (170, 286), (200, 310), (200, 390)], 0.12)
    p.poly([(156, 200), (184, 200), (184, 240), (156, 240)], 0.15)
    p.line([(170, 80), (170, 10)], 5, 0.25, into_mask=True)
    p.poly([(170, 12), (230, 26), (170, 40)], 0.6)
    p.poly([(20, 400), (320, 400), (300, 380), (40, 380)], 0.4)
    g, m = p.done(); return g, m, {}


def log():
    """A cut log of brazilwood: bark and growth rings."""
    w, h = 520, 220; p = Pic(w, h)
    body = p.poly([(70, 30), (470, 40), (470, 180), (70, 190)], lin(0, 30, 0, 190, 0.55, 0.25))
    p.grain_strokes(body, 140, 60, 0.2, 2, seed=7, ang=0.0)
    p.ell(70, 110, 46, 80, 0.72)
    for rr in (34, 24, 14, 6):
        p.shape(lambda d, s, rr=rr: d.ellipse([(70 - rr * .58) * s, (110 - rr) * s, (70 + rr * .58) * s, (110 + rr) * s], outline=255, width=int(2 * s)), 0.45, into_mask=False)
    p.ell(470, 110, 26, 70, 0.3)
    g, m = p.done(); return g, m, {}


def wood_cross():
    w, h = 260, 420; p = Pic(w, h)
    p.poly([(112, 30), (148, 30), (150, 360), (110, 360)], lin(110, 0, 150, 0, 0.7, 0.35))
    p.poly([(40, 110), (220, 104), (220, 140), (40, 146)], lin(0, 104, 0, 146, 0.72, 0.4))
    p.poly([(20, 420), (60, 360), (200, 350), (245, 420)], lin(0, 350, 0, 420, 0.5, 0.3))
    p.line([(122, 60), (126, 330)], 2, 0.3); p.line([(60, 122), (200, 118)], 2, 0.3)
    g, m = p.done(); return g, m, {}


def ingots():
    w, h = 360, 230; p = Pic(w, h)
    for (x, y) in [(40, 150), (180, 150), (110, 80)]:
        p.poly([(x, y + 60), (x + 140, y + 60), (x + 120, y), (x + 20, y)], lin(x, 0, x + 140, 0, 0.95, 0.55))
        p.poly([(x + 20, y), (x + 120, y), (x + 112, y + 12), (x + 28, y + 12)], 0.98)
        p.line([(x + 40, y + 34), (x + 100, y + 34)], 3, 0.6)
    g, m = p.done(); return g, m, {}


def vase():
    w, h = 260, 400; p = Pic(w, h)
    body = [(110, 30), (150, 30), (150, 70), (200, 130), (220, 220), (200, 320), (165, 380), (95, 380), (60, 320), (40, 220), (60, 130), (110, 70)]
    p.poly(body, lin(40, 0, 220, 0, 0.97, 0.7))
    for y in (78, 300, 360): p.line([(70 if y > 100 else 112, y), (190 if y > 100 else 148, y)], 4, 0.3)
    for k in range(5):
        x = 70 + k * 30; p.line([(x, 170), (x + 14, 200), (x, 230), (x + 14, 260)], 4, 0.35)
    p.ell(130, 215, 34, 34, 0.5, opacity=0.6, into_mask=False)
    g, m = p.done(); return g, m, {}


def ducat(seed=1):
    w, h = 170, 170; p = Pic(w, h)
    p.ell(85, 85, 78, 78, lin(0, 0, 170, 170, 0.92, 0.5))
    p.ell(85, 85, 62, 62, lin(0, 0, 170, 170, 0.75, 0.55))
    p.shape(lambda d, s: d.ellipse([30 * s, 30 * s, 140 * s, 140 * s], outline=255, width=int(3 * s)), 0.4, into_mask=False)
    p.poly([(60, 70), (110, 70), (106, 104), (64, 104)], 0.45, into_mask=False)
    for x in (64, 85, 106): p.poly([(x - 8, 72), (x, 52), (x + 8, 72)], 0.45, into_mask=False)
    g, m = p.done(); return g, m, {}


# =============================================================== First World War props (photos / documents)
def _wheel(p, cx, cy, r, spokes=12, v=0.15):
    p.ell(cx, cy, r, r, v)
    p.ell(cx, cy, r * 0.8, r * 0.8, 0.82, into_mask=False)
    for k in range(spokes):
        a = k * math.pi * 2 / spokes
        p.line([(cx, cy), (cx + math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8)], 3, 0.25)
    p.ell(cx, cy, r * 0.18, r * 0.18, 0.3)


def car():
    """An open touring car of 1910, side view, bonnet to the right, two passengers in the back (plumed hat, wide hat)."""
    w, h = 820, 430; p = Pic(w, h)
    body = [(60, 300), (70, 240), (180, 230), (250, 190), (300, 230), (560, 232), (600, 214), (760, 222), (790, 250), (796, 310), (60, 320)]
    p.poly(body, lin(0, 190, 0, 320, 0.4, 0.16))
    p.poly([(600, 214), (760, 222), (786, 248), (600, 246)], lin(600, 0, 790, 0, 0.55, 0.3))       # bonnet
    for x in range(620, 770, 16): p.line([(x, 226), (x, 244)], 2, 0.2)
    p.poly([(520, 232), (560, 150), (572, 152), (536, 232)], 0.25)                                      # windscreen frame
    p.poly([(530, 230), (562, 158), (566, 160), (538, 230)], 0.85, opacity=0.6)
    p.line([(70, 262), (790, 262)], 3, 0.6)
    # passengers in the back
    p.ell(170, 175, 40, 50, 0.3); p.ell(170, 118, 26, 30, 0.62)                                        # man
    p.poly([(140, 102), (200, 102), (196, 82), (144, 82)], 0.18)
    for k in range(7): p.line([(170, 82), (150 + k * 8, 40 + abs(k - 3) * 6)], 4, 0.85, into_mask=True)  # plume
    p.ell(250, 182, 36, 44, 0.55); p.ell(250, 130, 24, 28, 0.66)                                       # woman
    p.ell(250, 108, 52, 12, 0.85); p.ell(250, 100, 26, 14, 0.8)
    p.ell(470, 178, 30, 40, 0.3); p.ell(470, 128, 22, 26, 0.6); p.poly([(446, 112), (494, 112), (490, 98), (450, 98)], 0.2)  # driver
    p.line([(500, 190), (528, 170)], 6, 0.2)
    for x in (190, 660): _wheel(p, x, 318, 82)
    p.poly([(110, 300), (280, 300), (270, 286), (120, 286)], 0.2)
    g, m = p.done(); return g, m, {"seat": (200, 150)}


def taxi():
    """A Paris taxi of 1914: tall cab, open front seat, bonnet to the right."""
    w, h = 640, 470; p = Pic(w, h)
    p.poly([(40, 360), (40, 120), (70, 96), (330, 96), (350, 130), (350, 250), (460, 250), (480, 236), (600, 246), (612, 300), (612, 368), (40, 372)],
           lin(0, 96, 0, 372, 0.42, 0.18))
    p.poly([(70, 130), (170, 130), (170, 220), (70, 220)], 0.85); p.poly([(190, 130), (320, 130), (320, 220), (190, 220)], 0.85)
    p.poly([(480, 236), (600, 246), (608, 290), (480, 290)], lin(480, 0, 610, 0, 0.55, 0.3))
    p.line([(40, 300), (612, 300)], 3, 0.6)
    p.ell(400, 210, 26, 34, 0.3); p.ell(400, 168, 18, 20, 0.62); p.poly([(380, 156), (420, 156), (416, 144), (384, 144)], 0.2)
    for x in (150, 500): _wheel(p, x, 372, 70)
    g, m = p.done(); return g, m, {}


def pistol():
    w, h = 420, 270; p = Pic(w, h)
    p.poly([(30, 60), (390, 60), (396, 74), (392, 112), (150, 112), (130, 120), (40, 116), (24, 92)], lin(0, 60, 0, 120, 0.55, 0.18))
    for x in range(250, 380, 14): p.line([(x, 64), (x - 8, 106)], 3, 0.1)
    p.poly([(40, 112), (140, 112), (122, 250), (52, 250), (30, 200)], lin(40, 0, 140, 0, 0.35, 0.15))
    for k in range(6): p.line([(52, 140 + k * 18), (118, 140 + k * 18)], 2, 0.45)
    p.shape(lambda d, s: d.arc([150 * s, 100 * s, 230 * s, 180 * s], 0, 180, fill=255, width=int(8 * s)), 0.2)
    p.line([(186, 112), (176, 150)], 6, 0.15)
    g, m = p.done(); return g, m, {"muzzle": (396, 86)}


def bomb():
    w, h = 240, 300; p = Pic(w, h)
    p.ell(120, 190, 95, 95, rad(90, 160, 140, 0.55, 0.12))
    for k in range(-2, 3): p.line([(120 + k * 34, 100), (120 + k * 40, 285)], 2, 0.08)
    p.poly([(100, 92), (140, 92), (136, 70), (104, 70)], 0.3)
    p.line([(120, 70), (130, 44), (150, 30), (170, 34)], 5, 0.25, into_mask=True)
    for a in range(0, 360, 45):
        r_ = math.radians(a); p.line([(172, 32), (172 + math.cos(r_) * 22, 32 + math.sin(r_) * 22)], 3, 0.95, into_mask=True)
    g, m = p.done(); return g, m, {}


def poison():
    w, h = 200, 330; p = Pic(w, h)
    p.poly([(40, 120), (160, 120), (170, 320), (30, 320)], lin(30, 0, 170, 0, 0.6, 0.2))
    p.poly([(80, 40), (120, 40), (124, 122), (76, 122)], lin(76, 0, 124, 0, 0.6, 0.25))
    p.poly([(72, 14), (128, 14), (128, 44), (72, 44)], 0.3)
    p.poly([(48, 180), (152, 180), (155, 270), (45, 270)], 0.92)
    p.ell(100, 214, 22, 20, 0.15); p.line([(70, 250), (130, 236)], 6, 0.15); p.line([(70, 236), (130, 250)], 6, 0.15)
    g, m = p.done(); return g, m, {}


def _paper(w, h, seed, ink):
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = np.minimum.reduce([xx, w - xx, yy, h - yy])
    stain = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 30); stain /= stain.std()
    tone = 0.97 - 0.10 * np.clip(1 - edge / 40, 0, 1) - 0.03 * np.clip(stain, -1, 2)
    return np.clip(tone - ink * 0.85, 0, 1), np.ones((h, w), np.float32)


def telegram(text="STOP"):
    import lib
    w, h = 640, 440; S2 = 2; r = np.random.default_rng(31)
    im = Image.new("L", (w * S2, h * S2), 0); d = ImageDraw.Draw(im)
    d.text((40 * S2, 26 * S2), "TELEGRAM", fill=255, font=lib.font("serifb", 56 * S2))
    d.line([(40 * S2, 100 * S2), ((w - 40) * S2, 100 * S2)], fill=255, width=3 * S2)
    d.line([(40 * S2, 108 * S2), ((w - 40) * S2, 108 * S2)], fill=255, width=1 * S2)
    for k in range(5):
        y = 150 + k * 46
        x = 50
        while x < w - 210:
            ww = r.uniform(40, 110)
            d.rectangle([x * S2, (y - 8) * S2, (x + ww) * S2, (y + 8) * S2], fill=170); x += ww + 18
        d.text((x * S2, (y - 16) * S2), text, fill=255, font=lib.font("elite", 28 * S2))
    ink = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    g, m = _paper(w, h, 7, ink); return g, m, {}


def cheque():
    import lib
    w, h = 760, 340; S2 = 2; r = np.random.default_rng(5)
    im = Image.new("L", (w * S2, h * S2), 0); d = ImageDraw.Draw(im)
    d.rectangle([14 * S2, 14 * S2, (w - 14) * S2, (h - 14) * S2], outline=255, width=3 * S2)
    d.text((40 * S2, 34 * S2), "BERLIN, 5 JULY 1914", fill=255, font=lib.font("elite", 26 * S2))
    d.text((40 * S2, 110 * S2), "PAY TO", fill=255, font=lib.font("serifb", 34 * S2))
    d.text((190 * S2, 112 * S2), "Austria-Hungary", fill=255, font=lib.font("italic", 34 * S2))
    d.line([(180 * S2, 156 * S2), (720 * S2, 156 * S2)], fill=255, width=2 * S2)
    d.text((40 * S2, 186 * S2), "THE SUM OF", fill=255, font=lib.font("serifb", 30 * S2))
    d.line([(250 * S2, 222 * S2), (720 * S2, 222 * S2)], fill=255, width=2 * S2)
    d.rectangle([520 * S2, 30 * S2, 720 * S2, 86 * S2], outline=255, width=3 * S2)
    big = [(440, 290), (470, 258), (490, 296), (520, 262), (546, 298), (580, 266), (620, 300), (660, 276), (700, 284)]
    d.line([(x * S2, y * S2) for x, y in big], fill=255, width=4 * S2, joint="curve")
    ink = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    g, m = _paper(w, h, 9, ink); return g, m, {"blank": (620, 58)}


def locomotive():
    """A steam locomotive with tender, side view, chimney to the right."""
    w, h = 960, 440; p = Pic(w, h)
    p.poly([(380, 160), (840, 160), (860, 180), (860, 320), (380, 320)], lin(0, 160, 0, 320, 0.38, 0.14))   # boiler
    p.ell(860, 240, 24, 80, 0.2)
    p.poly([(760, 70), (812, 70), (806, 160), (766, 160)], lin(760, 0, 812, 0, 0.4, 0.15)); p.poly([(748, 52), (824, 52), (818, 76), (754, 76)], 0.2)
    p.ell(640, 150, 30, 26, 0.3)
    p.poly([(330, 90), (470, 90), (470, 330), (330, 330)], lin(0, 90, 0, 330, 0.3, 0.12))                   # cab
    p.poly([(350, 120), (450, 120), (450, 200), (350, 200)], 0.85); p.poly([(316, 80), (484, 80), (484, 98), (316, 98)], 0.15)
    p.poly([(40, 170), (310, 170), (310, 330), (40, 330)], lin(0, 170, 0, 330, 0.34, 0.16))                 # tender
    p.line([(40, 200), (310, 200)], 3, 0.6)
    p.poly([(860, 320), (920, 380), (860, 380)], 0.2)
    p.poly([(360, 330), (880, 330), (880, 350), (360, 350)], 0.12); p.poly([(40, 330), (310, 330), (310, 348), (40, 348)], 0.12)
    for x in (480, 610, 740): _wheel(p, x, 370, 62, 10)
    for x in (90, 180, 260): _wheel(p, x, 384, 40, 8)
    p.line([(480, 370), (740, 370)], 10, 0.3)
    for k, (x, y, rr) in enumerate([(800, 40, 34), (760, 14, 26), (700, 10, 20)]): p.ell(x, y, rr * 1.4, rr, 0.92 - k * 0.04)
    g, m = p.done(); return g, m, {}


def dreadnought():
    """A big-gun battleship, side view, bow to the right."""
    w, h = 1100, 380; p = Pic(w, h)
    p.poly([(30, 250), (1070, 236), (1040, 300), (980, 330), (90, 332), (50, 300)], lin(0, 236, 0, 332, 0.42, 0.16))
    p.line([(40, 290), (1050, 280)], 3, 0.6)
    p.poly([(200, 250), (860, 244), (860, 210), (200, 214)], 0.32)                     # superstructure deck
    for x0, x1, y in [(380, 520, 150), (600, 700, 140)]:
        p.poly([(x0, 212), (x1, 212), (x1, y), (x0, y)], lin(0, y, 0, 212, 0.45, 0.25))
    for x in (430, 650): p.poly([(x - 22, 150), (x + 22, 150), (x + 18, 70), (x - 18, 70)], lin(x - 22, 0, x + 22, 0, 0.4, 0.15))
    for x in (300, 790): p.line([(x, 214), (x, 30)], 6, 0.2, into_mask=True); p.poly([(x - 30, 70), (x + 30, 70), (x + 26, 96), (x - 26, 96)], 0.25)
    for x, d_ in [(150, -1), (250, -1), (900, 1), (1000, 1)]:                           # turrets
        p.poly([(x - 50, 246), (x + 50, 244), (x + 40, 206), (x - 40, 208)], lin(0, 206, 0, 246, 0.5, 0.25))
        p.line([(x + d_ * 30, 220), (x + d_ * 120, 214)], 9, 0.15, into_mask=True)
        p.line([(x + d_ * 30, 232), (x + d_ * 120, 228)], 9, 0.15, into_mask=True)
    for k, (x, y, rr) in enumerate([(430, 52, 30), (470, 30, 24), (650, 50, 28), (690, 28, 22)]): p.ell(x, y, rr * 1.5, rr, 0.88)
    g, m = p.done(); return g, m, {}


def yacht():
    """A white imperial steam yacht: slim hull, two funnels, three masts, bow to the right."""
    w, h = 900, 330; p = Pic(w, h)
    p.poly([(40, 220), (870, 210), (830, 270), (110, 282), (60, 260)], lin(0, 210, 0, 282, 0.92, 0.66))
    p.line([(50, 236), (860, 228)], 4, 0.3)
    p.poly([(250, 214), (650, 210), (650, 176), (250, 180)], 0.86)
    for k in range(14): p.ell(270 + k * 27, 196, 5, 6, 0.3, into_mask=False)
    for x in (380, 500): p.poly([(x - 20, 178), (x + 20, 178), (x + 16, 96), (x - 16, 96)], lin(x - 20, 0, x + 20, 0, 0.75, 0.45)); p.poly([(x - 18, 96), (x + 18, 96), (x + 18, 112), (x - 18, 112)], 0.15)
    for x in (170, 440, 720): p.line([(x, 212), (x - 8, 40)], 5, 0.25, into_mask=True)
    p.line([(170, 60), (440, 50), (720, 60), (860, 210)], 2, 0.35, into_mask=True)
    g, m = p.done(); return g, m, {}


def siege_gun():
    """A huge siege howitzer on a wheeled carriage, barrel raised to the right."""
    w, h = 760, 560; p = Pic(w, h)
    p.poly([(250, 330), (700, 70), (740, 130), (300, 400)], lin(250, 400, 300, 330, 0.18, 0.45))          # barrel
    p.poly([(690, 64), (752, 40), (770, 112), (732, 136)], 0.2)
    p.poly([(140, 300), (420, 300), (470, 420), (90, 420)], lin(0, 300, 0, 420, 0.38, 0.18))              # cradle + carriage
    p.ell(300, 350, 80, 80, 0.3)
    p.poly([(60, 420), (520, 420), (520, 470), (60, 470)], 0.2)
    for x in (140, 430): _wheel(p, x, 470, 82, 14, 0.12)
    p.poly([(20, 450), (100, 420), (110, 440), (40, 480)], 0.25)
    g, m = p.done(); return g, m, {}


def machine_gun():
    w, h = 620, 380; p = Pic(w, h)
    p.poly([(150, 120), (430, 120), (430, 200), (150, 200)], lin(0, 120, 0, 200, 0.45, 0.15))             # water jacket
    for x in range(170, 420, 22): p.line([(x, 124), (x, 196)], 3, 0.6)
    p.poly([(430, 150), (600, 146), (600, 166), (430, 170)], 0.15)
    p.poly([(80, 110), (160, 110), (160, 210), (80, 210)], 0.2); p.poly([(40, 150), (82, 140), (82, 180), (40, 180)], 0.3)
    p.poly([(120, 210), (420, 210), (360, 240), (140, 240)], 0.45, opacity=0.8)                             # ammunition belt
    for a, b in [((290, 200), (120, 370)), ((290, 200), (460, 370)), ((290, 200), (300, 370))]: p.line([a, b], 12, 0.2, into_mask=True)
    g, m = p.done(); return g, m, {}


def biplane():
    w, h = 700, 320; p = Pic(w, h)
    p.poly([(60, 150), (520, 140), (600, 150), (600, 186), (520, 196), (60, 170)], lin(0, 140, 0, 196, 0.6, 0.3))
    p.poly([(60, 150), (20, 100), (60, 104), (110, 150)], 0.35); p.poly([(30, 160), (130, 158), (130, 172), (30, 174)], 0.4)
    p.poly([(250, 80), (520, 80), (530, 96), (240, 96)], lin(0, 80, 0, 96, 0.75, 0.45))
    p.poly([(260, 206), (540, 206), (548, 222), (250, 222)], lin(0, 206, 0, 222, 0.7, 0.45))
    for x in (300, 480): p.line([(x, 96), (x + 8, 206)], 5, 0.25, into_mask=True)
    p.ell(612, 168, 8, 70, 0.25, opacity=0.6)
    p.ell(400, 128, 22, 20, 0.3)
    for x in (380, 470): _wheel(p, x, 270, 34, 8)
    p.line([(380, 270), (420, 196), (470, 270)], 5, 0.25, into_mask=True)
    g, m = p.done(); return g, m, {}


def soldier(kind="fr"):
    """A generic infantryman, rifle shouldered, facing right. kind: fr (kepi), de (spiked helmet), gb (peaked cap), ru (cap)."""
    w, h = 300, 720; p = Pic(w, h)
    coat = 0.42 if kind == "fr" else 0.5
    p.poly([(90, 190), (210, 190), (236, 470), (64, 470)], lin(64, 0, 236, 0, coat + 0.12, coat - 0.15))      # coat
    p.poly([(96, 470), (146, 470), (140, 690), (98, 690)], lin(0, 470, 0, 690, 0.3 if kind == "fr" else 0.4, 0.2))
    p.poly([(156, 470), (206, 470), (204, 690), (160, 690)], lin(0, 470, 0, 690, 0.3 if kind == "fr" else 0.4, 0.2))
    p.poly([(90, 680), (150, 680), (156, 712), (84, 712)], 0.12); p.poly([(154, 680), (214, 680), (222, 712), (150, 712)], 0.12)
    p.line([(64, 300), (236, 300)], 10, 0.15)
    p.poly([(132, 160), (168, 160), (166, 192), (134, 192)], 0.6)
    p.ell(150, 128, 38, 44, lambda xx, yy: 0.72 - 0.15 * np.clip((xx - 130) / 60, 0, 1))
    p.line([(132, 150), (148, 146), (166, 150)], 4, 0.2)
    if kind == "fr":
        p.poly([(114, 108), (184, 102), (178, 50), (122, 56)], lin(0, 50, 0, 108, 0.35, 0.2)); p.poly([(176, 104), (210, 108), (180, 116)], 0.15)
    elif kind == "de":
        p.ell(150, 92, 46, 30, 0.2); p.poly([(144, 66), (156, 66), (152, 30), (148, 30)], 0.15); p.poly([(186, 100), (214, 110), (184, 112)], 0.15)
    else:
        p.ell(150, 92, 44, 18, 0.3); p.poly([(180, 98), (216, 104), (182, 110)], 0.15)
    # rifle on the shoulder
    p.line([(70, 470), (230, 40)], 10, 0.2, into_mask=True); p.line([(230, 40), (246, 0)], 4, 0.5, into_mask=True)
    p.poly([(60, 450), (92, 462), (80, 520), (50, 506)], 0.25)
    p.ell(208, 240, 26, 26, 0.6)
    g, m = p.done(); return g, m, {}


def officer(hat="spike", mustache=True, young=False):
    """A generic man in uniform (bust). hat: spike, plume, cap, top, none. Not a likeness of anyone."""
    w, h = 560, 680; p = Pic(w, h)
    cx, hy = 280, 270
    p.poly([(40, 680), (70, 520), (160, 450), (400, 450), (490, 520), (520, 680)], lin(0, 450, 0, 680, 0.3, 0.16))
    if hat != "top" and not young:
        for x in (230, 330): p.line([(x, 470), (x, 680)], 3, 0.6)
        for y in range(510, 680, 50): p.ell(280, y, 8, 8, 0.85)
        p.poly([(100, 470), (190, 462), (196, 488), (104, 496)], 0.75); p.poly([(370, 462), (460, 470), (456, 496), (364, 488)], 0.75)
    else:
        p.poly([(230, 450), (330, 450), (300, 640), (260, 640)], 0.88); p.poly([(262, 470), (298, 470), (290, 600), (270, 600)], 0.2)
    p.poly([(230, 360), (330, 360), (330, 460), (230, 460)], 0.58)
    fw = 92 if young else 100
    p.ell(cx, hy, fw, 122, lambda xx, yy: 0.74 - 0.16 * np.clip((xx - cx + 30) / 140, 0, 1) - 0.06 * np.clip((yy - hy) / 122, 0, 1))
    p.ell(cx - 34, hy - 6, 11, 7, 0.15); p.ell(cx + 34, hy - 6, 11, 7, 0.15)
    p.line([(cx - 52, hy - 30), (cx - 18, hy - 34)], 6, 0.2); p.line([(cx + 18, hy - 34), (cx + 52, hy - 30)], 6, 0.2)
    p.line([(cx, hy - 6), (cx - 8, hy + 34), (cx + 6, hy + 38)], 4, 0.4)
    if mustache:
        p.poly([(cx - 70, hy + 40), (cx - 30, hy + 50), (cx, hy + 54), (cx + 30, hy + 50), (cx + 70, hy + 40), (cx + 60, hy + 64), (cx, hy + 66), (cx - 60, hy + 64)], 0.18)
    p.line([(cx - 26, hy + 80), (cx + 26, hy + 80)], 4, 0.25)
    if hat == "spike":
        p.ell(cx, hy - 104, 112, 62, lin(0, hy - 160, 0, hy - 50, 0.35, 0.15)); p.poly([(cx - 112, hy - 92), (cx + 130, hy - 92), (cx + 110, hy - 74), (cx - 104, hy - 74)], 0.12)
        p.poly([(cx - 12, hy - 160), (cx + 12, hy - 160), (cx + 4, hy - 230), (cx - 4, hy - 230)], 0.2); p.ell(cx, hy - 104, 28, 30, 0.75, into_mask=False)
    elif hat == "plume":
        p.poly([(cx - 104, hy - 80), (cx + 104, hy - 80), (cx + 94, hy - 170), (cx - 94, hy - 170)], lin(0, hy - 170, 0, hy - 80, 0.3, 0.15))
        p.poly([(cx - 120, hy - 84), (cx + 130, hy - 84), (cx + 120, hy - 66), (cx - 110, hy - 66)], 0.12)
        for k in range(11): p.line([(cx, hy - 170), (cx - 120 + k * 24, hy - 250 + abs(k - 5) * 12)], 7, 0.82, into_mask=True)
    elif hat == "cap":
        p.ell(cx, hy - 118, 118, 40, 0.3); p.poly([(cx - 100, hy - 110), (cx + 100, hy - 110), (cx + 94, hy - 80), (cx - 94, hy - 80)], 0.2)
        p.poly([(cx - 80, hy - 82), (cx + 120, hy - 82), (cx + 90, hy - 62), (cx - 60, hy - 66)], 0.1)
    elif hat == "top":
        p.poly([(cx - 84, hy - 90), (cx + 84, hy - 90), (cx + 80, hy - 240), (cx - 80, hy - 240)], lin(cx - 84, 0, cx + 84, 0, 0.3, 0.1))
        p.ell(cx, hy - 90, 130, 20, 0.12)
    else:   # bare head, hair
        p.ell(cx, hy - 82, 98, 54, lin(0, hy - 140, 0, hy - 40, 0.3, 0.2))
    g, m = p.done(); return g, m, {}


def books():
    w, h = 460, 380; p = Pic(w, h); r = np.random.default_rng(4)
    y = 370
    for k in range(7):
        th = r.uniform(34, 54); x0 = 40 + r.uniform(-24, 24); ww = r.uniform(300, 380)
        p.poly([(x0, y), (x0 + ww, y), (x0 + ww, y - th), (x0, y - th)], lin(0, y - th, 0, y, 0.62 - k % 3 * 0.12, 0.3))
        p.line([(x0 + 20, y - th / 2), (x0 + 60, y - th / 2)], 4, 0.85); p.line([(x0 + ww - 24, y - th + 4), (x0 + ww - 24, y - 4)], 3, 0.85)
        y -= th
    g, m = p.done(); return g, m, {}


def lamp():
    w, h = 220, 700; p = Pic(w, h)
    p.poly([(98, 200), (122, 200), (130, 660), (90, 660)], lin(90, 0, 130, 0, 0.45, 0.15))
    p.poly([(70, 650), (150, 650), (160, 700), (60, 700)], 0.2)
    p.poly([(56, 80), (164, 80), (140, 190), (80, 190)], 0.93)
    for x in (56, 110, 164): p.line([(x, 80), (80 + (x - 56) * 60 / 108, 190)], 5, 0.15, into_mask=True)
    p.poly([(40, 60), (180, 60), (110, 10)], 0.18); p.poly([(76, 186), (144, 186), (130, 206), (90, 206)], 0.2)
    p.ell(110, 130, 24, 30, 1.0, into_mask=False)
    g, m = p.done(); return g, m, {}


def wire():
    w, h = 700, 230; p = Pic(w, h)
    for k in range(14):
        cx = 50 + k * 46
        p.shape(lambda d, s, cx=cx: d.ellipse([(cx - 50) * s, 40 * s, (cx + 50) * s, 200 * s], outline=255, width=int(4 * s)), 0.15)
    for x in range(40, 680, 22):
        for y in (40 + (x * 7) % 150,):
            p.line([(x - 8, y - 8), (x + 8, y + 8)], 3, 0.1, into_mask=True); p.line([(x + 8, y - 8), (x - 8, y + 8)], 3, 0.1, into_mask=True)
    for x in (30, 670): p.line([(x, 20), (x + 6, 228)], 10, 0.25, into_mask=True)
    g, m = p.done(); return g, m, {}


def domino():
    w, h = 190, 340; p = Pic(w, h)
    p.poly([(20, 14), (170, 14), (176, 326), (14, 326)], lin(14, 0, 176, 0, 0.95, 0.78))
    p.line([(26, 170), (164, 170)], 5, 0.3)
    for (x, y) in [(60, 60), (130, 60), (95, 95), (60, 130), (130, 130), (60, 215), (130, 285), (95, 250)]: p.ell(x, y, 13, 13, 0.12)
    g, m = p.done(); return g, m, {}


def suitcase():
    w, h = 400, 320; p = Pic(w, h)
    p.poly([(30, 90), (370, 90), (376, 300), (24, 300)], lin(0, 90, 0, 300, 0.52, 0.28))
    p.line([(30, 140), (370, 140)], 5, 0.2)
    for x in (90, 310): p.poly([(x - 18, 84), (x + 18, 84), (x + 18, 112), (x - 18, 112)], 0.8)
    p.shape(lambda d, s: d.arc([150 * s, 30 * s, 250 * s, 120 * s], 180, 360, fill=255, width=int(14 * s)), 0.2)
    g, m = p.done(); return g, m, {}


def bars():
    w, h = 340, 380; p = Pic(w, h)
    p.poly([(20, 20), (320, 20), (320, 360), (20, 360)], 0.2)
    p.poly([(50, 50), (290, 50), (290, 330), (50, 330)], 0.82)
    for x in range(80, 290, 46): p.line([(x, 50), (x, 330)], 12, 0.15)
    p.line([(50, 190), (290, 190)], 10, 0.15)
    g, m = p.done(); return g, m, {}


def xmas_tree():
    w, h = 320, 440; p = Pic(w, h)
    for k, (y0, y1, hw) in enumerate([(20, 150, 70), (90, 260, 110), (190, 380, 150)]):
        p.poly([(160, y0), (160 + hw, y1), (160 - hw, y1)], lin(0, y0, 0, y1, 0.45, 0.2))
    p.poly([(140, 380), (180, 380), (180, 430), (140, 430)], 0.3)
    for (x, y) in [(130, 140), (190, 200), (110, 250), (210, 320), (150, 300), (100, 350)]: p.ell(x, y, 9, 9, 0.95, into_mask=False)
    p.poly([(160, 0), (172, 22), (148, 22)], 0.95)
    g, m = p.done(); return g, m, {}


def museum():
    w, h = 640, 440; p = Pic(w, h)
    p.poly([(30, 140), (610, 140), (610, 420), (30, 420)], lin(0, 140, 0, 420, 0.82, 0.62))
    p.poly([(20, 120), (620, 120), (620, 146), (20, 146)], 0.4)
    for x in range(70, 600, 110):
        p.poly([(x, 190), (x + 60, 190), (x + 60, 300), (x, 300)], 0.3); p.ell(x + 30, 190, 30, 26, 0.3)
    p.poly([(270, 320), (370, 320), (370, 420), (270, 420)], 0.25)
    p.poly([(20, 412), (620, 412), (630, 440), (10, 440)], 0.35)
    g, m = p.done(); return g, m, {}


def sarajevo_plan():
    """Stylised street plan of central Sarajevo, 1914, engraved on paper. 1700 x 880.
    Miljacka west-east; Appel Quay on its north bank; Cumurija and Latin bridges; Franz Joseph St north from the Latin Bridge; town hall east."""
    import lib
    w, h = 1700, 880; S2 = 2; r = np.random.default_rng(14)
    im = Image.new("L", (w * S2, h * S2), 0); d = ImageDraw.Draw(im)
    def P_(pts): return [(x * S2, y * S2) for x, y in pts]
    def ry(x): return 590 + 14 * math.sin(x / 260)                          # river centre line
    # city blocks north of the quay, and south of the river (outlined, hatched)
    for (x0, y0, x1, y1) in [(40, 300, 260, 470), (290, 330, 520, 470), (550, 310, 760, 470), (840, 290, 1100, 470), (1130, 300, 1210, 470),
                             (1430, 280, 1530, 470), (40, 90, 300, 270), (330, 110, 620, 300), (650, 80, 1000, 270), (1030, 70, 1210, 270),
                             (1270, 60, 1560, 250), (60, 700, 380, 860), (420, 690, 770, 860), (860, 700, 1180, 860), (1300, 690, 1650, 860)]:
        x0 += r.uniform(-8, 8); x1 += r.uniform(-8, 8)
        d.rectangle(P_([(x0, y0), (x1, y1)]), outline=255, width=3 * S2)
        for k in range(int(x0) + 10, int(x1), 14):
            d.line(P_([(k, y0 + 6), (k - 0, y1 - 6)]), fill=110, width=S2)
    # the river: two banks and engraved water lines
    xs = np.arange(0, w + 1, 10)
    for off in (-34, 34):
        d.line(P_([(x, ry(x) + off) for x in xs]), fill=255, width=4 * S2)
    for off in range(-24, 26, 8):
        for x in range(0, w, 60):
            xx = x + r.uniform(0, 30); d.line(P_([(xx, ry(xx) + off), (xx + 26, ry(xx + 26) + off)]), fill=150, width=S2)
    # Appel Quay: double road line
    for y in (500, 540):
        d.line(P_([(0, y), (1640, y)]), fill=255, width=3 * S2)
    # Franz Joseph Street going north from the Latin Bridge corner
    for x in (1220, 1262):
        d.line(P_([(x, 500), (x, 0)]), fill=255, width=3 * S2)
    # bridges
    for bx, wd in ((800, 34), (1241, 40)):
        for dx in (-wd / 2, wd / 2):
            d.line(P_([(bx + dx, 540), (bx + dx, ry(bx) + 40)]), fill=255, width=4 * S2)
    # town hall at the east end
    d.rectangle(P_([(1560, 330), (1690, 470)]), fill=200, outline=255, width=4 * S2)
    # labels
    fl = lib.font("elite", 22 * S2); fi = lib.font("italic", 34 * S2)
    d.text((40 * S2, 508 * S2), "A P P E L   Q U A Y", fill=255, font=fl)
    d.text((360 * S2, (ry(360) - 18) * S2), "Miljacka", fill=255, font=fi)
    d.text((740 * S2, 650 * S2), "ĆUMURIJA BR.", fill=255, font=fl)
    d.text((1150 * S2, 650 * S2), "LATIN BRIDGE", fill=255, font=fl)
    d.text((1276 * S2, 380 * S2), "FRANZ", fill=255, font=fl); d.text((1276 * S2, 408 * S2), "JOSEPH ST.", fill=255, font=fl)
    d.text((1556 * S2, 290 * S2), "TOWN HALL", fill=255, font=fl)
    d.text((1600 * S2, 30 * S2), "N", fill=255, font=lib.font("serifb", 40 * S2))
    d.line(P_([(1660, 80), (1660, 20)]), fill=255, width=4 * S2); d.polygon(P_([(1648, 34), (1660, 12), (1672, 34)]), fill=255)
    ink = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    g, m = _paper(w, h, 21, ink)
    return g, m, {"west": (60, 520), "bomb": (800, 520), "corner": (1241, 520), "hall": (1590, 520), "princip": (1205, 470),
                  "fjs": (1241, 400), "river_b": (830, 600)}
