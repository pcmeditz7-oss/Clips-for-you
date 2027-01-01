# sort the faces by the colour of the clothes and show the largest straight ones of everybody
import json, cv2, numpy as np, colorsys
A = sum([json.load(open(f'f{k}.json')) for k in range(4)], [])
def who(c):
    b, g, r = [x / 255 for x in c]; h, s, v = colorsys.rgb_to_hsv(r, g, b); h *= 360
    if v < .16 or s < .25: return 'black'
    return 'red' if h < 16 or h > 345 else 'yellow' if h < 62 else 'green' if h < 190 else 'blue' if h < 255 else 'purple'
for a in A: a['who'] = who(a['col'])
cap = cv2.VideoCapture('ref.mp4')
def frame(f): cap.set(1, f); return cap.read()[1]
for w in ('red', 'green', 'purple', 'yellow', 'black', 'blue'):
    L = [a for a in A if a['who'] == w]; 
    for a in L: a['s'] = a['h'] * (1 - min(1, abs(a['yaw']) / 40) * .8) * (1 - min(1, abs(a['pitch']) / 50) * .5) * (1 - .25 * min(1, a['jawOpen'] * 2))
    L.sort(key=lambda a: -a['s']); out = []
    for a in L:
        if all(abs(a['f'] - b['f']) > 20 for b in out): out.append(a)
        if len(out) == 12: break
    print(w, len(L), [(a['f'], a['h'], a['yaw'], a['pitch'], a['jawOpen']) for a in out[:8]])
    T = []
    for a in out:
        im = frame(a['f']); cx, cy = a['c']; r = a['h'] * .95; M = np.float32([[150 / r, 0, 150 - cx * 150 / r], [0, 150 / r, 150 - cy * 150 / r]]); q = cv2.warpAffine(im, M, (300, 300), flags=cv2.INTER_CUBIC); cv2.putText(q, f"{a['f']} h{a['h']:.0f} y{a['yaw']:.0f} p{a['pitch']:.0f}", (4, 16), 0, .45, (0, 255, 255), 1); T.append(q)
    while len(T) < 12: T.append(np.zeros((300, 300, 3), np.uint8))
    cv2.imwrite(f'p_{w}.jpg', np.vstack([np.hstack(T[:6]), np.hstack(T[6:])]), [1, 92])
json.dump(A, open('faces.json', 'w'))
