# wait.py FIRST LAST -> returns when every frame of these shots is there (or the renderer has stopped)
import json, os, sys, time, subprocess
T = json.load(open('ep1/out/work/timeline.json'))['shots']; a, b = int(sys.argv[1]), int(sys.argv[2])
N = [f for s in T[a:b + 1] if not (s.get('fx') or {}).get('black') for f in range(round(s['t0'] * 24), round(s['t1'] * 24))]; t = time.time(); gone = 0
while True:
    m = [f for f in N if not os.path.exists(f'ep1/out/frames/f{f:05d}.exr')]
    if not m: time.sleep(20); break  # the last pictures are still being made small
    gone = 0 if subprocess.run(['pgrep', '-f', 'run.py ep1/film.json'], capture_output=True).stdout.strip() else gone + 1
    if gone > 12: print('renderer has stopped'); break
    time.sleep(10)
print(f'{len(N) - len(m)} of {len(N)} frames after {(time.time() - t) / 60:.0f} min')
