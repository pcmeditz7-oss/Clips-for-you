# the big titles: old printed letters, worn away, with hair hanging from them
import numpy as np, cv2, sys
from PIL import Image, ImageDraw, ImageFont
def card(big, small, out, seed=4, font='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'):
    W, H = 1920, 1080; r = np.random.RandomState(seed); im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); F = ImageFont.truetype(font, 190); sp = 10; wd = [d.textlength(c, font=F) for c in big]; x = (W - sum(wd) - sp * (len(big) - 1)) / 2; y = 360
    for c, v in zip(big, wd): d.text((x, y + r.randint(-5, 6)), c, fill=255, font=F); x += v + sp
    a = np.asarray(im).astype(np.float32) / 255; n = sum(cv2.resize(r.randn(H // k + 2, W // k + 2).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * g for k, g in ((3, .30), (9, .55), (40, .45))); e = cv2.GaussianBlur(a, (0, 0), 2.2); m = np.clip((e - .46 - .13 * n) * 9, 0, 1); m *= np.clip(1.25 - .42 * np.maximum(0, n - .55) * 2.2, .25, 1)
    ys, xs = np.nonzero((a > .5) & (np.roll(a, -3, 0) < .5)); S = np.zeros((H, W), np.uint8)
    for j in r.choice(len(ys), 150):
        L = 20 + 210 * r.rand() ** 2.2; x0, y0 = xs[j], ys[j] - 6; q = np.linspace(0, 1, 18); p = np.stack([x0 + np.sin(q * 3 + r.rand() * 6) * 7 * q, y0 + q * L], 1); cv2.polylines(S, [(p * 8).astype(int)], False, 255, 1 + (r.rand() < .25), cv2.LINE_AA, 3)
    m = np.maximum(m, S.astype(np.float32) / 255 * .72); g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g); G = ImageFont.truetype(font.replace('-Bold', '-Regular'), 44); t = '  '.join(' '.join(w) for w in small.split()); d.text(((W - d.textlength(t, font=G)) / 2, 700), t, fill=235, font=G); s = np.asarray(g).astype(np.float32) / 255
    c = np.zeros((H, W, 4), np.float32); c[..., :3] = np.array([.80, .88, .93]) * m[..., None] + np.array([.36, .55, .78]) * (s * (1 - m))[..., None]; al = np.maximum(m, s); sh = cv2.GaussianBlur(np.maximum(m, s), (0, 0), 9) * .85; c[..., 3] = np.maximum(al, sh); c[..., :3] /= np.maximum(c[..., 3:], 1e-3); c[..., :3] = np.clip(c[..., :3], 0, 1); cv2.imwrite(out, (c * 255).astype(np.uint8))
if __name__ == '__main__': card(*sys.argv[1:4])
