#!/usr/bin/env python3
"""Tighten narration pauses, broadcast-pace, and lay out the master timeline.

For each segment: decode, detect real silences from the waveform (not the transcript),
shrink long pauses, then atempo + broadcast EQ chain. Word timings are warped through
the same mapping. Output: narration_tight/sNN.wav, timeline_audio.json with the absolute
start of every segment and every word.
"""
import json, os, subprocess, sys
import numpy as np

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAR = os.path.join(H, "narration")
OUT = os.path.join(H, "build", "narration_tight")
os.makedirs(OUT, exist_ok=True)
SR = 44100
TEMPO = 1.12
SENT_GAP = 0.62   # max pause after a sentence (pre-tempo)
MIN_SIL = 0.30    # silences shorter than this are left alone
KEEP_IN = 0.40    # max pause inside a sentence (pre-tempo)

# layout: (kind, id, extra seconds). Chapter cards get a short breath before the voice.
LAYOUT = [
    ("seg", "s01"), ("title", "title", 5.0),
    ("chap", "ch1", 2.2), ("seg", "s02"), ("seg", "s03"),
    ("chap", "ch2", 2.2), ("seg", "s04"), ("seg", "s05"),
    ("chap", "ch3", 2.2), ("seg", "s06"), ("seg", "s07"),
    ("chap", "ch4", 2.2), ("seg", "s08"), ("seg", "s09"),
    ("chap", "ch5", 2.2), ("seg", "s10"), ("seg", "s11"),
    ("chap", "ch6", 2.2), ("seg", "s12"),
    ("chap", "ch7", 2.2), ("seg", "s13"),
    ("chap", "ch8", 2.2), ("seg", "s14"), ("end", "end", 6.0),
]
SEG_LEAD = 0.25   # silence before each segment
SEG_TAIL = 0.55   # silence after each segment


def decode(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, dtype=np.float32).copy()


def silences(x, thr_db=-38.0, win=0.02):
    n = int(win * SR)
    frames = len(x) // n
    rms = np.sqrt(np.mean(x[: frames * n].reshape(frames, n) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    quiet = db < thr_db
    out, start = [], None
    for i, q in enumerate(quiet):
        if q and start is None:
            start = i
        elif not q and start is not None:
            out.append((start * win, i * win)); start = None
    if start is not None:
        out.append((start * win, frames * win))
    return out


def process(seg_id):
    x = decode(os.path.join(NAR, f"{seg_id}.mp3"))
    words = json.load(open(os.path.join(NAR, f"{seg_id}_words.json")))["words"]
    dur = len(x) / SR
    sil = silences(x)
    # sentence-ending gaps: a word ending in । ? . or "
    ends = [w["e"] for w in words if w["w"].rstrip('"').endswith(("।", "?", ".", "!"))]
    cuts = []  # (start, end) of audio to remove
    for a, b in sil:
        if a < 0.05 or b > dur - 0.05:   # leading/trailing silence: trim fully, re-padded later
            cuts.append((a, b)); continue
        L = b - a
        if L < MIN_SIL:
            continue
        sentence = any(abs(e - a) < 0.6 or (a - 0.2 <= e <= b) for e in ends)
        keep = SENT_GAP if sentence else KEEP_IN
        if L > keep:
            m = (a + b) / 2
            cuts.append((m - (L - keep) / 2, m + (L - keep) / 2))
    cuts.sort()
    keep_parts, t, mapping = [], 0.0, []   # mapping: (orig_t, new_t) knots
    removed = 0.0
    for a, b in cuts:
        if a > t:
            keep_parts.append(x[int(t * SR): int(a * SR)])
        mapping.append((a, a - removed))
        removed += b - a
        mapping.append((b, b - removed))
        t = b
    keep_parts.append(x[int(t * SR):])
    y = np.concatenate(keep_parts)
    # short crossfade-free result; apply tiny fades at cut points is unnecessary since cuts are in silence
    def warp(tt):
        r = 0.0
        for a, b in cuts:
            if tt >= b: r += b - a
            elif tt > a: r += tt - a
        return (tt - r) / TEMPO
    tmp = os.path.join(OUT, f"{seg_id}_cut.wav")
    import wave
    with wave.open(tmp, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    dst = os.path.join(OUT, f"{seg_id}.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af",
                    f"atempo={TEMPO},highpass=f=75,equalizer=f=3200:t=q:w=1.2:g=2.0,"
                    "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120",
                    "-ar", str(SR), "-ac", "1", dst], check=True)
    os.remove(tmp)
    newdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                            "-of", "csv=p=0", dst]).decode())
    nw = [{"w": w["w"], "s": round(warp(w["s"]), 3), "e": round(warp(w["e"]), 3)} for w in words]
    return newdur, nw


def main():
    t = 0.0
    blocks, allwords = [], []
    for item in LAYOUT:
        kind, bid = item[0], item[1]
        if kind == "seg":
            d, ws = process(bid)
            start = t + SEG_LEAD
            blocks.append({"kind": "seg", "id": bid, "start": round(start, 3), "dur": round(d, 3),
                           "end": round(start + d + SEG_TAIL, 3)})
            for w in ws:
                allwords.append({"seg": bid, "w": w["w"], "s": round(start + w["s"], 3), "e": round(start + w["e"], 3)})
            t = start + d + SEG_TAIL
            print(f"{bid}: {d:.2f}s at {start:.2f}")
        else:
            blocks.append({"kind": kind, "id": bid, "start": round(t, 3), "dur": item[2], "end": round(t + item[2], 3)})
            t += item[2]
    json.dump({"total": round(t, 3), "blocks": blocks, "words": allwords},
              open(os.path.join(H, "build", "timeline_audio.json"), "w"), ensure_ascii=False, indent=1)
    print(f"TOTAL {t:.2f}s = {t/60:.2f} min")


if __name__ == "__main__":
    main()
