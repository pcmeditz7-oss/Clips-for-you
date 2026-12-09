"""YouTube thumbnail (1280x720) in the video's look: the map, the line, two kings, ransom letters."""
import os, sys
import numpy as np, cv2
import mapscene as ms
import scene as base
import figures as fg
from lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "thumbnail.jpg")
ms.setup()
base.P["king_big"] = base.piece_from(fg.king("smug"), 0.62, seed=40)
ms.YL[:] = [("iberia", 0, 10 ** 9), ("brazil_east", 0, 10 ** 9)]
c = ms.C(-26, 18, 0.40, sx=960, sy=470)
F = 2000
cv = np.empty((H, W, 3), np.float32)
ms.draw_map(cv, c, F)
TL = ms.TL
els = [
    dict(kind="meridian", at=0, lon=TL, dur=1, w=16),
    dict(kind="piece", at=0, name="king_big", x=430, y=470, ang=-4, flip=True),
    dict(kind="piece", at=0, name="king_big", x=1500, y=470, ang=4),
    dict(kind="fig", at=0, x=430, y=770, text="SPAIN", size=54, ang=-2),
    dict(kind="fig", at=0, x=1500, y=770, text="PORTUGAL", size=54, ang=2),
    dict(kind="fig", at=0, ll=(TL, 47), dx=0, dy=0, text="1494", size=66, ang=-3),
    dict(kind="sheet", at=0, x=960, y=950, w=1720, h=210, seed=61, ang=0.8),
    dict(kind="ransom", at=0, x=960, y=950, text="ONE  LINE.  TWO  KINGS.", size=86, seed=8, every=0),
]
for i, e in enumerate(els):
    e.setdefault("until", 10 ** 9); e["id"] = ("t", i)
    ms.draw_el(e, cv, F, c)
cv *= ms.make_paper()[..., None]
img = np.clip(cv, 0, 255).astype(np.uint8)
img = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_AREA)
cv2.imwrite(out, cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
print(out, os.path.getsize(out))
