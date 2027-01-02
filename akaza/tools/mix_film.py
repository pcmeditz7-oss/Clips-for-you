"""mix_film.py <out.wav>   narration + synthesised koto score + sound effects, timed to scenes/film.js."""
import sys, subprocess, pathlib, numpy as np
R = pathlib.Path(__file__).resolve().parents[1]; SR = 48000; OFF = .2; DUR = 1839 / 30; N = int(SR * DUR); rng = np.random.default_rng(5)
def load(p, af='anull'): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
fx, mus = np.zeros(N, np.float32), np.zeros(N, np.float32)
def put(bus, x, t, peak, raw=False):            # t in narration seconds
    x = np.asarray(x, np.float32); x = x / (np.abs(x).max() + 1e-9) * peak; i = max(0, int((t + (0 if raw else OFF)) * SR)); j = min(N, i + len(x)); bus[i:j] += x[:j - i]
def band(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F, len(x)).astype(np.float32)
T = lambda d: np.arange(int(d * SR)) / SR
def fade(x, a=.3, b=.4):
    x = x.copy(); i, j = int(a * SR), int(b * SR); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x
noise = lambda d: rng.standard_normal(int(d * SR))
sfx = R.parent / 'episode1/sfx'; imp, who, ris, fire = (load(sfx / f'{k}.mp3') for k in ('impact', 'whoosh', 'riser', 'fire'))
hit = imp * np.exp(-np.arange(len(imp)) / SR / .13); boom = imp * np.exp(-np.arange(len(imp)) / SR / .45)
def rip(d=.95):
    L = int(d * SR); t = np.arange(L) / L; g = np.repeat(rng.random(L // 90 + 1) ** 4, 90)[:L]; e = np.minimum(1, t * 9) * (1 - t) ** .6 * (.35 + 1.1 * np.exp(-((t - .55) / .2) ** 2)); x = band(noise(d)[:L], 900, 9000) * (.25 + g) * e; return np.tanh(x / x.std() * .9)
def bell(f, d=1.6, parts=((1, 1), (2.01, .5), (2.76, .35), (5.4, .15))): t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * (2.2 + r)) for r, a in parts)
def coins(t0, n=9, pk=.05):
    for k in range(n): t = T(.35); f = 3100 + rng.random() * 2600; put(fx, sum(np.sin(2 * np.pi * f * r * t) for r in (1, 1.52, 2.31)) * np.exp(-t * 16), t0 + k * .075 + rng.random() * .03, pk * (1 - k * .07))
def chime(t0, notes=(1318, 1568, 2093, 2637), pk=.06, gap=.07):
    for k, f in enumerate(notes): put(fx, bell(f, 1.4), t0 + k * gap, pk)
def clang(t0, pk=.22): t = T(.7); put(fx, sum(np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t * d) for f, d in ((1870, 7), (2930, 8), (4310, 9), (5630, 11), (7210, 13))) + band(noise(.7), 3000, 9000) * np.exp(-t * 40) * 1.5, t0, pk)
def puff(d, lo, hi, a, b): return fade(band(noise(d), lo, hi), a, b)
# ---- effects
W = T(5.2); put(fx, fade(band(noise(5.2), 120, 700) * (1 + .5 * np.sin(W * 2.2)), .2, .5), 0, .03, True)
put(fx, who, 0, .16, True); put(fx, hit, .62, .40); put(fx, rip(), 84 / 30, .26, True); put(fx, who, 95 / 30, .12, True); put(fx, hit, 4.0, .40); coins(4.12)
for t in (4.92, 9.74, 14.4, 22.3, 31.0, 35.55, 39.8, 47.2, 51.2): put(fx, puff(.42, 700, 7000, .22, .16), t - .2, .11); put(fx, who, t - .2, .10)
put(fx, hit, 5.97, .16); put(fx, puff(.25, 300, 2600, .05, .18), 8.75, .10)                                  # name tag, empty purse
put(fx, who, 10.1, .12); coins(10.62, 6, .045); put(fx, hit, 10.8, .15)
put(fx, boom, 11.62, .40); put(fx, hit, 11.67, .26)
for t in (13.06, 13.31, 13.55): put(fx, hit, t, .36)
put(fx, who, 15.2, .14); put(fx, boom, 15.52, .46); chime(16.85, (784, 988, 1175, 1568, 1976), .045, .16); put(fx, puff(.4, 200, 2400, .03, .34), 17.42, .07)
t = T(4.1); put(fx, fade(band(noise(4.1), 900, 9000) + .6 * band(noise(4.1), 200, 900), .25, .35), 18.35, .075); put(fx, puff(.3, 1200, 8000, .04, .22), 18.68, .13)
put(fx, hit, 24.38, .15); chime(26.28, pk=.05)
put(fx, who, 27.72, .12); coins(28.36, 9, .055); put(fx, rip(.7), 29.05, .22)
for t in (29.62, 29.78, 29.99): q = T(.12); put(fx, np.sin(2 * np.pi * (900 + 1400 * q / .12) * q) * np.exp(-q * 30), t, .05)
chime(30.25, (1568, 1976, 2349), .035, .11)
for t in (31.2, 31.55, 31.95, 32.7, 33.1, 33.5, 34.3, 34.62, 34.95, 35.3):
    q = T(.9); c = band(noise(.9), 1800, 9000) * (rng.random(len(q)) > .985) * np.exp(-q * 3.2); put(fx, boom, t, .15); put(fx, np.convolve(c, np.exp(-np.arange(200) / 40), 'same'), t + .1, .07)
