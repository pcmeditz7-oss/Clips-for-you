#!/usr/bin/env python3
"""Music for the Shorts: find out what a channel uses, confirm it by ear-print, fetch it.

  sounds  CHANNEL_URL [--top 15] [--days 120]   recent best-performing Shorts + the sound YouTube shows
                                               ("Original Sound" = music mixed in by the creator)
  match   SHORT(url|file) SONG [SONG ...]       does this song play in that Short? which version, and
                                               from which second of the song? (chroma cross-correlation)
  part    SONG [--sound SONG_URL] [--channel URL ...] [--shorts URL/file ...] [--scan 40]
                                               WHICH PART of the song the channels use: matches the song
                                               against every Short, lists offsets + views, the most-used
                                               start second (-> music_start) and where it repeats
  drops   SONG                                 where the build-ups end and the DROP hits (song seconds)
  get     URL [-o DIR] [--name NAME]           download a song's audio (best quality, .m4a/.opus)
  search  "song name artist"                   list uploads of a song (Topic channels = official audio)

Run with: py -3.12 music_tools.py <cmd> ...
"""
import argparse, json, re, shutil, subprocess, sys, tempfile, time, urllib.request
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np

SKILL = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def ytdlp():
    p = shutil.which("yt-dlp")
    if not p:
        sys.exit("yt-dlp not found (winget install yt-dlp.yt-dlp)")
    return p


