#!/usr/bin/env python3
"""Find the exact 5-second moment inside a movie file.

  probe SRC                                  streams, size, fps, HDR, subtitle tracks
  subs  SRC "quote words" [--track N]        search the subtitles (embedded or SRC.srt) -> timestamps
  transcribe SRC --from A --to B             local Whisper word timestamps for a range (no subs needed)
  shots SRC --from A --to B                  shot cuts in a range (PySceneDetect) + suggested 5 s windows
  sheet SRC --from A --to B [--every 0.5]    contact sheet JPG with timestamps, to look at and pick
  peaks SRC --from A --to B                  loudness per 0.25 s (find the bang / scream / punchline)

Times accept seconds or hh:mm:ss(.ms). Run with: py -3.12 clip_tools.py <cmd> ...
"""
import argparse, json, math, re, shutil, subprocess, sys, tempfile
from difflib import SequenceMatcher
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SKILL = Path(__file__).resolve().parent.parent
FF, FP = shutil.which("ffmpeg"), shutil.which("ffprobe")


def t2s(t):
    if t is None:
        return None
    parts = [float(p) for p in str(t).replace(",", ".").split(":")]
    s = 0.0
    for p in parts:
        s = s * 60 + p
    return s


def s2t(s):
    h, r = divmod(max(0, s), 3600)
    m, r = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{r:06.3f}"


def probe_json(src):
    r = subprocess.run([FP, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(src)],
                       capture_output=True, text=True, encoding="utf-8")
    return json.loads(r.stdout)


def cmd_probe(a):
    j = probe_json(a.src)
    print(f"duration {s2t(float(j['format'].get('duration', 0)))}  size {int(j['format'].get('size', 0)) / 1e6:.0f} MB")
    for s in j["streams"]:
        lang = s.get("tags", {}).get("language", "")
        if s["codec_type"] == "video":
            hdr = s.get("color_transfer") in ("smpte2084", "arib-std-b67")
            print(f"  #{s['index']} video {s['codec_name']} {s['width']}x{s['height']} {s.get('r_frame_rate')} {s.get('pix_fmt')} {'HDR' if hdr else 'SDR'}")
        elif s["codec_type"] == "audio":
            print(f"  #{s['index']} audio {s['codec_name']} {s.get('channels')}ch {lang}")
        elif s["codec_type"] == "subtitle":
            print(f"  #{s['index']} subs  {s['codec_name']} {lang} {s.get('tags', {}).get('title', '')}")
    side = Path(a.src).with_suffix(".srt")
    if side.exists():
        print(f"  sidecar subtitles: {side.name}")


# ---------------------------------------------------------------- subtitles
def read_text_any(p):
    raw = Path(p).read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode("utf-8", errors="replace")


def load_subs(src, track=None):
    side = [p for p in (Path(src).with_suffix(".srt"), Path(src).with_suffix(".en.srt")) if p.exists()]
    if side and track is None:
        text = read_text_any(side[0])
    else:
        j = probe_json(src)
        subs = [s for s in j["streams"] if s["codec_type"] == "subtitle"]
        text_subs = [s for s in subs if s["codec_name"] in ("subrip", "ass", "ssa", "mov_text", "webvtt", "text")]
        if not text_subs:
            sys.exit("no text subtitle track (image subs like PGS can't be searched). Use: transcribe")
        if track is None:
            pick = next((s for s in text_subs if s.get("tags", {}).get("language", "") in ("eng", "en")), text_subs[0])
        else:
            pick = next(s for s in subs if s["index"] == track)
        tmp = Path(tempfile.mkdtemp()) / "s.srt"
        subprocess.run([FF, "-v", "error", "-y", "-i", str(src), "-map", f"0:{pick['index']}", str(tmp)], check=True)
        text = read_text_any(tmp)
    cues = []
    for block in re.split(r"\n\s*\n", text.replace("\r", "")):
        m = re.search(r"(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)", block)
        if m:
            body = block[m.end():].strip()
            body = re.sub(r"<[^>]+>|\{[^}]+\}", "", body).replace("\n", " ")
            cues.append((t2s(m.group(1)), t2s(m.group(2)), body))
    return cues


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower())


def cmd_subs(a):
    cues = load_subs(a.src, a.track)
    q = norm(a.query)
    scored = []
    for i, (s, e, t) in enumerate(cues):
        window = " ".join(c[2] for c in cues[i:i + 3])
        score = max(SequenceMatcher(None, q, norm(t)).ratio(), 1.0 if q in norm(t) else 0, 0.95 if q in norm(window) else 0,
                    sum(w in norm(window).split() for w in q.split()) / max(1, len(q.split())) * 0.9)
        scored.append((score, i))
    scored.sort(reverse=True)
    for score, i in scored[: a.n]:
        s, e, t = cues[i]
        ctx = " | ".join(c[2] for c in cues[max(0, i - 1): i + 2])
        print(f"{score:.2f}  {s2t(s)} -> {s2t(e)}   {ctx[:160]}")


