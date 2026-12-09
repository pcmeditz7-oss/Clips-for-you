"""YouTube thumbnail (1280x720) in the video's look: Europe 1914, the car at Sarajevo, the wrong turn bending into the trench line."""
import os, sys
import numpy as np, cv2
import mapscene as ms
import scene as base
import figures as fg
from lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "thumbnail.jpg")
ms.setup()
base.P["car_big"] = base.piece_from(fg.car(), 0.78, seed=40)
ms.YL[:] = [("central", 0, 10 ** 9)]
c = ms.C(18.41, 43.86, 1.9, sx=1080, sy=610)
F = 2000
cv = np.empty((H, W, 3), np.float32)
ms.draw_map(cv, c, F)
SA = ms.PL["sarajevo"]
TURN = [SA, (17.0, 45.6), (13.5, 46.6), (10.0, 47.4), (7.6, 48.6)]
els = [
    dict(kind="ink", at=0, path=ms.WFL, w=14, dur=1),
    dict(kind="ink", at=0, path=TURN, arrow=True, head=48, w=12, dur=1, dashed=True),
    dict(kind="ink", at=0, circle=SA, r=(46, 40), w=9, dur=1, seed=3),
    dict(kind="piece", at=0, name="car_big", ll=SA, dx=360, dy=-10, ang=-4),
    dict(kind="fig", at=0, ll=SA, dx=360, dy=-190, text="SARAJEVO, 1914", size=50, ang=-2),
    dict(kind="fig", at=0, ll=(0.5, 50.6), dx=170, dy=10, text="THE WESTERN FRONT", size=40, ang=2),
    dict(kind="sheet", at=0, x=960, y=950, w=1500, h=210, seed=61, ang=0.8),
    dict(kind="ransom", at=0, x=960, y=950, text="ONE  WRONG  TURN.", size=112, seed=29, every=0),
]
for i, e in enumerate(els):
    e.setdefault("until", 10 ** 9); e["id"] = ("t", i)
    ms.draw_el(e, cv, F, c)
cv *= ms.make_paper()[..., None]
img = np.clip(cv, 0, 255).astype(np.uint8)
img = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_AREA)
cv2.imwrite(out, cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
print(out, os.path.getsize(out))