# ---------------------------------------------------------------- what a channel uses
def sound_of(video_id):
    req = urllib.request.Request(f"https://www.youtube.com/shorts/{video_id}",
                                 headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9", "Cookie": "SOCS=CAI"})
    try:
        h = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    except Exception as e:
        return f"? ({e.__class__.__name__})"
    h = h.replace("\\x22", '"').replace("\\x7b", "{").replace("\\x7d", "}")
    m = re.search(r'"soundAttributionTitle":\{"content":"([^"]+)"', h)
    return m.group(1) if m else "-"


def cmd_sounds(a):
    url = a.channel.rstrip("/")
    if not url.endswith("/shorts"):
        url += "/shorts"
    r = subprocess.run([ytdlp(), url, "--flat-playlist", "-J", "--no-warnings", "--playlist-end", str(a.scan)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(r.stderr[-1200:])
    ents = [e for e in json.loads(r.stdout).get("entries", []) if e.get("view_count")]
    # the shorts tab is newest-first: the first `scan` entries are the recent ones; rank them by views
    ents.sort(key=lambda e: -e["view_count"])
    print(f"top {a.top} of the newest {len(ents)} Shorts, by views, with the sound YouTube attributes:")
    for e in ents[: a.top]:
        print(f"{e['view_count']:>11,}  {sound_of(e['id'])[:40]:<40}  {(e.get('title') or '')[:60]}  https://youtu.be/{e['id']}")
        time.sleep(0.4)
    print("\n'Original Sound' = the creator mixed the music in. Name the song with `match` against candidates,"
          "\nor ask the user (they often know it), or check the comments / the creator's other platforms.")


# ---------------------------------------------------------------- ear-print match
def load_audio(src, sr=22050):
    src = str(src)
    if re.match(r"https?://", src):
        tmp = Path(tempfile.mkdtemp())
        subprocess.run([ytdlp(), "-q", "--no-warnings", "-f", "ba/b", "-o", str(tmp / "a.%(ext)s"), src], check=True)
        src = str(next(tmp.iterdir()))
    raw = subprocess.run([shutil.which("ffmpeg"), "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def features(x, sr=22050, n_fft=2048, hop=256):
    """Per-band onset strength (40 log bands, 60-9000 Hz): survives EQ, volume and movie sound on top."""
    if len(x) < n_fft:
        x = np.pad(x, (0, n_fft - len(x)))
    n = 1 + (len(x) - n_fft) // hop
    frames = np.lib.stride_tricks.as_strided(x, (n, n_fft), (x.strides[0] * hop, x.strides[0]))
    mag = np.abs(np.fft.rfft(frames * np.hanning(n_fft).astype(np.float32), axis=1))
    f = np.fft.rfftfreq(n_fft, 1 / sr)
    edges = np.geomspace(60, 9000, 41)
    B = np.stack([mag[:, (f >= edges[k]) & (f < edges[k + 1])].sum(1) for k in range(40)], 1)
    B = np.diff(np.log1p(B * 10), axis=0)
    B -= B.mean(1, keepdims=True)
    B /= np.linalg.norm(B, axis=1, keepdims=True) + 1e-9
    return B.astype(np.float32), hop / sr


def best_offset(Q, S):
    m, n = len(Q), len(S)
    if n < m:
        return -1, 0.0, 0.0
    sim = Q @ S.T
    acc = np.zeros(n - m + 1, np.float32)
    for i in range(m):
        acc += sim[i, i: i + n - m + 1]
    acc /= m
    o = int(acc.argmax())
    z = (acc[o] - np.median(acc)) / (acc.std() + 1e-9)
    return o, float(acc[o]), float(z)


def cmd_match(a):
    q, step = features(load_audio(a.short))
    print(f"Short: {len(q) * step:.1f} s of audio")
    rows = []
    for s in a.songs:
        S, _ = features(load_audio(s))
        o, score, z = best_offset(q, S)
        rows.append((score, z, o * step, s))
    rows.sort(reverse=True)
    second = rows[1][0] if len(rows) > 1 else 0.05
    for k, (score, z, off, s) in enumerate(rows):
        ratio = score / max(second if k == 0 else rows[0][0], 1e-6)
        if k == 0 and score > 0.12 and z > 6 and (len(rows) == 1 or ratio > 2.5):
            verdict = "MATCH"
        elif score > 0.12 and z > 5:
            verdict = "maybe"
        else:
            verdict = "no"
        print(f"{verdict:<6} sim={score:.3f} z={z:5.1f}  music starts at {off:6.1f}s of the song  {s}")
    print("\nMATCH = same recording. Typical: match ~0.2+, unrelated songs ~0.03-0.05."
          "\nThe offset is where the Short's music sits in the song (loops repeat, so nearby repeats fit too).")


# ---------------------------------------------------------------- which part of the song the niche uses
def short_audio(src, cache):
    """local audio of one Short (cached by video id)"""
    src = str(src)
    if not re.match(r"https?://", src):
        return src
    vid = re.search(r"(?:shorts/|youtu\.be/|v=)([\w-]{11})", src)
    vid = vid.group(1) if vid else re.sub(r"\W", "_", src)[-20:]
    hit = list(cache.glob(vid + ".*"))
    if hit:
        return str(hit[0])
    subprocess.run([ytdlp(), "-q", "--no-warnings", "-f", "ba/b", "-o", str(cache / (vid + ".%(ext)s")), src],
                   capture_output=True)
    hit = list(cache.glob(vid + ".*"))
    return str(hit[0]) if hit else None


def channel_shorts(url, scan):
    url = url.rstrip("/")
    if not url.endswith("/shorts"):
        url += "/shorts"
    r = subprocess.run([ytdlp(), url, "--flat-playlist", "-J", "--no-warnings", "--playlist-end", str(scan)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(f"  ! {url}: {r.stderr.strip()[-200:]}")
        return []
    return [(f"https://www.youtube.com/shorts/{e['id']}", e.get("view_count") or 0, e.get("title") or "")
            for e in json.loads(r.stdout).get("entries", [])]


def sound_shorts(song_url, scan):
    """Shorts made with this song via YouTube's sound picker (the song's "Shorts using this sound" page)"""
    m = re.search(r"(?:youtu\.be/|v=|shorts/|source/)([\w-]{11})", song_url) or re.fullmatch(r"([\w-]{11})", song_url)
    if not m:
        sys.exit(f"--sound needs the song's YouTube URL or id, got {song_url}")
    return channel_shorts(f"https://www.youtube.com/source/{m.group(1)}", scan)


def cmd_part(a):
    from concurrent.futures import ThreadPoolExecutor
    S, step = features(load_audio(a.song))
    song_len = len(S) * step
    shorts = []
    for snd in a.sound or []:
        shorts += sound_shorts(snd, a.scan)
    for ch in a.channel or []:
        shorts += channel_shorts(ch, a.scan)
    shorts += [(x, 0, "") for x in (a.shorts or [])]
    if not shorts:
        sys.exit("give --sound SONG_URL and/or --channel URL(s) and/or --shorts URL/file(s)")
    cache = Path(a.cache)
    cache.mkdir(parents=True, exist_ok=True)
    print(f"song: {Path(a.song).name} ({song_len:.0f} s) - checking {len(shorts)} Shorts...")
    with ThreadPoolExecutor(4) as ex:
        files = list(ex.map(lambda t: short_audio(t[0], cache), shorts))
    hits = []
    for (url, views, title), f in zip(shorts, files):
        if not f:
            continue
        try:
            q, _ = features(load_audio(f))
        except Exception:
            continue
        o, score, z = best_offset(q, S)
        if score > 0.12 and z > 6:
            hits.append((o * step, views, len(q) * step, score, title, url))
    if not hits:
        print("none of these Shorts use this song (or the song is buried under loud movie sound)")
        return
    hits.sort(key=lambda h: -h[1])
    print(f"\n{len(hits)} of {len(shorts)} Shorts use it:")
    drops = [d for _, d in find_drops(a.song)]
    for off, views, ln, score, title, url in hits:
        dr = [d - off for d in drops if off - 0.3 <= d <= off + ln]
        dtxt = f"drop at {dr[0]:4.1f}s in" if dr else "no drop    "
        print(f"  song {off:6.1f}-{off + ln:6.1f}s  {dtxt}  {views:>11,} views  sim={score:.2f}  {title[:44]}  {url}")
    # most-used part: group the start seconds (within 3 s); rank by HOW MANY Shorts use it, views only break
    # ties (one huge Short must not outvote ten creators who all start at the same spot)
    offs = sorted(hits, key=lambda h: h[0])
    tot = sum(h[1] for h in hits) or 1
    best, best_w = None, -1
    for h in offs:
        grp = [g for g in offs if 0 <= g[0] - h[0] <= 3.0]
        w = len(grp) + sum(g[1] for g in grp) / tot
        if w > best_w:
            best, best_w = grp, w
    start = float(min(g[0] for g in best)) if best[0][0] < 1.0 else float(np.median([g[0] for g in best]))
    start = 0.0 if start < 0.5 else start
    print(f"\nMOST-USED PART: starts at {start:.1f}s of the song ({len(best)} of {len(hits)} Shorts, "
          f"{sum(g[1] for g in best):,} views)  ->  \"music_start\": {start:.1f}")
    if drops:
        print(f"the song's drops: {', '.join(f'{d:.2f}s' for d in drops)} - in a 5 s Short set \"music_drop\": "
              f"{min(drops, key=lambda d: abs(d - start) if d >= start else 1e9):.2f} so the drop hits the payoff shot")
    others = [g for g in hits if g not in best]
    if others:
        print("other parts used: " + ", ".join(f"{g[0]:.1f}s" for g in sorted(others, key=lambda g: -g[1])[:8]))

# ---------------------------------------------------------------- drops
def find_drops(src, min_break=1.5):
    """Breaks (the highs drop out: intro / build-up) and the DROP that ends each one, in song seconds.
    Returns [(break_start, drop), ...]."""
    sr, hop, n_fft = 22050, 512, 2048
    x = load_audio(src, sr)
    n = 1 + (len(x) - n_fft) // hop
    if n < 10:
        return []
    fr = np.lib.stride_tricks.as_strided(x, (n, n_fft), (x.strides[0] * hop, x.strides[0]))
    mag = np.abs(np.fft.rfft(fr * np.hanning(n_fft).astype(np.float32), axis=1))
    f = np.fft.rfftfreq(n_fft, 1 / sr)
    hf = 20 * np.log10(mag[:, f > 2500].sum(1) + 1e-6)
    k = max(1, int(0.5 * sr / hop))
    sm = np.convolve(hf, np.ones(k) / k, "same")
    thr = (np.percentile(sm, 10) + np.percentile(sm, 60)) / 2
    on = sm > thr
    out, i = [], 0
    while i < n:
        if on[i]:
            i += 1
            continue
        j = i
        while j < n and not on[j]:
            j += 1
        if (j - i) * hop / sr >= min_break and j < n:
            lo = max(0, j - k)
            d = lo + 1 + int(np.argmax(np.diff(hf[lo: j + k])))
            out.append((round(i * hop / sr, 2), round(d * hop / sr, 2)))
        i = j
    return out


def cmd_drops(a):
    ds = find_drops(a.song)
    if not ds:
        print("no build-up -> drop found (the song keeps the same energy all the way)")
        return
    for b, d in ds:
        print(f"build-up {b:6.2f}s -> DROP at {d:6.2f}s")
    print(f'\nIn the job: "music_drop": {ds[0][1]}  -> the renderer starts the song so the drop lands on the cut to the'
          f"\nlast (payoff) shot. Or by hand: music_start = drop - (second in the Short where the drop should hit).")


# ---------------------------------------------------------------- fetch
def cmd_get(a):
    out = Path(a.o)
    out.mkdir(parents=True, exist_ok=True)
    tmpl = str(out / ((a.name or "%(artist,uploader)s - %(title)s") + ".%(ext)s"))
    r = subprocess.run([ytdlp(), a.url, "-f", "ba[ext=m4a]/ba", "--no-playlist", "--restrict-filenames", "--encoding", "utf-8",
                        "-o", tmpl, "--print", "after_move:filepath"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(r.stderr[-1200:])
    print(r.stdout.strip().splitlines()[-1])


def cmd_search(a):
    r = subprocess.run([ytdlp(), f"ytsearch{a.n}:{a.query}", "--flat-playlist", "--no-warnings",
                        "--print", "%(view_count)s|%(duration)s|%(channel)s|%(title)s|%(id)s"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    rows = []
    for ln in r.stdout.splitlines():
        v, d, ch, t, i = (ln.split("|") + [""] * 5)[:5]
        rows.append((int(v) if v.isdigit() else 0, d, ch, t, i))
    rows.sort(key=lambda x: (not x[2].endswith("- Topic"), -x[0]))
    for v, d, ch, t, i in rows:
        tag = "OFFICIAL " if ch.endswith("- Topic") else "         "
        print(f"{tag}{v:>11,}  {ch[:24]:<24} {t[:60]}  https://youtu.be/{i}")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("sounds"); p.add_argument("channel"); p.add_argument("--top", type=int, default=15)
    p.add_argument("--scan", type=int, default=60, help="how many of the newest Shorts to rank"); p.set_defaults(f=cmd_sounds)
    p = sp.add_parser("match"); p.add_argument("short"); p.add_argument("songs", nargs="+"); p.set_defaults(f=cmd_match)
    p = sp.add_parser("part"); p.add_argument("song"); p.add_argument("--channel", nargs="*", help="channel URL(s): reference + competitors")
    p.add_argument("--sound", nargs="*", help="the song's YouTube URL/id: checks the Shorts made with that sound")
    p.add_argument("--shorts", nargs="*", help="Short URLs or files"); p.add_argument("--scan", type=int, default=40, help="newest Shorts per channel")
    p.add_argument("--cache", default="music/.shorts_cache"); p.set_defaults(f=cmd_part)
    p = sp.add_parser("drops"); p.add_argument("song"); p.set_defaults(f=cmd_drops)
    p = sp.add_parser("get"); p.add_argument("url"); p.add_argument("-o", default="music", help="folder (default ./music next to your jobs - songs are not shipped with the skill)")
    p.add_argument("--name"); p.set_defaults(f=cmd_get)
    p = sp.add_parser("search"); p.add_argument("query"); p.add_argument("-n", type=int, default=10); p.set_defaults(f=cmd_search)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
