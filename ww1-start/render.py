"""Render frames (4 workers, each to its own segment), synthesize placeholder SFX, mix with the VO, mux."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys, subprocess, json, os
import numpy as np
from multiprocessing import Process

sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
SR = 44100


def worker(i, a, b):
    import mapscene as scene
    scene.setup()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", f"{OUT}/seg{i}.mp4"], stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(scene.frame(f).tobytes())
        if f % 100 == 0: print(f"w{i} {f}", flush=True)
    p.stdin.close(); p.wait()


# ---------------------------------------------------------------- placeholder foley
def lp(x, k):
    c = np.cumsum(np.concatenate([[0], x])); return (c[k:] - c[:-k]) / k


def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def make_sfx():
    r = np.random.default_rng(1); S = {}
    n = int(0.12 * SR); noise = r.normal(0, 1, n + 40)
    thump = np.sin(2 * np.pi * 95 * np.arange(n) / SR) * env(n, 0.002, 0.03)
    S["slap"] = 0.6 * lp(noise, 12)[:n] * env(n, 0.001, 0.025) * 3 + 0.5 * thump
    n = int(0.42 * SR); nz = r.normal(0, 1, n + 200)
    band = lp(nz, 3)[:n] - lp(nz, 30)[:n]
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * np.arange(n) / SR + r.uniform(0, 6))
    S["marker"] = band * am * np.minimum(1, np.arange(n) / (0.02 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.12 * SR)) * 0.9
    n = int(0.5 * SR); t = np.zeros(n)
    for k in range(7):
        s0 = int((k * 0.065 + r.uniform(0, 0.015)) * SR); m = int(0.012 * SR)
        t[s0:s0 + m] += r.normal(0, 1, m) * env(m, 0.0005, 0.003) * 1.2
    S["type"] = lp(np.concatenate([t, np.zeros(4)]), 2)[:n]
    n = int(0.55 * SR); nz = r.normal(0, 1, n + 60)
    S["scribble"] = (lp(nz, 6)[:n] - lp(nz, 50)[:n]) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 11 * np.arange(n) / SR))) * np.hanning(n) * 1.4
    n = int(0.4 * SR); nz = r.normal(0, 1, n + 80)
    S["slide"] = lp(nz, 40)[:n] * np.hanning(n) * 4
    for k in S: S[k] = [S[k] / (np.abs(S[k]).max() + 1e-9)]
    # CC0 samples (see sfx/README.md) replace the synthesized slap, marker and typing
    def load(name, cut=None):
        a = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "sfx", name), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                           capture_output=True).stdout
        a = np.frombuffer(a, np.float32).copy()
        if cut: a = a[:int(cut * SR)] * np.minimum(1, (int(cut * SR) - np.arange(min(len(a), int(cut * SR)))) / (0.04 * SR))
        return a / (np.abs(a).max() + 1e-9)
    S["slap"] = [load(f"drop_00{i}.ogg") for i in (1, 2, 3, 4)]
    S["marker"] = [load(f"scratch_00{i}.ogg") * 0.8 for i in (4, 5)]
    S["type"] = [load(f"typewriter{i}.wav", 0.5) * 0.8 for i in (1, 4, 6, 7, 8)]
    return S


def mix(events, dur_frames):
    vo = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "vo.mp3"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                        capture_output=True).stdout
    vo = np.frombuffer(vo, np.float32)
    N = int(dur_frames / 30 * SR) + SR; bus = np.zeros(N, np.float32)
    off = int(4 / 30 * SR); bus[off:off + len(vo)] += vo
    vo_peak = np.abs(vo).max()
    S = make_sfx(); last = {}
    for name, f, vol in sorted(events, key=lambda e: e[1]):
        if f - last.get(name, -99) < 3: continue     # merge near-simultaneous hits
        last[name] = f
        s0 = int(f / 30 * SR); var = S[name]; clip = var[(f * 7 + len(name)) % len(var)] * vol * vo_peak * 0.32
        bus[s0:s0 + len(clip)] += clip[:max(0, N - s0)]
    bus = bus[:int(dur_frames / 30 * SR)]
    bus /= max(1.0, np.abs(bus).max() / 0.97)
    import wave
    with wave.open(f"{OUT}/mix.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((bus * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    import mapscene as scene
    scene.setup(); D = scene.DUR
    if "--audio" not in sys.argv:
        pass
        ps = [Process(target=worker, args=(i, D * i // 8 * 2, D * (i + 1) // 8 * 2 if i < 3 else D)) for i in range(4)]
        [p.start() for p in ps]; [p.join() for p in ps]
        open(f"{OUT}/list.txt", "w").write("".join(f"file 'seg{i}.mp4'\n" for i in range(4)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/video.mp4"], check=True)
    mix(scene.SFX, D)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/video.mp4", "-i", f"{OUT}/mix.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", f"{OUT}/map-story.mp4"], check=True)
    json.dump(scene.SFX, open(f"{OUT}/sfx_events.json", "w"))
    print("done", D, "frames,", len(scene.SFX), "sfx events")
