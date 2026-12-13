#!/usr/bin/env python3
"""
finn-maps V3 — High-Res Esri Satellite & Bathymetry Tile Fetcher

Downloads and stitches free Esri World Imagery tiles:
  1. assets/earth_merc.jpg   (2048x2048 global Web Mercator bathymetry/satellite base)
  2. assets/earth_globe.jpg  (2048x1024 equirectangular texture for the Three.js 3D globe)
  3. assets/region.jpg       (High-res zoomed regional satellite plate + assets/region_meta.json)

Usage:
  python fetch_tiles.py
  python fetch_tiles.py --region -72,26,-115,-22 --zoom 4
  python fetch_tiles.py --region 22,31,50,62 --zoom 6 --force
"""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import argparse, json, math, urllib.request
import numpy as np
from PIL import Image, ImageEnhance

BASE = Path(__file__).resolve().parent
ASSETS = BASE / "assets"
TILE_URL = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
HEADERS = {"User-Agent": "finn-maps/3.0"}


def fetch_tile(z, tx, ty):
    url = TILE_URL.format(z=z, y=ty, x=tx)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return tx, ty, Image.open(BytesIO(r.read())).convert("RGB")


def lonlat_to_tile(lon, lat, z):
    n = 2**z
    x = int((lon + 180.0) / 360.0 * n)
    lat_c = max(-85.0511, min(85.0511, lat))
    lat_r = math.radians(lat_c)
    y = int((1.0 - math.asinh(math.tan(lat_r)) / math.pi) / 2.0 * n)
    return max(0, min(n - 1, x)), max(0, min(n - 1, y))


def merc_deg(lat):
    lat_c = max(-85.0511, min(85.0511, lat))
    return math.degrees(math.asinh(math.tan(math.radians(lat_c))))


def stitch_grid(z, x0, x1, y0, y1):
    w = (x1 - x0 + 1) * 256
    h = (y1 - y0 + 1) * 256
    canvas = Image.new("RGB", (w, h), (10, 36, 56))
    jobs = [(z, tx, ty) for ty in range(y0, y1 + 1) for tx in range(x0, x1 + 1)]
    with ThreadPoolExecutor(max_workers=12) as pool:
        for tx, ty, tile in pool.map(lambda j: fetch_tile(*j), jobs):
            canvas.paste(tile, ((tx - x0) * 256, (ty - y0) * 256))
    return canvas


def grade_satellite(img):
    """Crisp GeoGlobeTales bathymetry color pop: clean ocean contrast + vivid land relief."""
    img = ImageEnhance.Color(img).enhance(1.14)
    img = ImageEnhance.Contrast(img).enhance(1.08)
    img = ImageEnhance.Sharpness(img).enhance(1.18)
    return img


def merc_to_equirectangular(merc_img, out_w=2048, out_h=1024):
    """Remap Web Mercator global image cleanly into equirectangular for Three.js SphereGeometry."""
    arr = np.asarray(merc_img, dtype=np.uint8)
    mh, mw = arr.shape[:2]

    # Output latitudes from +90 (top) to -90 (bottom)
    lats = 90.0 - (np.arange(out_h, dtype=np.float64) + 0.5) * (180.0 / out_h)
    lats_clamped = np.clip(lats, -85.0, 85.0)
    merc_y = (1.0 - np.arcsinh(np.tan(np.radians(lats_clamped))) / math.pi) * 0.5 * (mh - 1)
    yi = np.clip(np.round(merc_y).astype(np.int32), 0, mh - 1)
    xi = np.clip(np.round(np.linspace(0, mw - 1, out_w)).astype(np.int32), 0, mw - 1)

    eq = arr[yi[:, None], xi[None, :]].copy()

    # Smooth polar caps (clean Antarctica ice sheet below -82 deg, Arctic ocean/ice above +84 deg)
    south_mask = lats < -83.5
    eq[south_mask] = np.array([232, 240, 246], dtype=np.uint8)
    return Image.fromarray(eq, mode="RGB")


def build_global(force=False):
    merc_path = ASSETS / "earth_merc.jpg"
    globe_path = ASSETS / "earth_globe.jpg"
    if not force and merc_path.exists() and globe_path.exists():
        print("Global textures already cached.")
        return
    print("Fetching global Esri World Imagery (zoom 3, 64 tiles)...")
    merc_img = grade_satellite(stitch_grid(3, 0, 7, 0, 7))
    merc_img.save(merc_path, quality=92, optimize=True)
    globe_img = merc_to_equirectangular(merc_img, 2048, 1024)
    globe_img.save(globe_path, quality=92, optimize=True)
    print(f"Saved {merc_path.name} ({merc_img.size}) and {globe_path.name} ({globe_img.size})")


