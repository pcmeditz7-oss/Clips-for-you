#!/usr/bin/env python3
"""Fallback fetcher: build upload.wikimedia.org standard-size thumbnail URLs from the file name (md5 path),
so no API call is needed. Credits were taken from the Commons search results (artist / license)."""
import hashlib, json, os, time, urllib.parse, urllib.request
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(H, "assets", "photos")
UA = {"User-Agent": "MapDocBuilder/1.0 (educational documentary; python-urllib)"}
ITEMS = {
    "refinery": ("Ras Tanura refinary 01.jpg", "Arabian American Oil Co. (Aramco)", "Public domain"),
    "reserves": ("Oil tanks, Fujairah Port.jpg", "Jpbowen", "CC BY-SA 4.0"),
    "tanker": ("Ras Laffan - IMO 9183295 approaching Port of Rotterdam, Holland 04-Jul-2006.jpg", "Alf van Beem", "CC0"),
    "tanker2": ("Supertanker AbQaiq.jpg", "Unknown", "Public domain"),
    "lpg2": ("Gas cylinder shortage leading to long queues in Mehsana, Gujarat, India during 2026 Iran War.jpg", "Nizil Shah", "CC BY-SA 3.0"),
}
cp = os.path.join(OUT, "credits.json"); credits = json.load(open(cp))
for key, (name, art, lic) in ITEMS.items():
    dst = os.path.join(OUT, key + ".jpg")
    if os.path.exists(dst): continue
    fn = name.replace(" ", "_"); h = hashlib.md5(fn.encode()).hexdigest()
    q = urllib.parse.quote(fn)
    for width in (1280, 960):
        url = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{q}"
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read(); break
        except Exception as e:
            print(key, width, e, flush=True); raw = None; time.sleep(20)
    if not raw:
        continue  # rerun later; nothing written
    open(dst, "wb").write(raw)
    credits[key] = {"title": "File:" + name, "page": "https://commons.wikimedia.org/wiki/File:" + q, "artist": art, "license": lic,
                    "credit": f"{art} · {lic} · Wikimedia Commons"}
    json.dump(credits, open(cp, "w"), ensure_ascii=False, indent=1)
    print(key, len(raw) // 1024, "KB", flush=True); time.sleep(30)
