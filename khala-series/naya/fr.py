# fr.py OUT.jpg FRAME... : finished frames with colour and titles, two in a row, 960x540 each
import sys, os; out, N = sys.argv[1], [int(x) for x in sys.argv[2:]]; sys.argv = ['run.py', 'ep1/film.json', 'ep1/out', '--prep']; sys.path.insert(0, os.getcwd())
import run, numpy as np, cv2
Y = [cv2.resize(np.frombuffer(run.one(f), np.uint8).reshape(1080, 1920, 3), (1280, 720), interpolation=cv2.INTER_AREA) for f in N]
if len(Y) % 2: Y.append(Y[-1] * 0)
cv2.imwrite(out, np.vstack([np.hstack(Y[k:k + 2]) for k in range(0, len(Y), 2)]))
