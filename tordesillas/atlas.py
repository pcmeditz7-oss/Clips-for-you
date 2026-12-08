"""A big engraved map of the northern world, centred on the Pacific: Russia on the left, Alaska in the middle, the US on the right.
Coastlines come from Natural Earth 1:50m (public domain), so they are approximations at this scale."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, json
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import INK, BOARD, YEL, font

LON0, LON1, LAT0, LAT1 = -20.0, 322.0, 2.0, 86.0       # lon in 0..360 (east-positive, wrapping past 180)
COS = math.cos(math.radians(55))
K = 58.0                                              # px per degree latitude
MW = int(round((LON1 - LON0) * COS * K)); MH = int(round((LAT1 - LAT0) * K))


SEAM = (180 - LON0) * COS * K


def wrap(lon):
    return lon + 360 if lon < -30 else lon


def M(lon, lat):
    return ((wrap(lon) - LON0) * COS * K, (LAT1 - lat) * K)


CITIES = {"stpete": (30.32, 59.94), "sevastopol": (33.52, 44.6), "washington": (-77.04, 38.9), "sitka": (-135.34, 57.05),
          "juneau": (-134.42, 58.30), "nome": (-165.41, 64.50), "prudhoe": (-148.34, 70.26), "victoria": (-123.37, 48.43)}


def _rings(holes=False):
    """Land rings in map px. Western-hemisphere-only polygons shift +360; polygons straddling 0 keep raw lon."""
    land = json.load(open(os.path.join(HERE, "geo/ne_50m_land.geojson")))
    out = []
    for ft in land["features"]:
        g = ft["geometry"]; polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            r0 = np.array(poly[0]); west = r0[:, 0].max() < 0 and r0[:, 0].min() < -30
            for ring in (poly[1:] if holes else poly[:1]):
                ring = np.array(ring, np.float64)
                if ring[:, 1].max() < LAT0 - 5: continue
                if west: ring[:, 0] += 360
                x = (ring[:, 0] - LON0) * COS * K; y = (LAT1 - ring[:, 1]) * K
                if x.max() < -50 or x.min() > MW + 50: continue
                out.append(np.stack([x, y], 1))
    return out


def _alaska():
    c = json.load(open(os.path.join(HERE, "geo/ne_50m_admin_0_countries.geojson")))
    us = [f for f in c["features"] if f["properties"]["ADMIN"] == "United States of America"][0]["geometry"]["coordinates"]
    out = []
    for poly in us:
        ring = np.array(poly[0], np.float64)
        mlon, mlat = ring[:, 0].mean(), ring[:, 1].mean()
        if mlat > 50 and (mlon < -129.6 or mlon > 0):
            ring[:, 0] = np.where(ring[:, 0] < 0, ring[:, 0] + 360, ring[:, 0])
            out.append(np.stack([(ring[:, 0] - LON0) * COS * K, (LAT1 - ring[:, 1]) * K], 1))
    return out


def _borders():
    """Only boundaries that already existed in 1867: Alaska/British line (1825), US/British (1818-46), US/Mexico (1848-54)."""
    b = json.load(open(os.path.join(HERE, "geo/ne_50m_admin_0_boundary_lines_land.geojson")))
    out = []
    for ft in b["features"]:
        g = ft["geometry"]; lines = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
        for ln in lines:
            a = np.array(ln, np.float64)
            if a[:, 0].max() < -60 and a[:, 1].min() > 24 and a[:, 0].min() > -170:
                a[:, 0] += 360
                out.append(np.stack([(a[:, 0] - LON0) * COS * K, (LAT1 - a[:, 1]) * K], 1))
    return out


def build(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    os.makedirs(cache, exist_ok=True)
    f0 = f"{cache}/map0.png"
    if os.path.exists(f0):
        return load(cache)
    w, h = MW, MH
    rings = _rings()
    land = Image.new("L", (w, h), 0); d = ImageDraw.Draw(land)
    for r in rings: d.polygon([tuple(p) for p in r], fill=255)
    hl = _rings(True)
    for r in hl: d.polygon([tuple(p) for p in r], fill=0)
    land = np.asarray(land) > 127
    al = Image.new("L", (w, h), 0); d = ImageDraw.Draw(al)
    for r in _alaska(): d.polygon([tuple(p) for p in r], fill=255)
    col = (np.asarray(al) > 127) & land
    inkm = np.zeros((h, w), np.float32)
    dist = cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5)
    for d0, wd in [(8, 2.2), (19, 1.8), (32, 1.5), (48, 1.3)]:
        inkm = np.maximum(inkm, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * 0.85)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wav = np.abs(((yy + 4 * np.sin(xx / 46)) % 22) - 11) < 1.1
    inkm = np.maximum(inkm, wav * (dist > 64) * 0.42); del wav, dist
    h1 = np.abs(((xx + yy) % 13) - 6.5) < 1.2
    inkm = np.maximum(inkm, col * h1 * 0.7); del h1
    h2 = np.abs(((xx - yy) % 13) - 6.5) < 1.1
    inkm = np.maximum(inkm, col * h2 * 0.45); del h2
    inkm = np.maximum(inkm, (land & ~col) * (np.abs(((xx + yy * 0.3) % 22) - 11) < 1.0) * 0.38)
    del xx, yy
    im = Image.fromarray((inkm * 255).astype(np.uint8)); del inkm
    d = ImageDraw.Draw(im)

    def dash(q, wd, on_len=22, period=40):
        res = np.asarray(q, np.float64); seg = np.hypot(*np.diff(res, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
        s = np.arange(0, L[-1], 2.0); px, py = np.interp(s, L, res[:, 0]), np.interp(s, L, res[:, 1]); on = (s % period) < on_len
        for i in range(1, len(s)):
            if on[i]: d.line([(px[i - 1], py[i - 1]), (px[i], py[i])], fill=255, width=wd)
    # graticule every 10 degrees, fine dotted
    for lon in range(-20, 321, 10): dash([M(lon if lon <= 180 else lon - 360, LAT0), M(lon if lon <= 180 else lon - 360, LAT1)], 2)
    for lat in range(10, 81, 10): dash([(0, M(0, lat)[1]), (w, M(0, lat)[1])], 2)
    # coastlines: each ring outlined (skip specks)
    for r in rings + hl:
        if len(r) < 4: continue
        q = np.vstack([r, r[:1]]); wd = 6 if np.ptp(r[:, 0]) > 60 else 4
        seam = np.abs(q[:, 0] - SEAM) < 1.0
        cut = seam[:-1] & seam[1:]                    # segments lying on the 180th meridian are not coast
        run = [tuple(q[0])]
        for i in range(len(q) - 1):
            if cut[i]:
                if len(run) > 1: d.line(run, fill=255, width=wd, joint="curve")
                run = [tuple(q[i + 1])]
            else: run.append(tuple(q[i + 1]))
        if len(run) > 1: d.line(run, fill=255, width=wd, joint="curve")
    for b in _borders(): dash([tuple(p) for p in b], 4)
    for c in CITIES.values():
        x, y = M(*c); d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=255)
    # compass rose in the north-west Pacific
    cx, cy = M(168, 24); R = 170
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=255, width=4); d.ellipse([cx - R * .8, cy - R * .8, cx + R * .8, cy + R * .8], outline=255, width=2)
    for k in range(8):
        a = k * math.pi / 4 - math.pi / 2; rr = R * (1.3 if k % 2 == 0 else 0.8)
        tip = (cx + math.cos(a) * rr, cy + math.sin(a) * rr)
        l = (cx + math.cos(a + 0.35) * R * .2, cy + math.sin(a + 0.35) * R * .2); r_ = (cx + math.cos(a - 0.35) * R * .2, cy + math.sin(a - 0.35) * R * .2)
        d.polygon([tip, l, (cx, cy)], fill=255); d.line([tip, r_, (cx, cy)], fill=255, width=3)

    def label(text, lon, lat, fname, size, sp):
        f = font(fname, size); x, y = M(lon, lat)
        tw = sum(f.getlength(c) for c in text) + sp * (len(text) - 1); x -= tw / 2
        for c in text:
            d.text((x, y), c, font=f, fill=235); x += f.getlength(c) + sp
    label("PACIFIC  OCEAN", -165, 38, "italic", 130, 24)
    label("ARCTIC  OCEAN", -165, 80.5, "italic", 90, 18)
    label("BERING SEA", 179, 57.5, "italic", 54, 10)
    label("RUSSIAN  EMPIRE", 95, 63, "serif", 130, 30)
    label("BRITISH  NORTH  AMERICA", -109, 57.6, "serif", 70, 16)
    label("UNITED  STATES", -101, 41.6, "serif", 90, 22)
    label("ALASKA", -153, 63.6, "serif", 58, 14)
    label("CHINA", 105, 36, "serif", 64, 16)
    a = np.asarray(im, np.float32) / 255
    gray = (255 - a * 230).astype(np.uint8)
    cv2.imwrite(f0, gray)
    # yellow paint layer for Alaska at half resolution (multiplied over the map)
    cm = cv2.resize(col.astype(np.uint8) * 255, (w // 2, h // 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    r = np.random.default_rng(5)
    st = cv2.blur(r.normal(0, 1, cm.shape).astype(np.float32), (61, 3)); st /= st.std()
    rough = cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 4)
    am = np.clip(cv2.GaussianBlur(cm, (0, 0), 1.5) * 1.2 + rough * 0.25 - 0.1, 0, 1)
    am *= 1 - 0.35 * (cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 1.0) > 0.7)
    shade = np.clip(1 + 0.05 * st, 0.85, 1.1)
    np.save(f"{cache}/yel_a.npy", am.astype(np.float16)); np.save(f"{cache}/yel_s.npy", shade.astype(np.float16))
    return load(cache)


def load(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    g0 = cv2.imread(f"{cache}/map0.png", cv2.IMREAD_GRAYSCALE)
    mips = [g0]
    for _ in range(3): mips.append(cv2.resize(mips[-1], (mips[-1].shape[1] // 2, mips[-1].shape[0] // 2), interpolation=cv2.INTER_AREA))
    ya = np.load(f"{cache}/yel_a.npy").astype(np.float32); ys = np.load(f"{cache}/yel_s.npy").astype(np.float32)
    return mips, ya, ys


if __name__ == "__main__":
    import time; t = time.time()
    mips, _, _ = build(); print(MW, MH, time.time() - t)
    cv2.imwrite(os.path.join(HERE, "out_atlas_preview.png"), mips[3])
