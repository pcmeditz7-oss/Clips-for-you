"""Study any Shorts channel's layout from a link and write a starter style file for make_short.py.

  py -3.12 style_tool.py study https://www.youtube.com/@SomeChannel -o styles/somechannel [--n 5] [--scan 60]
  py -3.12 style_tool.py study https://www.youtube.com/shorts/VIDEOID -o styles/x        (one Short)

Writes into the output folder:
  sheet.jpg         the top Shorts side by side (3 moments each) - LOOK at it before writing the style
  frame_<id>.png    one full-size frame per Short (for measuring by eye / zoom)
  measure.json      per Short: size, fps, duration, background colour, moving box (= the clip), static
                    overlay bands above/below it (text, header, comment...) with their main colour
  style.json        a starter style built from the median measurements - finish it by hand
                    (fonts, sizes, which job field goes in which text band), see SKILL.md "Any other style"

Only measures layout; it never copies their text, logo or avatar into the style.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

W, H = 1080, 1920


def ytdlp():
    p = shutil.which("yt-dlp")
    if not p:
        sys.exit("yt-dlp not found")
    return p


def top_shorts(url, n, scan):
    if "/shorts/" in url or "watch?v=" in url:
        return [(url, 0, "")]
    url = url.rstrip("/")
    if not url.endswith("/shorts"):
        url += "/shorts"
    r = subprocess.run([ytdlp(), url, "--flat-playlist", "-J", "--no-warnings", "--playlist-end", str(scan)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"could not list {url}: {r.stderr.strip()[-300:]}")
    es = json.loads(r.stdout).get("entries", [])
    es.sort(key=lambda e: -(e.get("view_count") or 0))
    return [(f"https://www.youtube.com/shorts/{e['id']}", e.get("view_count") or 0, e.get("title") or "") for e in es[:n]]


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,avg_frame_rate:format=duration", "-of", "json", str(p)],
                       capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    s = j["streams"][0]
    a, b = s["avg_frame_rate"].split("/")
    return dict(w=s["width"], h=s["height"], fps=round(float(a) / float(b or 1), 3), dur=float(j["format"]["duration"]))


def frames(p, dur, n=12):
    out = []
    for k in range(n):
        t = dur * (0.06 + 0.88 * k / (n - 1))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(p), "-frames:v", "1", "-vf",
                              f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) == W * H * 3:
            out.append(np.frombuffer(raw, np.uint8).reshape(H, W, 3))
    return np.stack(out)


def runs(mask_rows, min_len=6, gap=10):
    """[(start, end)] of True runs, joining gaps up to `gap` rows"""
    res, s, last = [], None, None
    for y in np.where(mask_rows)[0]:
        if s is None:
            s = last = y
        elif y - last <= gap:
            last = y
        else:
            if last - s >= min_len:
                res.append((int(s), int(last)))
            s = last = y
    if s is not None and last - s >= min_len:
        res.append((int(s), int(last)))
    return res


def measure(fr):
    f = fr.astype(np.int16)
    bg = np.median(np.concatenate([f[:, :40, :40].reshape(-1, 3), f[:, :40, -40:].reshape(-1, 3)]), 0)
    std = f.std(0).mean(2)                      # per-pixel change over time
    moving = std > 18
    rows = moving.mean(1) > 0.35
    cols = moving.mean(0) > 0.25
    yr, xr = np.where(rows)[0], np.where(cols)[0]
    box = None
    if len(yr) and len(xr):
        rr = runs(rows, 40, 30)
        y0, y1 = max(rr, key=lambda r: r[1] - r[0]) if rr else (int(yr[0]), int(yr[-1]))
        box = dict(x=int(xr[0]), y=int(y0), w=int(xr[-1] - xr[0] + 1), h=int(y1 - y0 + 1))
    med = np.median(f, 0)
    static_ink = (np.abs(med - bg).sum(2) > 90) & ~moving
    if box:
        static_ink[box["y"]:box["y"] + box["h"], box["x"]:box["x"] + box["w"]] = False
    bands = []
    for y0, y1 in runs(static_ink.mean(1) > 0.004, 4, 14):
        sub = static_ink[y0:y1 + 1]
        xs = np.where(sub.any(0))[0]
        px = med[y0:y1 + 1][sub]
        col = np.median(px, 0).astype(int).tolist() if len(px) else None
        bands.append(dict(y0=y0, y1=y1, x0=int(xs[0]), x1=int(xs[-1]), color=col,
                          where="above clip" if box and y1 < box["y"] else ("below clip" if box else "?")))
    return dict(background=[int(v) for v in bg], clip=box, static_bands=bands)


def cmd_study(a):
    out = Path(a.o)
    out.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="style_"))
    shorts = top_shorts(a.url, a.n, a.scan)
    print(f"studying {len(shorts)} Shorts")
    res, thumbs = [], []
    for url, views, title in shorts:
        vid = url.rstrip("/").split("/")[-1].split("=")[-1]
        dst = tmp / f"{vid}.mp4"
        r = subprocess.run([ytdlp(), "-q", "--no-warnings", "-f", "bv*[height<=1920][ext=mp4]/bv*/b", "-o", str(dst), url])
        if r.returncode or not dst.exists():
            print(f"  ! could not download {url}")
            continue
        info = probe(dst)
        fr = frames(dst, info["dur"])
        m = measure(fr)
        m.update(url=url, views=views, title=title, **info)
        res.append(m)
        Image.fromarray(fr[len(fr) // 2]).save(out / f"frame_{vid}.png")
        thumbs.append([Image.fromarray(fr[i]).resize((360, 640)) for i in (1, len(fr) // 2, len(fr) - 2)])
        print(f"  {vid}: {info['w']}x{info['h']} {info['fps']} fps {info['dur']:.1f}s  clip={m['clip']}  "
              f"{len(m['static_bands'])} static bands")
    if not res:
        sys.exit("nothing measured")
    sheet = Image.new("RGB", (len(thumbs) * 3 * 364, 644), "white")
    for i, ts in enumerate(thumbs):
        for j, t in enumerate(ts):
            sheet.paste(t, ((i * 3 + j) * 364, 0))
    sheet.save(out / "sheet.jpg", quality=88)
    (out / "measure.json").write_text(json.dumps(res, indent=1), encoding="utf-8")

    boxes = [m["clip"] for m in res if m["clip"]]
    clip = {k: int(np.median([b[k] for b in boxes])) for k in ("x", "y", "w", "h")} if boxes else dict(x=0, y=700, w=1080, h=700)
    bg = [int(v) for v in np.median([m["background"] for m in res], 0)]
    fps = float(np.median([m["fps"] for m in res]))
    ref = res[0]
    elements = []
    for b in ref["static_bands"]:
        elements.append({"type": "text", "field": "body", "font": "InterDisplay-Bold.ttf", "size": 52,
                         "color": "#%02x%02x%02x" % tuple(b["color"] or [255, 255, 255]),
                         "x0": max(40, b["x0"]), "x1": min(1040, b["x1"]), "align": "center",
                         "y": b["y0"], "anchor": "top", "max_lines": 6, "_measured": f"{b['where']} y {b['y0']}-{b['y1']}"})
    style = {"name": out.name, "reference": a.url, "fps": 60 if fps > 40 else 30,
             "background": "#%02x%02x%02x" % tuple(bg), "clip": clip, "watermark": False,
             "elements": elements,
             "_todo": "Starter only. Look at sheet.jpg/frame_*.png: give each text band its job field "
                      "(headline/body/comment/top_text), font, size, colour, alignment; delete bands that are "
                      "the platform UI; add a 'profile' element if they show avatar+name, a 'cam' element if "
                      "they have a reaction cam. Then render --still and compare side by side."}
    (out / "style.json").write_text(json.dumps(style, indent=2), encoding="utf-8")
    try:
        sys.path.insert(0, str(Path(__file__).parent)); import learn
        learn.add_channel(a.url, role="style", note=f"layout copied to {out}")
    except Exception:
        pass
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"-> {out / 'sheet.jpg'}\n-> {out / 'measure.json'}\n-> {out / 'style.json'} (starter: finish it by hand)")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("study")
    s.add_argument("url")
    s.add_argument("-o", required=True)
    s.add_argument("--n", type=int, default=5)
    s.add_argument("--scan", type=int, default=60)
    a = ap.parse_args()
    cmd_study(a)


if __name__ == "__main__":
    main()
