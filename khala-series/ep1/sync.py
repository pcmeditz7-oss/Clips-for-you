# sync.py [delete] -> after a change in gen.py that leaves all times alone: put the changed shots into the running timeline; "delete": throw their old pictures away
import json, os, sys; os.chdir(os.path.dirname(os.path.abspath(__file__)))
A, B = json.load(open('bench/film.before.json')), json.load(open('film.json')); q = lambda F: [x for b in F['beats'] for x in b['shots']]; sa, sb = q(A), q(B)
r = lambda F: [{k: v for k, v in b.items() if k != 'shots'} for b in F['beats']]; assert len(sa) == len(sb) and r(A) == r(B) and [x.get('w') for x in sa] == [x.get('w') for x in sb], 'times changed: make the timeline again'
T = json.load(open('out/work/timeline.json')); d = [i for i in range(len(sa)) if sa[i] != sb[i]]; print('changed shots', d)
for i in d:
    s = T['shots'][i]
    for k in sb[i]:
        if k in s and sa[i].get(k) != sb[i][k]:
            if k == 'cam': s[k].update(sb[i][k])
            elif k == 'cast' and len(s[k]) == len(sb[i][k]): [c.update(n) for c, n in zip(s[k], sb[i][k])]
            else: s[k] = sb[i][k]
json.dump(T, open('out/work/t.tmp', 'w')); os.replace('out/work/t.tmp', 'out/work/timeline.json')
if 'delete' in sys.argv:
    for i in d:
        s = T['shots'][i]; L = [f'out/frames/f{f:05d}.exr' for f in range(round(s['t0'] * 24), round(s['t1'] * 24))] + [f'out/frames/made{i:03d}.json']; n = [os.remove(x) for x in L if os.path.exists(x)]; print(i, len(n), 'files of the old shot deleted')