# ---------------------------------------------------------------- whisper
def cmd_transcribe(a):
    from faster_whisper import WhisperModel
    s, e = t2s(a.frm), t2s(a.to)
    wav = Path(tempfile.mkdtemp()) / "a.wav"
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{s:.3f}", "-to", f"{e:.3f}", "-i", str(a.src), "-vn", "-ac", "1",
                    "-ar", "16000", str(wav)], check=True)
    m = WhisperModel(a.model, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(str(wav), word_timestamps=True, vad_filter=True, language=a.lang)
    for sg in segs:
        print(f"{s2t(s + sg.start)} -> {s2t(s + sg.end)}  {sg.text.strip()}")
        if a.words:
            print("    " + " ".join(f"{w.word.strip()}@{s + w.start:.2f}" for w in sg.words))


# ---------------------------------------------------------------- shots
def cmd_shots(a):
    from scenedetect import open_video, SceneManager
    from scenedetect.detectors import ContentDetector
    s, e = t2s(a.frm), t2s(a.to)
    v = open_video(str(a.src))
    v.seek(s)
    sm = SceneManager()
    sm.add_detector(ContentDetector(threshold=a.threshold, min_scene_len=6))
    sm.detect_scenes(v, end_time=e)
    cuts = [s] + [sc[0].seconds for sc in sm.get_scene_list()][1:] + [e]
    cuts = sorted(set(round(c, 3) for c in cuts))
    print("shots:")
    for i in range(len(cuts) - 1):
        print(f"  {s2t(cuts[i])} -> {s2t(cuts[i + 1])}  ({cuts[i + 1] - cuts[i]:.2f}s)")
    d = a.dur
    print(f"\n{d:.0f}s windows that start on a cut (clean first frame):")
    for c in cuts[:-1]:
        if c + d <= e + 0.01:
            inside = [x for x in cuts if c < x < c + d]
            tail = (c + d) - max([c] + inside)
            note = "ends mid-shot" if tail > 0.3 else "ends near a cut"
            print(f"  start {s2t(c)} ({c:.3f})  -> {len(inside)} cut(s) inside, {note}")


# ---------------------------------------------------------------- contact sheet
def cmd_sheet(a):
    s, e = t2s(a.frm), t2s(a.to)
    n = max(1, int(math.floor((e - s) / a.every)) + 1)
    tmp = Path(tempfile.mkdtemp())
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", str(a.src),
                    "-vf", f"fps=1/{a.every},scale={a.w}:-2:out_range=full,format=yuvj420p", "-frames:v", str(n), str(tmp / "%04d.jpg")], check=True)
    frames = sorted(tmp.glob("*.jpg"))
    if not frames:
        sys.exit("no frames")
    fw, fh = Image.open(frames[0]).size
    cols = a.cols
    rows = math.ceil(len(frames) / cols)
    sheet = Image.new("RGB", (cols * fw, rows * (fh + 26)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype(str(SKILL / "assets/fonts/Inter-SemiBold.ttf"), 18)
    except Exception:
        f = ImageFont.load_default()
    for i, p in enumerate(frames):
        x, y = (i % cols) * fw, (i // cols) * (fh + 26)
        sheet.paste(Image.open(p), (x, y + 26))
        d.text((x + 6, y + 3), s2t(s + i * a.every), font=f, fill=(255, 230, 0))
    out = Path(a.out or Path(a.src).with_suffix(f".sheet_{int(s)}_{int(e)}.jpg"))
    sheet.save(out, quality=88)
    print(out)


# ---------------------------------------------------------------- loudness
def cmd_peaks(a):
    s, e = t2s(a.frm), t2s(a.to)
    r = subprocess.run([FF, "-hide_banner", "-ss", f"{s:.3f}", "-to", f"{e:.3f}", "-i", str(a.src), "-vn",
                        "-af", "astats=metadata=1:reset=12,ametadata=print:key=lavfi.astats.Overall.RMS_level", "-ar", "48000",
                        "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    ts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    lv = [float(x) if x not in ("-inf", "inf") else -120 for x in re.findall(r"RMS_level=(-?[\w.]+)", r.stderr)]
    buckets = {}
    for t, l in zip(ts, lv):
        k = round(t / 0.25) * 0.25
        buckets[k] = max(buckets.get(k, -120), l)
    for k in sorted(buckets):
        bar = "#" * max(0, int((buckets[k] + 60) / 2))
        print(f"{s2t(s + k)}  {buckets[k]:6.1f} dB  {bar}")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("probe"); p.add_argument("src"); p.set_defaults(f=cmd_probe)
    p = sp.add_parser("subs"); p.add_argument("src"); p.add_argument("query"); p.add_argument("--track", type=int)
    p.add_argument("-n", type=int, default=6); p.set_defaults(f=cmd_subs)
    p = sp.add_parser("transcribe"); p.add_argument("src"); p.add_argument("--from", dest="frm", required=True)
    p.add_argument("--to", required=True); p.add_argument("--model", default="small"); p.add_argument("--lang", default=None)
    p.add_argument("--words", action="store_true"); p.set_defaults(f=cmd_transcribe)
    p = sp.add_parser("shots"); p.add_argument("src"); p.add_argument("--from", dest="frm", required=True)
    p.add_argument("--to", required=True); p.add_argument("--threshold", type=float, default=27.0)
    p.add_argument("--dur", type=float, default=5.0); p.set_defaults(f=cmd_shots)
    p = sp.add_parser("sheet"); p.add_argument("src"); p.add_argument("--from", dest="frm", required=True)
    p.add_argument("--to", required=True); p.add_argument("--every", type=float, default=1.0)
    p.add_argument("--cols", type=int, default=6); p.add_argument("--w", type=int, default=320); p.add_argument("-o", "--out")
    p.set_defaults(f=cmd_sheet)
    p = sp.add_parser("peaks"); p.add_argument("src"); p.add_argument("--from", dest="frm", required=True)
    p.add_argument("--to", required=True); p.set_defaults(f=cmd_peaks)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
