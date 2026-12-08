"""One engraved paper map of the whole world that wraps around at the 180th meridian (the camera can fly across it).
Centred on the Atlantic, where the story is. Coastlines: Natural Earth 1:50m (public domain), simplified at this scale."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, json
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import INK, BOARD, YEL, font

COS = math.cos(math.radians(25))
MW = 286 * 36                       # map width in px; a multiple of 13 and 22 so every hatch pattern wraps seamlessly
K = MW / (360 * COS)                # px per degree of latitude (~31.6)
LAT0, LAT1 = -64.0, 76.0
MH = int(round((LAT1 - LAT0) * K))
PAD = 320                           # wrap padding for distance fields


def M(lon, lat):
    """Map px of a lon/lat. Linear in lon (no wrapping): lon 200 lies one copy to the right of lon -160."""
    return ((lon + 180) * COS * K, (LAT1 - lat) * K)


def lon_of(x): return x / (COS * K) - 180


# lon/lat of every place the story touches
PL = {
    "tordesillas": (-5.00, 41.50), "lisbon": (-9.14, 38.72), "seville": (-5.98, 37.39), "cadiz": (-6.29, 36.53),
    "rome": (12.50, 41.90), "genoa": (8.93, 44.41), "valencia": (-0.38, 39.47), "madrid": (-3.70, 40.42),
    "zaragoza": (-0.88, 41.65), "badajoz": (-6.97, 38.88), "setubal": (-8.89, 38.52), "alcacovas": (-8.15, 38.39),
    "paris": (2.35, 48.86), "london": (-0.13, 51.51), "amsterdam": (4.90, 52.37),
    "capeverde": (-23.51, 14.93), "azores": (-28.0, 38.6), "canaries": (-15.5, 28.1), "goodhope": (18.47, -34.36),
    "calicut": (75.78, 11.25), "goa": (73.83, 15.49), "malacca": (102.25, 2.19), "macau": (113.54, 22.20),
    "tanegashima": (130.98, 30.6), "ternate": (127.38, 0.79), "mactan": (123.97, 10.29), "manila": (120.98, 14.60),
    "acapulco": (-99.88, 16.85), "isabela": (-71.08, 19.89), "pascoal": (-39.40, -16.90), "saopaulo": (-46.63, -23.55),
    "rio": (-43.17, -22.91), "ouropreto": (-43.50, -20.39), "guinea": (-1.0, 5.0),
}
DOTS = ["tordesillas", "lisbon", "seville", "cadiz", "rome", "genoa", "valencia", "madrid", "zaragoza", "badajoz", "paris", "london",
        "amsterdam", "calicut", "goa", "malacca", "macau", "ternate", "manila", "acapulco", "isabela", "saopaulo", "rio", "ouropreto"]


def _xy(ring):
    ring = np.asarray(ring, np.float64)
    return np.stack([(ring[:, 0] + 180) * COS * K, (LAT1 - ring[:, 1]) * K], 1)


def _rings(holes=False):
    land = json.load(open(os.path.join(HERE, "geo/ne_50m_land.geojson")))
    out = []
    for ft in land["features"]:
        g = ft["geometry"]; polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            for ring in (poly[1:] if holes else poly[:1]):
                r = np.asarray(ring, np.float64)
                if r[:, 1].max() < LAT0 - 3 or r[:, 1].min() > LAT1 + 3: continue
                out.append((r, _xy(r)))
    return out


def _country(names, keep=lambda lon, lat: True):
    c = json.load(open(os.path.join(HERE, "geo/ne_50m_admin_0_countries.geojson")))
    out = []
    for ft in c["features"]:
        if ft["properties"]["ADMIN"] not in names: continue
        g = ft["geometry"]; polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            r = np.asarray(poly[0], np.float64)
            if keep(r[:, 0].mean(), r[:, 1].mean()): out.append(_xy(r))
    return out


def _iberian_border():
    """Castile/Portugal: the only land border drawn (it already existed in 1494)."""
    b = json.load(open(os.path.join(HERE, "geo/ne_50m_admin_0_boundary_lines_land.geojson")))
    out = []
    for ft in b["features"]:
        g = ft["geometry"]; lines = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
        for ln in lines:
            a = np.asarray(ln, np.float64)
            if a[:, 0].min() > -9.6 and a[:, 0].max() < -6.0 and a[:, 1].min() > 36.8 and a[:, 1].max() < 42.3: out.append(_xy(a))
    return out


# regions that paint yellow (each: country names + filter), kept as small crops
REGIONS = {
    "iberia": (("Spain", "Portugal"), lambda lo, la: la > 35.5 and lo > -10, None),
    "brazil_east": (("Brazil",), lambda lo, la: True, -46.5),
    "brazil": (("Brazil",), lambda lo, la: True, None),
    "moluccas": (("Indonesia",), lambda lo, la: 124 < lo < 129.6 and -2.6 < la < 3, None),
    "philippines": (("Philippines",), lambda lo, la: True, None),
}


def _poly_mask(polys, x0, y0, w, h):
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    for p in polys: d.polygon([(x - x0, y - y0) for x, y in p], fill=255)
    return np.asarray(im) > 127


def build(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    os.makedirs(cache, exist_ok=True)
    f0 = f"{cache}/map0.png"
    if os.path.exists(f0): return load(cache)
    w, h = MW, MH
    rings = _rings(); hl = _rings(True)
    land = Image.new("L", (w, h), 0); d = ImageDraw.Draw(land)
    for _, r in rings: d.polygon([tuple(p) for p in r], fill=255)
    for _, r in hl: d.polygon([tuple(p) for p in r], fill=0)
    land = np.asarray(land) > 127
    feat = _poly_mask(_country(("Spain", "Portugal"), REGIONS["iberia"][1]), 0, 0, w, h) & land
    # distance to land, computed on a wrapped strip so the coast lines continue across the seam
    lp = np.concatenate([land[:, -PAD:], land, land[:, :PAD]], 1)
    dist = cv2.distanceTransform((~lp).astype(np.uint8), cv2.DIST_L2, 5)[:, PAD:PAD + w]
    inkm = np.zeros((h, w), np.float32)
    for d0, wd in [(8, 2.2), (19, 1.8), (32, 1.5), (48, 1.3)]:
        inkm = np.maximum(inkm, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * 0.85)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wav = np.abs(((yy + 4 * np.sin(xx * 2 * math.pi * 36 / w)) % 22) - 11) < 1.1
    inkm = np.maximum(inkm, wav * (dist > 64) * 0.42); del wav, dist
    h1 = np.abs(((xx + yy) % 13) - 6.5) < 1.2
    inkm = np.maximum(inkm, feat * h1 * 0.7); del h1
    h2 = np.abs(((xx - yy) % 13) - 6.5) < 1.1
    inkm = np.maximum(inkm, feat * h2 * 0.45); del h2
    inkm = np.maximum(inkm, (land & ~feat) * (np.abs(((xx + yy * 0.3) % 22) - 11) < 1.0) * 0.38)
    del xx, yy
    im = Image.fromarray((inkm * 255).astype(np.uint8)); del inkm
    d = ImageDraw.Draw(im)

    def dash(q, wd, on_len=22, period=40):
        res = np.asarray(q, np.float64); seg = np.hypot(*np.diff(res, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
        s = np.arange(0, L[-1], 2.0); px, py = np.interp(s, L, res[:, 0]), np.interp(s, L, res[:, 1]); on = (s % period) < on_len
        for i in range(1, len(s)):
            if on[i]: d.line([(px[i - 1], py[i - 1]), (px[i], py[i])], fill=255, width=wd)
    for lon in range(-180, 180, 10): dash([M(lon, LAT1), M(lon, LAT0)], 2)
    for lat in range(-60, 71, 10): dash([(0, M(0, lat)[1]), (w, M(0, lat)[1])], 2)
    # coastlines (segments lying on the 180th meridian are Natural Earth's cut, not coast)
    for raw, r in rings + hl:
        if len(r) < 4: continue
        q = np.vstack([r, r[:1]]); rq = np.vstack([raw, raw[:1]])
        wd = 6 if np.ptp(r[:, 0]) > 60 else 4
        seam = np.abs(np.abs(rq[:, 0]) - 180) < 1e-6
        cut = seam[:-1] & seam[1:]
        run = [tuple(q[0])]
        for i in range(len(q) - 1):
            if cut[i]:
                if len(run) > 1: d.line(run, fill=255, width=wd, joint="curve")
                run = [tuple(q[i + 1])]
            else: run.append(tuple(q[i + 1]))
        if len(run) > 1: d.line(run, fill=255, width=wd, joint="curve")
    for b in _iberian_border(): dash([tuple(p) for p in b], 4, 14, 26)
    for n in DOTS:
        x, y = M(*PL[n]); d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=255)
    # compass rose in the southern Indian Ocean
    cx, cy = M(78, -42); R = 170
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
    label("ATLANTIC  OCEAN", -32, 31, "italic", 92, 16)
    label("PACIFIC  OCEAN", -128, -10, "italic", 110, 20)
    label("PACIFIC  OCEAN", 172, 22, "italic", 92, 16)
    label("INDIAN  OCEAN", 78, -18, "italic", 100, 18)
    label("SOUTH  CHINA  SEA", 114, 14.5, "italic", 34, 6)
    label("MEDITERRANEAN", 20, 34.3, "italic", 34, 6)
    label("AFRICA", 20, 8, "serif", 100, 26)
    label("ARABIA", 46, 24, "serif", 54, 12)
    label("INDIA", 78, 24, "serif", 58, 14)
    label("CHINA", 104, 34, "serif", 70, 18)
    label("JAPAN", 142, 44, "serif", 34, 8)
    label("CASTILE", -2.6, 38.9, "serif", 34, 7)
    label("PORTUGAL", -15.5, 41.6, "serif", 30, 6)
    a = np.asarray(im, np.float32) / 255
    gray = (255 - a * 230).astype(np.uint8)
    cv2.imwrite(f0, gray)
    # yellow paint layers at half resolution, each a crop: alpha + streaky shade
    r = np.random.default_rng(5); meta = {}
    for name, (names, keep, east_of) in REGIONS.items():
        polys = _country(names, keep)
        allp = np.vstack(polys); x0, y0 = (allp.min(0) - 30).astype(int); x1, y1 = (allp.max(0) + 30).astype(int)
        m = _poly_mask(polys, x0, y0, x1 - x0, y1 - y0) & land[max(0, y0):y1, max(0, x0):x1][:y1 - y0, :x1 - x0]
        if east_of is not None:
            xs = np.arange(x0, x1) / (COS * K) - 180
            m &= (xs >= east_of)[None, :]
        cm = cv2.resize(m.astype(np.uint8) * 255, ((x1 - x0) // 2, (y1 - y0) // 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        st = cv2.blur(r.normal(0, 1, cm.shape).astype(np.float32), (61, 3)); st /= st.std() + 1e-6
        rough = cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 4)
        am = np.clip(cv2.GaussianBlur(cm, (0, 0), 1.5) * 1.2 + rough * 0.25 - 0.1, 0, 1) * (cv2.GaussianBlur(cm, (0, 0), 3) > 0.02)
        am *= 1 - 0.35 * (cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 1.0) > 0.7)
        shade = np.clip(1 + 0.05 * st, 0.85, 1.1)
        np.save(f"{cache}/yel_{name}_a.npy", am.astype(np.float16)); np.save(f"{cache}/yel_{name}_s.npy", shade.astype(np.float16))
        meta[name] = [int(x0), int(y0)]
    json.dump(meta, open(f"{cache}/yel.json", "w"))
    return load(cache)


def load(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    g0 = cv2.imread(f"{cache}/map0.png", cv2.IMREAD_GRAYSCALE)
    mips = [g0]
    for _ in range(3): mips.append(cv2.resize(mips[-1], (mips[-1].shape[1] // 2, mips[-1].shape[0] // 2), interpolation=cv2.INTER_AREA))
    meta = json.load(open(f"{cache}/yel.json"))
    yel = {n: (np.load(f"{cache}/yel_{n}_a.npy").astype(np.float32), np.load(f"{cache}/yel_{n}_s.npy").astype(np.float32), tuple(o))
           for n, o in meta.items()}
    return mips, yel


if __name__ == "__main__":
    import time; t = time.time()
    mips, yel = build(); print(MW, MH, K, time.time() - t)
    cv2.imwrite(os.path.join(HERE, "out_atlas_preview.png"), mips[2])
