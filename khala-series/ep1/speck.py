# speck.py [FIRST LAST] -> looks in every frame that was made between two others for torn places: more fine edges than both rendered neighbours have there. ep1/bench/speck.json = [[strength, frame, shot, y, x], ...]
import sys, os, json; sys.path.insert(0, '.'); import cv2, numpy as np; from multiprocessing import Pool; from exact import read, ldr
cv2.setNumThreads(1); T = json.load(open('ep1/out/work/timeline.json'))['shots']; D = 'ep1/out/frames'
def tv(f):
    x = (np.clip(ldr(read(f'{D}/f{f:05d}.exr')[0]), 0, 1) * 255).astype(np.uint8).astype(np.float32); e = np.abs(cv2.Laplacian(x, cv2.CV_32F)).max(2); return cv2.blur(np.minimum(e, 120), (25, 25))[::8, ::8]
def one(i):
    p = f'{D}/made{i:03d}.json'
    if not os.path.exists(p): return i, []
    M = set(json.load(open(p))); a, b = round(T[i]['t0'] * 24), round(T[i]['t1'] * 24); C = {}; out = []
    def g(f, k=True):
        if f not in C: C[f] = cv2.dilate(tv(f), np.ones((5, 5)))
        return C[f]
    for f in sorted(M):
        l = f - 1
        while l in M: l -= 1
        r = f + 1
        while r in M: r += 1
        q = [g(k) for k in (l, r) if a <= k < b and os.path.exists(f'{D}/f{k:05d}.exr')]
        if not q: continue
        d = tv(f) - np.maximum.reduce(q); y, x = np.unravel_index(d.argmax(), d.shape); out.append((round(float(d.max()), 1), f, i, int(y) * 8, int(x) * 8))
    return i, out
if __name__ == '__main__':
    A = [int(v) for v in sys.argv[1:3]] or [0, len(T) - 1]; S = []
    with Pool(int(os.environ.get('J', 2))) as P:
        for i, o in P.imap(one, range(A[0], A[1] + 1)): S += o; w = max(o, default=(0,)); print(i, w[0], sum(x[0] > 8 for x in o), 'of', len(o), flush=True)
    S.sort(reverse=True); json.dump(S, open(os.environ.get('SPECK', 'ep1/bench/speck.json'), 'w')); print(len(S), 'made frames;', [(t, sum(s[0] > t for s in S)) for t in (6, 8, 10, 12, 15, 20, 30)])
