# The frame between two rendered frames, made from the true movement of every thing in the 3D data (not guessed from the picture).
# X = Exact(DATA, SHOT); picture, how unsure = X.mid(A, za, p, B, zb, q, f)      A, B: linear RGB; za, zb: distance of every pixel
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')  # many small products: more threads only wait for each other
import json, numpy as np, cv2
from mid import ldr
def block(e, n=32): h, w = e.shape; e = e[:h // n * n, :w // n * n].reshape(h // n, n, w // n, n).mean((1, 3)); return float(np.sort(e.ravel())[-3:].mean())
def read(p):
    import OpenEXR; P = OpenEXR.File(p, separate_channels=True).parts; c = {n.split('.', 1)[1]: v.pixels for q in P for n, v in q.channels.items()}
    return np.dstack([c['Combined.' + k] for k in 'RGB']).astype(np.float32), c['Depth.Z'].astype(np.float32) if 'Depth.Z' in c else None
class Exact:
    def __init__(s, D, N):
        s.S = json.load(open(f'{D}/s{N:02d}.json')); F = json.load(open(f'{D}/film.json')); s.a, s.g, s.o, s.D, s.bin, s.c, s.st, s.ti, s.win, s.sel = s.S['a'], F['geos'], F['objs'], D, {}, {}, {}, {}, None, None  # win = (x, y, height, width of the whole picture): only a part of the picture
    def raw(s, i, off, n):
        if i not in s.bin: s.bin[i] = np.memmap(f'{s.D}/s{i:02d}.bin', np.uint8, 'r')
        return np.frombuffer(s.bin[i][off:off + n * 4].tobytes(), np.float32)
    def head(s, f): F = s.S['F'][f - s.a]; return s.raw(s.S['i'], F['mt'], len(F['obs']) * 16).reshape(-1, 4, 4), {d[0]: d for d in F['df']}, F
    def cam(s, f): F = s.S['F'][f - s.a]; C = np.array(F['cam']).reshape(4, 4).T; return C, np.linalg.inv(C), .5 / np.tan(np.radians(F['fov']) / 2)
    def moving(s, p, f, q):
        """world positions at the three frames of every point that moves by itself"""
        H = [s.head(x) for x in (p, f, q)]; R = [[], [], [], []]; I = [{(o[0], o[1]): k for k, o in enumerate(h[2]['obs'])} for h in H]
        for key in I[0]:
            if key not in I[1] or key not in I[2]: continue
            oid, gid = key; o, g = s.o[oid], s.g[gid]; M = [h[0][i[key]] for h, i in zip(H, I)]; d = [h[1].get(oid) for h in H]
            if o['kind'] == 'line' or g['n'] < 3 or (o['kind'] == 'inst' and not all(d)): continue
            if np.allclose(M[0], M[1], atol=1e-6) and np.allclose(M[0], M[2], atol=1e-6) and (not any(d) or all(d) and d[0][1] == d[1][1] == d[2][1]): continue
            P = [s.raw(s.S['i'], x[1], x[3] * 3).reshape(-1, 3) if x else s.raw(g['shot'], g['pos'], g['n'] * 3).reshape(-1, 3) for x in d]
            if len({len(x) for x in P}) > 1: continue
            W = [np.c_[x, np.ones(len(x), np.float32)] @ m[:, :3] for x, m in zip(P, M)]
            if max(np.abs(W[0] - W[1]).max(), np.abs(W[0] - W[2]).max()) < 1e-4: continue
            hr = bool(o['who'] and (o['kind'] == 'inst' or g.get('sway') and g['n'] > 20000)); D = s.dense(g, W, f) if o['kind'] != 'inst' and not hr and 3 <= g.get('ni', 0) <= 150000 else None
            if D: W = D
            [r.append(w) for r, w in zip(R, W + [np.full((len(W[0]), 1), hr, bool)])]
        return [np.concatenate(r) if r else np.zeros((0, 3), np.float32) for r in R]
    def chain(s, p, q, h=720, w=1280):
        """how far (in points of the picture) the links of a chain go between two frames: thin, shiny and crossing each other, nothing can be guessed there"""
        H = [s.head(x) for x in (p, q)]; I = [{(o[0], o[1]): k for k, o in enumerate(a[2]['obs'])} for a in H]; top = 0.
        for key in I[0]:
            o = s.o[key[0]]
            if o['kind'] != 'inst' or o['who'] or key not in I[1] or s.g[key[1]]['n'] < 3: continue
            d = [a[1].get(key[0]) for a in H]
            if not all(d) or d[0][3] != d[1][3]: continue
            (x, y, z), (X, Y, Z) = (s.proj(np.c_[v, np.ones(len(v), np.float32)] @ a[0][i[key]][:, :3], f, h, w, True) for v, a, i, f in ((s.raw(s.S['i'], e[1], e[3] * 3).reshape(-1, 3), a, i, f) for e, a, i, f in zip(d, H, I, (p, q)))); k = (z > .05) & (Z > .05) & (x > 0) & (x < w) & (y > 0) & (y < h)
            if k.sum() > 50: top = max(top, float(np.percentile(np.hypot(X - x, Y - y)[k], 95)))
        return top
    def dense(s, g, W, f, px=3.5, h=720, w=1280):
        """more points on the large triangles, so that on the screen no two neighbours are further apart than px: also coarse cloth then moves as a whole up to its edge"""
        k = (g['shot'], g['ix'])
        if k not in s.ti: s.raw(g['shot'], 0, 1); s.ti[k] = np.frombuffer(s.bin[g['shot']][g['ix']:g['ix'] + g['ni'] // 3 * 12].tobytes(), np.uint32).reshape(-1, 3).astype(np.int64)
        I = s.ti[k]; x, y, d = s.proj(W[1], f, h, w, True); X, Y, Z = x[I], y[I], d[I]; ok = (Z.min(1) > .05) & (X.max(1) > -20) & (X.min(1) < w + 20) & (Y.max(1) > -20) & (Y.min(1) < h + 20); I, X, Y = I[ok], X[ok], Y[ok]
        if not len(I): return None
        e = np.sqrt(np.max([(X[:, a] - X[:, b]) ** 2 + (Y[:, a] - Y[:, b]) ** 2 for a, b in ((0, 1), (1, 2), (2, 0))], 0)); L = np.clip(np.ceil(e / px), 1, 40).astype(int); out = [[v] for v in W]
        for l in np.unique(L[L > 1]):
            u, v = np.meshgrid(np.arange(l + 1), np.arange(l + 1)); m = (u + v <= l) & (np.maximum(np.maximum(u, v), l - u - v) < l); b = (np.stack([u[m], v[m], l - u[m] - v[m]], 1) / l).astype(np.float32); T = I[L == l]
            for o, v in zip(out, W): o.append((b @ v[T].astype(np.float32)).reshape(-1, 3))
        return [np.concatenate(o).astype(np.float32) for o in out]
    def proj(s, W, f, h, w, all=False):
        x0, y0, h, w = (0, 0, h, w) if all or not s.win else s.win; _, V, fl = s.cam(f); q = W @ V[:3, :3].T.astype(np.float32) + V[:3, 3].astype(np.float32); z = -q[..., 2]; zz = np.maximum(z, .02); return (q[..., 0] * fl * h / zz + w / 2 - .5 - x0).astype(np.float32), (-q[..., 1] * fl * h / zz + h / 2 - .5 - y0).astype(np.float32), z.astype(np.float32)
    def field(s, z, a, W, hr, to, zo):
        """for every pixel of frame a: where it is in the frames `to` (x, y, distance)"""
        h, w = z.shape; C, _, fl = s.cam(a); x0, y0, hh, ww = s.win or (0, 0, h, w); gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); zc = np.minimum(z, 200.)
        P = np.dstack([(gx + x0 + .5 - ww / 2) * zc / (fl * hh), -(gy + y0 + .5 - hh / 2) * zc / (fl * hh), -zc]) @ C[:3, :3].T.astype(np.float32) + C[:3, 3].astype(np.float32); out = [np.dstack(s.proj(P, t, h, w)) for t, _ in to]; own = np.zeros((h, w), bool)
        hm = np.zeros((h, w), np.float32); e = out[1]; bad = np.abs(cv2.remap(zo, e[..., 0], e[..., 1], cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE) - e[..., 2]) > .015 + .012 * z  # not where a thing that stands still would be
        if len(W):
            x, y, d = s.proj(W, a, h, w); I = np.flatnonzero((d > .05) & (x > -.5) & (y > -.5) & (x < w - .5) & (y < h - .5)); H_ = hr[:, 0].astype(bool)
            for hair, t1, t2, R in ((False, .012, .008, 9), (True, .05, .02, 7)):  # solid things first, then the hair around them
                i = I[H_[I] == hair]; xi, yi = np.rint(x[i]).astype(int), np.rint(y[i]).astype(int); k = np.abs(d[i] - z[yi, xi]) < t1 + t2 * d[i]; i, xi, yi = i[k], xi[k], yi[k]
                if not len(i): continue
                m = np.full((h, w), 255, np.uint8); lab = np.zeros((h, w), np.int64); r = np.argsort(-d[i]); lab[yi[r], xi[r]] = i[r]; m[yi, xi] = 0
                dist, L = cv2.distanceTransformWithLabels(m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); t = np.zeros(L.max() + 1, np.int64); t[L[m == 0]] = lab[m == 0]; near = t[L]; dz = np.abs(d[near] - z); me = ((dist < R) & (dz < t1 + t2 * z) | (dist < 3.5 * R) & (dz < .10 + .02 * z) & bad) & ~own
                for o, (t_, Wt) in zip(out, to):
                    X, Y, Z = s.proj(Wt, t_, h, w); v = np.dstack([X[near] - x[near], Y[near] - y[near], Z[near] - d[near]]) * me[..., None]; n = cv2.GaussianBlur(me.astype(np.float32), (0, 0), 1.5); v = cv2.GaussianBlur(v, (0, 0), 1.5) / np.maximum(n, 1e-3)[..., None]
                    o[me] = (np.dstack([gx, gy, z]) + v)[me]
                own |= me
                if hair: hm = me.astype(np.float32)
        return out, hm
    def splat(s, T, V):
        """carry the values V of every pixel to its new place T (x, y, distance); the nearest wins"""
        h, w = T.shape[:2]; x, y, z = T[..., 0].ravel(), T[..., 1].ravel(), T[..., 2].ravel(); V = V.reshape(-1, V.shape[2])
        if s.sel is not None: k = s.sel[np.clip(np.rint(y), 0, h - 1).astype(np.int64), np.clip(np.rint(x), 0, w - 1).astype(np.int64)]; x, y, z, V = x[k], y[k], z[k], V[k]  # only what lands where it is needed
        x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); fx, fy = x - x0, y - y0; C = []
        for a, b, c in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            xi, yi = x0 + a, y0 + b; k = np.flatnonzero((xi >= 0) & (yi >= 0) & (xi < w) & (yi < h) & (c > .02) & (z > .02)); C.append((yi[k] * w + xi[k], k, c[k]))
        r = np.argsort(-z); zb = np.full(h * w, 1e9, np.float32); rank = np.empty(len(z), np.int64); rank[r] = np.arange(len(z))
        for j, k, c in C: q = np.argsort(rank[k], kind='stable'); b = np.full(h * w, 1e9, np.float32); b[j[q]] = z[k[q]]; zb = np.minimum(zb, b)
        W = np.zeros(h * w); O = np.zeros((h * w, V.shape[1]))
        for j, k, c in C:
            m = z[k] < zb[j] * 1.012 + .02; j, k, c = j[m], k[m], c[m]; W += np.bincount(j, c, h * w)
            for n in range(V.shape[1]): O[:, n] += np.bincount(j, c * V[k, n], h * w)
        return (O / np.maximum(W, 1e-6)[:, None]).reshape(h, w, -1).astype(np.float32), (W > .2).reshape(h, w)
    def mid(s, A, za, p, B, zb, q, f, old=None, W=None):
        h, w = za.shape; t = (f - p) / (q - p); W = W or s.moving(p, f, q); G = np.dstack(np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))); C = []
        cub = lambda I, m: cv2.remap(I, m[..., 0], m[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); lin = lambda I, m: cv2.remap(I, m[..., 0], m[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=-9)
        for I, zi, a, Wa, J, zj, b, Wb, u in ((A, za, p, W[0], B, zb, q, W[2], t), (B, zb, q, W[2], A, za, p, W[0], 1 - t)):
            (F, Q), hm = s.field(zi, a, Wa, W[3], ((f, W[1]), (b, Wb)), zj); V, ok = s.splat(F, np.dstack([F[..., :2] - G, Q[..., :2] - F[..., :2], F[..., 2], Q[..., 2], hm]))
            if not ok.all(): _, L = cv2.distanceTransformWithLabels((~ok).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); r = np.zeros(L.max() + 1, np.int64); r[L[ok]] = np.flatnonzero(ok); V = V.reshape(-1, V.shape[2])[r[L]] if ok.any() else V  # empty places take the movement of their neighbour: with zeros there, the smoothing made black dots along the edges of a moving hand
            V = np.dstack([cv2.medianBlur(np.ascontiguousarray(V[..., n]), 5) for n in range(V.shape[2])])
            m1, m2 = G - V[..., :2], G + V[..., 2:4]; zt = lin(zj, m2); see = (np.abs(zt - V[..., 5]) < np.where(V[..., 6] > .3, .06, .012) + .01 * V[..., 5]).astype(np.float32); see = cv2.erode(see, np.ones((3, 3))); see = cv2.GaussianBlur(see, (0, 0), 1.) * (zt > 0)
            k = (u * see)[..., None]; c1, c2 = cub(I, m1), cub(J, m2); C.append((c1 * (1 - k) + c2 * k, V[..., 4], ok, np.abs(ldr(c1) - ldr(c2)).mean(2) * (see > .5), V[..., 6], see))
        (x, zx, ox, ex, hx, sx), (y, zy, oy, ey, hy, sy) = C; k = np.clip(.5 + (zx - zy) / (.02 + .015 * np.minimum(zx, zy)), 0, 1); k = np.where(ox & oy, k, np.where(oy, 1., 0.)).astype(np.float32); hole = ~(ox | oy)
        o = x * (1 - k[..., None]) + y * k[..., None]; z = np.where(k > .5, zy, zx)
        low = ((np.where(ox, sx, 0) * (1 - k) + np.where(oy, sy, 0) * k) < .6).astype(np.float32); low = cv2.GaussianBlur(cv2.dilate(low, np.ones((5, 5))), (0, 0), 1.)[..., None]  # seen in only one of the two pictures: take away single stray points
        c = o.astype(np.float32)
        for _ in range(2): c = np.dstack([cv2.medianBlur(np.ascontiguousarray(c[..., n]), 5) for n in range(3)])
        o = o * (1 - low) + c * low
        if old is not None:  # flying hair: too thin for exact places, the picture's own flow makes it softer and calmer
            hh = np.clip(cv2.GaussianBlur(np.where(ox, hx, 0) * (1 - k) + np.where(oy, hy, 0) * k, (0, 0), 5) * 2.2, 0, 1); so = cv2.GaussianBlur(((hx * (1 - k) + hy * k < .2) & ((np.abs(zx - zy) > 0))).astype(np.float32), (0, 0), 1.2); s.hh = hh
            o = o * (1 - hh[..., None]) + old * hh[..., None]; hb = cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(hole.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))), np.ones((3, 3))).astype(np.float32), (0, 0), 1.)[..., None]; o = o * (1 - hb) + old * hb; hole[:] = hole & False  # only real holes, soft; a single empty point takes its neighbour
        I = ldr(np.maximum(o, 0)).astype(np.float32); near = cv2.dilate(((ox != oy) | (low[..., 0] > .05) | ~(ox | oy)).astype(np.uint8), np.ones((5, 5))) > 0
        for _ in range(2):  # stray single points next to a moving edge
            M = np.dstack([cv2.medianBlur(np.ascontiguousarray(I[..., n]), 3) for n in range(3)]); bad = near & (np.abs(I - M).mean(2) > .035)
            if not bad.any(): break
            Mo = np.dstack([cv2.medianBlur(np.ascontiguousarray(o[..., n].astype(np.float32)), 3) for n in range(3)]); o = np.where(bad[..., None], Mo, o); I = np.where(bad[..., None], M, I)
        if hole.any(): m = hole.astype(np.uint8); o = np.where(hole[..., None], cv2.GaussianBlur(o * ~hole[..., None], (0, 0), 3) / np.maximum(cv2.GaussianBlur((~hole).astype(np.float32), (0, 0), 3), 1e-3)[..., None], o); z = np.where(hole, za, z)
        return np.maximum(o, 0).astype(np.float32), z.astype(np.float32), block(ex * (1 - k) + ey * k), float(hole.mean())
    def mend(s, A, za, p, B, zb, q, f, x, e, mag, W, lo=.05, hi=.11, least=7., most=250.):
        """only where the picture's own movement is unsure (e), for example where an edge of cloth goes behind the cap, take the true movement; in small windows, that is fast"""
        H, Wd = za.shape; m = np.clip((cv2.dilate(e, np.ones((7, 7))) - lo) / (hi - lo), 0, 1); g = cv2.resize(m, (Wd // 16, H // 16), interpolation=cv2.INTER_AREA); n, L, st, _ = cv2.connectedComponentsWithStats(cv2.dilate((g > .08).astype(np.uint8), np.ones((3, 3)))); pad = int(min(mag, 60)) + 20
        B_ = [[max(a * 16 - pad, 0), max(b * 16 - pad, 0), min((a + c) * 16 + pad, Wd), min((b + d) * 16 + pad, H)] for i, (a, b, c, d, _) in enumerate(st) if i and g[L == i].sum() > least]
        k = True
        while k:  # windows that overlap a lot become one
            k = False
            for i in range(len(B_)):
                for j in range(i):
                    a, b = B_[i], B_[j]; u = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]; ar = lambda r: (r[2] - r[0]) * (r[3] - r[1])
                    if ar(u) < 1.15 * (ar(a) + ar(b)) or len(B_) > 5: B_[j] = u; del B_[i]; k = True; break
                if k: break
        if g.sum() > most: return x  # flying hair everywhere: nothing better to take
        s.nw = [len(B_), sum((a[2] - a[0]) * (a[3] - a[1]) for a in B_) / H / Wd]
        if not B_: return x
        near = cv2.dilate((m > 0).astype(np.uint8), np.ones((25, 25))) > 0; m = cv2.GaussianBlur(m, (0, 0), 1.5); o = x.copy(); cover = np.zeros((H, Wd), np.float32); P = [s.proj(v, t, H, Wd) for v, t in zip(W[:3], (p, f, q))]
        for x0, y0, x1, y1 in B_:
            c = (slice(y0, y1), slice(x0, x1)); k = np.zeros(len(W[0]), bool)
            for X, Y, Z in P: k |= (X > x0 - 12) & (X < x1 + 12) & (Y > y0 - 12) & (Y < y1 + 12) & (Z > .05)
            s.win, s.sel = (x0, y0, H, Wd), np.ascontiguousarray(near[c])
            try: y = s.mid(A[c], za[c], p, B[c], zb[c], q, f, np.ascontiguousarray(x[c]), [v[k] for v in W])[0]
            finally: s.win = s.sel = None
            r = 12; w = np.ones(y.shape[:2], np.float32)  # not up to the edge of the window
            if x0: w[:, :r] = 0
            if y0: w[:r] = 0
            if x1 < Wd: w[:, -r:] = 0
            if y1 < H: w[-r:] = 0
            w = (cv2.GaussianBlur(w, (0, 0), 3) * m[c])[..., None]; o[c] = o[c] * (1 - w) + y * w
        return o
    def there(s, A, za, p, B, zb, q, M, f, W=None, wide=False):
        """is every solid moving thing (chain, hand, face) in picture M where the 3D data says? 0 = all there; about .1 and more = something is missing. Points seen in A and B are looked up in M."""
        h, w = za.shape; W = W or s.moving(p, f, q); k = ~W[3][:, 0].astype(bool) if len(W[3]) else np.zeros(0, bool); P = [x[k] for x in W[:3]]
        if not len(P[0]): return 0., 0
        if len(P[0]) > 120000: j = np.random.default_rng(1).choice(len(P[0]), 120000, False); P = [x[j] for x in P]
        (xa, ya, da), (xf, yf, df), (xb, yb, db) = (s.proj(x, t, h, w) for x, t in zip(P, (p, f, q))); inn = lambda x, y, d: (d > .05) & (x > 2) & (y > 2) & (x < w - 3) & (y < h - 3)
        A1, B1 = inn(xa, ya, da), inn(xb, yb, db); k = np.flatnonzero((A1 | B1) & inn(xf, yf, df)); r = lambda v, m: np.clip(np.rint(v[k]), 0, m - 1).astype(int); near = lambda z, x, y, d: np.abs(z[r(y, h), r(x, w)] - d[k]) < .012 + .008 * d[k]; v = (~A1[k] | near(za, xa, ya, da)) & (~B1[k] | near(zb, xb, yb, db)); k = k[v]  # coming into the picture counts too
        if len(k) < 6: return 0., 0
        if len(k) > 30000: k = np.sort(np.random.default_rng(1).choice(k, 30000, False))
        a, m, b = (cv2.GaussianBlur(ldr(x), (0, 0), 1.2) for x in (A, M, B)); g = lambda I, x, y: cv2.remap(I, x[k][None], y[k][None], cv2.INTER_LINEAR)[0]; ca, cm, cb = g(a, xa, ya), g(m, xf, yf), g(b, xb, yb)
        oa, ob = A1[k], B1[k]; one = ~(oa & ob); ca = np.where(oa[:, None], ca, cb); cb = np.where(ob[:, None], cb, ca); e = np.maximum(np.abs(cm - (ca + cb) / 2).mean(1) - .7 * np.abs(ca - cb).mean(1) - .02 * one, 0); c = (yf[k] // 24).astype(int) * 1000 + (xf[k] // 24).astype(int); u, inv, n = np.unique(c, return_inverse=True, return_counts=True); E = np.bincount(inv, e) / n; E = E[n >= 4]
        return (float(np.sort(E)[-3:].mean()) if len(E) else 0.), len(k)
