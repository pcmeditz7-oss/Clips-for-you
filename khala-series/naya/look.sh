#!/bin/bash
# look.sh OUT.jpg SHOT... : six pictures of every finished shot, with colour and titles
cd "$(dirname "$0")"; ../venv/bin/python - "$@" <<'P'
import sys, os; out, N = sys.argv[1], [int(x) for x in sys.argv[2:]]; sys.argv = ['run.py', 'ep1/film.json', 'ep1/out', '--prep']; sys.path.insert(0, os.getcwd())
import run, numpy as np, cv2; from multiprocessing import Pool; cv2.setNumThreads(1)
def pic(f): y = np.frombuffer(run.one(f), np.uint8).reshape(1080, 1920, 3); return cv2.resize(y, (480, 270), interpolation=cv2.INTER_AREA)
F = [(i, a + int((b - 1 - a) * u)) for i in N for a, b in [run.SH[i]] for u in (.02, .2, .4, .6, .8, .98)]; ok = [os.path.exists(f'{run.O}/frames/f{f:05d}.exr') for _, f in F]
with Pool(2) as P: Y = P.map(pic, [f for (_, f), o in zip(F, ok) if o])
Y = iter(Y); T = [cv2.putText(next(Y) if o else np.zeros((270, 480, 3), np.uint8), f'{i} {f}', (6, 20), 0, .55, (0, 255, 255), 1) for (i, f), o in zip(F, ok)]
cv2.imwrite(out, np.vstack([np.hstack(T[k:k + 6]) for k in range(0, len(T), 6)]))
P
