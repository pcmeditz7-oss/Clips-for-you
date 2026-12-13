#!/usr/bin/env python3
"""Read the ON-VIDEO text of a channel's most-viewed Shorts (the caption on top, the headline, the one
comment under the clip...) so Claude can study what viral captions look like.

  py -3.12 scripts/caption_study.py study https://www.youtube.com/@Channel [--n 50 | --n 0 = all] [--scan 300] [--fresh]
  py -3.12 scripts/caption_study.py patterns                  # numbers across every studied channel
  py -3.12 scripts/caption_study.py show @Channel [--top 20]  # the captions, best first, to read

What `study` does, per Short (top N by views, whole Shorts tab scanned):
  downloads a small video-only copy (<=720p) -> 10 frames -> finds the moving clip box -> the median frame
  (text that stays on screen is sharp, the clip is a blur) -> OCR (RapidOCR) -> text lines outside the
  clip, grouped into blocks -> each block gets a role: header (avatar/name/@handle), headline (big, short),
  caption (text above the clip), comment (text under the clip), other. The video is deleted afterwards.
Writes memory/studies/<channel>/captions.json + read_*.jpg (the text areas of 10 Shorts per sheet, to check
the OCR by eye), and registers the channel in memory/channels.json (learn.py).

The text is studied for its PATTERN (length, shape, openers, words, tone). Never reuse a caption or a topic.
Needs: yt-dlp, ffmpeg, numpy, Pillow, rapidocr_onnxruntime (pip install rapidocr_onnxruntime).
"""
import argparse, json, re, shutil, statistics as stats, subprocess, sys, tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import style_tool  # measure(), frames(), probe(), ytdlp()
import learn

SKILL = Path(__file__).resolve().parent.parent
STUDIES = learn.MEM / "studies"
W, H = 1080, 1920
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def handle_of(url):
    m = re.search(r"youtube\.com/(@[\w.\-]+)", url)
    return m.group(1) if m else url.rstrip("/").split("/")[-1]


