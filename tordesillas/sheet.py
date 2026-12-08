import sys, numpy as np, cv2, mapscene as ms
ms.setup()
fr = [int(x) for x in sys.argv[1].split(",")]
tiles = []
for f in fr:
    im = cv2.cvtColor(ms.frame(f), cv2.COLOR_RGB2BGR)
    im = cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA)
    cv2.putText(im, str(f), (8, 352), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    tiles.append(im)
while len(tiles) % 3: tiles.append(np.full_like(tiles[0], 255))
rows = [np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)]
cv2.imwrite(sys.argv[2], np.vstack(rows))
