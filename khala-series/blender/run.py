#!/usr/bin/env python3
"""run.py FILM.json OUT  -> finished film. Voices, sound, every shot in Blender, colour, subtitles, MP4. Run it again to continue where it stopped.
   run.py FILM.json OUT --only 3 7   -> only these shots      --prep -> only voices, timeline, sound, titles      --join -> only the last step"""
import sys, os, json, math, shutil, subprocess, argparse, time
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('PUPPET_NM', H + '/node_modules'); A = argparse.ArgumentParser(); A.add_argument('film'); A.add_argument('out'); A.add_argument('--only', type=int, nargs='*'); A.add_argument('--prep', action='store_true'); A.add_argument('--join', action='store_true')
A.add_argument('--size', default='1600x900'); A.add_argument('--spp', default='8'); A.add_argument('--jobs', type=int, default=2); A.add_argument('--threads', default='2')
def sh(*c, **k): subprocess.run([str(x) for x in c], check=True, **k)
def shot(i):
    S = T['shots'][i]; a, b = SH[i]; d = f'{O}/data/{i:03d}'
    if dark(i): return
    if all(os.path.exists(f'{O}/frames/f{f:05d}.exr') for f in range(a, b)): return
    t = time.time(); os.makedirs(d, exist_ok=True)
    if not os.path.exists(f'{d}/ok'): sh('node', H + '/export.cjs', f'{O}/work/timeline.json', d, i, i, stdout=subprocess.DEVNULL); open(f'{d}/ok', 'w').close()
    x = subprocess.run(['nice', '-n', '5', sys.executable, H + '/smart.py', d, O + '/frames', str(i), '--res', '1', '--spp', a_.spp, '--size', a_.size, '--threads', a_.threads, '--quick'], capture_output=True, text=True); print((x.stdout + x.stderr).strip()[-600:], f'| all {time.time() - t:.0f}s', flush=True)
    if x.returncode == 0: shutil.rmtree(d)  # the 3D data of a shot is large and can be exported again
def raw(f, i, after=None):  # one picture, graded, without titles
    from post import finish
    s = T['shots'][i]; lt = f / FPS - s['t0']; fl = 0
    for x in s.get('flash') or []:
        u = lt - (x * (s['t1'] - s['t0']) if 0 <= x <= 1 else x)
        if 0 <= u < .5: fl = max(fl, math.exp(-u * 9) * (1 if u < .05 else .8 + .2 * math.sin(u * 90)))
    return finish(f'{O}/frames/f{f:05d}.exr', f, s['set'], H=1080, titles=False, fps=FPS, flash=fl, after=after, gain=(T.get('gain') or {}).get(str(s.get('id', '')).split('_')[0], 1))  # 'gain' in the film: {scene: more or less light}
_x = {}
def one(f):
    import numpy as np, cv2; from post import ends; from fx import Fx
    if 'fx' not in _x: C = f'{os.path.dirname(F)}/cards/cards.json'; C = json.load(open(C)) if os.path.exists(C) else {}; _x['fx'] = Fx(T, {k: cv2.imread(f'{os.path.dirname(F)}/cards/{v}', -1) for k, v in C.items()})
    X = _x['fx']; i = next(k for k, (a, b) in enumerate(SH) if a <= f < b)
    def prev():
        if _x.get('pi') != i: _x['pv'], _x['pi'] = raw(SH[i][0] - 1, i - 1, lambda y: X.body(y, SH[i][0] - 1, i - 1)).astype(np.float32) / 255, i
        return _x['pv']
    y = X.apply(np.zeros((1080, 1920, 3), np.float32), f, i) if dark(i) else None
    if y is None: k = {}; raw(f, i, lambda z: k.setdefault('y', X.apply(z, f, i, prev if i else None))); y = k['y']
    return ends(y, f, 1080, True, FPS).tobytes()
def dark(i): return bool((T['shots'][i].get('fx') or {}).get('black'))
def join():
    n = SH[-1][1]; D_ = {f for i, (a, b) in enumerate(SH) if dark(i) for f in range(a, b)}; miss = [f for f in range(n) if f not in D_ and not os.path.exists(f'{O}/frames/f{f:05d}.exr')]; assert not miss, f'{len(miss)} frames missing: {miss[:10]}'
    c = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', str(FPS), '-i', '-', '-i', f'{O}/work/mix.wav', '-t', str(n / FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', f'{O}/film.mp4']
    p = subprocess.Popen(c, stdin=subprocess.PIPE)
    with Pool(4) as q:
        for x in q.imap(one, range(n), chunksize=2): p.stdin.write(x)
    p.stdin.close(); assert p.wait() == 0; print('wrote', f'{O}/film.mp4')
a_ = A.parse_args(); O = os.path.abspath(a_.out); F = os.path.abspath(a_.film); os.environ['TITLES_DIR'] = O + '/titles'; sys.path.insert(0, H); os.makedirs(O + '/frames', exist_ok=True)
if __name__ == '__main__' and not a_.join:
    if not os.path.exists(f'{O}/work/mix.wav') or a_.prep:
        for s in ('voices', 'timeline', 'sound'): sh('python3', H + '/sk/scripts/film.py', s, F, '--out', O)
    if not os.path.exists(f'{O}/titles/titles.json') or a_.prep: os.makedirs(O + '/titles', exist_ok=True); sh('node', H + '/export.cjs', f'{O}/work/timeline.json', O + '/titles', env={**os.environ, 'TITLES': '1'}, stdout=subprocess.DEVNULL)
T = json.load(open(f'{O}/work/timeline.json')); FPS = T.get('fps', 24); SH = [(round(s['t0'] * FPS), round(s['t1'] * FPS)) for s in T['shots']]
if __name__ == '__main__' and not a_.prep:
    if not a_.join:
        with ThreadPoolExecutor(a_.jobs) as q: list(q.map(shot, a_.only if a_.only is not None else range(len(SH))))
    if a_.join or a_.only is None: join()
