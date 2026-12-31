# smart.py DATA OUT SHOT [bl.py options]  -> all frames of a shot, but Blender renders only what it must.
# plan.py reads in the 3D data where everything moves evenly; there every 4th or 2nd frame is rendered and the ones between are made from
# the motion of the picture (mid.py). If the picture then shows that something was too fast, those frames are rendered after all.
import sys, os, json, subprocess, time, numpy as np, cv2, OpenEXR
import post; from mid import Pair; from plan import Shot
here = os.path.dirname(os.path.abspath(__file__)); cv2.setNumThreads(2)
def save(p, x, z):
    c = {f'ViewLayer.Combined.{n}': x[..., i].astype(np.float16) for i, n in enumerate('RGB')}
    if z is not None: c['ViewLayer.Depth.Z'] = z.astype(np.float32)
    OpenEXR.File({'compression': OpenEXR.DWAA_COMPRESSION, 'type': OpenEXR.scanlineimage}, c).write(p + '.tmp'); os.replace(p + '.tmp', p)
def run(D, O, N, render):
    P = lambda f: f'{O}/f{f:05d}.exr'; s = Shot(D, N); G = s.steps(); n = s.b - s.a; lp = f'{O}/made{N:03d}.json'; made = set(json.load(open(lp))) if os.path.exists(lp) else set(); real = 0; launches = 0
    while G:
        L = sorted(f for f in {s.a, s.b - 1, *(x for g in G for x in g)} if f in made or not os.path.exists(P(f)))
        if L:
            render(L); real += len(L); launches += 1; made -= set(L); miss = [f for f in L if not os.path.exists(P(f))]
            if miss: sys.exit(f'shot {N}: not rendered {miss}')
        H = []
        for p, q in G:
            if all(os.path.exists(P(f)) for f in range(p, q + 1)): continue
            (A, za), (B, zb) = post.read(P(p)), post.read(P(q)); r = Pair(A, B); m = None if r.fast and q - p > 2 else [r.at((f - p) / (q - p)) for f in range(p + 1, q)]
            if m is None or max(e for _, e in m) > (.15 if q - p > 2 else .26): h = (p + q) // 2; H += [(p, h), (h, q)]
            else:
                for f, (x, _) in zip(range(p + 1, q), m): save(P(f), x, None if za is None else (za + zb) / 2); made.add(f)
            json.dump(sorted(made), open(lp, 'w'))
        G = H
    return n, real, launches, made
if __name__ == '__main__':
    D, O, N, *opt = sys.argv[1:]; os.makedirs(O, exist_ok=True); t = time.time()
    def render(L):
        r = subprocess.run([sys.executable, here + '/bl.py', D, O, '--shot', N, '--frames', ','.join(map(str, L)), *opt], capture_output=True, text=True)
        if r.returncode: print((r.stdout + r.stderr)[-1500:])
    n, real, k, made = run(D, O, int(N), render); print(f'shot {N}: {n} frames, {real} rendered, {len(made)} made between, {k} starts, {time.time() - t:.0f}s', flush=True)
