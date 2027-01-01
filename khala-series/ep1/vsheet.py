# vsheet.py OUT shot...: only the 9:16 windows, large
import sys, numpy as np, cv2; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from vpath import *
TH = np.load(H + '/v/th.npy', mmap_mode='r'); R = []
for i in map(int, sys.argv[2:]):
    x, z, how = path(i); n = len(x); row = []
    for k, u in enumerate((.12, .5, .88)): c = x[min(n - 1, int(n * u))]; m = WIN / z / 2; a = int((c - m) * 640); row.append(cv2.resize(np.array(TH[i, k])[:, a:a + int(2 * m * 640)], (168, 300)))
    t = np.hstack(row); cv2.putText(t, str(i), (5, 18), 0, .6, (0, 255, 255), 2); R.append(np.pad(t, ((0, 6), (0, 8), (0, 0))))
C = 5
while len(R) % C: R.append(np.zeros_like(R[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(R[k:k + C]) for k in range(0, len(R), C)]), [1, 88])
