# scenes made only for the YouTube thumbnails -> ep1/out/work/tl_y.json (one second each, frame 12 of every second is the picture)
import json, os; H = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(H + '/out/work/timeline.json'))
STAND = {"rh": [-.3, 1.02, .2], "lh": [.34, .95, .16], "mode": "stand"}; cam = lambda f, on, **k: dict(frame=f, on=on, move='static', shake=0, roll=0, **k)
GRIP = {"rh": [-.105, 1.255, .35], "lh": [.34, .98, .30], "rf": [-.45, -.35, .8], "lf": [-.1, .3, 1], "rp": [.1, -1, -.2], "lp": [-.2, -1, .2], "curl": .42, "lean": .08}
half = lambda who, emo: dict(cast=[dict(who=who, pos=[0, 0, -.1], face=0, emotion=emo, float=1, noblink=True, pose=STAND)], cam=cam('CU', who + '.head', dx=-.36), set='kamra')
S = [
 dict(cast=[dict(who='inaya', pos=[-.235, -.10, .45], face=10, emotion='shock', noblink=True, gaze=[.3, 0]), dict(who='khala_asli', pos=[.19, .0, .14], face=-10, emotion='jabra', float=1, noblink=True, pose=GRIP)], cam=cam('MCU', [.16, 1.53, .2], scale=1.27), light=dict(hemi=.8, key=.6, face=1.15), set='kamra'),
 half('khala', 'calm'), half('khala_asli', 'jabra'),
 dict(cast=[dict(who='khala_asli', pos=[0, 0, -.5], face=-6, emotion='jabra', float=1, noblink=True, pose={"rh": [-.42, 1.58, .30], "rf": [-.35, .6, .6], "rp": [.3, -.4, .9], "lh": [.40, 1.12, .44], "lf": [-.1, .3, 1], "lp": [-.2, -1, .2], "curlR": .85, "curlL": .42, "lean": .12})], cam=cam('MCU', 'khala_asli.head', scale=1.25, dx=-.34, dy=-.14, pitch=-8), props=[dict(type='zanjeer', len=1.25, pins=[dict(at=0, to='khala_asli.handR'), dict(at=1, keys=[[0, -1.25, 2.15, .15], [1, -1.2, 2.15, .17]], till=1)], init=[[-.5, 1.7, -.2], [-.8, 1.9, 0], [-1.25, 2.15, .15]])], light=dict(hemi=.95, key=.7, face=1.25), set='haveli', setOpts=dict(chair=0)),
 half('khala_asli', 'grin'),
]
for i, s in enumerate(S): s.update(t0=i * 1., t1=i + 1., id=f'y_{i}', mood='dread'); s.setdefault('props', []); s.setdefault('setOpts', {})
T.update(shots=S, lines=[], subs=[], cues=[], dur=float(len(S)), moods=[], kicks=[], env=[0.] * (24 * len(S) + 2)); T.pop('dark', 0); json.dump(T, open(H + '/out/work/tl_y.json', 'w'))
