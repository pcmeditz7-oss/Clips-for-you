# many.py OUT.jpg FIRST LAST [N] -> finished pictures of shots FIRST..LAST, N per shot (default 1), three in a row, with shot and frame number
import sys, os; sys.argv, a = ['run.py', 'ep1/film.json', 'ep1/out', '--prep'], sys.argv[1:]
sys.path.insert(0, os.getcwd()); import run, numpy as np, cv2
n = int(a[3]) if len(a) > 3 else 1; T = []
for i in range(int(a[1]), int(a[2]) + 1):
    p, q = run.SH[i]
    for k in range(n):
        f = int(p + (q - p) * (k + .5) / n)
        if not os.path.exists(f'{run.O}/frames/f{f:05d}.exr'): continue
        y = cv2.resize(np.frombuffer(run.one(f), np.uint8).reshape(1080, 1920, 3), (800, 450), interpolation=cv2.INTER_AREA); T.append(cv2.putText(y, f'{i}: {f}', (8, 24), 0, .7, (0, 255, 255), 2))
if not T: sys.exit('no pictures yet')
while len(T) % 3: T.append(T[0] * 0)
cv2.imwrite(a[0], np.vstack([np.hstack(T[k:k + 3]) for k in range(0, len(T), 3)]), [1, 88])
