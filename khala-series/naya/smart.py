# smart.py DATA OUT SHOT [bl.py options]  -> all frames of a shot, but Blender renders only what it must.
# plan.py reads in the 3D data where everything moves evenly; there every 4th or 2nd frame is rendered and the ones between are made from
# the motion of the picture (mid.py). If the picture then shows that something was too fast, those frames are rendered after all.
import sys, os, json, subprocess, time; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np, cv2, OpenEXR
import post; from mid import Pair, crisp; from plan import Shot; from exact import Exact, read
here = os.path.dirname(os.path.abspath(__file__)); cv2.setNumThreads(2)
def save(p, x, z):
    c = {f'ViewLayer.Combined.{n}': x[..., i].astype(np.float16) for i, n in enumerate('RGB')}
    if z is not None: c['ViewLayer.Depth.Z'] = z.astype(np.float32)
    OpenEXR.File({'compression': OpenEXR.DWAA_COMPRESSION, 'type': OpenEXR.scanlineimage}, c).write(p + '.tmp'); os.replace(p + '.tmp', p)
def run(D, O, N, render):
    P = lambda f: f'{O}/f{f:05d}.exr'; s = Shot(D, N); G = s.steps(); X = Exact(D, N); why = [0, 0]; n = s.b - s.a; lp = f'{O}/made{N:03d}.json'; made = set(json.load(open(lp))) if os.path.exists(lp) else set(); real = 0; launches = 0
    while G:
        L = sorted(f for f in {s.a, s.b - 1, *(x for g in G for x in g)} if f in made or not os.path.exists(P(f)))
        if L:
            render(L); real += len(L); launches += 1; made -= set(L); miss = [f for f in L if not os.path.exists(P(f))]
            if miss: sys.exit(f'shot {N}: not rendered {miss}')
        H = []
        for p, q in G:
            if all(os.path.exists(P(f)) for f in range(p, q + 1)): continue
            (A, za), (B, zb) = read(P(p)), read(P(q)); r = Pair(A, B); top = .15 if q - p > 2 else .22; m = []
            if X.chain(p, q) > 9: H += [(p, (p + q) // 2), ((p + q) // 2, q)]; continue
            for f in range(p + 1, q):
                if za is None or zb is None: m = None; break
                W = X.moving(p, f, q); x, e = r.at((f - p) / (q - p)); t = X.there(A, za, p, B, zb, q, x, f, W)[0]  # first from the picture's own movement
                if r.fast and e > .09 or e > top or t > .085:  # then from the true movement in the 3D data; with much flying hair only over a gap of one frame
                    y, _, e2, _ = X.mid(A, za, p, B, zb, q, f, x); t2 = X.there(A, za, p, B, zb, q, y, f, W)[0]; why[0] += 1
                    if float(X.hh.mean()) > (.12 if q - p > 2 else .6) or e2 > top or t2 > .085 or t2 > t + .02: m = None; break
                    x = y; why[1] += 1
                else:
                    y = None
                    if r.fast and t > .045: y, _, e2, _ = X.mid(A, za, p, B, zb, q, f, x); y = y if e2 < top and X.there(A, za, p, B, zb, q, y, f, W)[0] < .7 * t else None; why[0] += 1; why[1] += y is not None
                    x = X.mend(A, za, p, B, zb, q, f, x, r.e, r.mag, W) if y is None else y  # edges that go behind something
                m.append(crisp(x, A, B, (f - p) / (q - p)))
            if m is None: h = (p + q) // 2; H += [(p, h), (h, q)]
            else:
                for f, x in zip(range(p + 1, q), m): save(P(f), x, None); made.add(f)
            json.dump(sorted(made), open(lp, 'w'))
        G = H
    for f in range(s.a, s.b):  # the finished shot only keeps its colours, that is a tenth of the size
        if os.path.getsize(P(f)) > 2e6: save(P(f), post.read(P(f))[0], None)
    return n, real, launches, made, why
if __name__ == '__main__':
    D, O, N, *opt = sys.argv[1:]; os.makedirs(O, exist_ok=True); t = time.time()
    def render(L):
        r = subprocess.run([sys.executable, here + '/bl.py', D, O, '--shot', N, '--frames', ','.join(map(str, L)), *opt], capture_output=True, text=True)
        if r.returncode: print((r.stdout + r.stderr)[-1500:])
    n, real, k, made, why = run(D, O, int(N), render); print(f'shot {N}: {n} frames, {real} rendered, {len(made)} made between ({why[1]} of {why[0]} with the true movement), {k} starts, {time.time() - t:.0f}s', flush=True)
