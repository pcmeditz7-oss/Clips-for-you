# oldnew.py OUT.jpg n... : old episode (left) next to the new pictures (right), same shot, same moment
import cv2, sys, json, subprocess, numpy as np, os
from concurrent.futures import ThreadPoolExecutor
S = json.load(open('../ep1/out/work/timeline.json'))['shots']; N = json.load(open('ep1/out/work/timeline.json'))['shots']; W = os.environ.get('PV', 'ep1/blpv'); I = {s['id']: s for s in S}
def old(i): s = I[N[i]['id']]; t = s['t0'] + .55 * (s['t1'] - s['t0']); r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', '../ep1/out/film.mp4', '-frames:v', '1', '-vf', 'scale=480:270', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout; return np.frombuffer(r, np.uint8).reshape(270, 480, 3).copy()
L = [int(x) for x in sys.argv[2:] if os.path.exists(f'{W}/{int(x):03d}.jpg')]
with ThreadPoolExecutor(3) as q: O = list(q.map(old, L))
T = []
for i, o in zip(L, O): y = cv2.resize(cv2.imread(f'{W}/{i:03d}.jpg'), (480, 270), interpolation=cv2.INTER_AREA); cv2.putText(o, f'{i} {N[i]["id"]}', (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); T.append(np.hstack([o, y]))
if len(T) % 2: T.append(T[0] * 0)
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(T[k:k + 2]) for k in range(0, len(T), 2)]), [1, 88])
