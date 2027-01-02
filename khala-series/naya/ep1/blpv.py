# blpv.py SHOT[@part] ... : one real Blender picture per shot (middle, or at the given part 0..1) into ep1/blpv/NNN.jpg
# the 3D data of up to 8 neighbouring shots is exported in one go; two pictures at a time
import sys, os, json, subprocess, shutil, time
from concurrent.futures import ThreadPoolExecutor
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(K); T = 'ep1/out/work/timeline.json'; J = json.load(open(T)); S, FPS = J['shots'], J['fps']; W = os.environ.get('PV', 'ep1/blpv'); os.makedirs(W, exist_ok=True); tl = f'ep1/out/work/tl_bl{os.getpid()}.json'; shutil.copy(T, tl); env = {**os.environ, 'PUPPET_NM': K + '/node_modules'}
def at(q): i, _, u = q.partition('@'); i = int(i); u = float(u or .55); s = S[i]; a, b = round(s['t0'] * FPS), round(s['t1'] * FPS); return i, min(b - 1, a + int((b - a) * u)), ('' if '@' not in q else '_' + q.split('@')[1])
def group(L):
    t = time.time(); d = f'{W}/d{os.getpid()}_{L[0][0]}_{L[0][1]}'; os.makedirs(d, exist_ok=True); A = []
    for i, f, n in L:
        if (S[i].get('fx') or {}).get('black'): continue
        if A and A[-1][0] == i: continue
        A.append((i, f, n))
    if not A: shutil.rmtree(d); return
    r = subprocess.run(['node', 'export.cjs', tl, d], env={**env, 'LIST': ','.join(f'{i}:{f}' for i, f, _ in A)}, capture_output=True, text=True, timeout=400); e = [x for x in r.stdout.split('\n') if x.startswith(('PAGE', 'LOG', 'ERR'))]
    if e or r.returncode: print('EXPORT', A, e[:3], r.stderr[-300:], flush=True)
    for i, f, n in A:
        if not os.path.exists(f'{d}/s{i:02d}.json'): print(i, 'FAILED export', flush=True); continue
        r = subprocess.run(['nice', '-n', '5', sys.executable, 'bl.py', d, d + '/x', '--shot', str(i), '--frames', str(f), '--res', '1', '--size', '960x540', '--spp', '2', '--threads', '2', '--quick'], capture_output=True, text=True, timeout=300); p = f'{d}/x/f{f:05d}.exr'
        if not os.path.exists(p): print(i, 'FAILED', (r.stdout + r.stderr)[-500:], flush=True); continue
        subprocess.run([sys.executable, 'ep1/look/show.py', f'{W}/{i:03d}{n}.jpg', S[i]['set'], p], check=True, env={**os.environ, 'GAIN': str((J.get('gain') or {}).get(S[i]['id'].split('_')[0], 1))}); print(i, S[i]['id'], f'{time.time() - t:.0f}s', flush=True)
    shutil.rmtree(d, ignore_errors=True)
L = [at(q) for q in sys.argv[1:]]; G = []
for x in L:
    if G and len(G[-1]) < 8 and x[0] != G[-1][-1][0]: G[-1].append(x)
    else: G.append([x])
with ThreadPoolExecutor(2) as q:
    for r in [q.submit(group, g) for g in G]:
        try: r.result()
        except Exception as e: print('FAILED', repr(e)[:300], flush=True)
os.remove(tl)