chime(31.95, (1046, 1318, 1568, 2093), .045, .1)
put(fx, bell(196, 3.2, ((1, 1), (2.4, .6), (3.9, .3), (5.2, .15))), 36.45, .16)
put(fx, boom, 38.5, .28); put(fx, bell(3520, .9), 39.22, .09); put(fx, bell(3100, .7), 39.36, .05)
q = T(1.5); put(fx, fade(band(noise(1.5), 500, 2600) * (.5 + .5 * np.sin(2 * np.pi * 11 * q) ** 2), .15, .3), 41.05, .07)
for k in range(9): q = T(.13); put(fx, np.sin(2 * np.pi * (240 + 60 * rng.random() + 900 * q) * q) * np.exp(-q * 22), 41.4 + k * .13 + rng.random() * .05, .08)
put(fx, boom, 41.5, .22)
for k in range(14): q = T(.03); put(fx, np.sin(2 * np.pi * 1500 * q) * np.exp(-q * 160), 43.0 + .72 * (1 - (1 - k / 14) ** 2), .07)
put(fx, boom, 43.72, .48); put(fx, fade(fire[:int(4.4 * SR)], .3, .5), 42.7, .09)
put(fx, ris[-int(1.3 * SR):], 44.78, .17); put(fx, boom, 46.06, .52); put(fx, puff(.8, 1500, 9000, .01, .75), 46.08, .12); chime(46.1, (2637, 2093, 1568, 1046), .05, .05)
put(fx, fade(fire[:int(.95 * SR)], .1, .4), 47.85, .15); W = T(4); put(fx, fade(band(noise(4), 120, 700) * (1 + .5 * np.sin(W * 2)), .3, .4), 47.2, .03); put(fx, who, 49.3, .15)
for t in (51.43, 51.78, 52.06): put(fx, who, t - .08, .13); clang(t)
put(fx, puff(.6, 1500, 9000, .01, .55), 52.28, .09); chime(52.32, (1046, 1318, 1568, 2093, 2637), .055, .09)
for k in range(16): put(fx, bell(2400 + rng.random() * 3600, .5), 56.0 + rng.random() * .5, .03)
put(fx, puff(.5, 2000, 9000, .01, .45), 56.02, .09); chime(58.95, (1046, 1318, 1568, 2093), .05, .1)
# ---- koto (Karplus-Strong), pad and taiko
def pluck(f, d=2.4, br=.55):
    n = int(SR / f); buf = band(rng.uniform(-1, 1, max(n, 64)), 0, 9000)[:n] * 1.0; out = np.zeros(int(d * SR), np.float32); L = len(out); k = 0; b = buf.copy(); rho = .9965 if f < 400 else .994
    while k < L: m = min(n, L - k); out[k:k + m] = b[:m]; b = rho * (br * b + (1 - br) * np.roll(b, 1)); k += n
    return fade(out, .002, .3)
hz = lambda m: 440 * 2 ** ((m - 69) / 12); cache = {}
def note(m, t, v):
    if m not in cache: cache[m] = pluck(hz(m))
    put(mus, cache[m], t, v)
