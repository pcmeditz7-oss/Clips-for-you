import json, numpy as np
def S(fs):
    T = {}
    for fn in fs:
        d = json.load(open(fn)); fps = d['fps']; R = d['R']; segs = []; cur = [R[0]]
        for a, b in zip(R, R[1:]):
            j = np.hypot(b['c'][0] - a['c'][0], b['c'][1] - a['c'][1]) / a['h']
            if b['f'] - a['f'] != 1 or j > .25 or abs(b['h'] / a['h'] - 1) > .12: segs.append(cur); cur = [b]
            else: cur.append(b)
        segs.append(cur)
        for s in segs:
            if len(s) < fps * .7: continue
            g = lambda k: np.array([x[k] for x in s]); sm = lambda v: np.convolve(np.pad(v, 2, 'edge'), np.ones(5) / 5, 'valid')
            for k in ('yaw', 'pit', 'rol'):
                v = sm(g(k)); T.setdefault(k + ' range/shot', []).append(np.ptp(v)); T.setdefault(k + ' deg/s', []).append(np.abs(np.diff(v)).mean() * fps); T.setdefault(k + ' top deg/s', []).append(np.percentile(np.abs(np.diff(v)), 95) * fps)
            c = np.array([x['c'] for x in s]) / g('h').mean(); T.setdefault('head path /s', []).append(np.linalg.norm(np.diff(np.c_[sm(c[:, 0]), sm(c[:, 1])], axis=0), axis=1).mean() * fps)
            j = g('jaw'); T.setdefault('jaw p95', []).append(np.percentile(j, 95)); T.setdefault('jaw change/s', []).append(np.abs(np.diff(j)).mean() * fps); T.setdefault('brow range', []).append(np.ptp(sm(g('brow')))); T.setdefault('gaze range', []).append(np.ptp(sm(g('gx'))))
            b = g('bl'); m = np.median(b); pk = ((b[1:-1] > m + .25) & (b[1:-1] >= b[:-2]) & (b[1:-1] > b[2:])).sum(); T.setdefault('blinks/min', []).append(pk / len(s) * fps * 60); T.setdefault('len', []).append(len(s) / fps); T.setdefault('size change', []).append((g('h')[-5:].mean() / g('h')[:5].mean() - 1) / (len(s) / fps) * 100)
    return T
a, b = S(['mv/hr0.json', 'mv/hr1.json']), S(['mv/he0.json', 'mv/he1.json'])
print('%-18s %26s %26s' % ('', 'reference 25/50/75', 'episode 1'))
for k in a: f = lambda v: ' '.join('%7.3f' % x for x in np.percentile(v, [25, 50, 75])); print('%-18s %26s %26s' % (k, f(a[k]), f(b[k])))
print(len(a['len']), len(b['len']), 'mean blinks', np.average(a['blinks/min'], weights=a['len']), np.average(b['blinks/min'], weights=b['len']))
# camera speed inside a shot: even or eased?
for n in ('ref', 'ep'):
    P = []
    for k in (0, 1):
        d = json.load(open(f'mv/{n}{k}.json')); fps = d['fps']; cur = []
        for r in d['R'] + [dict(cut=True, d=99)]:
            if r.get('cut') or r['d'] > 14 or 'z' not in r:
                if len(cur) > fps * 1.2: v = np.array(cur) - 1; q = np.array([x.mean() for x in np.array_split(v[1:-1], 8)]); P.append(q / np.abs(q).mean() * np.sign(q.sum())) if abs(v.sum()) > .03 else 0
                cur = []
            else: cur.append(r['z'])
    print(n, len(P), 'zoom speed over the shot', np.median(P, 0).round(2))
