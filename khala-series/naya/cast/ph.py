# the family photograph on the wall: six (everybody), seven (and somebody behind them), five (Abbu is gone, Khala is there)
import json, sys; import os; sys.path[:0] = [os.path.abspath('ep1'), os.path.abspath('cast')]; os.chdir('ep1'); from gen import a, C, S; os.chdir('..'); from new import CAST
q = lambda *x, **k: a(*x, noblink=True, **k)
base = [q('abbu', -.70, -.50, 6, [.1, .2, .75, .15, 0]), q('ammi', .02, -.58, 0, [.05, .1, .6, .25, 0]), q('phuppi', .78, -.50, -6, [0, .1, .75, 0, 0]), q('nani', 1.16, .02, -12, [0, .1, .7, .1, 0], y=-.10), q('zara', .42, .06, -4, [.1, .1, .8, .35, 0], y=-.10), q('inaya', -.32, .06, 4, [.05, .1, .75, .3, 0], y=-.08)]
cam = lambda: C('MS', [.06, 1.24, -.2], 'static', scale=1.50, drift=0, roll=[0, 0])
kh = q('khala_asli', -1.24, -.40, 12, 'closed', y=.0); no = [x for x in base if x['who'] != 'abbu']
kh2 = q('khala', -.72, -.30, 10, [.0, -.1, .8, .5, 0], pose=dict(lh=[.34, 1.26, .26], lf=[.4, -.3, .8], lp=[0, -1, 0], curlL=.3))
L = dict(hemi=1.5, key=.75, face=1.1)
B = [dict(id=n, dur=.3, set='haveli', setOpts={'chair': 0, 'subah': 1}, shots=[S(c, cam(), 1, light=L)]) for n, c in (('six', base), ('seven', base + [kh]), ('five', no + [kh2]))]
json.dump(dict(title='photo', fps=30, grid=2, life=0, size=[1920, 1080], cast=CAST, beats=B), open(sys.argv[1], 'w'))
