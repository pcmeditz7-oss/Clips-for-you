# photo.py : three graded pictures -> old brown family photographs (ep1/photos)
import cv2, numpy as np
for i, n in enumerate(('six', 'seven', 'five')):
    y = cv2.imread(f't1/ph/p/z{i:02d}.jpg').astype(np.float32) / 255; h, w = y.shape[:2]; r = np.random.RandomState(4); g = y @ np.float32([.16, .55, .29]); g = np.clip((g - .03) * 1.12, 0, 1) ** .88; g = cv2.GaussianBlur(g, (0, 0), .7)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot((xx - w / 2) / w, (yy - h / 2) / h); g = g * (1 - .55 * np.clip((d - .32) / .4, 0, 1)) * (1 + .10 * cv2.resize(r.rand(5, 8).astype(np.float32) - .5, (w, h), interpolation=cv2.INTER_CUBIC)) + .030 * r.randn(h, w); o = .07 + g[..., None] * np.float32([.56, .76, .93]) * .92
    L = np.zeros((h, w), np.float32)
    for _ in range(26): a = r.rand(2) * (w, h); b = a + r.randn(2) * (70, 24); cv2.line(L, tuple(map(int, a * 4)), tuple(map(int, b * 4)), float(.15 + .4 * r.rand()), 1, cv2.LINE_AA, 2)
    o = o + L[..., None] * .5; cv2.imwrite(f'ep1/photos/{n}.jpg.new.jpg', np.clip(o * 255, 0, 255).astype(np.uint8), [1, 92])
