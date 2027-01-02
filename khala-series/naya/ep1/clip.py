# clip.py OUT_PREFIX SHOT [COLS] -> finished pictures (colour, effects, titles) of one rendered shot: contact sheet + small film
import sys, os; sys.argv, a = ['run.py', 'ep1/film.json', 'ep1/out', '--prep'], sys.argv[1:]
import numpy as np, cv2, subprocess, runpy
from multiprocessing import Pool
sys.path.insert(0, os.getcwd())
import run
def pic(f): y = np.frombuffer(run.one(f), np.uint8).reshape(1080, 1920, 3); return cv2.resize(y, (960, 540), interpolation=cv2.INTER_AREA)
if __name__ == '__main__':
    out, i = a[0], int(a[1]); c = int(a[2]) if len(a) > 2 else 6; p, q = run.SH[i]; F = [f for f in range(p, q) if os.path.exists(f'{run.O}/frames/f{f:05d}.exr')]
    with Pool(3) as P: Y = P.map(pic, F)
    T = [cv2.putText(cv2.resize(y, (380, 214), interpolation=cv2.INTER_AREA), str(f), (6, 18), 0, .5, (0, 255, 255), 1) for y, f in zip(Y, F)]
    while len(T) % c: T.append(np.zeros_like(T[0]))
    cv2.imwrite(out + '.jpg', np.vstack([np.hstack(T[k:k + c]) for k in range(0, len(T), c)]))
    w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '960x540', '-r', str(run.FPS), '-i', '-', '-pix_fmt', 'yuv420p', '-crf', '18', out + '.mp4'], stdin=subprocess.PIPE); [w.stdin.write(y.tobytes()) for y in Y]; w.stdin.close(); w.wait(); print(len(F), 'pictures')