def build_region(bbox, zoom=4, force=False, name="region"):
    reg_path = ASSETS / f"{name}.jpg"
    meta_path = ASSETS / f"{name}_meta.json"
    lat_min, lat_max, lon_min, lon_max = bbox
    if not force and reg_path.exists() and meta_path.exists():
        old = json.loads(meta_path.read_text(encoding="utf-8"))
        if old.get("request") == list(bbox) and old.get("zoom") == zoom:
            print("Regional satellite texture already cached.")
            return

    x0, y0 = lonlat_to_tile(lon_min, lat_max, zoom)
    x1, y1 = lonlat_to_tile(lon_max, lat_min, zoom)
    nx, ny = x1 - x0 + 1, y1 - y0 + 1
    if nx * ny > 120:
        raise SystemExit(f"Region requires {nx*ny} tiles (>120). Lower --zoom or tighten --region.")
    print(f"Fetching regional Esri World Imagery (zoom {zoom}, {nx}x{ny}={nx*ny} tiles)...")
    img = grade_satellite(stitch_grid(zoom, x0, x1, y0, y1))
    img.save(reg_path, quality=92, optimize=True)

    n = 2**zoom
    lon0 = x0 / n * 360.0 - 180.0
    lon1 = (x1 + 1) / n * 360.0 - 180.0
    lat_top = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y0 / n))))
    lat_bot = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y1 + 1) / n))))
    meta = {
        "request": list(bbox),
        "zoom": zoom,
        "width": img.size[0],
        "height": img.size[1],
        "lonMin": lon0,
        "lonMax": lon1,
        "latMin": lat_bot,
        "latMax": lat_top,
        "mercMin": merc_deg(lat_bot),
        "mercMax": merc_deg(lat_top),
    }
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Saved {reg_path.name} ({img.size}) + {meta_path.name}")


def build_broll(query="breaking ocean storm wave", force=False):
    broll_path = ASSETS / "broll.jpg"
    if not force and broll_path.exists():
        print("B-roll photo already cached.")
        return
    try:
        from urllib.parse import quote
        api = (
            "https://commons.wikimedia.org/w/api.php?action=query&generator=search"
            f"&gsrsearch={quote(query + ' filetype:bitmap')}&gsrnamespace=6&gsrlimit=8"
            "&prop=imageinfo&iiprop=url|size|mime&iiurlwidth=1200&format=json"
        )
        req = urllib.request.Request(api, headers=HEADERS)
        data = json.loads(urllib.request.urlopen(req, timeout=12).read())
        pages = list(data.get("query", {}).get("pages", {}).values())
        for pg in pages:
            title = (pg.get("title") or "").lower()
            if any(bad in title for bad in ("painting", "christ", "rembrandt", "diagram", "map", "chart", "logo")):
                continue
            ii = (pg.get("imageinfo") or [{}])[0]
            if ii.get("mime") not in ("image/jpeg", "image/png"):
                continue
            w, h = ii.get("width", 0), ii.get("height", 0)
            if w < 800 or h < 500:
                continue
            img_url = ii.get("thumburl") or ii.get("url")
            if not img_url:
                continue
            img_req = urllib.request.Request(img_url, headers=HEADERS)
            im = Image.open(BytesIO(urllib.request.urlopen(img_req, timeout=15).read())).convert("RGB")
            im = ImageEnhance.Contrast(im).enhance(1.12)
            im.save(broll_path, quality=90, optimize=True)
            print(f"Saved {broll_path.name} ({im.size}) from Wikimedia Commons ({pg.get('title')})")
            return
    except Exception as e:
        print(f"Optional B-roll skipped ({e})")


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    ap = argparse.ArgumentParser(description="Fetch crisp Esri World Imagery textures for finn-maps V3.")
    ap.add_argument("--region", default="-72,34,-122,-18", help="lat_min,lat_max,lon_min,lon_max for high-res regional layer")
    ap.add_argument("--zoom", type=int, default=4, help="Esri tile zoom level for regional layer (4-6)")
    ap.add_argument("--broll", default="ocean storm wave ship sea", help="Optional Wikimedia Commons photo search for B-roll cut-in (empty to skip)")
    ap.add_argument("--name", default="region", help="Output basename for the regional layer (assets/<name>.jpg + <name>_meta.json)")
    ap.add_argument("--force", action="store_true", help="Re-download even if cached")
    args = ap.parse_args()
    build_global(force=args.force)
    if args.region:
        bbox = [float(x.strip()) for x in args.region.split(",")]
        if len(bbox) != 4:
            ap.error("--region must be lat_min,lat_max,lon_min,lon_max")
        build_region(bbox, zoom=args.zoom, force=args.force, name=args.name)
    if args.broll:
        build_broll(args.broll, force=args.force)


if __name__ == "__main__":
    main()
