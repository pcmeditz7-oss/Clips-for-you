"""Three more channel profile pictures (800x800, safe inside the circle crop), in the map-story look:
globe split by the line, caravel cut-out, compass rose."""
import os, sys, json, math
import numpy as np, cv2
from PIL import Image, ImageDraw
import lib
from lib import *
import figures as fg
import scene as base

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else HERE
N = 1600
lib.W, lib.H = N, N           # ink() and place() clip to this canvas


def paper_bg(color, seed=3):
    r = np.random.default_rng(seed)
    tex = cv2.GaussianBlur(r.normal(0, 1, (N, N)).astype(np.float32), (0, 0), 3)
    return np.asarray(color, np.float32)[None, None] * (1 + 0.035 * tex[..., None])


def grain(img, seed=5):
    r = np.random.default_rng(seed)
    img *= (1 + 0.04 * cv2.GaussianBlur(r.normal(0, 1, (N, N)).astype(np.float32), (0, 0), 0.8))[..., None]
    return img


def disc_mask(R, cx=N / 2, cy=N / 2, deckle=True, seed=1):
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    d = np.hypot(xx - cx, yy - cy); ang = np.arctan2(yy - cy, xx - cx)
    wob = (4 * np.sin(ang * 23 + seed) + 3 * np.sin(ang * 57 + 1) + 2 * np.sin(ang * 131 + 2)) if deckle else 0
    return cv2.GaussianBlur((d < R + wob).astype(np.float32), (0, 0), 1.2)


def lay(img, mask, color, shadow=True):
    if shadow:
        sh = cv2.GaussianBlur(np.roll(np.roll(mask, 14, 0), 10, 1), (0, 0), 14)
        img = img * (1 - 0.32 * sh[..., None])
    return img * (1 - mask[..., None]) + np.asarray(color, np.float32)[None, None] * mask[..., None]


def ring(img, cx, cy, r, w, key):
    t = np.linspace(0, 2 * np.pi * 1.02, 720)
    ink(img, [np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], 1)], 1.0, 0, weight=w, key=key, solid=True)


def save(img, name):
    p = os.path.join(OUT, name)
    out = cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (800, 800), interpolation=cv2.INTER_AREA)
    cv2.imwrite(p, cv2.cvtColor(out, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95]); print(p)


# ------------------------------------------------------------------ 1. globe split by the line
def globe():
    land = json.load(open(os.path.join(HERE, "geo/ne_50m_land.geojson")))
    EW, EH = 3600, 1800
    im = Image.new("L", (EW, EH), 0); d = ImageDraw.Draw(im)
    for ft in land["features"]:
        g = ft["geometry"]; polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            d.polygon([((lo + 180) * 10, (90 - la) * 10) for lo, la in poly[0]], fill=255)
            for hole in poly[1:]: d.polygon([((lo + 180) * 10, (90 - la) * 10) for lo, la in hole], fill=0)
    eq = np.asarray(im, np.float32) / 255
    R = 600; lon0, lat0 = math.radians(-28), math.radians(14)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    x, y = (xx - N / 2) / R, -(yy - N / 2) / R
    rho = np.hypot(x, y); inside = rho < 1
    c = np.arcsin(np.clip(rho, 0, 1))
    lat = np.arcsin(np.clip(np.cos(c) * math.sin(lat0) + np.where(rho > 0, y * np.sin(c) * math.cos(lat0) / np.maximum(rho, 1e-6), 0), -1, 1))
    lon = lon0 + np.arctan2(x * np.sin(c), rho * np.cos(c) * math.cos(lat0) - y * np.sin(c) * math.sin(lat0))
    lond, latd = (np.degrees(lon) + 540) % 360 - 180, np.degrees(lat)
    mx = ((lond + 180) * 10).astype(np.float32); my = ((90 - latd) * 10).astype(np.float32)
    lm = cv2.remap(eq, mx, my, cv2.INTER_LINEAR) * inside
    img = paper_bg(BOARD)
    gm = disc_mask(R + 30, seed=2)
    img = lay(img, gm, BEIGE)                                   # paper rim
    # ocean: engraved horizontal lines; land: yellow paint with streaks
    ocean = BEIGE[None, None] * np.ones((N, N, 1), np.float32)
    lines = (np.abs(((yy + 3 * np.sin(xx / 40)) % 18) - 9) < 1.1).astype(np.float32) * 0.35
    ocean = ocean * (1 - lines[..., None]) + INK[None, None] * lines[..., None]
    st = cv2.blur(np.random.default_rng(4).normal(0, 1, (N, N)).astype(np.float32), (61, 3)); st /= st.std()
    paint = YEL[None, None] * np.clip(1 + 0.05 * st, 0.85, 1.1)[..., None]
    lmb = cv2.GaussianBlur(lm, (0, 0), 1.0)[..., None]
    sphere = ocean * (1 - lmb) + paint * lmb
    # graticule every 15 degrees, dashed
    gx = np.minimum((lond + 180) % 15, 15 - (lond + 180) % 15); gy = np.minimum((latd + 90) % 15, 15 - (latd + 90) % 15)
    dash = ((xx + yy) % 26) < 15
    gl = (((gx < 0.35) | (gy < 0.3)) & dash).astype(np.float32) * 0.55
    sphere = sphere * (1 - gl[..., None]) + INK[None, None] * gl[..., None]
    # coastlines
    edge = cv2.morphologyEx((lm > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)).astype(np.float32)
    edge = cv2.GaussianBlur(edge, (0, 0), 0.8)[..., None]
    sphere = sphere * (1 - edge) + INK[None, None] * edge
    im_in = cv2.GaussianBlur(inside.astype(np.float32), (0, 0), 1.0)[..., None]
    img = img * (1 - im_in) + sphere * im_in
    # the line: the 46.5 W meridian, pole to pole, on the visible side
    pts = []
    for la in np.linspace(-89, 89, 400):
        p, l = math.radians(la), math.radians(-46.5)
        cosc = math.sin(lat0) * math.sin(p) + math.cos(lat0) * math.cos(p) * math.cos(l - lon0)
        if cosc < 0: continue
        px = R * math.cos(p) * math.sin(l - lon0); py = R * (math.cos(lat0) * math.sin(p) - math.sin(lat0) * math.cos(p) * math.cos(l - lon0))
        pts.append((N / 2 + px, N / 2 - py))
    ink(img, [np.array(pts)], 1.0, 0, weight=26, key="globe-line", solid=True)
    ring(img, N / 2, N / 2, R + 2, 12, "globe-rim")
    save(grain(img), "pfp_globe.jpg")


