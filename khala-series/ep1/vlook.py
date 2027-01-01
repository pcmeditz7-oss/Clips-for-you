# vlook.py K [n]: n evenly spread pictures of a finished part, the last ones from the end card -> ep1/v/look_K.jpg
import sys, cv2, numpy as np, os
H = os.path.dirname(os.path.abspath(__file__)) + ('/v/long' if os.environ.get('PLAN') == 'long' else '/v'); k = int(sys.argv[1]); n = int(sys.argv[2]) if len(sys.argv) > 2 else 40; c = cv2.VideoCapture(f'{H}/parts/part_{k}.mp4'); N = int(c.get(7)); W = set([2, 20] + [int((i + .5) * N / (n - 6)) for i in range(n - 6)] + [N - 52, N - 46, N - 25, N - 4]); R = []; i = 0
while c.grab():
    if i in W: y = cv2.resize(c.retrieve()[1], (216, 384), interpolation=cv2.INTER_AREA); cv2.putText(y, f'{i/24:.1f}', (4, 378), 0, .45, (0, 255, 255), 1); R.append(y)
    i += 1
C = 10
while len(R) % C: R.append(np.zeros_like(R[0]))
cv2.imwrite(f'{H}/look_{k}.jpg', np.vstack([np.hstack(R[j:j + C]) for j in range(0, len(R), C)]), [1, 88]); print(k, i, N)
