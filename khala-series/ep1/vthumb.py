# three small pictures of every shot out of the finished 16:9 film -> ep1/v/th.npy
import subprocess, numpy as np, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from vpath import SH, H
from multiprocessing import Pool
def one(i):
    a, b = SH[i]; n = b - a; F = [a + int(n * u) for u in (.12, .5, .88)]; r = []
    for f in F: r.append(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{f / 24 + .01:.3f}', '-i', H + '/out/send/khala-aa-gayi-episode-1-phone-720p.mp4', '-frames:v', '1', '-vf', 'scale=640:360', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout, np.uint8).reshape(360, 640, 3))
    return np.stack(r)
if __name__ == '__main__':
    with Pool(3) as p: np.save(H + '/v/th.npy', np.stack(p.map(one, range(len(SH)), chunksize=4)))
