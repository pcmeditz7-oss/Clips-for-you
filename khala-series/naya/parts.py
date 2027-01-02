#!/usr/bin/env python3
"""parts.py OUT [N] -> OUT/film.mp4 made from parts of about N shots (default 24). Run it again after some shots changed: only their parts are made again."""
import sys, os, subprocess; O_, N = os.path.abspath(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 24
H = os.path.dirname(os.path.abspath(__file__)); F_ = os.environ.get('FILM', os.path.dirname(O_) + '/film.json'); sys.argv = ['run.py', F_, O_, '--prep']; sys.path.insert(0, H); import run
from multiprocessing import Pool
V = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
def exr(f): return f'{run.O}/frames/f{f:05d}.exr'
def black(f): return any(run.dark(k) and x <= f < y for k, (x, y) in enumerate(run.SH))
if __name__ == '__main__':
    P = [(run.SH[i][0], run.SH[min(i + N, len(run.SH)) - 1][1]) for i in range(0, len(run.SH), N)]; n = P[-1][1]; d = run.O + '/parts'; os.makedirs(d, exist_ok=True)
    miss = [f for f in range(n) if not black(f) and not os.path.exists(exr(f))]
    look = max(os.path.getmtime(x) for x in (H + '/grade.json', H + '/post.py', H + '/fx.py', run.O + '/titles/titles.json')); L = []
    for k, (a, b) in enumerate(P):
        p = f'{d}/p{k:02d}_{a}_{b}.mp4'; L.append(p); m = [f for f in miss if a - 1 <= f < b]
        if m: print('part', k, 'waits for', len(m), 'frames, first', m[0], flush=True); continue
        new = max([look] + [os.path.getmtime(exr(f)) for f in range(max(a - 1, 0), b) if not black(f)])
        if os.path.exists(p) and os.path.getmtime(p) > new: continue
        w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', str(run.FPS), '-i', '-', *V, '-video_track_timescale', '15360', p + '.tmp.mp4'], stdin=subprocess.PIPE)
        with Pool(4) as q:
            for x in q.imap(run.one, range(a, b), chunksize=2): w.stdin.write(x)
        w.stdin.close(); assert w.wait() == 0; os.replace(p + '.tmp.mp4', p); print('part', k, b - a, 'frames', flush=True)
    if miss: sys.exit(f'{len(miss)} frames still missing')
    open(d + '/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in L))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', d + '/list.txt', '-i', run.O + '/work/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-t', str(n / run.FPS), '-af', 'aresample=192000,alimiter=limit=0.66:attack=3:release=60:level=false,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', run.O + '/film.mp4'], check=True); print('wrote', run.O + '/film.mp4', n)
