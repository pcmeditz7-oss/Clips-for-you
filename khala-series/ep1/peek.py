# peek.py OUT.jpg FIRST LAST [N] -> small quick picture(s) of every shot that is not rendered yet
import sys, os, json, subprocess as sp; sys.path.insert(0, '.')
import cv2, numpy as np; from exact import read, ldr
out, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); n = int(sys.argv[4]) if len(sys.argv) > 4 else 1
S = json.load(open('ep1/out/work/timeline.json'))['shots']; env = dict(os.environ, PUPPET_NM=os.getcwd() + '/node_modules'); T = []
for i in range(a, b + 1):
    f0, f1 = round(S[i]['t0'] * 24), round(S[i]['t1'] * 24); F = [int(f0 + (f1 - f0) * (k + .5) / n) for k in range(n)]
    sp.run('rm -rf ep1/bench/pk ep1/bench/pko; mkdir -p ep1/bench/pk', shell=True)
    sp.run(['nice', 'node', 'export.cjs', 'ep1/out/work/timeline.json', 'ep1/bench/pk', str(i), str(i)], env=env, capture_output=True)
    sp.run(['nice', 'venv/bin/python', 'bl.py', 'ep1/bench/pk', 'ep1/bench/pko', '--shot', str(i), '--frames', ','.join(map(str, F)), '--res', '1', '--size', '800x450', '--spp', '2', '--threads', '2', '--quick'], capture_output=True)
    for f in F:
        try: p = (np.clip(ldr(read(f'ep1/bench/pko/f{f:05d}.exr')[0])[..., ::-1] * 1.15, 0, 1) * 255).astype(np.uint8).copy()
        except Exception as e: p = np.zeros((450, 800, 3), np.uint8); print(i, f, e)
        cv2.putText(p, f'{i}: {f} {S[i]["id"]}', (8, 26), 0, .8, (0, 255, 255), 2); T.append(p)
while len(T) % 3: T.append(T[0] * 0)
cv2.imwrite(out, np.vstack([np.hstack(T[k:k + 3]) for k in range(0, len(T), 3)]), [1, 88])
