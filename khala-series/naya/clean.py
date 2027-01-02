# clean.py [--fix] SHOT... : takes single stray points out of finished in-between pictures (an older exact.py left them beside moving edges). A point goes only if at most one of its 8 neighbours looks like it, so hair, threads and edges stay.
import sys, os, json, numpy as np, cv2
from multiprocessing import Pool
sys.path.insert(0, '.'); import post; from mid import ldr; from smart import save
T = json.load(open('ep1/out/work/timeline.json')); fps = T['fps']; fix = '--fix' in sys.argv; P = lambda f: f'ep1/out/frames/f{f:05d}.exr'; N8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
med = lambda I: np.dstack([cv2.medianBlur(np.ascontiguousarray(I[..., n]), 3) for n in range(3)])
def alone(x, most=1):
    I = ldr(np.maximum(x, 0)).astype(np.float32); d = np.abs(I - med(I)).mean(2); y, k = np.nonzero(d > .06); ok = (y > 0) & (k > 0) & (y < d.shape[0] - 1) & (k < d.shape[1] - 1); y, k = y[ok], k[ok]; s = np.zeros(len(y), int)
    for a, b in N8: s += np.abs(I[y + a, k + b] - I[y, k]).mean(1) < .6 * d[y, k]
    m = np.zeros(d.shape, bool); m[y[s <= most], k[s <= most]] = True; return m
def one(i):
    s = T['shots'][i]; a, b = round(s['t0'] * fps), round(s['t1'] * fps); m = f'ep1/out/frames/made{i:03d}.json'
    if not os.path.exists(m): return i, 0, 0, 0
    m = set(json.load(open(m))); R, M = [], []; c = 0
    if not all(os.path.exists(P(f)) for f in range(a, b)): return i, -1, -1, 0
    X = {}; B = lambda q: cv2.boxFilter(q.astype(np.float32), -1, (25, 25), normalize=False); r = [f for f in range(a, b) if f not in m]
    def rb(f):  # how many lonely points a rendered picture has around every place: tiles and cloth have them too
        if f not in X: [X.pop(k) for k in list(X) if k < f - 12]; X[f] = cv2.dilate(B(alone(post.read(P(f))[0].astype(np.float32))), np.ones((33, 33)))
        return X[f]
    for f in sorted(m):
        x = post.read(P(f))[0].astype(np.float32); lim = np.maximum(rb(max(k for k in r if k < f)), rb(min(k for k in r if k > f))) + 1.5; q = alone(x); w = cv2.dilate((q & (B(q) > lim)).astype(np.uint8), np.ones((13, 13))) > 0; q &= w; M.append(int(q.sum()))
        if fix and q.sum() > 3:
            q = alone(x, 2) & w
            for _ in range(4):
                x = np.where(q[..., None], med(x), x); q = alone(x, 2) & w
                if not q.any(): break
            save(P(f), x, None); c += 1
    return i, 0, int(np.max(M)) if M else 0, c
if __name__ == '__main__':
    cv2.setNumThreads(1)
    with Pool(2) as q:
        for i, r, m, k in q.imap(one, [int(x) for x in sys.argv[1:] if x != '--fix']): print(i, 'most', m, 'cleaned', k, flush=True)