def pad(ms, a, b, v): q = T(b - a + .8); put(mus, fade(sum(np.sin(2 * np.pi * hz(m) * (1 + d) * q + i) * (.6 if m > 60 else 1) for i, m in enumerate(ms) for d in (-.0016, .0016)), 1.0, 1.1), a - .4, v)
def taiko(t, v): q = T(.6); put(mus, np.sin(2 * np.pi * (62 * q + 9 * (1 - np.exp(-q * 22)))) * np.exp(-q * 8) + .25 * band(noise(.6), 100, 900) * np.exp(-q * 38), t, v)
def line(a, b, seq, step, v):
    t, i = a, 0
    while t < b - .1:
        if seq[i % len(seq)]: note(seq[i % len(seq)], t, v * (.8 + .3 * rng.random()))
        t += step; i += 1
pad((38, 45, 50), 0, 5, .07); [taiko(t, .20) for t in (.62, 1.5, 4.0)]
line(5.0, 18.3, [62, 0, 69, 70, 69, 0, 65, 64, 62, 0, 57, 62, 64, 0, 65, 0], .42, .12); pad((38, 53, 57), 5, 12, .055); pad((34, 53, 58), 11.5, 18.4, .055)
line(18.5, 22.2, [74, 0, 70, 69, 0, 65, 0, 64], .46, .10); pad((38, 50, 57), 18.4, 22.3, .05)
line(22.4, 35.4, [65, 69, 72, 0, 74, 72, 69, 0, 67, 69, 72, 77, 0, 74, 72, 69], .36, .12); pad((41, 53, 57, 60), 22.3, 27.6, .06); pad((46, 53, 58, 62), 27.5, 31, .06); pad((41, 53, 57, 60, 65), 31, 35.6, .07)
line(35.7, 38.3, [69, 0, 65, 64, 62, 0], .46, .10); pad((38, 53, 57), 35.6, 38.4, .05); pad((37, 44, 49), 38.5, 42.7, .075)
k = 0; t = 42.75
while t < 46.0: taiko(t, .24 if k % 4 == 0 else .15); t += .27; k += 1
pad((38, 44, 50), 42.7, 47.2, .075); line(47.5, 51.1, [74, 0, 0, 70, 69, 0, 0, 65], .46, .09); pad((38, 45, 53), 47.2, 51.2, .055)
for t in (51.25, 51.45, 51.62, 51.8, 51.95, 52.1): taiko(t, .20)
line(52.5, 59.3, [65, 69, 72, 77, 76, 72, 69, 0, 70, 74, 77, 0, 76, 74, 72, 69], .40, .13); pad((46, 53, 58, 62), 52.4, 55.2, .065); pad((48, 55, 58, 64), 55.1, 57.2, .065); pad((41, 53, 57, 60, 65), 57.1, 61.1, .085)
for m, t in ((53, 59.45), (60, 59.55), (65, 59.65), (69, 59.75), (72, 59.85), (77, 60.0)): note(m, t, .13)
# ---- voice on top
v = load(R / 'audio/narration.mp3', 'highpass=f=70,acompressor=threshold=-26dB:ratio=3.5:attack=4:release=90:makeup=3'); v = v / np.abs(v).max() * .8; voice = np.zeros(N, np.float32); i = int(OFF * SR); voice[i:i + len(v)] = v[:N - i]
e = np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same'); g = np.clip(e / .08, 0, 1); g = np.convolve(g, np.ones(7200) / 7200, 'same')
a, b = fx * (1 - .6 * g), mus * (1 - .45 * g) * 1.4; mix = voice + a + b; k = int(.9 * SR); mix[-k:] *= np.linspace(1, 0, k) ** 1.3
if len(sys.argv) > 2:
    rms = lambda x, s, t: 20 * np.log10(np.sqrt(np.mean(x[int((s + OFF) * SR):int((t + OFF) * SR)] ** 2)) + 1e-9)
    for s, t in ((.66, 1.1), (4.05, 4.6), (6, 6.6), (11.4, 12), (13.1, 13.9), (15.5, 16.2), (20.8, 22), (28.4, 29.1), (31.6, 32.2), (34.3, 35.3), (41.6, 42.5), (43.5, 44.5), (46.1, 47), (47.85, 48.4), (51.4, 52.3), (52.4, 53.2), (56.2, 56.8), (58.2, 59)): print(f'{s:6.2f}  voice {rms(voice, s, t):6.1f}  fx {rms(a, s, t):6.1f}  music {rms(b, s, t):6.1f}')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9', '-ar', str(SR), '-ac', '2', sys.argv[1]], input=mix.astype(np.float32).tobytes(), check=True)
