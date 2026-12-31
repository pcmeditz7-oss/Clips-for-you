# Reads the 3D data of a shot and says how far everything on screen is from moving evenly between two frames (pixels in a 900 line picture).
import json, numpy as np, os
class Shot:
    def __init__(s, D, N):
        s.S = json.load(open(f'{D}/s{N:02d}.json')); s.a, s.b = s.S['a'], s.S['b']; F = json.load(open(f'{D}/film.json')); s.g, s.o = F['geos'], F['objs']; s.D, s.bin, s.ix, s.base, s.c = D, {}, {}, {}, {}
    def raw(s, i, off, n):
        if i not in s.bin: s.bin[i] = np.memmap(f'{s.D}/s{i:02d}.bin', np.uint8, 'r')
        return np.frombuffer(s.bin[i][off:off + n * 4].tobytes(), np.float32)
    def pts(s, f):
        if f in s.c: return s.c[f]
        F = s.S['F'][f - s.a]; M = s.raw(s.S['i'], F['mt'], len(F['obs']) * 16).reshape(-1, 4, 4); df = {d[0]: d for d in F['df']}; V = np.linalg.inv(np.array(F['cam']).reshape(4, 4).T); fl = 450 / np.tan(np.radians(F['fov']) / 2); R = {}
        for (oid, gid, _, _), m in zip(F['obs'], M):
            o = s.o[oid]; g = s.g[gid]
            if o['kind'] != 'mesh' or g['n'] < 3: continue
            if gid not in s.ix: n = g['n']; k = 3000 if o['who'] else 150; s.ix[gid] = np.unique(np.linspace(0, n - 1, min(n, k)).astype(int)); s.base[gid] = s.raw(g['shot'], g['pos'], n * 3).reshape(-1, 3)[s.ix[gid]]
            d = df.get(oid); p = s.raw(s.S['i'], d[1], d[3] * 3).reshape(-1, 3)[s.ix[gid]] if d else s.base[gid]
            q = np.c_[p, np.ones(len(p))] @ (V @ m.T).T; z = -q[:, 2]; R[oid, gid] = np.c_[q[:, :2] * fl / np.maximum(z, .05)[:, None], z]
        s.c[f] = R; [s.c.pop(k) for k in list(s.c) if k < f - 6]; return R
    def light(s, f): return np.array([np.array(l['c']) * l['k'] for l in s.S['F'][f - s.a]['L']]).ravel()
    def dev(s, p, f, q):
        """how unevenly things move (pixels), how unevenly the light changes (share)"""
        P, X, Q = s.pts(p), s.pts(f), s.pts(q); t = (f - p) / (q - p); w = 0.
        for k in (P.keys() ^ X.keys()) | (X.keys() ^ Q.keys()):  # something came or went, in view and big enough to notice
            x = P.get(k, X.get(k, Q.get(k))); x = x[(x[:, 2] > .1) & (np.abs(x[:, 0]) < 800) & (np.abs(x[:, 1]) < 450)]
            if len(x) and np.ptp(x[:, :2], 0).max() > 8: return 99., 1.
        for k in P.keys() & X.keys() & Q.keys():
            x, a, b = X[k], P[k], Q[k]; m = (x[:, 2] > .1) & (np.abs(x[:, 0]) < 800) & (np.abs(x[:, 1]) < 450)
            if m.sum() < 4: continue
            e = np.linalg.norm(x[m, :2] - a[m, :2] * (1 - t) - b[m, :2] * t, axis=1); n = max(4, len(e) // 50); w = max(w, float(np.sort(e)[-n:].mean()))
        A, L, C = s.light(p), s.light(f), s.light(q); lw = float(np.abs(L - A * (1 - t) - C * t).sum() / max(1e-6, L.sum())) if len(A) == len(L) == len(C) else 1.
        if s.S['F'][f - s.a]['dis'] != s.S['F'][p - s.a]['dis'] and q - p > 2: return 99., lw
        return w, lw
    def slide(s, p, q):
        """how far a person moves across what is behind them (pixels)"""
        P, Q = s.pts(p), s.pts(q); st, wh = [], []
        for k in P.keys() & Q.keys():
            a, b = P[k], Q[k]; m = (b[:, 2] > .1) & (a[:, 2] > .1) & (np.abs(b[:, 0]) < 800) & (np.abs(b[:, 1]) < 450)
            if m.sum() < 8: continue
            d = (b - a)[m, :2]; (wh if s.o[k[0]]['who'] else st).append(d)
        if not st or not wh: return 0.
        c = np.median(np.concatenate(st), 0); return max(float(np.percentile(np.linalg.norm(d - c, axis=1), 80)) for d in wh)
    def steps(s, big=2.5, small=6., lim=.08):
        """which frames have to be rendered: a list of gaps (p, q); everything between p and q can be made from the two"""
        G = []; p = s.a
        def ok(p, q, m): return s.slide(p, q) < 24 and all(d[0] < m and d[1] < lim for d in (s.dev(p, f, q) for f in range(p + 1, q)))
        while p < s.b - 1:
            for n in (4, 2, 1):
                if p + n <= s.b - 1 and (n == 1 or ok(p, p + n, big if n == 4 else small)): G.append((p, p + n)); p += n; break
        return G
