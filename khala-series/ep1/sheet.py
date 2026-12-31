# sheet.py OUT.jpg COLS WIDTH picture ... : pictures on one sheet
import sys, cv2, numpy as np
o, c, w, *f = sys.argv[1:]; c, w = int(c), int(w); L = []
for p in f:
    x = cv2.imread(p); x = cv2.resize(x, (w, round(w * x.shape[0] / x.shape[1])), interpolation=cv2.INTER_AREA); cv2.putText(x, p.split('/')[-1][:-4], (8, 24), 0, .7, (0, 255, 255), 2); L.append(x)
L += [L[0] * 0] * (-len(L) % c); cv2.imwrite(o, np.vstack([np.hstack(L[i:i + c]) for i in range(0, len(L), c)]), [1, 90])
