# Effects and transitions that are put on the finished picture (after Blender, before the subtitles). Every shot may carry
# fx:{fin,sin,fout,sout: black|white|fade|whip|flash|hair; hit:[s..]; shake; aberr; flick; dim:[a,b]; sepia; fire:[a,b]; black:1; title,sub}
import numpy as np, cv2, math, os
B = np.float32
def ease(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def wob(t, s): return math.sin(t * 37.1 + s) * .5 + math.sin(t * 61.7 + s * 2.3) * .3 + math.sin(t * 23.3 + s * 5.1) * .4
_c = {}
def hairmap(w, h, seed=7):
    """when the hair reaches every point of the picture (0..1) and how it shines there"""
    k = (w, h, seed)
    if k in _c: return _c[k]
    W, H = w // 2, h // 2; A = np.full((H, W), 1.35, B); S = np.zeros((H, W), B); r = np.random.RandomState(seed)
    for l in range(46):  # locks of hair: every strand of a lock follows nearly the same way
        side = (l + r.randint(2)) % 3; u = r.rand(); p = np.array({0: (-.08, u * .8), 1: (1.08, u * .8), 2: (u, -.12)}[side]) * (W, H); c = np.array([W * r.uniform(.1, .9), H * r.uniform(.45, 1.15)]); d = c - p; L = np.linalg.norm(d) * r.uniform(1.25, 1.9); d = d / np.linalg.norm(d); n = np.array([-d[1], d[0]])
        t0 = .52 * l / 46; bend = r.uniform(-.45, .45) * L; wv = r.uniform(10, 34); ph = r.rand() * 6; q = np.linspace(0, 1, 40); base = p + d * (q * L)[:, None] + n * (bend * np.sin(q * 2.2) + wv * np.sin(q * 6 + ph) * q)[:, None]; wide = r.uniform(26, 62)
        for i in range(64):
            o = r.normal() * wide; P = base + n * (o * (.35 + .65 * np.sin(q * 2.9 + .2)) + 5 * np.sin(q * 9 + r.rand() * 6))[:, None]; th = 1.2 + 3.0 * r.rand() ** 2; br = r.rand() ** 2.5; t1 = t0 + .05 * r.rand(); e = r.uniform(.75, 1.)
            for a in range(int(39 * e)):
                m = tuple(int(v) for v in P[a] * 8), tuple(int(v) for v in P[a + 1] * 8); wd = max(1, int(th * (1 - .6 * q[a]) + .6)); x0, x1 = sorted((m[0][0] // 8, m[1][0] // 8)); y0, y1 = sorted((m[0][1] // 8, m[1][1] // 8)); x0, y0, x1, y1 = max(0, x0 - 4), max(0, y0 - 4), min(W, x1 + 5), min(H, y1 + 5)
                if x1 <= x0 or y1 <= y0: continue
                z = np.zeros((y1 - y0, x1 - x0), np.uint8); v0 = (x0 * 8, y0 * 8); cv2.line(z, (m[0][0] - v0[0], m[0][1] - v0[1]), (m[1][0] - v0[0], m[1][1] - v0[1]), 255, wd, cv2.LINE_AA, 3); g = z > 110; v = t1 + .36 * q[a]; sub = A[y0:y1, x0:x1]; new = g & (v < sub); sub[new] = v; S[y0:y1, x0:x1][g] = br * (.25 + .75 * max(0, math.sin(q[a] * 5 + ph + o * .02)) ** 3)
    A = np.minimum(A, 1.0); S = cv2.GaussianBlur(S, (0, 0), .8); _c[k] = cv2.resize(A, (w, h), interpolation=cv2.INTER_LINEAR), cv2.resize(S, (w, h), interpolation=cv2.INTER_LINEAR); return _c[k]
def hair(y, p):
    if p <= 0: return y
    h, w = y.shape[:2]; A, S = hairmap(w, h); m = np.clip((p * 1.08 - A) * 26, 0, 1)[..., None]; c = (.008 + .16 * S)[..., None] * np.array([1.15, 1.0, .92], B); return y * (1 - m) + c * m
def smear(y, a, sign=1):  # the camera is thrown to the side
    if a < .02: return y
    h, w = y.shape[:2]; n = int(w * .34 * a) // 2 * 2 + 1; q = cv2.resize(y, (w // 2, h // 2), interpolation=cv2.INTER_AREA); q = cv2.blur(q, (max(1, n // 2), 1), borderType=cv2.BORDER_REFLECT); q = cv2.warpAffine(q, np.float32([[1, 0, sign * w * .10 * a], [0, 1, 0]]), (q.shape[1], q.shape[0]), borderMode=cv2.BORDER_REFLECT); q = cv2.resize(q, (w, h)); return y * (1 - min(1, a * 2.5)) + q * min(1, a * 2.5)
def fire(y, t, a, b, seed=3):
    if not a <= t < b + .8: return y
    h, w = y.shape[:2]; r = np.random.RandomState(seed); N = 210; k = min(1, (t - a) / .08) * (1 - ease((t - b) / .8)); L = np.zeros((h // 2, w // 2, 3), B); flick = .75 + .25 * wob(t * .7, 2)
    for i in range(N):
        s = r.rand(6); u = ((t - a) * (.55 + .9 * s[0]) + s[1]) % 1; x = w / 4 + (s[2] - .5) * w * .42 * (1 + u) + math.sin(t * 5 + s[3] * 9) * 12; z = h / 2 * (.98 - u * 1.0 - .10 * s[4]); al = (1 - u) ** 1.2 * min(1, u * 9); rr = .8 + 3.2 * s[5] ** 3
        cv2.circle(L, (int(x * 8), int(z * 8)), int(rr * 8), (.10 * al, .42 * al, 1.3 * al), -1, cv2.LINE_AA, 3)
    L = L + cv2.GaussianBlur(L, (0, 0), 5) * 2.2; yy = np.linspace(0, 1, h // 2, dtype=B)[:, None]; L += (np.array([.02, .13, .42], B) * (yy ** 1.5 * .55 * flick)[..., None]); return 1 - (1 - y) * (1 - np.clip(cv2.resize(L, (w, h)) * k, 0, 1))
class Fx:
    def __init__(s, T, cards=None): s.T, s.S, s.fps, s.cards = T, T['shots'], T.get('fps', 24), cards or {}
    def move(s, y, t, sh, X, i):
        h, w = y.shape[:2]; am = X.get('shake', 0); dx = dy = ro = 0.; z = 1.
        if am: dx += wob(t * .55, i) * .0042 * am * w; dy += wob(t * .60, i + 9) * .0042 * am * w; ro += wob(t * .4, i + 4) * .28 * am; z += .013 * am
        for q in X.get('hit', []):
            u = t - q
            if 0 <= u < .8: e = math.exp(-u * 7.5); dx += wob(u + .3, 1) * .016 * w * e; dy += wob(u + .7, 5) * .020 * w * e; ro += wob(u, 3) * .9 * e; z += .055 * e
        if not (dx or dy or ro or z != 1): return y
        M = cv2.getRotationMatrix2D((w / 2, h / 2), ro, z); M[:, 2] += (dx, dy); return cv2.warpAffine(y, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    def body(s, y, f, i):  # everything inside one shot
        sh = s.S[i]; X = sh.get('fx') or {}; t = f / s.fps - sh['t0']; d = sh['t1'] - sh['t0']; h, w = y.shape[:2]
        if X.get('black'): return np.zeros_like(y)
        if X.get('dim'): a, b = X['dim']; k = ease((t - a) / (b - a)); y = y * (1 - .93 * k) * (1 + .10 * wob(t * .35, 1) * (1 - k))
        if X.get('flick'): v = wob(t * .23, i); y = y * (1 - .16 * X['flick'] * max(0, v)) * (.55 if (int(t * 12) * 7919 + i) % 23 == 0 else 1)
        if X.get('sepia'): g = (y @ np.array([.12, .55, .33], B))[..., None]; k = X['sepia']; y = y * (1 - k) + np.clip(g * np.array([.62, .84, 1.08], B) + .02, 0, 1) * k
        if X.get('fire'): y = fire(y, t, *X['fire'])
        y = s.move(y, t, sh, X, i); ab = X.get('aberr', 0) * (1 + sum(3 * math.exp(-(t - q) * 6) for q in X.get('hit', []) if t >= q))
        if ab: e = .0022 * ab; M = lambda z: cv2.getRotationMatrix2D((w / 2, h / 2), 0, z); y = np.dstack([cv2.warpAffine(y[..., 0], M(1 + e), (w, h), borderMode=cv2.BORDER_REFLECT), y[..., 1], cv2.warpAffine(y[..., 2], M(1 + 2 * e), (w, h), borderMode=cv2.BORDER_REFLECT)])
        return y
    def apply(s, y, f, i, prev=None):
        """y: finished picture (BGR 0..1) without titles; prev(): the finished last picture of the shot before"""
        sh = s.S[i]; X = sh.get('fx') or {}; N = (s.S[i + 1].get('fx') or {}) if i + 1 < len(s.S) else {}; t = f / s.fps - sh['t0']; r = sh['t1'] - 1 / s.fps - f / s.fps; y = s.body(y, f, i); k = X.get('fin'); a = X.get('sin')
        if k == 'black': y = y * ease((t + 1 / s.fps) / (a or .5))
        elif k == 'white': q = 1 - ease(t / (a or .8)); y = y + (np.array([.80, .93, 1.0], B) - y) * q
        elif k == 'flash' and t < .16: y = np.clip(y + (.85, .42, .20, .08)[min(3, int(t * s.fps))] * np.array([1., .95, .9], B), 0, 1)
        elif k == 'fade' and prev is not None and t < (a or .42): q = ease((t + 1 / s.fps) / (a or .42)); y = prev() * (1 - q) + y * q
        elif k == 'whip': y = smear(y, max(0, 1 - t / .20) ** 1.5, 1)
        elif k == 'hair': y = hair(y, 1 - ease(t / (a or .42)))
        k = X.get('fout'); a = X.get('sout')
        if k == 'black': y = y * ease(r / (a or .5))
        elif k == 'hair': y = hair(y, 1 - max(0, r) / (a or .42))
        if N.get('fin') == 'whip' or k == 'whip': y = smear(y, max(0, 1 - r / .16) ** 1.5, 1)
        if N.get('fin') == 'hair': y = hair(y, 1 - r / .34)
        if X.get('title') and s.cards.get(X['title']) is not None: c = s.cards[X['title']]; q = ease((t - .35) / .5) * (1 if X.get('fout') != 'black' else ease(r / .7)); z = 1 + .035 * t / (sh['t1'] - sh['t0']); y = s.card(y, c, q, z, t)
        return np.clip(y, 0, 1)
    def card(s, y, c, q, z, t):
        h, w = y.shape[:2]; k = ('card', id(c), w)
        if k not in _c: _c[k] = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA).astype(B) / 255
        c = cv2.warpAffine(_c[k], cv2.getRotationMatrix2D((w / 2, h / 2), 0, z), (w, h)); al = c[..., 3:] * q * (.82 + .18 * (wob(t * .5, 3) > -.55)); return y * (1 - .45 * q) * (1 - al) + c[..., :3] * al
