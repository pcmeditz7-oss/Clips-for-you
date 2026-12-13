"""Fill profile.json from the user's own YouTube channel link: picture, name and @handle in one go.

  py -3.12 profile_tool.py from-channel https://www.youtube.com/@TheirChannel [--profile ../profile.json]

Saves the channel picture (900 px) next to profile.json as avatar.jpg and writes name + handle.
Only for the user's OWN channel - never fill a profile with someone else's picture or name.
"""
import argparse
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("from-channel")
    s.add_argument("url")
    s.add_argument("--profile", default=str(SKILL / "profile.json"))
    a = ap.parse_args()

    ytdlp = shutil.which("yt-dlp") or sys.exit("yt-dlp not found")
    url = a.url if a.url.startswith("http") else "https://www.youtube.com/" + (a.url if a.url.startswith("@") else "@" + a.url)
    r = subprocess.run([ytdlp, url, "--flat-playlist", "--playlist-end", "1", "-J", "--no-warnings"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"could not read {url}: {r.stderr.strip()[-300:]}")
    j = json.loads(r.stdout)
    name = j.get("channel") or j.get("uploader") or j.get("title")
    handle = j.get("uploader_id") or ""
    thumbs = [t for t in j.get("thumbnails", []) if t.get("url")]
    pic = next((t for t in thumbs if t.get("id") == "avatar_uncropped"), None) or \
        max((t for t in thumbs if (t.get("width") or 0) == (t.get("height") or -1)), key=lambda t: t.get("width") or 0, default=None)

    pp = Path(a.profile)
    prof = json.loads(pp.read_text(encoding="utf-8")) if pp.exists() else {}
    prof["name"] = name or prof.get("name", "Your Channel")
    if handle:
        prof["handle"] = handle if handle.startswith("@") else "@" + handle
    if pic:
        u = pic["url"]
        if "googleusercontent" in u and "=s" not in u.split("/")[-1]:
            u += "=s900"
        dst = pp.parent / "avatar.jpg"
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        dst.write_bytes(urllib.request.urlopen(req, timeout=30).read())
        prof["avatar"] = "avatar.jpg"
    prof["channel_url"] = url
    pp.write_text(json.dumps(prof, indent=2, ensure_ascii=False), encoding="utf-8")
    try:
        sys.path.insert(0, str(Path(__file__).parent)); import learn
        learn.add_channel(url, role="own", note="the user's own channel")
    except Exception:
        pass
    print(f"name: {prof['name']}\nhandle: {prof.get('handle')}\navatar: {prof.get('avatar') or 'not found'}\n-> {pp}")


if __name__ == "__main__":
    main()
