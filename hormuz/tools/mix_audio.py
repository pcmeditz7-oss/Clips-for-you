#!/usr/bin/env python3
"""Master audio: narration at block starts + synthesized 102 BPM editorial bed (mood per chapter)
+ synthesized SFX driven by the shot timeline (cuts, pins, word boxes, climaxes). Bed is ducked under the voice.
Port of the finn-vox-maps mix_vox_audio.py synth to numpy. Output: build/mix.wav (stereo, -15 LUFS)."""
import json, os, subprocess
import numpy as np

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(H, "build")
SR = 44100
AUD = json.load(open(os.path.join(B, "timeline_audio.json")))
TL = json.loads(open(os.path.join(B, "timeline.js")).read().split("=", 1)[1].rstrip(";\n "))
TOTAL = AUD["total"]
N = int(TOTAL * SR) + SR
rng = np.random.default_rng(7)


def decode(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, dtype=np.float32).copy()


# ---------------- narration ----------------
vo = np.zeros(N, np.float32)
for b in AUD["blocks"]:
    if b["kind"] != "seg":
        continue
    x = decode(os.path.join(B, "narration_tight", b["id"] + ".wav"))
    i0 = int(b["start"] * SR)
    vo[i0:i0 + len(x)] += x[: N - i0]

# ---------------- music bed ----------------
bed = np.zeros(N, np.float32)


def add(buf, t0, sig):
    i0 = int(t0 * SR)
    if i0 >= N or i0 + len(sig) <= 0:
        return
    s = sig[: N - i0]
    buf[i0:i0 + len(s)] += s


def note(dur, f, amp, attack=.015, decay=2.8, bell=0.0):
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    env = np.minimum(1, t / attack) * np.exp(-u * decay)
    s = np.sin(2 * np.pi * f * t) * .72 + np.sin(4 * np.pi * f * t) * .2 + np.sin(6 * np.pi * f * t) * .08
    s += np.sin(2 * np.pi * f * 1.003 * t) * .25  # slight chorus
    if bell:
        s += bell * np.sin(2 * np.pi * f * 7.1 * t) * np.exp(-t * 18)
    return (s * env * amp).astype(np.float32)


def tick(amp=.08, freq=2200, L=.022):
    n = int(L * SR); k = np.arange(n); u = k / n
    s = np.sin(2 * np.pi * freq * k / SR) * .45 + rng.uniform(-1, 1, n) * .55
    return (s * amp * np.exp(-u * 18)).astype(np.float32)


def pad(dur, f, amp):
    n = int(dur * SR); t = np.arange(n) / SR
    env = np.minimum(1, t / (dur * .35)) * np.minimum(1, (dur - t) / (dur * .35))
    s = sum(np.sin(2 * np.pi * f * h * (1 + d) * t) / h for h, d in [(1, 0), (1, .004), (2, -.003), (3, .002)])
    return (s * env * amp * .5).astype(np.float32)


CH = {
    "bright": [[146.83, 220.00, 261.63, 329.63], [116.54, 174.61, 220.00, 293.66], [130.81, 196.00, 261.63, 329.63], [110.00, 164.81, 220.00, 261.63]],
    "dark": [[130.81, 155.56, 196.00, 233.08], [103.83, 155.56, 207.65, 261.63], [116.54, 174.61, 207.65, 233.08], [98.00, 146.83, 196.00, 233.08]],
    "mid": [[146.83, 174.61, 220.00, 261.63], [116.54, 174.61, 220.00, 293.66], [130.81, 164.81, 196.00, 246.94], [110.00, 164.81, 220.00, 261.63]],
}
blk = {b["id"]: b for b in AUD["blocks"]}
MOOD = [(0, "dark"), (blk["title"]["start"], "bright"), (blk["ch3"]["start"], "dark"), (blk["ch6"]["start"], "mid"), (blk["ch8"]["start"], "bright")]


def mood_at(t):
    m = MOOD[0][1]
    for a, k in MOOD:
        if t >= a: m = k
    return m