# ------------------------------------------------------------------ 2. caravel cut-out on yellow
def ship():
    img = paper_bg(BOARD, 7)
    img = lay(img, disc_mask(640, seed=5), YEL)
    pc = base.piece_from(fg.caravel(), 1.85, seed=9)
    for k, y in enumerate((1060, 1130)):          # marker waves under the hull
        pts = [(300 + i * 50, y + (16 if i % 2 else -16) + k * 4) for i in range(21)]
        ink(img, [spline(pts, 10)], 1.0, 0, weight=13, key=("wave", k), solid=True)
    place(img, pc["img"], N / 2 + 10, 760, -4, 1.0)
    ink(img, [ellipse_pts(N / 2, N / 2, 690, 680, start=-115, turns=1.06, rot=-8, seed=7)], 1.0, 0, weight=14, key="ship-ring", solid=True)
    save(grain(img, 6), "pfp_ship.jpg")


# ------------------------------------------------------------------ 3. compass rose
def compass():
    img = paper_bg(YEL, 9)
    img = lay(img, disc_mask(600, seed=8), BEIGE)
    cx = cy = N / 2
    # the big points sit on top of the small ones
    def layer(n, r_out, r_in, rot, dark_draw, line_draw, fill_light):
        for k in range(n):
            a = rot + k * 2 * math.pi / n
            tip = (cx + r_out * math.sin(a), cy - r_out * math.cos(a))
            l = (cx + r_in * math.sin(a - math.pi / n), cy - r_in * math.cos(a - math.pi / n))
            r = (cx + r_in * math.sin(a + math.pi / n), cy - r_in * math.cos(a + math.pi / n))
            fill_light.polygon([l, tip, r, (cx, cy)], fill=255)
            dark_draw.polygon([tip, (cx, cy), r], fill=255)
            line_draw.line([l, tip, r], fill=255, width=9); line_draw.line([tip, (cx, cy)], fill=255, width=5)
    base_img = img.copy()
    for (n, ro, ri, rot) in [(4, 330, 80, math.pi / 4), (4, 520, 105, 0)]:
        fl = Image.new("L", (N, N), 0); dkk = Image.new("L", (N, N), 0); ln = Image.new("L", (N, N), 0)
        layer(n, ro, ri, rot, ImageDraw.Draw(dkk), ImageDraw.Draw(ln), ImageDraw.Draw(fl))
        fa = cv2.GaussianBlur(np.asarray(fl, np.float32) / 255, (0, 0), 1)[..., None]
        da = cv2.GaussianBlur(np.asarray(dkk, np.float32) / 255, (0, 0), 1)[..., None]
        la = cv2.GaussianBlur(np.asarray(ln, np.float32) / 255, (0, 0), 1)[..., None]
        base_img = base_img * (1 - fa) + BEIGE * fa
        base_img = base_img * (1 - da) + INK * da
        base_img = base_img * (1 - la) + INK * la
    img = base_img
    # rings: dashed inner ring and tick marks, yellow hub
    for k in range(64):
        a = k * 2 * math.pi / 64; r0 = 545 if k % 8 else 520
        p = [(cx + r0 * math.sin(a), cy - r0 * math.cos(a)), (cx + 575 * math.sin(a), cy - 575 * math.cos(a))]
        ink(img, [np.array(p)], 1.0, 0, weight=6 if k % 8 else 9, key=("tick", k), solid=True)
    ring(img, cx, cy, 580, 10, "c-rim")
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    hub = cv2.GaussianBlur((np.hypot(xx - cx, yy - cy) < 46).astype(np.float32), (0, 0), 1)[..., None]
    img = img * (1 - hub) + YEL * hub
    ring(img, cx, cy, 48, 8, "hub")
    save(grain(img, 10), "pfp_compass.jpg")


if __name__ == "__main__":
    globe(); ship(); compass()
