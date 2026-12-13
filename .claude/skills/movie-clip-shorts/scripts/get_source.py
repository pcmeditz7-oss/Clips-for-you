#!/usr/bin/env python3
"""Get the ORIGINAL, highest-quality source for a scene.

Best source = the user's own movie file (Blu-ray / 4K remux / digital purchase). Use it directly.
Second best = the studio's / official clip channel's upload at its top resolution (never a re-upload,
never a Short of someone else, never a compilation with text burned in).

  search "movie name scene words"  [-n 15]        list candidate uploads, official channels first
  get URL [--section 1:02-1:20] [-o DIR]          download best video+audio (optionally only a section)
        [--cookies-from-browser BROWSER]          only if the USER chose this (YouTube bot check)

Run with: py -3.12 get_source.py <cmd> ...
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

OFFICIAL = re.compile(r"^(movieclips|movieclips trailers|fandango movieclips|rotten tomatoes( trailers| classic trailers| coming soon)?|"
                      r"joblo .*|ign|warner bros\.?( pictures| entertainment| uk)?|universal pictures.*|sony pictures.*|"
                      r"paramount( pictures.*| plus)?|netflix.*|marvel entertainment|disney.*|pixar|20th century studios.*|lionsgate.*|"
                      r"a24|hbo.*|max|prime video.*|amazon mgm studios|focus features|neon|searchlight pictures|dreamworks.*|"
                      r"still watching netflix|netflix is a joke|hbo max|max|sky|channel 4|itv|sony pictures entertainment|"
                      r"illumination|legendary|blumhouse|apple tv|peacock|starz|fx networks|amc|bbc.*|mgm|studiocanal.*|"
                      r"magnolia pictures.*|bleecker street|entertainment one.*|well go usa.*|shout! studios|criterion collection)$", re.I)
BAD = re.compile(r"#shorts|compilation|edit|reaction|explained|review|fan ?made|ai |4k60|upscaled|tiktok", re.I)


CONFIG = Path(__file__).resolve().parent.parent / "config.json"


def cookie_args(override=None):
    b = override
    if b is None and CONFIG.exists():
        b = json.loads(CONFIG.read_text(encoding="utf-8")).get("cookies_from_browser") or None
    return ["--cookies-from-browser", b] if b and b != "none" else []


def ytdlp():
    p = shutil.which("yt-dlp")
    if not p:
        sys.exit("yt-dlp not found - install: winget install yt-dlp.yt-dlp  (or pip install -U yt-dlp)")
    return p


def cmd_search(a):
    r = subprocess.run([ytdlp(), f"ytsearch{a.n}:{a.query}", "--flat-playlist", "-J", "--no-warnings", *cookie_args(a.cookies_from_browser)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(r.stderr[-1500:])
    rows = []
    for e in json.loads(r.stdout).get("entries", []):
        ch = e.get("channel") or e.get("uploader") or ""
        title = e.get("title") or ""
        off = bool(OFFICIAL.search(ch))
        bad = bool(BAD.search(title)) or (e.get("duration") or 0) < 20
        rows.append((not off, bad, -(e.get("view_count") or 0), e, ch, title, off))
    rows.sort(key=lambda x: x[:3])
    for _, bad, _, e, ch, title, off in rows:
        tag = "OFFICIAL " if off else ("skip?    " if bad else "         ")
        d = e.get("duration") or 0
        print(f"{tag}{int(d // 60):>2}:{int(d % 60):02d}  {ch[:28]:<28}  {title[:70]}  https://youtu.be/{e.get('id')}")


def cmd_get(a):
    out = Path(a.o)
    out.mkdir(parents=True, exist_ok=True)
    cmd = [ytdlp(), a.url, "-f", "bv*+ba/b", "-S", "res,fps,proto:https,br", "--merge-output-format", "mkv",
           "-o", str(out / "%(title).80B [%(id)s].%(ext)s"), "--no-playlist", "--restrict-filenames", "--encoding", "utf-8",
           "--print", "after_move:filepath"]
    if a.section:
        cmd += ["--download-sections", f"*{a.section}"]   # snaps to keyframes, no re-encode (keeps quality)
    cmd += cookie_args(a.cookies_from_browser)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        err = r.stderr[-1500:]
        if "Only images are available" in err or "n challenge" in err or "Requested format is not available" in err:
            err += ("\n\nyt-dlp can't decode YouTube's current player. Update it, then retry:\n"
                    "  winget upgrade yt-dlp.yt-dlp   and/or   yt-dlp --update-to nightly")
        if "confirm you" in err and "bot" in err:
            err += ("\n\nYouTube's bot check blocked the download. Options (the user's choice):\n"
                    "  1. use the user's own movie file (best quality anyway)\n"
                    "  2. re-run with --cookies-from-browser firefox|chrome|edge  (the user's signed-in browser)\n"
                    "  3. download the clip yourself and pass the file path")
        sys.exit(err)
    path = r.stdout.strip().splitlines()[-1]
    print(path)
    pr = subprocess.run([shutil.which("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height,r_frame_rate,codec_name,color_transfer", "-of", "csv=p=0", path],
                        capture_output=True, text=True)
    print("video:", pr.stdout.strip())
    try:
        w, h = [int(x) for x in pr.stdout.split(",")[1:3]]
        if max(w, h) < 1920:
            print("  ! below 1080p - look for a better source before posting")
    except Exception:
        pass


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("search"); p.add_argument("query"); p.add_argument("-n", type=int, default=15)
    p.add_argument("--cookies-from-browser", help="override config.json (none = off)"); p.set_defaults(f=cmd_search)
    p = sp.add_parser("get"); p.add_argument("url"); p.add_argument("--section"); p.add_argument("-o", default="sources")
    p.add_argument("--cookies-from-browser", help="override config.json (none = off)"); p.set_defaults(f=cmd_get)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