step = 60 / 102
b = 0
while b * step < TOTAL - 1.0:
    t = b * step; m = mood_at(t); ch = CH[m][(b // 4) % 4]
    if b % 4 == 0:
        for f in ch:
            add(bed, t, note(step * 4.2, f, .040 if m != "dark" else .034, attack=.08, bell=.15 if m == "bright" else 0))
        add(bed, t, note(step * 1.8, ch[0] * .5, .13, attack=.015))
        if m == "dark":
            add(bed, t, pad(step * 4.1, ch[0] * .5, .05))
    if m == "dark":
        add(bed, t + step * .5, note(.22, ch[0] * .5, .07, attack=.004, decay=6))  # pulsing low 8ths
    if b % 2 == 1 and m != "dark":
        add(bed, t, note(.18, ch[(b % 3) + 1] * 2, .028, attack=.004))
    hat = (.03 if b % 2 == 0 else .017) * (.6 if m == "dark" else 1)
    add(bed, t, tick(hat, 2600 if b % 2 == 0 else 3400))
    b += 1
# silence the bed under the title card's first beat for a cleaner hit, gentle fades
tt = np.arange(N) / SR
bed *= np.minimum(1, tt / .8) * np.clip((TOTAL - tt) / 3.0, 0, 1)

# ---------------- SFX ----------------
fx = np.zeros(N, np.float32)


def whoosh(dur=.5, amp=.16, rise=True):
    n = int(dur * SR); u = np.arange(n) / n
    w = rng.standard_normal(n).astype(np.float32)
    # moving one-pole lowpass: cutoff sweeps
    out = np.empty(n, np.float32); y = 0.0
    cut = (.02 + .25 * (u if rise else 1 - u))
    for i in range(n):
        y += cut[i] * (w[i] - y); out[i] = y
    env = np.sin(np.pi * u) ** 1.6
    return out * env * amp * 2.2


def paper(dur=.22, amp=.14):
    n = int(dur * SR); r = rng.uniform(-1, 1, n)
    hp = np.diff(r, prepend=0) * .72
    return (hp * amp * np.sin(np.pi * np.arange(n) / n) ** 1.3).astype(np.float32)


def boom(dur=1.8, f0=104, f1=36, amp=.42):
    n = int(dur * SR); u = np.arange(n) / n
    ph = np.cumsum(2 * np.pi * (f0 + (f1 - f0) * u) / SR)
    env = np.minimum(1, np.arange(n) / (.01 * SR)) * (1 - u) ** 2
    s = np.sin(ph) * env * amp
    s[: int(.04 * SR)] += rng.uniform(-1, 1, int(.04 * SR)) * amp * .5 * np.linspace(1, 0, int(.04 * SR))
    return s.astype(np.float32)


def riser(dur=1.4, amp=.10):
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    f = 180 + 900 * u ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * .4 + rng.standard_normal(n) * .25
    return (s * u ** 2 * amp).astype(np.float32)


events = 0
shots = TL["shots"]
for i, s in enumerate(shots):
    t0 = s["t0"]; typ = s["type"]
    if i > 0:
        if typ in ("paper", "timeline"):
            add(fx, t0 - .05, paper(.28, .16))
        elif typ == "card" and s.get("kind") == "chapter":
            add(fx, t0 - 1.3, riser(1.3, .08)); add(fx, t0, boom(1.4, 90, 40, .26))
        else:
            add(fx, t0 - .25, whoosh(.5, .10))
        events += 1
    sfx = s.get("sfx")
    if typ == "card" and s.get("kind") in ("title", "end"):
        add(fx, t0 + .1, boom(2.4, 80, 30, .40))
    if typ == "climax":
        tb = s.get("tBig", t0 + .1)
        add(fx, tb, boom(1.8 if sfx == "boom" else 1.1, 104, 36, .42 if sfx == "boom" else .26))
        for k in ("tTop", "tSub", "tRed"):
            if s.get(k): add(fx, s[k], tick(.09, 1700))
    for p in s.get("pins", []):
        if p.get("t") and p["t"] > t0 + .05: add(fx, p["t"], tick(.11, 1700)); events += 1
    for l in s.get("labels", []):
        if l.get("t") and l["t"] > t0 + .05: add(fx, l["t"], paper(.14, .09))
    for line in s.get("copy", []):
        for tk in line:
            if tk.get("k") in ("box", "dbox"): add(fx, tk["t"], tick(.08, 2100))
            elif tk.get("k") == "big": add(fx, tk["t"], boom(.7, 140, 60, .18))
    for it in s.get("items", []):
        add(fx, it["t"], tick(.1, 1500))
    for e in s.get("events", []):
        add(fx, e["t"], tick(.12, 1300))
    for r in s.get("rings", []):
        if r.get("pulse") and r.get("t") and r["t"] > t0 + .05: add(fx, r["t"], note(.6, 880, .035, attack=.005, decay=5))

# ---------------- duck + mix ----------------
win = int(.05 * SR)
env = np.sqrt(np.convolve(vo ** 2, np.ones(win) / win, "same"))
voiced = (env > 0.01).astype(np.float32)
k = int(.35 * SR)
voiced = np.convolve(voiced, np.ones(k) / k, "same")  # smooth attack/release
duck = 1 - .45 * np.clip(voiced * 1.5, 0, 1)
mix = vo * 1.0 + bed * .30 * duck + fx * .8
mix = np.tanh(mix * 1.05) * .95
raw = os.path.join(B, "mix_raw.wav")
import wave
with wave.open(raw, "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix[: int(TOTAL * SR)], -1, 1) * 32767).astype("<i2").tobytes())
# two-pass loudnorm to -15 LUFS
meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                      stderr=subprocess.PIPE, text=True).stderr
j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
af = (f"loudnorm=I=-15:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", af, "-ar", str(SR), "-ac", "2", os.path.join(B, "mix.wav")], check=True)
print(f"mix.wav {TOTAL:.2f}s, {events} cut/pin events, input {j['input_i']} LUFS")
