"""Everything you hear that is not a voice: drone score, heartbeat, plucked strings, and a small SFX library.
All synthesised with numpy, so a film never depends on licensed audio. Put real recordings in <project>/sfx/<name>.wav
(or music.wav in the project folder) and they are used instead."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000
rs = np.random.RandomState(7)
def tt(d): return np.arange(int(d * SR)) / SR
def noise(d): return rs.randn(int(d * SR))
def flt(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], 'band', fs=SR, output='sos')
    elif lo: s = butter(o, lo, 'high', fs=SR, output='sos')
    else: s = butter(o, hi, 'low', fs=SR, output='sos')
    return sosfilt(s, x)
def env(d, a, r, p=1.0):
    t = tt(d); return np.clip(t / max(a, 1e-4), 0, 1) * np.exp(-np.clip(t - a, 0, None) / r) ** p
def norm(x, pk=.9): return x / (np.abs(x).max() + 1e-9) * pk
def mixin(dst, x, at, g=1.0):
    i = int(at * SR)
    if i < 0: x, i = x[-i:], 0
    n = min(len(x), len(dst) - i)
    if n > 0: dst[i:i + n] += x[:n] * g
def sweep(f0, f1, d, k=1.0):
    t = tt(d); f = f1 + (f0 - f1) * np.exp(-t * k); return np.sin(2 * np.pi * np.cumsum(f) / SR)

# ---------------------------------------------------------------- one-shots
def thunder(d=4.2):
    crack = flt(noise(d), 900, 7000) * env(d, .002, .05) * 1.1
    for k in range(5): mixin(crack, flt(noise(.25), 500, 5000) * env(.25, .002, .04), .05 + rs.rand() * .35, .5)
    roll = flt(noise(d), 28, 190, 3) * (env(d, .06, 1.1) * (1 + .7 * np.interp(tt(d), np.linspace(0, d, 24), rs.randn(24))))
    return norm(crack * .55 + roll * 3.2)
def boom(d=2.6): return norm(sweep(88, 33, d, 7) * env(d, .004, .55) + flt(noise(d), 30, 120) * env(d, .005, .35) * 1.2 + flt(noise(d), 300, 1500) * env(d, .001, .03) * .25)
def whoosh(d=.75):
    t = tt(d); w = np.exp(-((t - d * .62) / (d * .20)) ** 2); x = noise(d); a, b = flt(x, 250, 900), flt(x, 1200, 5200)
    k = np.clip(t / d, 0, 1); return norm((a * (1 - k) + b * k * .8) * w)
def knock(n=3, gap=.30):
    d = .5 + n * gap; o = np.zeros(int(d * SR))
    for i in range(n):
        h = (np.sin(2 * np.pi * 118 * tt(.22)) + .6 * np.sin(2 * np.pi * 203 * tt(.22)) + .3 * np.sin(2 * np.pi * 421 * tt(.22))) * env(.22, .001, .035) + flt(noise(.22), 500, 2600) * env(.22, .0005, .008) * .8
        mixin(o, h, i * gap + rs.rand() * .015, .85 + rs.rand() * .3)
    return norm(o)
def bells(fs, n, d, r=.18):   # anklets, chains, bangles
    o = np.zeros(int(d * SR))
    for _ in range(n):
        f = fs[rs.randint(len(fs))] * (1 + rs.randn() * .02); L = r * 4; h = sum(np.sin(2 * np.pi * f * m * tt(L)) * a for m, a in ((1, 1), (2.76, .5), (5.4, .25))) * env(L, .0008, r)
        mixin(o, h, rs.rand() * (d - L * .5) * .8, .3 + rs.rand() * .7)
    return norm(o)
def anklet(d=.7): return bells([4200, 4900, 5600, 6300], 16, d, .05)
def chain(d=1.1): return norm(bells([1250, 1720, 2300, 3100], 26, d, .045) + flt(noise(d), 1800, 6000) * env(d, .05, .3) * .12)
def drip(n=3, gap=.42):
    o = np.zeros(int((n * gap + .5) * SR))
    for i in range(n):
        f = 900 + rs.rand() * 700; t = tt(.14); mixin(o, np.sin(2 * np.pi * (f * t + 3400 * t ** 2)) * env(.14, .002, .028), i * gap + rs.rand() * .06, .7 + rs.rand() * .3)
    return norm(o + .28 * np.pad(o, (int(.09 * SR), 0))[:len(o)])
def splash(d=1.0): return norm(flt(noise(d), 500, 5200) * env(d, .012, .16) + np.pad(drip(4, .11), (int(.1 * SR), int(d * SR)))[:int(d * SR)] * .4)
def cloth(d=.5): t = tt(d); return norm(flt(noise(d), 900, 4600) * (np.sin(np.pi * t / d) ** 2) * (1 + .6 * np.sin(2 * np.pi * 11 * t)))
def step(n=2, gap=.42):
    o = np.zeros(int((n * gap + .3) * SR))
    for i in range(n): mixin(o, sweep(120, 55, .16, 30) * env(.16, .003, .03) + flt(noise(.16), 700, 2600) * env(.16, .004, .018) * .35, i * gap, .8 + rs.rand() * .3)
    return norm(o)
def creak(d=1.6):
    t = tt(d); f = 95 + 55 * np.sin(2 * np.pi * .7 * t) + 18 * np.interp(t, np.linspace(0, d, 30), rs.randn(30)); p = np.cumsum(f) / SR; x = (np.mod(p, 1) < .06).astype(float) - .06
    return norm((flt(x, 380, 900) + .8 * flt(x, 1300, 2600)) * np.sin(np.pi * t / d) ** .6)
def growl(d=1.8):
    t = tt(d); f = 62 + 10 * np.sin(2 * np.pi * 1.1 * t) + 6 * np.interp(t, np.linspace(0, d, 60), rs.randn(60)); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (1 + .7 * np.sin(2 * np.pi * 27 * t))
    return norm((flt(x, 150, 700) + .7 * flt(x, 900, 1900) + flt(noise(d), 700, 3200) * .35) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7)
def shriek(d=1.3):
    t = tt(d); f = 720 + 900 * np.sin(np.pi * t / d) ** 1.4 + 60 * np.sin(2 * np.pi * 23 * t); p = 2 * np.pi * np.cumsum(f) / SR
    return norm((np.sin(p + 2.6 * np.sin(p * 1.51)) + flt(noise(d), 1500, 7000) * .7) * env(d, .05, .5) * np.clip((d - t) / .2, 0, 1))
def riser(d=2.4): t = tt(d); return norm((flt(noise(d), 300, 6500) * .5 + sweep(90, 620, d, -1.0 / d) * .0 + np.sin(2 * np.pi * (110 * t + 130 * t ** 2.2 / d))) * (t / d) ** 2.6)
def sting(d=2.6):
    o = boom(d) * .9
    for f in (587.3, 622.3, 880, 932.3, 1174.7): o += np.sin(2 * np.pi * f * tt(d) + 2 * np.sin(2 * np.pi * 5.6 * tt(d))) * env(d, .008, .5) * .15
    return norm(o)
def bell(d=3.5): return norm(sum(np.sin(2 * np.pi * 293.7 * m * tt(d)) * a * env(d, .002, r) for m, a, r in ((.5, .5, 1.6), (1, 1, 1.2), (1.19, .5, .9), (2.0, .5, .6), (2.74, .35, .35), (4.1, .2, .2))))
def fade(x, a=.05, b=.2): d = len(x) / SR; t = np.arange(len(x)) / SR; return x * np.clip(t / a, 0, 1) * np.clip((d - t) / b, 0, 1)
def hiss(d=1.1): return norm(flt(noise(d), 3200, 9500) * np.sin(np.pi * tt(d) / d) ** .7 * (1 + .4 * np.sin(2 * np.pi * 31 * tt(d))))  # snake
def burn(d=1.0):  # a body turning to embers
    x = flt(noise(d), 700, 6000) * .12
    for _ in range(int(d * 170)): mixin(x, flt(noise(.012), 1500, 9000) * env(.012, .0003, .0025), rs.rand() * d * .95, rs.rand() ** 2 * 1.5)
    return norm(x * np.sin(np.pi * tt(d) / d) ** .5)
def glass(d=1.0): return norm(bells([2100, 3300, 4700, 6100, 7400], 34, d, .05) + flt(noise(d), 3000, 11000) * env(d, .001, .05) * .8)
def gasp(d=.55): t = tt(d); return norm(flt(noise(d), 900, 4200) * (t / d) ** 1.4 * np.clip((d - t) / .05, 0, 1) + flt(noise(d), 1800, 2600) * (t / d) ** 2 * .6 * np.clip((d - t) / .05, 0, 1))
def ghostwind(d=1.6): return norm(fade(flt(noise(d), 300, 1200) * (.6 + .4 * np.sin(2 * np.pi * 1.3 * tt(d))) + np.sin(2 * np.pi * np.cumsum(420 + 60 * np.sin(2 * np.pi * .9 * tt(d))) / SR) * .10, .25, .5))
def musicbox(notes=(1046.5, 1318.5, 1568, 1318.5, 1174.7, 1568), gap=.13):  # wind-up toy
    o = np.zeros(int((len(notes) * gap + 1.4) * SR))
    for i, f in enumerate(notes): t = tt(1.3); mixin(o, (np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / .12) + .2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / .05)) * env(1.3, .001, .4), i * gap)
    return norm(o)
def been(notes=(440, 466, 523, 466, 440, 392), d=1.6):  # snake charmer's pipe
    t = tt(d); f = np.interp(t, np.linspace(0, d, len(notes) * 2), np.repeat(notes, 2)) * (1 + .012 * np.sin(2 * np.pi * 6.5 * t)); p = np.cumsum(f) / SR; return norm(fade(flt((2 * np.mod(p, 1) - 1) * .6 + np.sign(np.sin(2 * np.pi * p)) * .4 + .35 * (2 * np.mod(147 * t, 1) - 1), 320, 2600), .05, .15))
def train(d=2.2): t = tt(d); return norm(fade(sum(np.sin(2 * np.pi * f * (1 - .03 * (t / d) ** 3) * t + .4 * np.sin(2 * np.pi * 5 * t)) for f in (311, 370, 466)) + flt(noise(d), 800, 2600) * .25, .12, .5))
SFX = dict(thunder=thunder, boom=boom, whoosh=whoosh, knock=knock, anklet=anklet, chain=chain, drip=drip, splash=splash, cloth=cloth, step=step, creak=creak, growl=growl, shriek=shriek, riser=riser, sting=sting, bell=bell,
           hiss=hiss, burn=burn, glass=glass, gasp=gasp, ghostwind=ghostwind, musicbox=musicbox, been=been, train=train)

# ---------------------------------------------------------------- beds (loops cut to length)
def rain(d):
    x = flt(noise(d), 700, 9000) * .16 + flt(noise(d), 180, 700) * .10; n = int(d * 34); dr = np.zeros(len(x))
    for _ in range(n): mixin(dr, flt(noise(.02), 1500, 8000) * env(.02, .0005, .004), rs.rand() * d, rs.rand() * .5)
    return x + dr * .55
def rain_inside(d): return flt(rain(d), None, 900) * 1.3
def fire(d):
    x = flt(noise(d), 90, 420) * .10 * (1 + .4 * np.interp(tt(d), np.linspace(0, d, int(d * 6) + 2), rs.randn(int(d * 6) + 2)))
    for _ in range(int(d * 11)): mixin(x, flt(noise(.015), 1200, 7000) * env(.015, .0004, .003), rs.rand() * d, rs.rand() ** 3 * 1.4)
    return x
def wind(d): t = tt(d); g = np.interp(t, np.linspace(0, d, int(d / 1.3) + 3), .4 + .6 * rs.rand(int(d / 1.3) + 3)); return (flt(noise(d), 140, 520) * .5 + flt(noise(d), 600, 1100) * .16 * g) * g * .5
def water(d): return flt(noise(d), 250, 1500) * .10 * (1 + .5 * np.sin(2 * np.pi * .23 * tt(d))) + .0
def morning(d):
    x = wind(d) * .4
    for _ in range(int(d * 1.6)): f = 2600 + rs.rand() * 1500; L = .09 + rs.rand() * .08; t = tt(L); mixin(x, np.sin(2 * np.pi * (f * t + (rs.rand() - .3) * 9000 * t ** 2)) * np.sin(np.pi * t / L) ** 2, rs.rand() * d, .05)
    return x
def crickets(d): t = tt(d); return sum(np.sin(2 * np.pi * f * t) * np.clip(np.sin(2 * np.pi * r * t + k), 0, 1) ** 6 * np.clip(np.sin(2 * np.pi * q * t + k), 0, 1) for f, r, q, k in ((4300, 27, .55, 0), (4750, 31, .38, 2), (3900, 23, .71, 4))) * .035
def hum(d): t = tt(d); return flt(np.sign(np.sin(2 * np.pi * 100 * t)), 80, 900) * .035 * (1 - .6 * (np.sin(2 * np.pi * .31 * t) * np.sin(2 * np.pi * 7.3 * t) > .55)) + flt(noise(d), 4000, 8000) * .010  # dying tube light
BEDS = dict(rain=rain, rain_inside=rain_inside, fire=fire, wind=wind, water=water, morning=morning, crickets=crickets, hum=hum)

# ---------------------------------------------------------------- score
MOODS = {  # drone, thin high tone, heartbeat level, heartbeat BPM, warm pad, plucked strings
    'dread': (1.0, .45, .55, 54, 0, 0), 'suspense': (.75, .8, .35, 54, 0, 0), 'chase': (1.0, .55, 1.0, 104, 0, 0), 'tender': (0, .06, 0, 54, 1, 1),
    'sorrow': (.12, .1, 0, 54, .9, .5), 'silence': (.10, .10, 0, 54, 0, 0), 'none': (0, 0, 0, 54, 0, 0)}
def pluck(f, d=2.4):  # Karplus-Strong, reads as a distant sitar/santoor
    n = int(SR / f); b = rs.uniform(-1, 1, n); b = np.convolve(b, np.ones(5) / 5, 'same'); N = int(d * SR); o = np.empty(N); L = 0
    while L < N: m = min(n, N - L); o[L:L + m] = b[:m]; b = .4985 * (b + np.roll(b, 1)); L += n
    return o * env(d, .001, .9)
def score(total, sections):
    """sections: [(t0,t1,mood)] covering the film. Levels glide over ~1 s; the low end vanishes in tender scenes on purpose."""
    N = int(total * SR); t = np.arange(N) / SR; knots = [[], []]; lv = np.zeros((6, N)); lv[3] = 54
    step_ = int(SR / 50); K = np.arange(0, N, step_); raw = np.array([MOODS['none']] * len(K), float)
    for a, b, m in sections: raw[(K / SR >= a) & (K / SR < b)] = MOODS[m]
    w = np.hanning(51); w /= w.sum()
    for j in range(6):
        c = raw[:, j]; c = np.convolve(np.pad(c, 25, 'edge'), w, 'valid') if j != 3 else c; lv[j] = np.interp(np.arange(N), K, c)
    lfo = .75 + .25 * np.sin(2 * np.pi * .11 * t) * np.sin(2 * np.pi * .037 * t + 1)
    saw = lambda f: 2 * np.mod(f * t + rs.rand(), 1) - 1
    dr = flt(saw(36.71) + saw(36.95) + .8 * saw(73.42) + .6 * saw(73.9) + .35 * saw(110.1), None, 210, 3) * .30 * lfo + flt(rs.randn(N), 30, 95) * .55 * lfo + flt(saw(146.8) + saw(155.6) * .5, 200, 600) * .05
    hi = (np.sin(2 * np.pi * 2349.3 * t + 1.5 * np.sin(2 * np.pi * .31 * t)) + .8 * np.sin(2 * np.pi * 2361 * t) + .5 * np.sin(2 * np.pi * 1244.5 * t + np.sin(2 * np.pi * 4.7 * t))) * .012 * (.6 + .4 * np.sin(2 * np.pi * .17 * t))
    hb = np.zeros(N); x = 0.0
    thud = sweep(74, 40, .42, 16) * env(.42, .006, .09); tom = norm(sweep(150, 74, .4, 14) * env(.4, .002, .11) + flt(noise(.4), 300, 1800) * env(.4, .001, .02) * .3)
    while x < total:
        bpm = lv[3][min(N - 1, int(x * SR))]; p = 60 / bpm; mixin(hb, thud, x, .95); mixin(hb, thud, x + min(.27, p * .3), .62)
        if bpm > 80: mixin(hb, tom, x + p * .5, .30); mixin(hb, tom, x + p * .75, .22)
        x += p
    pad = np.zeros(N); chords = [(146.8, 220, 293.7, 349.2), (116.5, 233.1, 293.7, 349.2), (98, 196, 293.7, 466.2), (110, 220, 277.2, 329.6)]; L = 5.2; i = 0
    if lv[4].max() > .02:
        while i * L < total:
            d = L + 1.8; tl = tt(d); e = np.minimum(1, tl / 1.6) * np.minimum(1, (d - tl) / 1.8)
            c = sum(sum(np.sin(2 * np.pi * f * h * tl * (1 + (.0012 if h % 2 else -.0012)) + rs.rand() * 6) / h ** 1.7 for h in range(1, 6)) for f in chords[i % 4])
            mixin(pad, flt(c, 170, 2200) * e * .034, i * L); i += 1
    pk = np.zeros(N); sc = [293.7, 311.1, 349.2, 392, 440, 466.2, 523.3, 587.3]; ph = [4, 5, 4, 3, 2, 1, 0, 2, 3, 4, 2, 1, 0]; x = .4; i = 0
    if lv[5].max() > .02:
        while x < total: mixin(pk, pluck(sc[ph[i % len(ph)]]), x, .22); x += [1.3, .65, .65, 1.95, 1.3, .65, 2.6][i % 7]; i += 1
    m = dr * lv[0] + hi * lv[1] + hb * .75 * lv[2] + pad * lv[4] + pk * lv[5]
    ir = noise(2.0) * np.exp(-tt(2.0) / .5); ir = flt(ir, 200, 5000); ir /= np.sqrt((ir ** 2).sum())
    return m + fftconvolve(pk * lv[5] + pad * lv[4] * .5 + hi * lv[1], ir)[:N] * .5
ROOMS = {'dry': (0, 0), 'room': (.16, .20), 'yard': (.10, .55), 'cave': (.30, .75)}   # wet, decay seconds
def reverb(x, kind):
    wet, dec = ROOMS[kind]
    if not wet: return x
    ir = flt(rs.randn(int(dec * 2.2 * SR)), 250, 5200) * np.exp(-np.arange(int(dec * 2.2 * SR)) / SR / (dec / 2.2)); ir /= np.sqrt((ir ** 2).sum())
    y = fftconvolve(x, ir); y[:len(x)] = y[:len(x)] * wet + x; y[len(x):] *= wet; return y
