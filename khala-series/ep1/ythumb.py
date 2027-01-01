"""YouTube thumbnails 1920x1080: ythumb.py [--draft] -> ep1/yt/send/thumbnail-N.jpg. The corner at the bottom right stays free: YouTube writes the length of the film there."""
import sys, os, json, numpy as np, cv2; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_ + '/..', H_]; DR = '--draft' in sys.argv; import post; from vcards import worn
W, H = 1920, 1080; B = np.float32; yy, xx = np.mgrid[0:H, 0:W].astype(B); os.makedirs(H_ + '/yt/send', exist_ok=True)
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1)); SETS = ['kamra', 'kamra', 'kamra', 'haveli']
def pic(i, gain=1.35, sat=1.18):
    p = f'{H_}/yt/{"" if DR else "fin/"}s_{i}.exr'; y = post.finish(p, 12 + 24 * i, SETS[i], titles=False, gain=gain).astype(B) / 255
    if y.shape[0] != H: y = cv2.resize(y, (W, H), interpolation=cv2.INTER_CUBIC)
    l = y.mean(2, keepdims=True); y = np.clip(l + (y - l) * sat, 0, 1); b = cv2.GaussianBlur(y, (0, 0), 2.2); d = cv2.GaussianBlur(y, (0, 0), 26); return np.clip(y + (y - b) * (.55 if DR else .22) + (y - d) * .14, 0, 1)
