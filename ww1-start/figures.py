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


def clock():
    w, h = 260, 260; p = Pic(w, h)
    p.ell(130, 130, 120, 120, lin(0, 0, 260, 260, 0.5, 0.25))
    p.ell(130, 130, 100, 100, 0.95)
    for k in range(12):
        a = k * math.pi / 6; r0 = 82 if k % 3 else 72
        p.line([(130 + math.cos(a) * r0, 130 + math.sin(a) * r0), (130 + math.cos(a) * 94, 130 + math.sin(a) * 94)], 5 if k % 3 == 0 else 3, 0.2)
    a4 = math.radians(4 * 30 - 90)
    p.line([(130, 130), (130 + math.cos(a4) * 55, 130 + math.sin(a4) * 55)], 11, 0.1)   # hour hand on 4
    p.line([(130, 130), (130, 50)], 7, 0.1)                                               # minute hand on 12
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
