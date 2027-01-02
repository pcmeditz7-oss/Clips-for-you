# redo.py SHOT ... : throw away the finished frames of these shots so that the next round makes them again
import json, os, sys
S = json.load(open('ep1/out/work/timeline.json')); F = S['fps']; n = 0
for i in map(int, sys.argv[1:]):
    s = S['shots'][i]
    for f in range(round(s['t0'] * F), round(s['t1'] * F)):
        p = f'ep1/out/frames/f{f:05d}.exr'
        if os.path.exists(p): os.remove(p); n += 1
    q = f'ep1/out/frames/made{i:03d}.json'; os.path.exists(q) and os.remove(q)
print('removed', n)
