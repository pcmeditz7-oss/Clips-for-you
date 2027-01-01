# worn old letters with hair hanging from them, for upright pictures: title, part labels, end cards -> ep1/v/card/*.png
import numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__)); D = H_ + '/v/card'; SB = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'; SR = SB.replace('-Bold', '-Regular')
def worn(lines, W, H, hair=150, seed=4):  # lines: [(text, size, middle y, 'big'|'small', colour BGR)]
    r = np.random.RandomState(seed); im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); g = Image.new('L', (W, H), 0); e = ImageDraw.Draw(g); col = None
    for t, z, y, k, *c in lines:
        F = ImageFont.truetype(SB if k == 'big' else SR, z); sp = z * (.05 if k == 'big' else .16); wd = [d.textlength(q, font=F) for q in t]; x = (W - sum(wd) - sp * (len(t) - 1)) / 2
        for q, v in zip(t, wd): (d if k == 'big' else e).text((x, y + (r.randint(-4, 5) if k == 'big' else 0)), q, fill=255, font=F, anchor='lm'); x += v + sp
    a = np.asarray(im).astype(np.float32) / 255; n = sum(cv2.resize(r.randn(H // k + 2, W // k + 2).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * q for k, q in ((3, .30), (9, .55), (40, .45))); b = cv2.GaussianBlur(a, (0, 0), 2.); m = np.clip((b - .46 - .12 * n) * 9, 0, 1) * np.clip(1.25 - .42 * np.maximum(0, n - .55) * 2.2, .3, 1)
    ys, xs = np.nonzero((a > .5) & (np.roll(a, -3, 0) < .5)); S = np.zeros((H, W), np.uint8)
    for j in r.choice(len(ys), hair) if len(ys) else []:
        L = 16 + 170 * r.rand() ** 2.4; q = np.linspace(0, 1, 18); p = np.stack([xs[j] + np.sin(q * 3 + r.rand() * 6) * 7 * q, ys[j] - 6 + q * L], 1); cv2.polylines(S, [(p * 8).astype(int)], False, 255, 1 + (r.rand() < .25), cv2.LINE_AA, 3)
    m = np.maximum(m, S.astype(np.float32) / 255 * .72); s = np.asarray(g).astype(np.float32) / 255; c = np.array([.80, .90, .96]) * m[..., None] + np.array([.60, .84, 1.0]) * s[..., None] * (1 - .5 * m[..., None]); al = np.maximum(m, s); sh = np.clip(cv2.GaussianBlur(al, (0, 0), 12) * 1.5 + cv2.GaussianBlur(s, (0, 0), 7) * 1.6, 0, .9); A = np.maximum(al, sh)
    return (np.clip(np.dstack([c / np.maximum(A, 1e-3)[..., None], A]), 0, 1) * 255).astype(np.uint8)
N = 10; HOOK = {2: 'Darwaze par kaun hai?', 3: 'Darwaza kaun kholega?', 4: 'Tasveer mein saatvaan kaun?', 5: 'Kya Phuppi ne sab dekha tha?', 6: 'Raat ko Zara kahan gayi?', 7: 'Abbu ko kya ho gaya hai?', 8: 'Ab bhaagna kahan hai?', 9: 'Neeche andhere mein kaun hai?', 10: 'Subah kisi ko kuch yaad nahi'}
LONG = {2: HOOK[2], 3: HOOK[4], 4: HOOK[7], 5: HOOK[9]}
if __name__ == '__main__':
    os.makedirs(D, exist_ok=True); w = lambda n, x: cv2.imwrite(f'{D}/{n}.png', x)
    w('title', worn([('KHALA', 240, 1140, 'big'), ('AA GAYI', 200, 1346, 'big'), ('EPISODE 1', 46, 1540, 'small'), ('MERA NAAM KYA HAI', 46, 1604, 'small')], 1080, 1920, 190)); w('jaari', worn([('JAARI HAI', 172, 880, 'big'), ('EPISODE 2', 50, 1090, 'small'), ('RUKHSANA', 50, 1160, 'small')], 1080, 1920, 150))
    for k in range(1, N + 1):
        w(f'label{k}', worn([('KHALA AA GAYI', 104, 90, 'big'), (f'EPISODE 1   PART {k}/{N}', 52, 208, 'small', 1)], 1080, 330, 60, 4 + k))
        if k > 1: w(f'next{k}', worn([('PART ' + str(k), 224, 850, 'big'), ('AGLA HISSA', 44, 660, 'small'), (HOOK[k], 56, 1110, 'small')], 1080, 1920, 150, 9 + k))
    D += '/../long/card'; os.makedirs(D, exist_ok=True)  # the long parts: no number of parts on them, and their own questions
    for k in range(1, 6): w(f'label{k}', worn([('KHALA AA GAYI', 104, 90, 'big'), (f'EPISODE 1   PART {k}', 52, 208, 'small', 1)], 1080, 330, 60, 4 + k))
    for k, h in LONG.items(): w(f'next{k}', worn([('PART ' + str(k), 224, 850, 'big'), ('AGLA HISSA', 44, 660, 'small'), (h, 56, 1110, 'small')], 1080, 1920, 150, 9 + k))
