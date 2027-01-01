# speckpic.py OUT.jpg FRAME:Y,X ... -> the marked places large: rendered neighbour before, made frame, after
import sys, os; sys.path.insert(0, '.'); import cv2, numpy as np; from exact import read, ldr
R = []
for v in sys.argv[2:]:
    f, yx = v.split(':'); f = int(f); y, x = [int(k) for k in yx.split(',')]; r = []
    for k in (f - 1, f, f + 1):
        p = f'ep1/out/frames/f{k:05d}.exr'; im = (np.clip(ldr(read(p)[0])[..., ::-1] * 1.1, 0, 1) * 255).astype(np.uint8) if os.path.exists(p) else np.zeros((720, 1280, 3), np.uint8)
        y0 = min(max(y - 110, 0), 720 - 220); x0 = min(max(x - 160, 0), 1280 - 320); c = cv2.resize(im[y0:y0 + 220, x0:x0 + 320], None, fx=1.25, fy=1.25, interpolation=cv2.INTER_CUBIC); r.append(cv2.putText(np.ascontiguousarray(c), str(k), (6, 20), 0, .6, (0, 255, 255), 1))
    R.append(np.hstack(r))
if len(R) % 2: R.append(R[0] * 0)
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(R[i:i + 2]) for i in range(0, len(R), 2)]), [1, 92])
