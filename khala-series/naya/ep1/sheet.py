# sheet.py OUT.jpg COLS nnn nnn ... : the preview pictures with their numbers
import cv2, sys, numpy as np, json, os
S = json.load(open('ep1/out/work/timeline.json'))['shots']; W = os.environ.get('PV', 'ep1/blpv'); o, c, *L = sys.argv[1:]; c = int(c); T = []; w = 1920 // c; h = w * 9 // 16
for q in L:
    p = f'{W}/{q if "_" in q else "%03d" % int(q)}.jpg'
    if not os.path.exists(p): continue
    y = cv2.resize(cv2.imread(p), (w, h), interpolation=cv2.INTER_AREA); i = int(q.split('_')[0]); t = f'{q} {S[i]["id"]}'; cv2.putText(y, t, (6, 18), 0, .5, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(y, t, (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); T.append(y)
while len(T) % c: T.append(T[0] * 0)
cv2.imwrite(o, np.vstack([np.hstack(T[k:k + c]) for k in range(0, len(T), c)]), [1, 90])
