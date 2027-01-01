# Where the 9:16 window stands in every frame of the 16:9 film.  W(f) -> centre 0..1.   Hand corrections: ep1/vfix.json {"shot": x | [x0,x1] | "who" | {"x":[..],"z":1.2}}
import json, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(H + '/out/work/timeline.json')); S = T['shots']; FPS = T['fps']; SH = [(round(s['t0'] * FPS), round(s['t1'] * FPS)) for s in S]; WIN = 405 / 1280
FIX = json.load(open(H + '/vfix.json')) if os.path.exists(H + '/vfix.json') else {}
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def smooth(a, s):
    if len(a) < 3: return a
    r = int(3 * s); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); return np.convolve(np.pad(a, r, mode='edge'), k, 'valid')
def heads(i):
    p = f'{H}/v/heads/{i}.json'; return json.load(open(p))['F'] if os.path.exists(p) else None
def path(i):
    a, b = SH[i]; n = b - a; z = 1.; F = heads(i); fix = FIX.get(str(i)); how = 'mid'
    if isinstance(fix, dict): z = fix.get('z', 1.); fix = fix.get('x')
    if isinstance(fix, list): u = np.linspace(0, 1, n); k = np.linspace(0, 1, len(fix)); x = np.interp(ease(u) if len(fix) == 2 else u, k, fix); x = smooth(x, 7) if len(fix) > 2 else x; how = 'pan'
    elif isinstance(fix, (int, float)): x = np.full(n, float(fix)); how = 'fix'
    else:
        x = np.full(n, .5); t = (a + np.arange(n)) / FPS; L = [l for l in T['lines'] if not l.get('vo') and l['t0'] < S[i]['t1'] and l['t1'] > S[i]['t0']]
        if F and (isinstance(fix, str) or S[i]['cam'].get('frame') != 'INSERT'):
            for j in range(n):
                q = [h for h in F[min(j, len(F) - 1)] if h[3] < 1 and -.05 < h[1] < 1.05 and -.15 < h[2] < 1.1]
                if not q: x[j] = np.nan; continue
                if isinstance(fix, str): g = [h for h in q if h[0] == fix] or q; x[j] = .75 * g[0][1] + .25 * g[0][5]; how = fix; continue
                sp = {l['who'] for l in L if l['t0'] - .25 <= t[j] <= l['t1'] + .2} or {l['who'] for l in L}; w = [h[4] ** 1.5 * (6 if h[0] in sp else 1) * (1.15 - abs(h[1] - .5)) for h in q]; c = [.75 * h[1] + .25 * h[5] for h in q]
                best = max(((sum(v for v, m in zip(w, c) if abs(m - o) < WIN * .30), -abs(o - .5), o) for o in c + [(p + r) / 2 for p in c for r in c]))[2]; inn = [(v, m) for v, m in zip(w, c) if abs(m - best) < WIN * .30]; x[j] = sum(v * m for v, m in inn) / sum(v for v, m in inn); how = 'auto'
            if np.isnan(x).all(): x[:] = .5
            elif np.isnan(x).any(): k = ~np.isnan(x); x = np.interp(np.arange(n), np.nonzero(k)[0], x[k])
            x = smooth(x, 9)
    m = WIN / z / 2; return np.clip(x, m, 1 - m), z, how
if __name__ == '__main__':
    import sys
    for i in map(int, sys.argv[1:]): x, z, how = path(i); print(i, how, z, x[0].round(3), x[len(x) // 2].round(3), x[-1].round(3))
