# pic.py OUT.jpg FRAME… -> finished 1080p pictures (colour, effects, titles), stacked
import sys, os; sys.argv, a = ['run.py', 'ep1/film.json', 'ep1/out', '--prep'], sys.argv[1:]
sys.path.insert(0, os.getcwd()); import run, numpy as np, cv2
Y = [np.frombuffer(run.one(int(f)), np.uint8).reshape(1080, 1920, 3) for f in a[1:]]; c = 1 if len(Y) == 1 else 2
if c == 2 and len(Y) % 2: Y.append(Y[0] * 0)
if c == 2: Y = [cv2.resize(y, (1100, 619), interpolation=cv2.INTER_AREA) for y in Y]
cv2.imwrite(a[0], np.vstack([np.hstack(Y[k:k + c]) for k in range(0, len(Y), c)]), [1, 90])
