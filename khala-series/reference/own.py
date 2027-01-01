# the stacked faces of the user's own video -> skin picture + moving mesh for the puppet engine
import sys, cv2, numpy as np, face_rig as F
F.KEEP = True; O = __import__('os').environ.get('REF', '../orig') + '/'; N = 1024
CFG = {  # source, AI pores from, pores, target skin (None = as it is), sharpen, flatten light, eye
 'zoya': ('zoya', 'zoya', .55, 1.0, .9, .03), 'ammi': ('ammi', 'ammi', .55, 1.0, .9, .03), 'lady': ('ladyn', 'lady', .5, 1.0, .9, .03), 'sana': ('sana', 'sana', .5, 1.0, .9, .03), 'man': ('mans', None, 0, .7, .9, .03), 'khala': ('khala', None, 0, .9, .75, .06)}
G = lambda z, s: cv2.resize(cv2.GaussianBlur(cv2.resize(z, (256, 256), interpolation=cv2.INTER_AREA), (0, 0), s / 4), (N, N), interpolation=cv2.INTER_CUBIC) if s > 12 else cv2.GaussianBlur(z, (0, 0), s)
for w in sys.argv[1:]:
    src, ai, pk, sh, fl, eye = CFG[w]; d = np.load(O + f'fu_{src}.npz'); im, V, uv, M, sz = d['img'], d['V'], d['uv'], d['M'], float(d['sz'])
    if w == 'man': b = cv2.resize(cv2.imread(O + 'en_mans_28.png'), (N, N), interpolation=cv2.INTER_CUBIC).astype(np.float32); im = im * .32 + b * .68  # 50 pixels in the video: its detail had to be filled in
    p = (uv * N).astype(np.int32); inn = cv2.erode(M, np.ones((3, 3)), iterations=30 if w != 'khala' else 34)
    # outside of the good middle part: carry the skin outwards
    def spread(z, m):
        o, k = z * m[..., None], m.copy(); acc, wt = o.copy(), k.copy()
        for s in (8, 20, 48, 110, 220): a, b = G(o, s), G(k, s); h = np.clip(1 - wt, 0, 1)[..., None]; acc += h * a / np.maximum(b, 1e-4)[..., None] * (b > 1e-3)[..., None]; wt = np.maximum(wt, (b > 1e-3).astype(np.float32))
        return acc
    im = spread(im, cv2.erode(M, np.ones((3, 3)), iterations=6)) ; im = im + sh * (im - G(im, 3.2)) + .45 * (im - G(im, 8)); im = np.clip(im, 0, 255).astype(np.float32); soft = cv2.GaussianBlur(inn, (0, 0), 7); im = im * soft[..., None] + spread(im, inn) * (1 - soft[..., None]); im = np.clip(im, 1, 255).astype(np.float32)
    # the same light on both halves, no coloured lamp left
    lab = cv2.cvtColor(im / 255, cv2.COLOR_BGR2LAB); lo = np.dstack([G(lab[..., k], 70) for k in range(3)]); sy = (lo + lo[:, ::-1]) / 2; mid = np.median(lo[inn > 0], 0); lab[..., 0] += fl * (sy[..., 0] - lo[..., 0]) + .35 * (mid[0] - sy[..., 0]); lab[..., 1:] += fl * (mid[1:] - lo[..., 1:]) * .85
    hi = lab - np.dstack([G(lab[..., k], 9) for k in range(3)])
    lab[..., 1:] -= .55 * hi[..., 1:] * (0 if w == 'khala' else 1)  # colour speckles of the small video
    im = np.clip(cv2.cvtColor(lab.astype(np.float32), cv2.COLOR_LAB2BGR) * 255, 0, 255)
    feat = np.zeros((N, N), np.float32)
    for ids in (F.EYE[0], F.EYE[1], set(sum(F.LIP_LO, []) + sum(F.LIP_UP, []) + [61, 291])): cv2.fillConvexPoly(feat, cv2.convexHull(p[sorted(ids)]), 1)
    feat = cv2.GaussianBlur(cv2.dilate(feat, np.ones((3, 3)), iterations=9), (0, 0), 8)
    if ai:
        a = cv2.resize(cv2.imread(O + f'en_{ai}_25.png'), (N, N), interpolation=cv2.INTER_CUBIC).astype(np.float32).mean(2); h = a - cv2.GaussianBlur(a, (0, 0), 3.0); h = np.clip(h, -14, 14); tr = np.zeros((N, N), np.float32); cv2.fillConvexPoly(tr, np.array([[628, 370], [690, 370], [735, 760], [680, 770]]), 1); h = h * (1 - cv2.GaussianBlur(tr, (0, 0), 9)) if w == 'lady' else h; im += (h * pk * 1.6 * (1 - feat))[..., None] * soft[..., None]
    rs = np.random.RandomState(5).randn(N, N).astype(np.float32); gr = cv2.GaussianBlur(rs, (0, 0), 1.3) * 3 - cv2.GaussianBlur(rs, (0, 0), 3.2) * 4; im += (gr * (2.2 if w != 'khala' else 3.5) * (1 - feat))[..., None]
    if w == 'man':  # his thin dark moustache
        q = p[[0, 164, 2]].mean(0); yy, xx = np.mgrid[0:N, 0:N]; u = np.abs(xx - p[0, 0]) / (abs(p[291, 0] - p[61, 0]) * .56); c = p[0, 1] - 13 + 34 * u ** 2; t = np.exp(-((yy - c) / (15 * np.clip(1.05 - u, .05, 1) ** .5)) ** 2) * (u < 1.05) * np.clip(u * 9, .35, 1); hs = cv2.GaussianBlur(rs, (0, 0), 1.1) * 3; im = im * (1 - (t * np.clip(.62 + .45 * hs, .2, .95))[..., None] * .86)
    if w == 'khala':  # thin bright threads left by the stacking: on the lips and beside the nose
        sm = cv2.medianBlur(np.clip(im, 0, 255).astype(np.uint8), 21).astype(np.float32); lp = np.zeros((N, N), np.float32); cv2.fillConvexPoly(lp, cv2.convexHull(p[sorted(set(sum(F.LIP_LO, []) + sum(F.LIP_UP, []) + [61, 291]))]), 1); lp = cv2.GaussianBlur(cv2.dilate(lp, np.ones((3, 3)), iterations=10), (0, 0), 6)[..., None]; im = im * (1 - lp) + cv2.GaussianBlur(sm, (0, 0), 2) * lp; im = np.minimum(im, sm + 26)
    # the lids: no white of the eye on the skin around the opening, a dark line of lashes on the upper edge
    for up, lo, ends in ((F.R_UP, F.R_LO, (33, 133)), (F.L_UP, F.L_LO, (263, 362))):
        pu = uv * N; line = [ends[0]] + list(up) + [ends[1]]; line = sorted(set(line), key=lambda i: pu[i, 0]); low = sorted(set([ends[0]] + list(lo) + [ends[1]]), key=lambda i: -pu[i, 0]); op = np.zeros((N, N), np.float32); cv2.fillPoly(op, [np.round(pu[line + low]).astype(np.int32)], 1)
        hole = cv2.dilate(op, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))); near = cv2.dilate(op, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71))); k = (near > 0) & (hole == 0); L = im.mean(2); lim = np.percentile(L[k], 82); src = k & (L < lim); br = cv2.dilate((k & (cv2.GaussianBlur(L, (0, 0), 2) > lim + 3)).astype(np.float32), np.ones((3, 3)), iterations=5) if w != 'khala' else 0 * hole; hole = np.maximum(hole, br * (cv2.dilate(op, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (59, 59))) > 0))
        f = np.zeros_like(im); wt = np.zeros((N, N), np.float32); m = src.astype(np.float32)
        for r in (7, 16, 34): q, c = G(im * m[..., None], r), G(m, r); h = np.clip(1 - wt, 0, 1) * (c > .02); f += (h / np.maximum(c, .02))[..., None] * q; wt = np.maximum(wt, (c > .02).astype(np.float32))
        b = cv2.GaussianBlur(hole, (0, 0), 4)[..., None] * np.clip(wt, 0, 1)[..., None]; im = im * (1 - b) + (f + gr[..., None] * 1.5) * b
        ln = np.zeros((N, N), np.float32); cv2.polylines(ln, [np.round(pu[line] * 8).astype(np.int32)], False, 1., 7 if w != 'man' else 5, cv2.LINE_AA, 3); ln = np.clip(cv2.GaussianBlur(ln, (0, 0), 1.6), 0, 1)[..., None] * (.80 if w != 'khala' else .9); im = im * (1 - ln) + np.array([14, 18, 30], np.float32) * ln
    im = np.clip(im, 0, 255).astype(np.uint8); cv2.imwrite(O + f'sk_{w}.png', im)
    WIDE = {'man': 1.0, 'khala': 1.03}.get(w, 1.06); V = V * [WIDE, 1, 1]; P = np.c_[uv * N, -V[:, 2] / sz * N]; P[:, 0] = N / 2 + (P[:, 0] - N / 2) * WIDE; ir = np.array([P[sorted(F.EYE[k])].mean(0) for k in (0, 1)]); P = np.vstack([P, np.repeat(ir[:1], 5, 0), np.repeat(ir[1:], 5, 0)])
    im = cv2.warpAffine(im, np.float32([[WIDE, 0, N / 2 * (1 - WIDE)], [0, 1, 0]]), (N, N), borderMode=cv2.BORDER_REPLICATE); cv2.imwrite(O + f'sk_{w}.png', im)
    F.build(O + f'sk_{w}.png', f'web/engine/faces/o_{w}', .12, eye, P=P)