spot = lambda y, x0, y0, rx, ry, k: np.clip(y * (1 + k * np.exp(-((xx - x0) / rx) ** 2 - ((yy - y0) / ry) ** 2))[..., None], 0, 1)   # a soft light on a face
def dead(y, x0, y0, rx, ry, k=.40): m = (np.exp(-np.maximum(0, ((xx - x0) / rx) ** 2 + ((yy - y0) / ry) ** 2 - .35)) * k)[..., None]; l = (y @ np.array([.16, .55, .29], B))[..., None]; return np.clip(y * (1 - m) + l * np.array([.94, 1.02, 1.0], B) * m, 0, 1)  # dead skin: the warm lamp goes out of it
def tint(y, m, c, k): l = y.mean(2, keepdims=True); t = np.clip(l * 1.25 + .02, 0, 1) * np.array(c, B) * 1.5; m = (m * k)[..., None]; return np.clip(y * (1 - m) + t * m, 0, 1)
def glow(y, x0, y0, rx, ry, c, k): g = np.exp(-((xx - x0) / rx) ** 2 - ((yy - y0) / ry) ** 2)[..., None] * k; return 1 - (1 - y) * (1 - np.clip(g * np.array(c, B), 0, 1))
def text(y, lines, x0, x1, seed=3, hair=170):  # lines [(text, letter size, middle y, colour BGR)]: every line is pressed together until it fits between x0 and x1, so the letters are tall
    o = y; w = x1 - x0
    for j, (t, z, cy, c) in enumerate(lines):
        q = worn([(t, z, H // 2, 'big')], 3000, H, hair, seed + j).astype(B) / 255; ink = ease((q[..., :3].max(2) - .22) / .3) * q[..., 3]; lum = np.clip(q[..., :3].max(2) * 1.08, 0, 1); g = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); g = cv2.dilate(g, np.ones((3, 13 if len(t) > 5 or z > 320 else 7), np.uint8)); ink = np.maximum(cv2.GaussianBlur(cv2.dilate(ink, np.ones((1, 3), np.uint8)), (0, 0), .8) * .85, g); lum = np.maximum(lum, g * .93)  # only the letters grow, the hairs stay thin
        cols = np.nonzero(ink[H // 2 - z // 3:H // 2 + z // 3].max(0) > .5)[0]; l, r = cols[0] - 4, cols[-1] + 5; k = min(1, w / (r - l)); n = int((r - l) * k); f = lambda u: cv2.resize(u[:, l:r], (n, H), interpolation=cv2.INTER_AREA)
        R = np.zeros((H, W), B); L = R.copy(); X0 = x0 + (w - n) // 2; R[:, X0:X0 + n] = f(ink); L[:, X0:X0 + n] = f(lum); dy = cy - H // 2; M = np.array([[1, 0, 0], [0, 1, dy]], B); R, L = (cv2.warpAffine(u, M, (W, H)) for u in (R, L)); print(t, round(k, 2))
        e = cv2.dilate(R, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))); s = np.maximum(np.clip(cv2.GaussianBlur(e, (0, 0), 5) * 1.25, 0, 1) * .96, np.clip(cv2.GaussianBlur(e, (0, 0), 38) * 1.5, 0, .72))[..., None]; R = R[..., None]; o = o * (1 - s) * (1 - R) + L[..., None] * np.array(c, B) * R
    return o
def badge(y, t, x0, y0):  # EPISODE 1 on a strip of dried red
    from PIL import Image, ImageDraw, ImageFont; F = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 50); wd = sum(F.getlength(c) + 7 for c in t) - 7; w, h = int(wd + 60), 84; m = np.zeros((H, W), B); r = np.random.RandomState(4); n = cv2.GaussianBlur(r.randn(H, W).astype(B), (0, 0), 9) * 60; m = ((xx > x0 + n * .18) & (xx < x0 + w + n * .22) & (yy > y0 + n * .07) & (yy < y0 + h + n * .07)).astype(B); m = cv2.GaussianBlur(m, (0, 0), 1.1)[..., None]
    y = y * (1 - m) + np.array([.07, .05, .62], B) * m; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); x = x0 + 30
    for c in t: d.text((x, y0 + h / 2 + 1), c, fill=255, font=F, anchor='lm'); x += F.getlength(c) + 7
    a = (np.asarray(im).astype(B) / 255)[..., None]; return y * (1 - a) + np.array([.93, .97, 1.], B) * a
def save(n, y): p = f'{H_}/yt/send/thumbnail-{n}.jpg'; cv2.imwrite(p, np.clip(y, 0, 1) * 255, [1, 93]); print(p, os.path.getsize(p) // 1024, 'KB')
BONE, RED, YEL = (.86, .95, 1.), (.16, .13, 1.), (.25, .84, 1.)
def one():  # half of her face is the aunt, the other half is what came home
    a, b = pic(1, 1.18), pic(2, 1.75, 1.25); X = 1374
    r = np.random.RandomState(8); k = np.cumsum(r.randn(28)); k = (k - np.linspace(k[0], k[-1], 28)); k = k / abs(k).max() * 20 + r.randn(28) * 9; e = X + np.interp(np.arange(H), np.linspace(0, H, 28), k).astype(B) + (np.arange(H) - 540) * .012; d = xx - e[:, None]
    b = tint(b, ease((cv2.GaussianBlur(np.clip(d, 0, 400), (0, 0), 9) - 120) / 280) * .8, (.10, .08, .95), .85); a = tint(a, ease((1000 - xx) / 700), (.95, .55, .25), .35); b = dead(b, 1490, 560, 150, 300); b = spot(spot(b, 1480, 560, 170, 330, .16), 1478, 502, 62, 46, .9)
    m = ease(d / 2.4 + .5)[..., None]; y = a * (1 - m) + b * m; c = np.exp(-(d / 5.5) ** 2)[..., None]; y = y * (1 - c * .95); g = np.exp(-np.abs(d - 7) / 16)[..., None] * (d > 0)[..., None]; y = 1 - (1 - y) * (1 - g * np.array([.06, .10, .95], B) * .85)
    y *= 1 - .62 * ease((900 - xx) / 620)[..., None]; y = text(y, [('YE KHALA', 290, 430, BONE), ('NAHI HAI', 350, 735, RED)], 50, 965, 5); return badge(y, 'EPISODE 1', 62, 92)
def two():  # the hand on the shoulder
    y = pic(0, 1.5); y = spot(dead(y, 930, 300, 120, 200), 930, 290, 170, 260, .75); y = glow(y, 1120, 250, 520, 420, (.05, .04, .55), .55); y *= 1 - .70 * ease((xx - 1120) / 380)[..., None]
    y = text(y, [('KHALA', 330, 430, BONE), ('AA GAYI', 300, 720, YEL)], 1150, 1875, 11); return badge(y, 'EPISODE 1', 1325, 130)
def three():  # the chain
    y = pic(3, 1.5); y = spot(dead(y, 1330, 370, 110, 200), 1330, 370, 150, 260, .55); y = glow(y, 1500, 330, 520, 460, (.04, .03, .6), .5); y *= 1 - .74 * ease((yy - 520) / 260)[..., None] * ease((1180 - xx) / 300)[..., None]
    y = text(y, [('NAAM MAT', 250, 690, BONE), ('LENA!', 300, 920, RED)], 50, 1080, 21); return badge(y, 'EPISODE 1', 62, 62)
if __name__ == '__main__':
    for n, f in ((1, one), (2, two), (3, three)):
        if not [a for a in sys.argv[1:] if a.isdigit()] or str(n) in sys.argv: save(n, f())