def list_shorts(url, scan=300):
    url = url.rstrip("/")
    if not url.endswith("/shorts"):
        url += "/shorts"
    r = subprocess.run([style_tool.ytdlp(), url, "--flat-playlist", "-J", "--no-warnings"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"could not list {url}: {r.stderr.strip()[-300:]}")
    j = json.loads(r.stdout)
    es = [e for e in j.get("entries", []) if e.get("id")]
    if es and not any(e.get("view_count") for e in es):
        # the Shorts tab listing has no view counts: ask yt-dlp for the views of the newest `scan` Shorts
        es = es[:scan]
        print(f"  no view counts in the listing - reading views of the newest {len(es)} Shorts one by one ...")
        def views(chunk):
            r = subprocess.run([style_tool.ytdlp(), "--skip-download", "--no-warnings", "--ignore-errors",
                                "--print", "%(id)s %(view_count)s", *[f"https://www.youtube.com/shorts/{e['id']}" for e in chunk]],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            return dict(l.split() for l in r.stdout.splitlines() if len(l.split()) == 2)
        got = {}
        with ThreadPoolExecutor(8) as pool:
            for d in pool.map(views, [es[k:k + 10] for k in range(0, len(es), 10)]):
                got.update(d)
        for e in es:
            v = got.get(e["id"], "NA")
            e["view_count"] = int(v) if v.isdigit() else 0
    es.sort(key=lambda e: -(e.get("view_count") or 0))
    views = [e.get("view_count") or 0 for e in es]
    return es, (stats.median(views) if views else 0)


def download(vid, tmp):
    dst = tmp / f"{vid}.mp4"
    subprocess.run([style_tool.ytdlp(), "-q", "--no-warnings", "-f",
                    "bv*[height<=1280][ext=mp4]/bv*[height<=1280]/b[height<=1280]/b", "-o", str(dst),
                    f"https://www.youtube.com/shorts/{vid}"], capture_output=True)
    hits = list(tmp.glob(vid + ".*"))
    return hits[0] if hits else None


_ocr = None


def ocr(img):
    global _ocr
    if _ocr is None:
        try:
            from rapidocr_onnxruntime import RapidOCR
        except ImportError:
            sys.exit("OCR missing: py -3.12 -m pip install rapidocr_onnxruntime")
        _ocr = RapidOCR()
    res, _ = _ocr(img)
    out = []
    for box, text, score in res or []:
        xs, ys = [p[0] for p in box], [p[1] for p in box]
        if float(score) < 0.5 or not text.strip():
            continue
        out.append(dict(text=text.strip(), x0=min(xs), x1=max(xs), y0=min(ys), y1=max(ys), score=float(score)))
    return out


def colour(img, l):
    """main ink colour of a text line: the pixels furthest from the line's own background"""
    crop = img[int(l["y0"]):int(l["y1"]) + 1, int(l["x0"]):int(l["x1"]) + 1].reshape(-1, 3).astype(int)
    if not len(crop):
        return None
    bgc = np.median(crop, 0)
    d = np.abs(crop - bgc).sum(1)
    ink = crop[d > np.percentile(d, 85)]
    c = np.median(ink if len(ink) else crop, 0).astype(int)
    return "#%02x%02x%02x" % tuple(c)


def blocks_of(lines, img):
    lines = sorted(lines, key=lambda l: (l["y0"], l["x0"]))
    # merge pieces on the same row (OCR splits a row at emoji / big gaps)
    rows = []
    for l in lines:
        if rows and abs((l["y0"] + l["y1"]) / 2 - (rows[-1]["y0"] + rows[-1]["y1"]) / 2) < 0.5 * (l["y1"] - l["y0"]):
            r = rows[-1]
            sep = " " if l["x0"] > r["x1"] else ""
            r.update(text=(r["text"] + sep + l["text"]) if l["x0"] >= r["x0"] else (l["text"] + " " + r["text"]),
                     x0=min(r["x0"], l["x0"]), x1=max(r["x1"], l["x1"]), y0=min(r["y0"], l["y0"]), y1=max(r["y1"], l["y1"]))
        else:
            rows.append(dict(l))
    blocks = []
    for r in rows:
        h = r["y1"] - r["y0"]
        is_name = "@" in r["text"] and len(r["text"].split()) <= 5
        if blocks and not is_name and not blocks[-1].get("is_name"):
            b = blocks[-1]
            bh = b["line_h"]
            if r["y0"] - b["y1"] < 0.9 * max(h, bh) and 0.7 < h / bh < 1.45 and b["where"] == r.get("where"):
                b["lines"].append(r["text"])
                b["y1"] = r["y1"]
                b["x0"], b["x1"] = min(b["x0"], r["x0"]), max(b["x1"], r["x1"])
                b["line_h"] = (bh * (len(b["lines"]) - 1) + h) / len(b["lines"])
                continue
        blocks.append(dict(lines=[r["text"]], x0=r["x0"], x1=r["x1"], y0=r["y0"], y1=r["y1"], line_h=h,
                           where=r.get("where"), color=colour(img, r), is_name=is_name))
    for b in blocks:
        b.pop("is_name", None)
        b["text"] = " ".join(b["lines"])
        b["words"] = len(b["text"].split())
        b["align"] = "center" if abs((b["x0"] + b["x1"]) / 2 - W / 2) < 60 else ("left" if b["x0"] < 140 else "?")
        for k in ("x0", "x1", "y0", "y1", "line_h"):
            b[k] = int(round(b[k]))
    return blocks


def roles(blocks, clip):
    above = [b for b in blocks if b["where"] == "above"]
    below = [b for b in blocks if b["where"] == "below"]
    for b in blocks:
        b["role"] = "other"
    for grp, side in ((above, "above"), (below, "below")):
        for b in grp:
            if "@" in b["text"] and b["words"] <= 4:
                b["role"] = "header" if side == "above" else "comment_name"
    rest = [b for b in above if b["role"] == "other"]
    if rest:
        big = max(rest, key=lambda b: b["line_h"])
        others = [b for b in rest if b is not big]
        if big["words"] <= 6 and (not others or big["line_h"] > 1.25 * max(o["line_h"] for o in others)):
            big["role"] = "headline"
        for b in rest:
            if b["role"] == "other" and b["words"] >= 3:
                b["role"] = "caption"
        # a lone short line right above the header row = channel name
    for b in below:
        if b["role"] == "other" and b["words"] >= 2:
            b["role"] = "comment"
    if not clip:
        for b in blocks:
            if b["role"] == "other" and b["words"] >= 3:
                b["role"] = "caption"
    return blocks


def read_short(path):
    info = style_tool.probe(path)
    fr = style_tool.frames(path, info["dur"], n=10)
    m = style_tool.measure(fr)
    clip = m["clip"]
    if clip and (clip["h"] > 1700 or clip["w"] < 300):
        clip = None  # full-screen video or nothing found
    med = np.median(fr, 0).astype(np.uint8)
    lines = ocr(med)
    # text that only shows on some frames (pops in late / changes): OCR one late frame too
    late = ocr(fr[-2])
    have = {l["text"].lower() for l in lines}
    for l in late:
        if l["text"].lower() not in have and l["score"] > 0.8:
            l["late"] = True
            lines.append(l)
    keep = []
    for l in lines:
        cy = (l["y0"] + l["y1"]) / 2
        if clip and clip["y"] - 4 < cy < clip["y"] + clip["h"] + 4 and clip["x"] - 4 < (l["x0"] + l["x1"]) / 2 < clip["x"] + clip["w"] + 4:
            continue  # inside the clip = burned-in film subtitles / moving text
        l["where"] = "above" if clip and cy < clip["y"] else ("below" if clip else "frame")
        keep.append(l)
    blocks = roles(blocks_of(keep, med), clip)
    return dict(dur=round(info["dur"], 2), fps=info["fps"], clip=clip, background=m["background"],
                blocks=blocks), med


def text_sheet(items, path):
    """the text areas of several Shorts (clip greyed out), side by side - to check the OCR by eye"""
    tiles = []
    for it in items:
        img = Image.fromarray(it["_img"]).copy()
        d = ImageDraw.Draw(img)
        c = it["clip"]
        if c:
            d.rectangle([c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"]], fill=(60, 60, 60))
            d.text((c["x"] + 20, c["y"] + 20), f"#{it['rank']}  {it['views']:,} views", fill=(255, 255, 0))
        tiles.append(img.resize((432, 768)))
    sheet = Image.new("RGB", (5 * 436, ((len(tiles) + 4) // 5) * 772), "white")
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 5) * 436, (i // 5) * 772))
    sheet.save(path, quality=85)


def cmd_study(a):
    handle = handle_of(a.url)
    out = STUDIES / handle.lstrip("@")
    print(f"listing {handle} ...")
    es, median_views = list_shorts(a.url, a.scan)
    out.mkdir(parents=True, exist_ok=True)
    top = es[:a.n] if a.n else es
    known = {}
    if (out / "captions.json").exists() and not a.fresh:  # Shorts read before: reuse their text, update views
        old = json.loads((out / "captions.json").read_text(encoding="utf-8"))
        known = {s["id"]: s for s in old.get("top", []) + old.get("rest", [])}
    print(f"{len(es)} Shorts ranked, median {median_views:,.0f} views; reading the top {len(top)} "
          f"({sum(e['id'] in known for e in top)} already read)")
    tmp = Path(tempfile.mkdtemp(prefix="capstudy_"))
    res = []
    for i, e in enumerate(top, 1):
        if e["id"] in known:
            r = dict(known[e["id"]], rank=i, views=e.get("view_count") or known[e["id"]].get("views", 0))
            res.append(r)
    try:
        with ThreadPoolExecutor(a.workers) as pool:
            futs = [(i, e, pool.submit(download, e["id"], tmp)) for i, e in enumerate(top, 1) if e["id"] not in known]
            for i, e, f in futs:
                p = f.result()
                if not p:
                    print(f"  ! #{i} {e['id']}: download failed")
                    continue
                try:
                    r, img = read_short(p)
                except Exception as ex:
                    print(f"  ! #{i} {e['id']}: {ex}")
                    continue
                finally:
                    p.unlink(missing_ok=True)
                r.update(rank=i, id=e["id"], url=f"https://www.youtube.com/shorts/{e['id']}",
                         views=e.get("view_count") or 0, title=e.get("title") or "", _img=img)
                res.append(r)
                main = " | ".join(f"{b['role']}: {b['text'][:60]}" for b in r["blocks"] if b["role"] in ("headline", "caption", "comment"))
                print(f"  #{i:<3}{r['views']:>12,}  {main[:150]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    res.sort(key=lambda r: r["rank"])
    fresh = [r for r in res if "_img" in r]
    for k in range(0, len(fresh), 10):
        text_sheet(fresh[k:k + 10], out / f"read_{date.today()}_{k // 10 + 1:02d}.jpg")
    for r in res:
        r.pop("_img", None)
    doc = dict(channel=handle, url=a.url, studied=str(date.today()), shorts_total=len(es),
               median_views=median_views, top=res, own=(a.role == "own"))
    (out / "captions.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
    learn.add_channel(a.url, role=a.role, note=a.note, studied=str(out / "captions.json"))
    print(f"-> {out / 'captions.json'}\n-> {out}/read_*.jpg  (LOOK at them: fix OCR slips by hand in captions.json)")


def load_all():
    docs = []
    for p in sorted(STUDIES.glob("*/captions.json")):
        docs.append(json.loads(p.read_text(encoding="utf-8")))
    return docs


def words(t):
    return re.findall(r"[A-Za-z0-9'’$%]+", t)


def describe(texts):
    if not texts:
        return "none"
    n = [len(words(t)) for t in texts]
    return (f"{len(texts)} - words median {stats.median(n):.0f} (p25 {np.percentile(n, 25):.0f}, p75 {np.percentile(n, 75):.0f}), "
            f"'?' in {sum('?' in t for t in texts) * 100 // len(texts)}%, numbers in {sum(bool(re.search(r'[0-9]', t)) for t in texts) * 100 // len(texts)}%, "
            f"ALL CAPS words in {sum(any(w.isupper() and len(w) > 2 for w in words(t)) for t in texts) * 100 // len(texts)}%")


def openers(texts, k=3, top=12):
    c = Counter(" ".join(words(t)[:k]).lower() for t in texts if len(words(t)) >= k)
    return ", ".join(f'"{o}" x{n}' for o, n in c.most_common(top) if n > 1) or "-"


def cmd_patterns(a):
    docs = [d for d in load_all() if not d.get("own")]  # the user's own channel: learn.py brief
    if not docs:
        sys.exit("nothing studied yet - run: caption_study.py study <channel link>")
    allcap, allcom, allhead = [], [], []
    for d in docs:
        sh = d["top"]
        cap = [" ".join(b["text"] for b in s["blocks"] if b["role"] == "caption") for s in sh]
        cap = [c for c in cap if c]
        com = [b["text"] for s in sh for b in s["blocks"] if b["role"] == "comment"]
        head = [b["text"] for s in sh for b in s["blocks"] if b["role"] == "headline"]
        allcap += cap; allcom += com; allhead += head
        lay = Counter(("headline " if any(b["role"] == "headline" for b in s["blocks"]) else "") +
                      ("caption " if any(b["role"] == "caption" for b in s["blocks"]) else "") +
                      ("comment" if any(b["role"] == "comment" for b in s["blocks"]) else "") or "no text" for s in sh)
        vs = [s["views"] for s in sh]
        print(f"\n## {d['channel']}  ({d['shorts_total']} Shorts, median {d['median_views']:,.0f}; top {len(sh)}: "
              f"{min(vs):,}-{max(vs):,} views; studied {d['studied']})")
        print("  layouts:", ", ".join(f"{k.strip()} x{n}" for k, n in lay.most_common()))
        print("  captions:", describe(cap))
        print("  caption openers:", openers(cap))
        if head:
            print("  headlines:", describe(head))
        if com:
            print("  comments:", describe(com))
            print("  comment openers:", openers(com, 2))
    print("\n(emoji are not counted: OCR cannot see them - look at the read_*.jpg sheets for emoji)")
    print("\n## ALL CHANNELS")
    print("  captions:", describe(allcap))
    print("  caption openers (3 words):", openers(allcap, 3, 20))
    print("  caption openers (2 words):", openers(allcap, 2, 20))
    if allhead:
        print("  headlines:", describe(allhead))
    if allcom:
        print("  comments:", describe(allcom))
        print("  comment openers:", openers(allcom, 2, 15))
    stop = set("the a an and of to in his her he she it was is that this for on with at as by from they their be had has i you".split())
    cw = Counter(w.lower() for t in allcap for w in words(t) if w.lower() not in stop and len(w) > 2)
    print("  most used caption words:", ", ".join(f"{w} {n}" for w, n in cw.most_common(40)))


def cmd_show(a):
    for d in load_all():
        if a.channel and a.channel.lstrip("@").lower() != d["channel"].lstrip("@").lower():
            continue
        print(f"\n## {d['channel']}")
        for s in d["top"][:a.top]:
            parts = [f"[{b['role']}] {b['text']}" for b in s["blocks"] if b["role"] in ("headline", "caption", "comment")]
            print(f"#{s['rank']} {s['views']:,}  " + "  ".join(parts))


def main():
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("study"); s.add_argument("url"); s.add_argument("--n", type=int, default=50)
    s.add_argument("--workers", type=int, default=4); s.add_argument("--scan", type=int, default=300); s.add_argument("--role", default="reference")
    s.add_argument("--note", default=""); s.add_argument("--fresh", action="store_true", help="read every Short again")
    sp.add_parser("patterns")
    s = sp.add_parser("show"); s.add_argument("channel", nargs="?"); s.add_argument("--top", type=int, default=50)
    a = ap.parse_args()
    {"study": cmd_study, "patterns": cmd_patterns, "show": cmd_show}[a.cmd](a)


if __name__ == "__main__":
    main()
