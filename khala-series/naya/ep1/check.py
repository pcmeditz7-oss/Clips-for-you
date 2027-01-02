# every line there? how long, how loud, how high is each voice, how long is the film now
import json, wave, subprocess, numpy as np, collections
from script import SC
R = collections.defaultdict(list); T = 0; D = {}
for s in SC:
    t = 0
    for k, i in enumerate(s['items']):
        if 'who' in i:
            w = wave.open(f"voice/line/{s['id']}_{k:02d}.wav"); x = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768; d = len(x) / 48000; n = len(i['sub'].replace('...', ' ').split())
            f = []   # pitch by autocorrelation on loud pieces
            for a in range(0, len(x) - 2400, 1200):
                y = x[a:a + 2400]; r = np.sqrt((y * y).mean())
                if r > .03:
                    y = y - y.mean(); c = np.fft.irfft(abs(np.fft.rfft(y, 9600)) ** 2)[:1200]; j = 110 + int(np.argmax(c[110:700]))
                    if c[j] > .45 * c[0]: f.append(48000 / j)
            R[(i['who'], i['mode'] == 'vo')].append((d, n, 20 * np.log10(np.sqrt((x * x).mean()) + 1e-9), np.median(f) if f else np.nan)); t += d + .42
            if d / n > .95 or d / n < .16: print('odd length', s['id'], k, i['sub'], '%.2f s' % d)
        else: t += i['dur']
    D[s['id']] = round(t); T += t
print('film %.0f s = %d:%02d' % (T, T // 60, T % 60), D)
for k, v in R.items(): v = np.array(v); print('%-12s %-5s %2d lines %5.1f s  %.2f words/s  loud %.1f dB (%.1f..%.1f)  pitch %.0f Hz' % (k[0], 'vo' if k[1] else '', len(v), v[:, 0].sum(), v[:, 1].sum() / v[:, 0].sum(), v[:, 2].mean(), v[:, 2].min(), v[:, 2].max(), np.nanmedian(v[:, 3])))
