#!/usr/bin/env python3
"""Download the archival photos from Wikimedia Commons (1280px standard thumbnails) and record credits."""
import json, os, re, sys, time, urllib.parse, urllib.request
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(H, "assets", "photos")
UA = {"User-Agent": "MapDocBuilder/1.0 (educational documentary; python-urllib)"}
PHOTOS = {
    "iss_hormuz": "File:The Strait of Hormuz connects the Gulf of Oman with the Persian Gulf.jpg",
    "iss_night": "File:ISS-46 Gulf of Oman with Strait of Hormuz at night.jpg",
    "sahand": "File:Aerial view of Iranian frigate Sahand burning after air attack Operation Praying Mantis DN-SN-89-03125.jpg",
    "tankerwar": "File:Earnest Will convoy.jpg",
    "roberts": "File:Samuel B Roberts damage.jpg",
    "vincennes": "File:USS Vincennes (CG-49) underway at sea, in June 1986 (NH 106519-KN).jpg",
    "ia655": "File:Wreckage of Iran Air Flight 655 02.jpg",
    "drone": "File:RQ-4 Global Hawk 3.jpg",
    "stena": "File:Stena Impero 2019-07-21 06.jpg",
    "altair": "File:June 2019 Gulf of Oman incident.jpg",
    "refinery": "File:Ras Tanura refinary 01.jpg",
    "reserves": "File:Oil tanks, Fujairah Port.jpg",
    "tanker": "File:Ras Laffan - IMO 9183295 approaching Port of Rotterdam, Holland 04-Jul-2006.jpg",
    "tanker2": "File:Supertanker AbQaiq.jpg",
    "lpg2": "File:Gas cylinder shortage leading to long queues in Mehsana, Gujarat, India during 2026 Iran War.jpg",
}
def get(url, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.read()
        except Exception as e:
            print("  retry", i, e, flush=True); time.sleep(10 + 12 * i)
    raise RuntimeError(url)
credits_path = os.path.join(OUT, "credits.json")
credits = json.load(open(credits_path)) if os.path.exists(credits_path) else {}
for key, title in PHOTOS.items():
    dst = os.path.join(OUT, key + ".jpg")
    if os.path.exists(dst) and key in credits:
        continue
    api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "titles": title, "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 1280, "format": "json"})
    page = next(iter(json.loads(get(api))["query"]["pages"].values()))
    ii = page["imageinfo"][0]; md = ii["extmetadata"]
    strip = lambda s: re.sub(r"\s+", " ", re.sub("<[^>]+>", "", s or "")).strip()
    art = strip(md.get("Artist", {}).get("value"))[:60] or "Unknown"
    lic = strip(md.get("LicenseShortName", {}).get("value"))
    raw = get(ii.get("thumburl") or ii["url"])
    open(dst, "wb").write(raw)
    credits[key] = {"title": title, "page": ii["descriptionurl"], "artist": art, "license": lic,
                    "credit": f"{art} · {lic} · Wikimedia Commons"}
    json.dump(credits, open(credits_path, "w"), ensure_ascii=False, indent=1)
    print(key, len(raw) // 1024, "KB |", credits[key]["credit"], flush=True)
    time.sleep(15)
