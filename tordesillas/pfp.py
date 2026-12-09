"""Channel profile picture (800x800, safe inside the circle crop): a round cut-out of the engraved map with the ink line, on yellow."""
import os, sys
import numpy as np, cv2
import mapscene as ms
import lib
from lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "pfp.jpg")
ms.setup()
ms.YL[:] = [("iberia", 0, 10 ** 9), ("brazil_east", 0, 10 ** 9)]

# map crop: the Atlantic between Brazil and Iberia, the line down the middle
c = ms.C(-26, 8, 0.265, sx=960, sy=540)
cv = np.empty((H, W, 3), np.float32)
ms.draw_map(cv, c, 2000)
x_line = ms.S(ms.TL, 0, c)[0]
ms.draw_el(dict(kind="meridian", at=0, lon=ms.TL, dur=1, w=22, until=10 ** 9, id=("p", 0)), cv, 2000, c)
D = 1000
cx = int(x_line + 150)                     # line a little left of centre
disc = cv[540 - D // 2:540 + D // 2, cx - D // 2:cx + D // 2].copy()

# canvas 1600 -> 800
N = 1600
r = np.random.default_rng(3)
tex = cv2.GaussianBlur(r.normal(0, 1, (N, N)).astype(np.float32), (0, 0), 3)
bg = YEL[None, None] * (1 + 0.035 * tex[..., None])
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
R = 560
d = np.hypot(xx - N / 2, yy - N / 2)
# deckled paper rim + soft shadow
ang = np.arctan2(yy - N / 2, xx - N / 2)
wob = 4 * np.sin(ang * 23) + 3 * np.sin(ang * 57 + 1) + 2 * np.sin(ang * 131 + 2)
rim = (d < R + 26 + wob).astype(np.float32)
shadow = cv2.GaussianBlur(np.roll(np.roll(rim, 14, 0), 10, 1), (0, 0), 14)
bg = bg * (1 - 0.35 * shadow[..., None])
bg = bg * (1 - rim[..., None]) + BEIGE[None, None] * rim[..., None]
mapimg = cv2.resize(disc, (2 * R, 2 * R), interpolation=cv2.INTER_AREA)
inner = cv2.GaussianBlur((d < R).astype(np.float32), (0, 0), 1.2)[..., None]
full = bg.copy()
full[N // 2 - R:N // 2 + R, N // 2 - R:N // 2 + R] = mapimg
bg = bg * (1 - inner) + full * inner
# hand-drawn marker ring round the disc
lib.W, lib.H = N, N          # ink() clips to the frame size; this canvas is square
ink(bg, [ellipse_pts(N / 2, N / 2, R + 52, R + 48, start=-120, turns=1.08, rot=-8, seed=4)], 1.0, 0, weight=14, key="ring", solid=True)
lib.W, lib.H = W, H
# paper grain
bg *= (1 + 0.04 * cv2.GaussianBlur(r.normal(0, 1, (N, N)).astype(np.float32), (0, 0), 0.8))[..., None]
img = cv2.resize(np.clip(bg, 0, 255).astype(np.uint8), (800, 800), interpolation=cv2.INTER_AREA)
cv2.imwrite(out, cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
print(out)
