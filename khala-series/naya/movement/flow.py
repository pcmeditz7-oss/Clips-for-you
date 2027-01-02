# how the picture moves: repeated frames, camera zoom/roll/shift per second, shake, how even the movement is
import cv2, numpy as np, sys, json
p, a, b, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; cv2.setNumThreads(1)
c = cv2.VideoCapture(p); fps = c.get(5); c.set(1, int(a * fps)); prev = None; R = []
for f in range(int(a * fps), int(b * fps)):
    ok, im = c.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(im, (398, 224), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    if prev is not None:
        d = float(cv2.absdiff(g, prev).mean()); r = dict(f=f, d=d); q = cv2.goodFeaturesToTrack(prev, 220, .01, 6)
        if q is not None and len(q) > 20:
            n, st, e = cv2.calcOpticalFlowPyrLK(prev, g, q, None, winSize=(21, 21)); m = st[:, 0] == 1
            if m.sum() > 15:
                M, inl = cv2.estimateAffinePartial2D(q[m], n[m], ransacReprojThreshold=.35)
                if M is not None:
                    s = np.hypot(M[0, 0], M[1, 0]); r.update(z=float(s), r=float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), x=float(M[0, 0] * 199 + M[0, 1] * 112 + M[0, 2] - 199), y=float(M[1, 0] * 199 + M[1, 1] * 112 + M[1, 2] - 112), inl=float(inl.mean()), fl=float(np.median(np.linalg.norm((n - q)[m][:, 0], axis=1))), cut=bool(d > 14 and inl.mean() < .5))
        R.append(r)
    prev = g
json.dump(dict(fps=fps, R=R), open(out, 'w'))
