"""Two engraved paper maps in ONE projection (equirectangular, standard parallel ~41°):
  * the world, wrapping at the 180th meridian (the camera can fly across the Pacific);
  * a 6x more detailed crop of Europe 1914, laid exactly over the world map, used when the camera zooms in.
Coastlines and rivers: Natural Earth (public domain). Borders of 1914: aourednik/historical-basemaps (GPL-3.0),
cut to the Natural Earth coast. Labels are drawn later, in screen space, by mapscene.py."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, json
import numpy as np, cv2
from PIL import Image, ImageDraw

COS = 0.75
MW = 286 * 36                       # world map width in px; a multiple of 13 and 22 so the hatching wraps seamlessly
K = MW / (360 * COS)                # world px per degree of latitude (~38.1)
LAT0, LAT1 = -58.0, 78.0
MH = int(round((LAT1 - LAT0) * K))
PAD = 320
R = 6                               # Europe px per world px
EK = K * R
E_LON0, E_LON1, E_LAT0, E_LAT1 = -12.0, 48.0, 29.0, 63.0
EW = int(round((E_LON1 - E_LON0) * COS * EK)); EH = int(round((E_LAT1 - E_LAT0) * EK))


def M(lon, lat):
    """World px of a lon/lat. Linear in lon (no wrapping): lon 200 lies one copy to the right of lon -160."""
    return ((lon + 180) * COS * K, (LAT1 - lat) * K)


def ME(lon, lat):
    """Europe px of a lon/lat."""
    return ((lon - E_LON0) * COS * EK, (E_LAT1 - lat) * EK)


EX0, EY0 = M(E_LON0, E_LAT1)        # world px of the Europe crop's top-left corner


def lon_of(x): return x / (COS * K) - 180


# lon/lat of every place the story touches
PL = {
    "sarajevo": (18.41, 43.86), "vienna": (16.37, 48.21), "budapest": (19.04, 47.50), "berlin": (13.40, 52.52),
    "belgrade": (20.46, 44.82), "petersburg": (30.32, 59.94), "paris": (2.35, 48.86), "london": (-0.13, 51.51),
    "brussels": (4.35, 50.85), "liege": (5.57, 50.63), "leuven": (4.70, 50.88), "dinant": (4.91, 50.26),
    "mons": (3.95, 50.45), "nieuwpoort": (2.75, 51.13), "ypres": (2.88, 50.85), "bordeaux": (-0.58, 44.84),
    "constantinople": (28.98, 41.01), "luxembourg": (6.13, 49.61), "tannenberg": (20.13, 53.50), "lemberg": (24.03, 49.84),
    "cer": (19.45, 44.62), "rome": (12.50, 41.90), "metz": (6.18, 49.12), "strasbourg": (7.75, 48.58),
    "portsmouth": (-1.09, 50.80), "wilhelmshaven": (8.13, 53.52), "bergen": (5.32, 60.39), "aachen": (6.08, 50.78),
    "reims": (4.03, 49.26), "verdun": (5.38, 49.16), "amsterdam": (4.90, 52.37), "warsaw": (21.01, 52.23),
    "prague": (14.42, 50.08), "helsinki": (24.94, 60.17), "riga": (24.11, 56.95), "kiev": (30.52, 50.45),
    "moscow": (37.62, 55.76), "mulhouse": (7.34, 47.75), "nancy": (6.18, 48.69), "antwerp": (4.40, 51.22),
    "lome": (1.22, 6.13), "apia": (-171.76, -13.83), "rabaul": (152.17, -4.20), "tsingtao": (120.38, 36.07),
    "dar": (39.28, -6.79), "delhi": (77.21, 28.61), "ottawa": (-75.70, 45.42), "sydney": (151.21, -33.87),
    "algiers": (3.06, 36.75), "dakar": (-17.45, 14.69), "tokyo": (139.69, 35.69), "washington": (-77.04, 38.90),
}
DOTS = ["sarajevo", "vienna", "budapest", "berlin", "belgrade", "petersburg", "paris", "london", "brussels", "liege",
        "leuven", "dinant", "mons", "nieuwpoort", "ypres", "bordeaux", "constantinople", "luxembourg", "rome",
        "metz", "strasbourg", "reims", "verdun", "amsterdam", "warsaw", "prague", "antwerp", "lemberg", "moscow"]
RIVERS = {"Marne", "Seine", "Somme", "Rhein", "Rhine", "Rhin", "Maas", "Mosel", "Danube", "Donau", "Sava", "Drina", "Bosna",
          "Morava", "Elbe", "Vistula", "Oder", "Thames", "Neman", "Dniester", "Dnepr", "Dnepre", "Prut", "Neva"}
BIG_RIVERS = {"Danube", "Donau", "Rhein", "Rhine", "Rhin", "Vistula", "Elbe", "Dnepr", "Dnepre"}
AISNE = [(5.0, 48.95), (4.92, 49.18), (4.72, 49.40), (4.37, 49.51), (4.12, 49.43), (3.90, 49.40), (3.60, 49.37),
         (3.32, 49.38), (3.05, 49.42), (2.83, 49.42)]


def _features(fname):
    return json.load(open(os.path.join(HERE, "geo", fname)))["features"]


def _polys(geom):
    return [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]


def _land_rings(holes=False):
    out = []
    for ft in _features("ne_50m_land.geojson"):
        for poly in _polys(ft["geometry"]):
            for ring in (poly[1:] if holes else poly[:1]):
                out.append(np.asarray(ring, np.float64))
    return out


def _proj(P, ring):
    ring = np.asarray(ring, np.float64); x, y = P(ring[:, 0], ring[:, 1])
    return np.stack([x, y], 1)


def _mask(polys, w, h, scale=1.0):
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    for p in polys:
        if len(p) > 2: d.polygon([(x * scale, y * scale) for x, y in p], fill=255)
    return np.asarray(im) > 127


def _hist(names):
    """Outer rings of 1914 polities by NAME."""
    out = []
    for ft in _features("world_1914.geojson"):
        if ft["properties"]["NAME"] in names:
            for poly in _polys(ft["geometry"]): out.append(np.asarray(poly[0], np.float64))
    return out


def _ne(names):
    out = []
    for ft in _features("ne_50m_admin_0_countries.geojson"):
        if ft["properties"]["ADMIN"] in names:
            for poly in _polys(ft["geometry"]): out.append(np.asarray(poly[0], np.float64))
    return out


ALSACE = [(5.85, 49.52), (6.55, 49.52), (6.95, 49.22), (7.70, 49.06), (8.25, 48.98), (7.65, 47.55), (7.05, 47.38), (5.85, 47.38)]
GNG = [(140.8, -1.5), (160, -1.5), (160, -7.2), (150, -7.8), (147.5, -8.3), (144, -7.6), (140.8, -6.4)]
# yellow paint layers: name -> (atlas, source, names, clip polygon in lon/lat or None)
REGIONS = {
    "central": ("E", "h", ("German Empire", "Austro-Hungarian Empire"), None),
    "germany": ("E", "h", ("German Empire",), None),
    "ah": ("E", "h", ("Austro-Hungarian Empire",), None),
    "bosnia": ("E", "n", ("Bosnia and Herzegovina",), None),
    "serbia": ("E", "h", ("Serbia",), None),
    "belgium": ("E", "h", ("Belgium",), None),
    "alsace": ("E", "h", ("German Empire",), ALSACE),
    "eprussia": ("E", "h", ("German Empire",), [(18.5, 55.5), (23.5, 55.5), (23.5, 53.2), (18.5, 53.2)]),
    "russia_e": ("E", "h", ("Russian Empire", "Grand Duchy of Finland"), None),
    "france": ("E", "h", ("France",), [(-6, 52), (10, 52), (10, 41), (-6, 41)]),
    "britain": ("E", "h", ("United Kingdom of Great Britain and Ireland",), None),
    "colonies": ("W", "h", ("Togoland", "Kamerun", "German E. Africa (Tanganyika)", "German South-West Africa", "Samoa"), None),
    "gng": ("W", "n", ("Papua New Guinea",), GNG),
    "empires4": ("W", "h", ("German Empire", "Austro-Hungarian Empire", "Russian Empire", "Grand Duchy of Finland", "Ottoman Empire"),
                 [(-10, 72), (60, 72), (60, 12), (-10, 12)]),
}


def _dash_line(d, pts, wd, on_len, period, fill=255):
    q = np.asarray(pts, np.float64)
    if len(q) < 2: return
    seg = np.hypot(*np.diff(q, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
    if L[-1] < 1: return
    s = np.arange(0, L[-1], 2.0); px, py = np.interp(s, L, q[:, 0]), np.interp(s, L, q[:, 1]); on = (s % period) < on_len
    run = []
    for i in range(len(s)):
        if on[i]: run.append((px[i], py[i]))
        elif run:
            if len(run) > 1: d.line(run, fill=fill, width=wd)
            run = []
    if len(run) > 1: d.line(run, fill=fill, width=wd)


def _borders(P, w, h, sub, wd, on_len, period, d, bbox=None):
    """Dashed land borders between 1914 polities, drawn once each (from the lower-numbered side)."""
    lw, lh = w // sub, h // sub
    feats = [ft for ft in _features("world_1914.geojson")]
    lab = np.zeros((lh, lw), np.int32)
    im = Image.new("I", (lw, lh), 0); dd = ImageDraw.Draw(im)
    for i, ft in enumerate(feats):
        for poly in _polys(ft["geometry"]):
            xy = _proj(P, poly[0]) / sub
            if bbox is not None:
                if xy[:, 0].max() < -50 or xy[:, 0].min() > lw + 50 or xy[:, 1].max() < -50 or xy[:, 1].min() > lh + 50: continue
            if len(xy) > 2: dd.polygon([tuple(p) for p in xy], fill=i + 1)
    lab = np.asarray(im, np.int32)
    land = np.zeros((lh, lw), np.uint8); im2 = Image.new("L", (lw, lh), 0); d2 = ImageDraw.Draw(im2)
    for r in _land_rings():
        xy = _proj(P, r) / sub
        if xy[:, 0].max() < 0 or xy[:, 0].min() > lw or xy[:, 1].max() < 0 or xy[:, 1].min() > lh: continue
        if len(xy) > 2: d2.polygon([tuple(p) for p in xy], fill=255)
    land = np.asarray(im2) > 127
    # fill land the 1914 polygons miss with the nearest polity
    src = np.where(lab > 0, 0, 255).astype(np.uint8)
    _, near = cv2.distanceTransformWithLabels(src, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(lab > 0)
    lut = np.zeros(len(ys) + 1, np.int32); lut[1:] = lab[ys, xs]     # labels are numbered in scan order
    full = np.where(land, lut[near], 0)
    full = cv2.medianBlur(full.astype(np.uint16), 5).astype(np.int32) * land
    for i in np.unique(full):
        if i == 0: continue
        m = (full == i).astype(np.uint8)
        cs, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        for c in cs:
            c = c[:, 0, :].astype(np.float64)
            if len(c) < 8: continue
            # outward neighbour label for every contour point
            ctr = np.roll(c, -2, 0) - np.roll(c, 2, 0); nx, ny = ctr[:, 1], -ctr[:, 0]; nn = np.hypot(nx, ny) + 1e-9
            ox = np.clip((c[:, 0] + nx / nn * 2.5).round().astype(int), 0, lw - 1); oy = np.clip((c[:, 1] + ny / nn * 2.5).round().astype(int), 0, lh - 1)
            ix = np.clip((c[:, 0] - nx / nn * 2.5).round().astype(int), 0, lw - 1); iy = np.clip((c[:, 1] - ny / nn * 2.5).round().astype(int), 0, lh - 1)
            o1, o2 = full[oy, ox], full[iy, ix]
            other = np.where(o1 != i, o1, o2)
            keep = (other > i)
            run = []
            k = cv2.GaussianBlur(c.reshape(-1, 1, 2).astype(np.float32), (1, 9), 0).reshape(-1, 2) if len(c) > 12 else c
            for j in range(len(c)):
                if keep[j]: run.append((k[j, 0] * sub + sub / 2, k[j, 1] * sub + sub / 2))
                else:
                    if len(run) > 3: _dash_line(d, run, wd, on_len, period)
                    run = []
            if len(run) > 3: _dash_line(d, run, wd, on_len, period)


def _ink_base(land, dists, wds, wave_period, wave_amp, wave_far, hatch, hatch_w, hatch_v, wrap):
    h, w = land.shape
    if wrap:
        lp = np.concatenate([land[:, -PAD:], land, land[:, :PAD]], 1)
        dist = cv2.distanceTransform((~lp).astype(np.uint8), cv2.DIST_L2, 5)[:, PAD:PAD + w]
    else:
        dist = cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5)
    inkm = np.zeros((h, w), np.float32)
    for d0, wd in zip(dists, wds):
        inkm = np.maximum(inkm, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * 0.85)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wav = np.abs(((yy + wave_amp * np.sin(xx * 2 * math.pi / (wave_period * 13))) % wave_period) - wave_period / 2) < wave_period / 20
    inkm = np.maximum(inkm, wav * (dist > wave_far) * 0.42); del wav, dist
    inkm = np.maximum(inkm, land * (np.abs(((xx + yy * 0.3) % hatch) - hatch / 2) < hatch_w) * hatch_v)
    del xx, yy
    return Image.fromarray((inkm * 255).astype(np.uint8))


def _yellow(P, land, polys, clip, rng_, sub_scale):
    allp = np.vstack(polys); x0, y0 = (allp.min(0) - 30).astype(int); x1, y1 = (allp.max(0) + 30).astype(int)
    h, w = land.shape
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(w, x1), min(h, y1)
    m = _mask([p - (x0, y0) for p in polys], x1 - x0, y1 - y0) & land[y0:y1, x0:x1]
    if clip is not None: m &= _mask([_proj(P, clip) - (x0, y0)], x1 - x0, y1 - y0)
    ys, xs = np.nonzero(m)
    if not len(xs): return None
    bx0, by0, bx1, by1 = xs.min() - 20, ys.min() - 20, xs.max() + 20, ys.max() + 20
    bx0, by0 = max(0, bx0), max(0, by0)
    m = m[by0:by1, bx0:bx1]; x0 += bx0; y0 += by0
    cm = cv2.resize(m.astype(np.uint8) * 255, (max(1, m.shape[1] // sub_scale), max(1, m.shape[0] // sub_scale)), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    st = cv2.blur(rng_.normal(0, 1, cm.shape).astype(np.float32), (61, 3)); st /= st.std() + 1e-6
    rough = cv2.GaussianBlur(rng_.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 4)
    am = np.clip(cv2.GaussianBlur(cm, (0, 0), 1.5) * 1.2 + rough * 0.25 - 0.1, 0, 1) * (cv2.GaussianBlur(cm, (0, 0), 3) > 0.02)
    am *= 1 - 0.35 * (cv2.GaussianBlur(rng_.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 1.0) > 0.7)
    shade = np.clip(1 + 0.05 * st, 0.85, 1.1)
    return am.astype(np.float16), shade.astype(np.float16), (int(x0), int(y0))


def build_world(cache):
    P = M; w, h = MW, MH
    rings = [_proj(P, r) for r in _land_rings()]; hl = [_proj(P, r) for r in _land_rings(True)]
    raws = _land_rings() + _land_rings(True)
    land = _mask(rings, w, h) & ~_mask(hl, w, h)
    im = _ink_base(land, (8, 19, 32, 48), (2.2, 1.8, 1.5, 1.3), 22, 4, 64, 22, 1.0, 0.38, True)
    d = ImageDraw.Draw(im)
    for lon in range(-180, 180, 10): _dash_line(d, [M(lon, LAT1), M(lon, LAT0)], 2, 22, 40)
    for lat in range(-50, 71, 10): _dash_line(d, [(0, M(0, lat)[1]), (w, M(0, lat)[1])], 2, 22, 40)
    _borders(P, w, h, 2, 2, 10, 18, d)
    for raw, r in zip(raws, rings + hl):
        if len(r) < 4: continue
        q = np.vstack([r, r[:1]]); rq = np.vstack([raw, raw[:1]])
        wd = 5 if np.ptp(r[:, 0]) > 60 else 3
        seam = np.abs(np.abs(rq[:, 0]) - 180) < 1e-6; cut = seam[:-1] & seam[1:]
        run = [tuple(q[0])]
        for i in range(len(q) - 1):
            if cut[i]:
                if len(run) > 1: d.line(run, fill=255, width=wd, joint="curve")
                run = [tuple(q[i + 1])]
            else: run.append(tuple(q[i + 1]))
        if len(run) > 1: d.line(run, fill=255, width=wd, joint="curve")
    a = np.asarray(im, np.float32) / 255
    cv2.imwrite(f"{cache}/world0.png", (255 - a * 230).astype(np.uint8))
    return land


def build_europe(cache):
    P = ME; w, h = EW, EH
    inb = lambda xy: not (xy[:, 0].max() < -100 or xy[:, 0].min() > w + 100 or xy[:, 1].max() < -100 or xy[:, 1].min() > h + 100)
    rings = [r for r in (_proj(P, q) for q in _land_rings()) if inb(r)]
    hl = [r for r in (_proj(P, q) for q in _land_rings(True)) if inb(r)]
    land = _mask(rings, w, h) & ~_mask(hl, w, h)
    im = _ink_base(land, (24, 60, 100, 150), (3.6, 3.2, 3.0, 2.8), 70, 12, 190, 64, 2.6, 0.36, False)
    d = ImageDraw.Draw(im)
    for lon in range(-10, 50, 5): _dash_line(d, [ME(lon, E_LAT1), ME(lon, E_LAT0)], 4, 60, 108)
    for lat in range(30, 64, 5): _dash_line(d, [ME(E_LON0, lat), ME(E_LON1, lat)], 4, 60, 108)
    # rivers (Natural Earth 10m) + the Aisne by hand
    for fname in ("ne_10m_rivers_lake_centerlines.geojson", "ne_10m_rivers_europe.geojson"):
        for ft in _features(fname):
            g = ft["geometry"]
            if g is None: continue
            lines = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
            nm = ft["properties"].get("name") or ""
            if nm not in RIVERS: continue
            for ln in lines:
                xy = _proj(P, ln)
                if not inb(xy) or len(xy) < 2: continue
                d.line([tuple(p) for p in xy], fill=200, width=7 if nm in BIG_RIVERS else 5, joint="curve")
    d.line([tuple(p) for p in _proj(P, AISNE)], fill=200, width=5, joint="curve")
    _borders(P, w, h, 4, 9, 40, 70, d, bbox=True)
    for r in rings + hl:
        if len(r) < 4: continue
        d.line([tuple(p) for p in np.vstack([r, r[:1]])], fill=255, width=12 if np.ptp(r[:, 0]) > 400 else 8, joint="curve")
    for n in DOTS:
        x, y = ME(*PL[n]); d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=255)
    a = np.asarray(im, np.float32) / 255
    cv2.imwrite(f"{cache}/eu0.png", (255 - a * 230).astype(np.uint8))
    # feather for laying the crop over the world map
    fh, fw = h // 8, w // 8
    yy, xx = np.mgrid[0:fh, 0:fw].astype(np.float32)
    e = np.minimum.reduce([xx, fw - 1 - xx, yy, fh - 1 - yy])
    np.save(f"{cache}/eu_feather.npy", np.clip(e / 50, 0, 1).astype(np.float32))
    return land


def build(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    os.makedirs(cache, exist_ok=True)
    if os.path.exists(f"{cache}/eu0.png") and os.path.exists(f"{cache}/yel.json"): return load(cache)
    lands = {"W": build_world(cache), "E": build_europe(cache)}
    r = np.random.default_rng(5); meta = {}
    for name, (at, src, names, clip) in REGIONS.items():
        P = ME if at == "E" else M
        raw = _hist(names) if src == "h" else _ne(names)
        polys = [_proj(P, q) for q in raw]
        if at == "E":
            h, w = lands["E"].shape
            polys = [p for p in polys if not (p[:, 0].max() < 0 or p[:, 0].min() > w or p[:, 1].max() < 0 or p[:, 1].min() > h)]
        res = _yellow(P, lands[at], polys, clip, r, 4 if at == "E" else 2)
        if res is None: print("empty region", name); continue
        am, sh, o = res
        np.save(f"{cache}/yel_{name}_a.npy", am); np.save(f"{cache}/yel_{name}_s.npy", sh)
        meta[name] = [at, o[0], o[1], 4 if at == "E" else 2]
    json.dump(meta, open(f"{cache}/yel.json", "w"))
    return load(cache)


def load(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    out = {}
    for nm in ("world", "eu"):
        g0 = cv2.imread(f"{cache}/{nm}0.png", cv2.IMREAD_GRAYSCALE)
        mips = [g0]
        for _ in range(3): mips.append(cv2.resize(mips[-1], (mips[-1].shape[1] // 2, mips[-1].shape[0] // 2), interpolation=cv2.INTER_AREA))
        out[nm] = mips
    feather = np.load(f"{cache}/eu_feather.npy")
    meta = json.load(open(f"{cache}/yel.json"))
    yel = {}
    for n, (at, x0, y0, sub) in meta.items():
        a = np.load(f"{cache}/yel_{n}_a.npy").astype(np.float32); s = np.load(f"{cache}/yel_{n}_s.npy").astype(np.float32)
        if at == "E":   # store origin and pixel size in WORLD px
            yel[n] = (a, s, (EX0 + x0 / R, EY0 + y0 / R), sub / R)
        else:
            yel[n] = (a, s, (float(x0), float(y0)), float(sub))
    return out["world"], out["eu"], feather, yel


if __name__ == "__main__":
    import time; t = time.time()
    w, e, fe, yel = build(); print(MW, MH, K, EW, EH, time.time() - t)
    cv2.imwrite(os.path.join(HERE, "out_atlas_world.png"), w[2])
    cv2.imwrite(os.path.join(HERE, "out_atlas_eu.png"), e[3])
