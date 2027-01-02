import json, numpy as np, sys
for n in sys.argv[1:]:
    Z = [json.load(open(f'mv/{n}{k}.json')) for k in (0, 1)]; fps = Z[0]['fps']; R = sum([z['R'] for z in Z], []); d = np.array([r['d'] for r in R]); ok = [r for r in R if 'z' in r and not r['cut'] and r['d'] < 14]
    dup = (d < .12 * np.median(d)).mean(); z = np.array([r['z'] for r in ok]); ro = np.array([r['r'] for r in ok]); x = np.array([r['x'] for r in ok]); y = np.array([r['y'] for r in ok]); f = np.array([r['f'] for r in ok]); nx = np.diff(f) == 1
    j = lambda v: np.median(np.abs(np.diff(v)[nx])) 
    print(n, 'fps', fps, 'repeated %.1f%%' % (dup * 100), 'diff pct', np.percentile(d, [1, 5, 10, 25, 50, 75, 90]).round(2), '\n zoom %/s med', round((np.median(z) - 1) * 100 * fps, 1), 'abs', round(np.median(abs(z - 1)) * 100 * fps, 1), '| roll deg/s', round(np.median(abs(ro)) * fps, 2), '| shift px/s', round(np.median(np.hypot(x, y)) * fps, 1), '| jitter per frame zoom', round(j(z) * 100, 4), 'roll', round(j(ro), 4), 'x', round(j(x), 3), 'y', round(j(y), 3), '| lively', np.percentile([r['fl'] for r in ok], [25, 50, 75, 90]).round(3) * fps)
    k = d[:-5]; pat = [np.median([d[i + o] for i in range(0, len(d) - 10, 5)]) for o in range(5)]; print(' every 5th', np.round(pat, 2), ' every 6th', np.round([np.median(d[o::6]) for o in range(6)], 2), ' every 2nd', np.round([np.median(d[o::2]) for o in range(2)], 2))
