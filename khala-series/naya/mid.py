# The frame between two rendered frames, made from how every point of the picture moves. Returns the picture and how unsure it is.
import cv2, numpy as np, post
def ldr(x): return post.srgb(post.aces(np.maximum(x, 0) * 1.05 / .6)).astype(np.float32)
def g8(y): return cv2.createCLAHE(2., (8, 8)).apply((cv2.cvtColor(y, cv2.COLOR_RGB2GRAY) * 255).astype(np.uint8))
def flow(a, b):
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); d.setVariationalRefinementIterations(5); return d.calc(a, b, None)
def warp(x, m): return cv2.remap(x, m[..., 0], m[..., 1], cv2.INTER_CUBIC if x.ndim == 3 and x.shape[2] == 3 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
class Pair:  # two rendered frames and the way from one to the other
    def __init__(o, A, B):
        o.A, o.B = A, B; h, w = A.shape[:2]; o.la, o.lb = ldr(A), ldr(B); ga, gb = g8(o.la), g8(o.lb); o.G = np.dstack(np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))); o.Fa, o.Fb = flow(ga, gb), flow(gb, ga)
        o.fb = block(np.minimum(np.linalg.norm(warp(o.Fb, o.G + o.Fa) + o.Fa, axis=2), 40)); o.mag = float(np.percentile(np.linalg.norm(o.Fa, axis=2), 99)); o.fast = o.fb > 28 and o.mag > 28
    def at(o, t):
        out = []
        for F, s, X, Y, lx, ly in ((o.Fa, t, o.A, o.B, o.la, o.lb), (o.Fb, 1 - t, o.B, o.A, o.lb, o.la)):
            u = o.G - s * F
            for _ in range(3): u = o.G - s * warp(F, u)
            f = warp(F, u); x, y = warp(X, u), warp(Y, u + f); e = cv2.GaussianBlur(np.abs(warp(lx, u) - warp(ly, u + f)).mean(2), (0, 0), 2.); out.append((x * (1 - s) + y * s, e))
        (p, ep), (q, eq) = out; k = 1 / (1 + np.exp(np.clip((ep - eq) * 160, -40, 40))); o.e = np.maximum(np.minimum(ep, eq), .7 * cv2.GaussianBlur(np.abs(ldr(np.maximum(p, 0)) - ldr(np.maximum(q, 0))).mean(2), (0, 0), 1.5)); return np.maximum(p * k[..., None] + q * (1 - k[..., None]), 0).astype(np.float32), block(np.minimum(ep, eq))
def mid(A, B, t=.5): p = Pair(A, B); m, e = p.at(t); return m, e, p
def block(e, n=32): h, w = e.shape; e = e[:h // n * n, :w // n * n].reshape(h // n, n, w // n, n).mean((1, 3)); return float(np.sort(e.ravel())[-3:].mean())
def crisp(x, A, B, t):  # a picture made from two is a little softer than they are: give back just that much, or the sharpness would beat in time
    hp = lambda s: s - cv2.GaussianBlur(s, (0, 0), .8); r = lambda v: np.sqrt(np.maximum(v, 0)); e = lambda h: float(np.sqrt(np.mean(np.minimum(np.abs(h), .1) ** 2)))
    s = r(x); h = hp(s); w = (1 - t) * e(hp(r(A))) + t * e(hp(r(B))); n = e(h); k = float(np.clip((w / max(n, 1e-6) - 1) / max(e(hp(h)) / max(n, 1e-6), .2), 0, .4)); return (np.maximum(s + k * h, 0) ** 2).astype(np.float32)
