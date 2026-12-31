# blpv.py SHOT[@part] ...  : one real Blender picture per shot (middle, or at the given part 0..1) into ep1/blpv/NNN.jpg ; two at a time
import sys, os, json, subprocess, shutil, time
from concurrent.futures import ThreadPoolExecutor
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(K); T = 'ep1/out/work/timeline.json'; S = json.load(open(T))['shots']; W = 'ep1/blpv'; os.makedirs(W, exist_ok=True); tl = f'ep1/out/work/tl_bl{os.getpid()}.json'; shutil.copy(T, tl); env = {**os.environ, 'PUPPET_NM': K + '/node_modules'}
def go(q):
    i, _, u = q.partition('@'); i = int(i); u = float(u or .55); s = S[i]; a, b = round(s['t0'] * 24), round(s['t1'] * 24); f = min(b - 1, a + int((b - a) * u)); t = time.time(); d = f'{W}/d{i}_{f}'; os.makedirs(d, exist_ok=True)
    try:
        subprocess.run(['node', 'export.cjs', tl, d, str(i), str(i)], check=True, env=env, stdout=subprocess.DEVNULL, stderr=open(W + '/err.txt', 'a'), timeout=200)
        r = subprocess.run(['nice', '-n', '5', sys.executable, 'bl.py', d, W + '/x', '--shot', str(i), '--frames', str(f), '--res', '1', '--size', '1280x720', '--spp', '2', '--threads', '2', '--quick'], capture_output=True, text=True, timeout=300)
        p = f'{W}/x/f{f:05d}.exr'
        if not os.path.exists(p): print(i, 'FAILED', (r.stdout + r.stderr)[-500:], flush=True); return
        subprocess.run([sys.executable, 'ep1/look/show.py', f'{W}/{i:03d}.jpg', s['set'], p], check=True); print(i, s['id'], s['set'], f'{time.time() - t:.0f}s', flush=True)
    except Exception as e: print(i, 'FAILED', repr(e)[:300], flush=True)
    finally: shutil.rmtree(d, ignore_errors=True)
with ThreadPoolExecutor(2) as q: list(q.map(go, sys.argv[1:]))
os.remove(tl)
