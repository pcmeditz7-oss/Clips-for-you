# Episode 1, shot by shot. Every item of script.py gets its pictures here; the result is film.json.
import json, sys; sys.path.insert(0, '../cast'); from new import modern
from script import SC; from cast import CAST
W, B = {}, []   # W[(scene, item)] = dict(shots=[...], sfx=[...], pre, gap, ...)
SCN = {s['id']: s for s in SC}
def a(who, x=0, z=0, f=0, e='calm', **k): return {'who': who, 'pos': [x, k.pop('y', 0), z], 'face': f, 'emotion': e, **k}
def C(frame, on, move='push', amt=1, **k): return {'frame': frame, 'on': on, 'move': move, 'amt': amt, 'shake': 0, **k}
def S(cast, cam, w=1, props=(), **k): return {'cast': list(cast), 'cam': cam, 'w': w, 'props': list(props), **k}
def I(sc, n, shots, sfx=(), **k): assert (sc, n) not in W, (sc, n); W[sc, n] = {'shots': shots if isinstance(shots, list) else [shots], 'sfx': [dict(name=x[0], gain=x[2], **(dict(shot=x[1][0], at=x[1][1]) if isinstance(x[1], tuple) else dict(at=x[1]))) if isinstance(x, tuple) else x for x in sfx], **k}
def X(**k): return k  # effects added after the render
CHUP = dict(rh=[-.02, 1.285, .215], rf=[.30, .95, .05], rp=[.35, .1, -1], curlR=[.08, .95, .95, .95])
KB = dict(rh=[-.35, 1.22, .43], rf=[.93, -.1, -.05], rp=[.05, .15, .98], rpole=[-1, -.35, -.2], curlR=.34, lh=[.15, 1.0, .33], lf=[-.15, -.55, .8], lp=[-.1, -.8, -.55], curlL=.22)
KB2 = {**KB, 'rh': [-.335, .98, .43]}
LOW = dict(rh=[-.30, 1.02, .20], lh=[.34, .95, .16], mode='stand')            # arms a little away from the body, for the true face
CLAW = dict(rh=[-.36, 1.12, .40], lh=[.36, 1.08, .42], rf=[.1, .2, 1], lf=[-.1, .2, 1], rp=[.2, -1, .2], lp=[-.2, -1, .2], curl=.42)
BRAID = dict(rh=[-.10, 1.22, .40], lh=[.03, 1.16, .42], rf=[.6, -.2, .7], lf=[-.6, -.2, .7], rp=[.2, -.9, 0], lp=[-.2, -.9, 0], curl=.45)
WHIP0 = dict(rh=[-.30, 1.70, -.06], rf=[-.1, 1, -.2], rp=[0, 0, 1], lh=[.40, .98, .20], curlR=.85, chTw=-22)
WHIP1 = dict(rh=[-.06, 1.18, .60], rf=[.1, -.1, 1], rp=[0, -1, 0], lh=[.42, 1.0, -.05], curlR=.85, chTw=22, lean=.10)
SIDE = dict(lh=[.40, .98, .12], rh=[-.40, .98, .12], lf=[.12, -1, .15], rf=[-.12, -1, .15], lp=[-1, 0, 0], rp=[1, 0, 0], curl=.25)  # hands out of the picture, so that no thumb comes through the dress
DOWN = dict(lh=[.37, .78, .06], rh=[-.37, .78, .06], lf=[.06, -1, .06], rf=[-.06, -1, .06], lp=[-1, 0, 0], rp=[1, 0, 0], curl=.25)  # arms hang beside the skirt
GRAB = dict(lh=[.05, 1.08, .52], rh=[-.05, 1.06, .52], lf=[0, .1, 1], rf=[0, .1, 1], lp=[0, -1, 0], rp=[0, 1, 0], curl=.45)
comb = lambda who, **k: dict(type='comb', held=who, grip=True, scale=1.25, off=[0, .112, .022], rot=[0, 0, 180], **k)
TABLE = lambda **k: dict(type='dastarkhwan', **k)
chain = lambda **k: dict(type='zanjeer', **k)
HV, HM = ('haveli', {'chair': 0}), ('haveli', {'chair': 0, 'subah': 1})
def at(set_, shots): 
    for s in shots: s.setdefault('set', set_[0]); s.setdefault('setOpts', set_[1])
    return shots
# ---- where everybody sits around the cloth
SEAT = dict(phuppi=(-1.30, .05, 60, -.42), abbu=(-.74, -.56, 10, -.46), inaya=(-.10, -.60, 0, -.40), zara=(.50, -.57, -8, -.32), ammi=(1.28, .05, -60, -.42), nani=(1.95, -1.15, -38, -.32))
def T(who, e='calm', **k): x, z, f, y = SEAT[who]; k.setdefault('y', y); who == 'nani' and k.setdefault('pose', LAP); return a(who, x + k.pop('dx', 0), z + k.pop('dz', 0), f + k.pop('df', 0), e, **k)
LAP = dict(rh=[-.25, .95, .20], lh=[.25, .95, .20], rf=[.1, -.15, 1], lf=[-.1, -.15, 1], rp=[0, -1, .1], lp=[0, -1, .1], curl=.5)
KUR = lambda **k: dict(type='kursi', pos=[1.95, 0, -1.18], rot=[0, -38, 0], **k)
def tk(who, e, frame='MCU', move='push', w=1, more=(), props=(), yaw=None, amt=1, **k):
    """somebody at the cloth talks: the camera looks a little past the front of the face"""
    f = SEAT[who][2]; cam = {q: k.pop(q) for q in list(k) if q in ('pitch', 'roll', 'scale', 'dx', 'dy', 'fov', 'punch', 'on', 'to', 'frame2')}; tk_ = {q: k.pop(q) for q in list(k) if q in ('fx', 'light', 'flash', 'boom', 'grade')}
    return S([T(who, e, **k), *more], C(frame, cam.pop('on', who + '.head'), move, amt, yaw=yaw if yaw is not None else f * .62 + (9 if f <= 0 else -9), **{'pitch': 3, **cam}), w, props, **tk_)

# ============================================================ s0  the rule of the house
dark = dict(hemi=.55, key=.45, face=.8)
I('s0', 0, at(('kamra', {}), [
    S([a('zara', 0, .24, 0, 'closed', pose='clasp'), a('khala', .07, -.18, 0, 'calm', y=.08, pitch=14, roll=6, pose=KB, pose2=KB2, **{'from': .1, 'to': .95})], C('MCU', 'zara.head', 'push', .8, yaw=-14, pitch=2, dx=.0, dy=.10, scale=1.45), 1, [comb('khala')], light=dark, fx=X(fin='black', sin=1.0)),
    S([a('zara', 0, .24, 0, 'closed', pose='clasp'), a('khala', .07, -.18, 0, 'calm', y=.08, pitch=14, roll=6, pose=KB, pose2=KB2, **{'from': .0, 'to': .8})], C('CU', 'zara.head', 'push', .7, yaw=16, dx=-.10, dy=-.02, scale=1.15), .8, [comb('khala')], light=dark)]),
  sfx=[('khrr', .35, 0), ('khrr2', 1.25, -2), ('khrr', (1, .15), 0), ('khrr2', (1, 1.0), -2)], mood='dread', beds=[('rain_inside', .16)], tail=.3)
I('s0', 1, S([a('zara', 0, .24, 0, 'closed', pose='clasp'), a('khala', .07, -.18, 0, 'calm', y=.08, pitch=16, roll=6, float=.35, pose=KB2, pose2=KB, **{'from': .1, 'to': .9})], C('ECU', 'zara.head', 'push', .8, yaw=6), 1, [comb('khala')], set='kamra', light=dark), gap=.35)
I('s0', 2, S([a('zara', 0, .24, 0, 'closed', pose='clasp'), a('khala', .07, -.18, 0, 'calm', y=.08, pitch=14, roll=6, float=.5, pose=KB, pose2=KB2, **{'from': .1, 'to': .9})], C('MS', [0, 1.34, .0], 'pull', .8, yaw=-6, scale=.8), 1, [comb('khala')], set='kamra', light=dark), sfx=[('khrr', .2, -8)], gap=.35)
I('s0', 3, S([a('zara', 0, .24, 0, 'closed', pose='clasp'), a('khala', .07, -.18, 0, 'smirk', y=.08, pitch=14, pitch2=2, roll=8, float=.7, pose=KB2, pose2=KB, noblink=True, **{'from': .2, 'to': .9})], C('MCU', 'khala.head', 'push', 1, yaw=4, scale=.9), 1, [comb('khala')], set='kamra', light=dark), gap=.5)
drag = lambda x0, x1, z0, z1, L=2.8, **k: chain(len=L, floor=.02, pins=[dict(at=0, keys=[[0, x0, .03, z0], [k.pop('T', 4), x1, .03, z1]])], init=[[x0, .02, z0], [x0 - .5, .02, z0 - .55], [x0 - .15, .02, z0 - 1.3], [x0 - .75, .02, z0 - 2.1]], **k)
I('s0', 4, [S([], C('INSERT', [.15, .07, .25], 'static', pitch=9, yaw=-12, scale=.95), 1, [drag(-.35, 1.15, .15, .55, T=2.1)], set='galiyara', setOpts={'lit': 2}, fx=X(fin='whip')),
             S([], C('INSERT', [0, .10, -1.1], 'pull', .6, pitch=12, yaw=8, scale=1.7), 1, [drag(-.2, .25, -1.9, -.4, L=3.2, T=2.1)], set='galiyara', setOpts={'lit': 2})], sfx=[('chain_drag', 0, 0)], mood='dread')
I('s0', 5, S([], C('INSERT', [0, .06, .55], 'push', .6, pitch=6, yaw=0, scale=1.2), 1, [chain(len=3.0, floor=.02, pins=[dict(at=0, keys=[[0, .02, .03, .1], [3, .08, .03, 1.9]])], init=[[.02, .02, .1], [.12, .02, -.6], [-.14, .02, -1.5], [.1, .02, -2.8]])], set='galiyara', setOpts={'lit': 2}), sfx=[('chain_drag', 0, -5)], gap=.4)
I('s0', 6, S([a('khala_asli', 0, -3.6, 0, 'jabra', float=1, noblink=True, pose=LOW)], C('EWS', [0, 1.25, -3.0], 'push', 1, pitch=1, scale=.62), 1, [chain(len=3.0, pins=[dict(at=0, to='khala_asli.handR')], init=[[-.3, 1.0, -3.4], [-.35, .03, -3.0], [.1, .02, -2.2], [-.1, .02, -1.2]])], set='galiyara', setOpts={'lit': 2}, fx=X(flick=1)), gap=.6, sfx=[('heartbeat', 0, -8)])
I('s0', 7, [S([a('khala_asli', 0, -1.35, 0, 'closed', y=-.02, float=.8, noblink=True)], C('MCU', [0, 1.52, -.6], 'push', 1, scale=1.5, pitch=0), 1, [dict(type='aaina', pos=[0, 1.52, -.6], w=.80, h=1.12)], set='kamra', light=dark, fx=X(fin='hair')),
             S([a('khala_asli', 0, -1.3, 0, 'closed', emotion2='jabra', y=-.02, float=.8, noblink=True, **{'from': .15, 'to': .6})], C('ECU', 'khala_asli.head', 'push', .8, pitch=0, scale=1.15), 1.1, [], set='kamra', light=dict(hemi=.5, key=.35, face=.9))], sfx=[('breath', .2, -2), ('riser_el', 0, -10)], mood='silence')
I('s0', 8, S([a('khala_asli', 0, -1.3, 0, 'jabra', y=-.02, float=.9, noblink=True, pitch=0, pitch2=5)], C('ECU', 'khala_asli.head', 'snap', 1, pitch=0, scale=1.0), 1, set='kamra', light=dict(hemi=.5, key=.35, face=1.0), fx=X(aberr=1)), pre=.15, gap=.7, sfx=[('whispers', 0, -6)])
I('s0', 9, S([a('khala_asli', 0, -2.9, 0, 'jabra', emotion2='jabra', float=1, noblink=True, pose=LOW, pos2=[0, 0, -2.2], **{'from': 0, 'to': 1})], C('WS', [0, 1.30, -2.4], 'push', .5, pitch=-2, scale=1.05), 1, [chain(len=3.4, pins=[dict(at=0, to='khala_asli.handR')], init=[[-.3, 1.0, -2.7], [-.35, .03, -2.3], [.2, .02, -1.6], [-.2, .02, -.6]])], set='galiyara', setOpts={'lit': 2}, flash=[.02], fx=X(title='KHALA AA GAYI', sub='EPISODE 1  ·  MERA NAAM KYA HAI', fout='black', sout=.7, flick=1)), sfx=[('jumpscare', 0, 0), ('scream', .15, -10), ('chain_rush', .3, -8)], mood='chase')

# ============================================================ s1  dastarkhwan
fam = lambda **e: [T('phuppi', e.get('phuppi', 'suspicious')), T('abbu', e.get('abbu', 'smile')), T('inaya', e.get('inaya', 'smile')), T('zara', e.get('zara', 'smile')), T('ammi', e.get('ammi', 'smile'))]
I('s1', 0, [S([], C('EWS', [0, 3.0, -8], 'push', 1.2, pitch=-5, scale=2.0, fov=34), 1.25, set='haveli_bahar', setOpts={'window': 1}, flash=[.45], fx=X(fin='black', sin=.8)),
             S([], C('MWS', [2.2, 1.7, -8.6], 'push', 1.0, pitch=-3, yaw=6, scale=2.2), .8, set='haveli_bahar', setOpts={'window': 1}),
             S([], C('MS', [0, .40, .0], 'craneDown', 1.2, pitch=46, yaw=12, scale=1.25), 1.0, [TABLE()], set=HV[0], setOpts=HV[1]),
             S(fam(), C('WS', [0, .72, -.2], 'push', .7, pitch=10, scale=.98), 1.3, [TABLE()], set=HV[0], setOpts=HV[1])],
  sfx=[('dinner', (2, 0), -8)], mood='tender', lamp=1)
I('s1', 1, at(HV, [S(fam(), C('INSERT', [-.3, .42, .1], 'truck', 3, pitch=22, yaw=-10, scale=1.0), 1.1, [TABLE()]), tk('ammi', 'smile', pose=dict(rh=[-.16, 1.02, .42], rf=[-.1, -.1, 1], rp=[0, -1, 0], curlR=[.02, .9, .9, .9]), gaze=[-.2, -.3], w=1.2)]), gap=.3)
I('s1', 2, at(HV, [S([T('ammi', 'smile'), T('zara', 'calm')], C('MCU', 'ammi.head', yaw=-34, pitch=3, scale=1.1), 1)]), gap=.35)
I('s1', 3, at(HV, [tk('ammi', 'calm', yaw=-22, more=[T('zara', 'smile')], scale=1.15, on=['ammi.head', 'zara.head'], frame='MS')]), gap=.25)
I('s1', 4, at(HV, [tk('zara', 'smile', pose='choti', yaw=6, roll=2)]), gap=.25)
I('s1', 5, at(HV, [tk('phuppi', 'suspicious', yaw=28, pitch=1)]), gap=.25)
I('s1', 6, at(HV, [tk('zara', 'grin', yaw=-14, more=[T('inaya', 'smile')], scale=1.2, on=['zara.head', 'inaya.head'])]), gap=.3)
I('s1', 7, at(HV, [tk('phuppi', 'suspicious', frame='CU', yaw=36, move='push', amt=1.3, light=dict(key=.6, face=1.1))]), gap=.45, sfx=[('thunder', .4, -14)])
I('s1', 8, at(HV, [tk('abbu', 'smile', yaw=2)]), gap=.25)
I('s1', 9, at(HV, [tk('abbu', 'smile', frame='MS', yaw=16, more=[T('inaya', 'smile')], on=['abbu.head', 'inaya.head'], scale=.95)]), gap=.3)
I('s1', 10, at(HV, [tk('inaya', 'smile', yaw=-12)]), gap=.2)
I('s1', 11, at(HV, [tk('abbu', 'grin', yaw=22, frame='MCU')]), gap=.4)
BR = [a('inaya', 0, .1, 0, [.1, .3, .7, .35, 0], y=-.40), a('abbu', .29, -.25, -10, [.05, .2, .6, .3, 0], y=-.17, pitch=14, yaw=-12, roll=3, pose={**BRAID, 'rh': [-.20, 1.02, .48], 'lh': [-.07, .96, .49]}, pose2={**BRAID, 'rh': [-.17, .97, .49], 'lh': [-.05, 1.03, .48]}, **{'from': .1, 'to': .9})]
tend = dict(hemi=.8, key=.9, face=1.1)
I('s1', 12, at(HV, [S(BR, C('MS', ['inaya.head', 'abbu.head'], 'orbit', .8, scale=.92), 1, light=tend, fx=X(fin='fade')), S([a('inaya', 0, .1, 0, 'smile', y=-.40), a('abbu', .29, -.25, -6, 'smile', y=-.17, pitch=16, pose=dict(rh=[-.13, .99, .50], lh=[.05, 1.01, .50], rf=[.9, .1, .3], lf=[-.9, .1, .3], rp=[.1, .2, -1], lp=[-.1, .2, -1], curl=.5), pose2=dict(rh=[-.11, .95, .51], lh=[.01, .97, .51], rf=[.9, .1, .3], lf=[-.9, .1, .3], rp=[.1, .2, -1], lp=[-.1, .2, -1], curl=.62))], C('INSERT', [.12, 1.02, .20], 'push', .7, pitch=4, yaw=10, scale=1.45), 1, light=tend)]), mood='tender', music=1)
I('s1', 13, at(HV, [S([a('inaya', 0, .1, 0, 'calm', y=-.40, gaze=[.1, -.4])], C('CU', 'inaya.head', 'push', .7, yaw=-10), 1, light=tend)]), gap=.3)
KN = lambda y, sc=.55, w=1, **k: S([a('inaya', 0, .1, 0, 'calm', y=-.40, **({'pose': SIDE} if y < .4 else {}))], C('INSERT', [.092, y, .24], 'push', .9, yaw=10, pitch=3, scale=sc, **k), w, light=tend)
I('s1', 14, at(HV, [KN(.47, sc=1.0)]), gap=.4)
I('s1', 15, at(HV, [KN(.64, sc=.42)]), gap=.35)
I('s1', 16, at(HV, [KN(.47, sc=.42, w=.8), S(BR, C('CU', 'abbu.head', 'push', .7, yaw=4), 1, light=tend)]), gap=.35)
I('s1', 17, at(HV, [S([a('inaya', 0, .1, 0, 'smile', y=-.40, yaw=0, yaw2=16, gaze=[.4, .3])], C('CU', 'inaya.head', 'push', .8, yaw=8), 1, light=tend)]), gap=.45)
I('s1', 18, at(HV, [KN(.31, sc=.42, w=.8), S(BR, C('CU', 'abbu.head', 'push', 1, yaw=-8), 1, light=tend)]), gap=.4)
I('s1', 19, at(HV, [S(BR, C('MCU', ['inaya.head', 'abbu.head'], 'push', .7, scale=1.25), 1, light=tend)]), gap=.6)
I('s1', 20, at(HV, [S([a('inaya', 0, .1, 0, 'smile', y=-.40)], C('CU', 'inaya.head', 'pull', .6, yaw=-6), .8, light=tend), S([T('nani', 'sad')], C('MWS', [1.95, .80, -1.1], 'push', .8, yaw=-24, pitch=4), 1.2, [KUR()])]), sfx=[('rocking', (1, 0), -4)], mood='sorrow')
I('s1', 21, at(HV, [S([T('nani', 'sad', gaze=[0, -.2])], C('MCU', 'nani.head', 'push', .8, yaw=-30), 1, [KUR()])]), sfx=[('rocking', 0, -8)], gap=.35, mood='dread')
I('s1', 22, at(HV, [S([T('nani', 'closed')], C('INSERT', [1.95, .10, -1.10], 'truck', 1, yaw=-50, pitch=6, scale=1.2), 1, [KUR()])]), sfx=[('rocking', 0, -5)], gap=.4)
I('s1', 23, at(HV, [S([T('nani', 'sad')], C('INSERT', [1.95, .14, -1.10], 'push', .6, yaw=-44, pitch=6, scale=1.1), .8, [KUR(stop=.55)]), S([T('nani', 'fear', yaw=-8, yaw2=34, gaze=[.7, .1], noblink=True, **{'from': .05, 'to': .4})], C('CU', 'nani.head', 'push', 1.2, yaw=-24), 1.2, [KUR(rock=0)], light=dict(face=1.2))]), sfx=[('rocking', 0, -6), ('riser_el', .4, -14)], mood='silence')
I('s1', 24, at(HV, [S([], C('INSERT', [0, .48, 0], 'push', .7, pitch=14, scale=.75), .9, [TABLE()], fx=X(hit=[.55, 1.27])), S(fam(phuppi='fear', abbu='suspicious', inaya='shock', zara='calm', ammi='fear'), C('WS', [0, .80, -.2], 'push', 1, pitch=9, scale=.85), 1.1, [TABLE()], fx=X(hit=[.32]))]), sfx=[('dastak', (0, .55), 4)], mood='silence')

# ============================================================ s2  the door
DOOR = lambda open_=0: ('bluedoor', {'open': open_} if open_ else {})
door = lambda frame='WS', w=1, y=1.15, **k: S(k.pop('cast', []), C(frame, [k.pop('x', 0), y, -1.6], k.pop('move', 'push'), k.pop('amt', 1), yaw=k.pop('yaw', 0), pitch=k.pop('pitch', 2), roll=k.pop('roll', 0), scale=k.pop('scale', .85)), w, set='bluedoor', **k)
I('s2', 0, at(HV, [tk('ammi', 'fear', yaw=-46, pitch=2, yaw2=20, gaze=[.5, 0])]), gap=.3, mood='suspense')
I('s2', 1, at(HV, [tk('phuppi', 'fear', frame='CU', yaw=26)]), gap=.35)
I('s2', 2, at(HV, [tk('phuppi', 'suspicious', frame='MCU', yaw=44, amt=1.2)]), gap=.35)
I('s2', 3, at(HV, [S([a('abbu', 0, -.2, 0, 'suspicious')], C('MS', 'abbu.head', 'push', 1, pitch=-6, scale=.95), 1)]), gap=.5, sfx=[('cloth', 0, -10)])
I('s2', 4, [door('WS', scale=.95, amt=.7), door('INSERT', .9, y=1.02, scale=.9, yaw=8, rattle=.4)], sfx=[('chain_tight', (1, 0), -8)], mood='silence')
I('s2', 5, door('MWS', y=1.35, amt=.8), gap=.4, sfx=[('breath', 0, -14)], mood='dread')
I('s2', 6, at(HV, [tk('ammi', 'fear', frame='CU', yaw=-40)]), gap=.3)
ST = lambda g0, g1, top=1.66, **k: dict(type='lat', path=[[0, top, -1.72], [.004, top - .07, -1.60], [-.02, top - .22, -1.575], [.03, top - .40, -1.57], [-.02, top - .58, -1.565], [.03, top - .74, -1.56]], grow=[[0, g0], [2.6, g1]], floor=-9, flat=.45, r=.020, wig=.012, **k)
I('s2', 7, door('MS', y=1.42, amt=1, yaw=-6, props=[ST(.05, .45)]), gap=.5, sfx=[('hair_slide', .2, -10)])
I('s2', 8, at(HV, [S([a('inaya', 0, 0, 0, 'suspicious', yaw=-4, yaw2=14, gaze=[.4, 0])], C('CU', 'inaya.head', 'push', .9, yaw=8), 1)]), gap=.35)
I('s2', 9, at(HV, [S([a('inaya', -.18, .05, 24, 'fear'), a('ammi', .24, -.1, -14, 'fear')], C('MCU', ['inaya.head', 'ammi.head'], 'push', .8, scale=1.05), 1)]), gap=.25)
I('s2', 10, at(HV, [S([a('ammi', .1, 0, -14, 'fear', yaw=10, yaw2=-10)], C('CU', 'ammi.head', 'push', 1, yaw=-8), 1)]), gap=.5)
I('s2', 11, door('MWS', y=1.2, amt=1, yaw=10, scale=.9), gap=.35)
I('s2', 12, door('CU', y=1.40, amt=.9, x=.05, scale=1.15, props=[ST(.45, 1.0)]), gap=.5, sfx=[('whispers', 0, -14)])
I('s2', 13, [door('MWS', 1.1, y=1.3, rattle=2.4, fx=X(shake=2.2)), door('INSERT', .7, y=1.05, x=.0, rattle=2.4, yaw=-10, fx=X(shake=2.5)), door('WS', 1.0, y=1.2, move='pull', amt=.5)], sfx=[('door_shake', 0, 3), ('latch', .2, -2)], mood='chase')
I('s2', 14, at(HV, [S([a('phuppi', 0, 0, 10, 'shock', pose='pointR')], C('MCU', 'phuppi.head', 'snap', 1, yaw=4), 1)]), gap=.25)
I('s2', 15, at(HV, [S([T('nani', 'fear', noblink=True)], C('INSERT', [1.95, .52, -.95], 'push', .7, yaw=-20, pitch=16, scale=1.0), .8, [KUR(rock=0)]), S([T('nani', 'fear', yaw=-16, yaw2=16, noblink=True, **{'from': .1, 'to': .5})], C('CU', 'nani.head', 'push', .9, yaw=-32), 1.3, [KUR(rock=0)])]), sfx=[('door_creak', .1, -14)], mood='dread')
I('s2', 16, at(HV, [S([a('inaya', 0, 0, 14, 'suspicious', gaze=[.5, 0])], C('MCU', 'inaya.head', 'push', .8, yaw=-6), 1)]), gap=.3)
I('s2', 17, at(HV, [S([T('nani', 'fear', yaw=18, yaw2=-14, noblink=True, **{'from': .0, 'to': .7})], C('ECU', 'nani.head', 'push', .8, yaw=-32, scale=1.15), 1, [KUR(rock=0)])]), gap=.35)
I('s2', 18, at(HV, [S([a('inaya', -.35, .1, 20, 'fear', gaze=[.5, 0]), a('ammi', .55, -.9, 10, 'fear', yaw=30), a('phuppi', 1.05, -1.0, -5, 'fear', yaw=30)], C('MS', 'inaya.head', 'push', .8, yaw=-4, dx=.18), 1)]), gap=.4)
zd = lambda **k: a('zara', .05, -1.05, k.pop('f', 172), 'calm', **k)
I('s2', 19, [door('WS', y=1.05, cast=[zd()], amt=1.2, scale=.9)], sfx=[('riser_el', 0, -8)], mood='silence')
I('s2', 20, door('MS', y=1.25, cast=[a('zara', -.22, -1.12, 96, 'calm')], yaw=14, amt=.8), gap=.35)
I('s2', 21, door('MCU', y=1.32, cast=[a('zara', -.20, -1.14, 92, 'smile')], yaw=10, amt=1, scale=1.05, props=[ST(.6, 1.0)]), gap=.5, mood='dread', sfx=[('breath', .2, -10)])
I('s2', 22, S([a('zara', 0, -.8, 24, 'calm', gaze=[.1, .4])], C('CU', 'zara.head', 'push', .8, yaw=6), 1, set='bluedoor'), gap=.05)
I('s2', 23, at(HV, [S([a('inaya', 0, 0, 0, 'shock', pose='reachFwd')], C('MCU', 'inaya.head', 'snap', 1.2), 1, fx=X(shake=1.6))]), gap=.45)
I('s2', 24, S([a('zara', 0, -.8, 10, [.2, .2, .75, .15, .02], noblink=True)], C('ECU', 'zara.head', 'push', .8), 1, set='bluedoor'), gap=.9, mood='silence')
I('s2', 25, [S([], C('INSERT', [0, .60, 0], 'push', .5, pitch=8, scale=.62), .7, [TABLE()], set=HV[0], setOpts=HV[1]), door('INSERT', 1.0, y=1.05, amt=1.2, scale=.7), S([a('inaya', 0, 0, 0, 'fear', noblink=True)], C('CU', 'inaya.head', 'push', 1), 1.1, set=HV[0], setOpts=HV[1])], sfx=[('latch', (1, .5), 3), ('heartbeat', .3, -4)], mood='silence', beds=[])
I('s2', 26, door('WS', y=1.2, doorOpen=[0, .55], amt=1, scale=.9), gap=.7, sfx=[('door_creak', .1, 0)], beds=[], mood='dread')

# ============================================================ s3  the guest
OD = ('bluedoor', {'open': 1})
kd = lambda e='smirk', **k: a('khala', k.pop('x', 0), k.pop('z', -.75), k.pop('f', 0), e, float=k.pop('fl', .55), **k)
I('s3', 0, at(OD, [S([kd('calm')], C('INSERT', [0, .16, -.7], 'craneUp', .4, pitch=4, scale=1.1), .9, flash=[.05]), S([kd('calm')], C('INSERT', [.02, .98, -.6], 'truck', 1, yaw=12), .8), S([kd('calm', noblink=True)], C('CU', 'khala.head', 'push', 1, pitch=-2), 1.0, fx=X(fin='fade')), S([kd('smirk', noblink=True)], C('WS', [0, 1.1, -.7], 'pull', .8, pitch=2, scale=.95), 1.3, flash=[.3])]), sfx=[('drone', 0, -8), ('drip', .6, -8), ('drip', (1, .3), -10), ('whispers', (2, 0), -12)], mood='dread')
I('s3', 1, at(OD, [S([kd('smile')], C('MCU', 'khala.head', 'push', .8, yaw=-6), 1)]), gap=.5)
I('s3', 2, at(HV, [S([a('ammi', 0, 0, 0, 'fear', emotion2=[0, 0, .75, 0, 0], noblink=True, **{'from': .1, 'to': .3})], C('CU', 'ammi.head', 'push', .7), 1.1), S([a('ammi', 0, 0, 0, [0, 0, .75, 0, 0], emotion2='grin', noblink=True, **{'from': .15, 'to': .5})], C('ECU', 'ammi.head', 'push', .8, scale=1.15), 1.0, fx=X(aberr=.6))]), sfx=[('sting', (1, .1), -10)], mood='silence')
I('s3', 3, at(HV, [S([a('ammi', 0, 0, 0, 'grin', noblink=True, pose='wide')], C('MS', 'ammi.head', 'push', .8), 1)]), gap=.4, mood='dread')
I('s3', 4, at(HV, [S([a('inaya', -.2, .1, 20, 'fear'), a('ammi', .3, -.25, 0, 'grin', noblink=True)], C('MCU', ['inaya.head', 'ammi.head'], 'push', .8, scale=1.1, yaw=-6), 1)]), gap=.35)
turn = [a('ammi', .0, -.3, 0, 'smile', yaw=-40, yaw2=0, noblink=True, **{'from': .2, 'to': .32}), a('phuppi', -.55, -.55, 0, 'calm', yaw=50, yaw2=4, noblink=True, **{'from': .2, 'to': .32}), a('abbu', .55, -.6, 0, 'smile', yaw=-50, yaw2=-3, noblink=True, **{'from': .2, 'to': .32}), a('zara', .98, -.35, -8, 'smile', yaw=-45, yaw2=-2, noblink=True, **{'from': .2, 'to': .32})]
I('s3', 5, at(HV, [S(turn, C('MS', [.22, 1.32, -.4], 'push', 1.1, scale=1.35), 1.5), S([a('inaya', 0, 0, 0, 'shock')], C('CU', 'inaya.head', 'pull', .7), .9)]), sfx=[('cloth', .55, -4), ('sting', (1, 0), -8)], mood='silence')
I('s3', 6, at(HV, [S([a('abbu', 0, 0, 0, 'smile', noblink=True)], C('CU', 'abbu.head', 'push', .8), 1)]), gap=.35, mood='dread')
I('s3', 7, at(HV, [S([a('inaya', 0, 0, 8, 'cry')], C('CU', 'inaya.head', 'push', .8, yaw=-6), 1)]), gap=.4)
SEAT2 = dict(phuppi=(-1.30, .05, 60, -.42), abbu=(-.86, -.56, 14, -.46), inaya=(-.34, -.62, 4, -.40), zara=(.16, -.58, -4, -.32), khala=(.68, -.58, -12, -.42), ammi=(1.28, .05, -60, -.42), nani=SEAT['nani'])
def T2(who, e='calm', **k): x, z, f, y = SEAT2[who]; k.setdefault('y', y); return a(who, x + k.pop('dx', 0), z + k.pop('dz', 0), f + k.pop('df', 0), e, **k)
K2 = lambda e='smirk', **k: T2('khala', e, float=k.pop('fl', .4), **k)
I('s3', 8, at(HV, [S([T2('phuppi', 'closed'), T2('abbu', 'smile'), T2('inaya', 'fear'), T2('zara', 'smile'), K2('smirk'), T2('ammi', 'grin')], C('WS', [0, .74, -.2], 'push', .7, pitch=10, scale=.98), 1, [TABLE()])]), gap=.35)
I('s3', 9, at(HV, [S([K2('smile')], C('MCU', 'khala.head', 'push', .8, yaw=-4), 1)]), gap=.35)
I('s3', 10, at(HV, [S([K2([.0, -.5, .9, .1, .02], noblink=True)], C('ECU', 'khala.head', 'push', .8, yaw=-10, scale=1.1), 1, light=dict(key=.5, face=1), fx=X(aberr=.4, flick=1))]), gap=.5, sfx=[('growl_el', 0, -14)])
I('s3', 11, at(HV, [S([T2('zara', 'grin', yaw=16, gaze=[.6, 0]), K2('smile', yaw=-20)], C('MS', ['zara.head', 'khala.head'], 'push', .8, scale=.95, yaw=-6), 1)]), gap=.3)
I('s3', 12, at(HV, [S([T2('zara', 'smile', yaw=18, gaze=[.6, .1]), K2('smirk', yaw=-24, gaze=[-.5, -.2], pose='reachR')], C('MCU', ['zara.head', 'khala.head'], 'push', .9, scale=1.2, yaw=2), 1)]), gap=.45, sfx=[('hair_slide', .1, -4)])
I('s3', 13, at(HV, [S([T2('inaya', 'suspicious', yaw=22, gaze=[.6, 0])], C('MCU', 'inaya.head', 'push', .8, yaw=12), 1)]), gap=.4)
I('s3', 14, at(HV, [S([K2('calm', noblink=True, yaw=-26)], C('MCU', 'khala.head', 'static', yaw=-26, scale=1.0), 1)]), gap=.6, mood='silence')
I('s3', 15, at(HV, [S([K2('smirk', noblink=True, yaw=-26, yaw2=-16)], C('ECU', 'khala.head', 'push', 1, yaw=-26, scale=1.05), 1, fx=X(aberr=.4))]), gap=.5, sfx=[('chain_tight', .3, -14)])
I('s3', 16, at(HV, [S([T2('inaya', 'fear', pitch=2, pitch2=-16, gaze=[.1, .9], **{'from': .2, 'to': .5})], C('MCU', 'inaya.head', 'push', .8, yaw=-8, pitch=-4), 1.1), S([T2('phuppi', 'closed', pitch=14, pose='clasp'), T2('abbu', 'smile')], C('MCU', 'phuppi.head', 'push', .7, yaw=36), .9)]), sfx=[('dhak', .4, 0)], mood='silence')
I('s3', 17, at(HV, [S([K2('calm', y=-.42, pos2=[.68, .02, -.62], noblink=True, fl=.5, **{'from': .0, 'to': .8}), T2('zara', 'smile'), T2('ammi', 'grin')], C('MS', [.62, 1.30, -.6], 'craneDown', .5, pitch=0, scale=1.45), .9, [TABLE()]), S([a('khala', 1.1, -.2, 40, 'calm', float=.6, pos2=[1.55, 0, -.55], noblink=True, **{'from': 0, 'to': 1})], C('INSERT', [1.3, .14, -.35], 'truck', .8, pitch=5, yaw=-10, scale=1.3), .9), S([T('nani', 'fear', noblink=True), a('khala', 1.02, -.98, 82, 'calm', float=.6, pos2=[1.30, 0, -.98], noblink=True, **{'from': 0, 'to': .9})], C('MWS', [1.58, 1.12, -1.0], 'push', 1, yaw=-4, pitch=2, scale=.95), 1.2, [KUR(rock=0)])]), sfx=[('cloth', .2, -10), ('drone', 0, -10), ('hair_slide', (1, 0), -8)], mood='dread')
nk = lambda ke, ne, **k: [T('nani', ne, noblink=True, **k), a('khala', 1.60, -.92, 60, ke, y=-.22, float=.5, pitch=8, noblink=True)]
I('s3', 18, at(HV, [S(nk('calm', 'fear'), C('MCU', ['khala.head', 'nani.head'], 'push', .8, yaw=-6, scale=1.15), 1, [KUR(rock=0)])]), gap=.35)
I('s3', 19, at(HV, [S([a('khala', 1.60, -.92, 40, 'sad', y=-.22, float=.5, noblink=True)], C('CU', 'khala.head', 'push', .8, yaw=22), 1)]), gap=.5)
I('s3', 20, at(HV, [S([T('nani', 'cry', noblink=True, tears=True)], C('CU', 'nani.head', 'push', .8, yaw=-28), 1, [KUR(rock=0)]), S([T('nani', [.1, .9, .6, -.4, .10], tears=True, noblink=True)], C('ECU', 'nani.head', 'push', .7, yaw=-36, scale=1.0), 1, [KUR(rock=0)])]), sfx=[('breath', .4, -14)], mood='sorrow')
I('s3', 21, at(HV, [S([a('khala', 1.60, -.92, 52, [-.1, -.6, .85, .1, .0], y=-.22, float=.6, noblink=True)], C('ECU', 'khala.head', 'push', .9, yaw=34, scale=1.1), 1, light=dict(key=.45, face=1), fx=X(aberr=.5))]), gap=.6, mood='dread')
I('s3', 22, at(HV, [S([a('inaya', 0, 0, 10, 'sad', gaze=[.5, 0])], C('MCU', 'inaya.head', 'push', .8, yaw=-6), 1)]), gap=.45)
PH = lambda photo, frame='MS', w=1, scale=.72, **k: S([], C(frame, [k.pop('x', 0), k.pop('y', 1.62), -1.0], k.pop('move', 'push'), k.pop('amt', 1), pitch=0, yaw=k.pop('yaw', 0), scale=scale, roll=k.pop('roll', 0)), w, [dict(type='tasveer', pos=[0, 1.62, -1.0], photo=photo, w=.96, h=.54), dict(type='deewar', pos=[0, 1.62, -1.03])], set='kamra', light=dict(hemi=.9, key=1.0, face=1.1), **k)
I('s3', 23, PH('six', scale=.95), gap=.35)
I('s3', 24, PH('six', scale=.62, amt=.7), gap=.4)
I('s3', 25, [PH('six', 'CU', 1, .62, x=-.18, move='truck', amt=3), PH('six', 'CU', 1, .62, x=.18, move='truck', amt=3)], sfx=[('clock', 0, -8)], mood='silence')
I('s3', 26, PH('seven', 'CU', 1, .85, x=-.30, y=1.67, amt=1.2, fx=X(flick=1)), pre=.1, gap=.45, sfx=[('heartbeat', 0, -2)], mood='silence')
LIVE = [a('khala_asli', .26, -.95, 0, 'calm', yaw=-24, yaw2=0, y=-.02, float=.5, noblink=True, emotion2='jabra', **{'from': .1, 'to': .45}), a('inaya', -.20, -.75, 0, [.1, .1, .62, .3, 0], noblink=True)]
FRM = lambda **k: dict(type='aaina', pos=[0, 1.45, -.4], w=1.05, h=.75, oval=0, wall='plain', back='#6a5a44', lit=1.5, light='#ffd0a0', lamp=3, spots=0, **k)
I('s3', 27, at(HV, [S(LIVE, C('MCU', [.05, 1.47, -.4], 'snap', 1, scale=1.05), 1, [FRM()], fx=X(sepia=1, hit=[.05], aberr=1.2, fin='flash')), S([a('khala_asli', .10, -.62, 0, 'jabra', y=-.02, float=.6, noblink=True)], C('ECU', 'khala_asli.head', 'push', 1, scale=1.1), .8, [], fx=X(sepia=.6, hit=[.0], aberr=2))]), sfx=[('jumpscare', 0, 3), ('scream', (1, -.2), -8)], mood='chase')
I('s3', 28, at(HV, [S([a('khala_asli', .10, -.62, 0, 'jabra', y=-.02, float=.6, noblink=True, pitch=0, pitch2=6)], C('ECU', 'khala_asli.head', 'push', .8, scale=1.0), 1, fx=X(sepia=.5, aberr=1))]), pre=.1, gap=.6, mood='silence')

# ============================================================ s3b  the kitchen
PL = dict(rh=[-.10, 1.03, .47], lh=[.10, 1.03, .47], rf=[.5, -.5, .7], lf=[-.5, -.5, .7], rp=[.6, 0, -.5], lp=[-.6, 0, -.5], curl=.5)
PL2 = dict(rh=[-.05, 1.01, .49], lh=[.13, 1.05, .45], rf=[.7, -.4, .5], lf=[-.5, -.5, .7], rp=[.6, 0, -.5], lp=[-.6, 0, -.5], curl=.55)
KS = ('bawarchi', {})
I('s3b', 0, at(('bawarchi', {'island': 1}), [S([a('phuppi', -.18, -1.45, 0, 'fear', pose=PL, pose2=PL2, pitch=16, y=-.02)], C('INSERT', [-.18, 1.08, -.98], 'push', .7, pitch=26, yaw=16, scale=1.0), 1, [dict(type='plate', held='phuppi', hand='L', grip=True, scale=.8, off=[-.07, .05, .06], rot=[25, 20, 70])], fx=X(fin='fade')),
    S([a('phuppi', -.18, -1.45, 0, 'fear', pose=PL2, pose2=PL, pitch=12, y=-.02)], C('MS', 'phuppi.head', 'push', .7, yaw=12, scale=1.05), 1.1)]), sfx=[('wash', 0, 0)], mood='suspense')
kp = lambda pe='fear', ie='fear', **k: [a('phuppi', .26, -.25, k.pop('pf', -24), pe, **k), a('inaya', -.26, -.10, 34, ie)]
I('s3b', 1, at(KS, [S(kp(gaze=[-.2, -.4]), C('MS', ['inaya.head', 'phuppi.head'], 'push', .8, scale=.95), 1)]), gap=.35, sfx=[('wash', 0, -10)])
I('s3b', 2, at(KS, [S([a('phuppi', .1, -.2, 14, 'fear', yaw=-6, yaw2=12, gaze=[.4, -.3])], C('CU', 'phuppi.head', 'push', .8, yaw=4), 1)]), gap=.35)
I('s3b', 3, at(KS, [S([a('inaya', -.1, -.1, 24, 'suspicious')], C('CU', 'inaya.head', 'push', .8, yaw=10), 1)]), gap=.3)
I('s3b', 4, at(KS, [S([], C('INSERT', [0, .26, .0], 'static', pitch=16, scale=1.25), 1, [dict(type='thaali', t=.10, y=.62)], fx=X(hit=[.46])), S([a('inaya', -.06, .05, 24, 'shock'), a('phuppi', .20, -.10, -34, 'fear', pose=dict(rh=[-.12, 1.33, .40], rf=[.1, .5, .8], rp=[.2, .8, -.5], curlR=.12))], C('MCU', ['inaya.head', 'phuppi.head'], 'snap', .8, scale=1.1), 1.1)]), sfx=[('plate_break', .46, 3), ('gasp', (1, .05), -8)], mood='chase')
I('s3b', 5, at(KS, [S([a('inaya', -.06, .05, 24, 'shock', mute=True), a('phuppi', .20, -.10, -20, 'fear', pose=dict(rh=[-.12, 1.33, .40], rf=[.1, .5, .8], rp=[.2, .8, -.5], curlR=.12))], C('CU', 'phuppi.head', 'push', .8, yaw=-6), 1)]), gap=.6, mood='silence')
LT = lambda **k: dict(type='lat', path=[[2.26, .03, .55], [1.85, .02, .62], [1.45, .02, .42], [1.05, .02, .60], [.70, .02, .45], [.45, .10, .50]], floor=.004, flat=.5, lift=.05, r=.040, n=200, thick=1.3, **k)
I('s3b', 6, at(KS, [S([], C('INSERT', [2.05, .10, .55], 'push', .8, yaw=-66, pitch=10, scale=.9), 1, [LT(grow=[[0, .04], [2.2, .42]])], light=dict(hemi=2.3, key=1.6, face=2.4)), S([], C('INSERT', [1.25, .08, .52], 'pull', .7, yaw=-48, pitch=12, scale=1.25), 1.3, [LT(grow=[[0, .40], [1.7, .92], [3, .92]], wig=.03)], light=dict(hemi=2.3, key=1.6, face=2.4)), S([a('phuppi', .14, -.2, -10, 'fear', noblink=True, gaze=[.6, -.6]), a('inaya', -.20, -.05, 10, 'shock', noblink=True, gaze=[.6, -.6])], C('MCU', ['inaya.head', 'phuppi.head'], 'push', .7, scale=1.2), 1), S([], C('INSERT', [1.6, .08, .52], 'push', .5, yaw=-60, pitch=10, scale=1.2), .9, [LT(grow=[[0, .92], [.3, .92], [1.4, .0]], wig=.03)], light=dict(hemi=2.3, key=1.6, face=2.4))]), sfx=[('hair_slide', 0, 2), ('heartbeat', (1, 0), -4), ('hair_slide', (3, 0), 2)], mood='silence')
I('s3b', 7, at(KS, [S([a('phuppi', .16, -.15, -26, 'fear', pose=dict(rh=[-.16, 1.12, .44], rf=[-.1, 0, 1], rp=[.6, .6, 0], curlR=.5)), a('inaya', -.16, .0, 30, 'fear')], C('MCU', ['inaya.head', 'phuppi.head'], 'push', .8, scale=1.15), 1)]), gap=.4, mood='dread')
I('s3b', 8, at(KS, [S([a('phuppi', 0, -.1, -6, [.2, .5, .8, -.2, .02], noblink=True)], C('CU', 'phuppi.head', 'push', 1, scale=.95), 1)]), gap=.7)

# ============================================================ s4  the mirror
KM = ('kamra', {})
sis = lambda ie, ze, **k: [a('inaya', -.24, .05, 34, ie, **k), a('zara', .24, .0, -26, ze)]
I('s4', 0, at(KM, [S(sis('fear', 'calm'), C('MS', ['inaya.head', 'zara.head'], 'push', .8, scale=1.0), 1, fx=X(fin='fade'))]), gap=.3, mood='suspense', sfx=[('clock', 0, -12)])
I('s4', 1, at(KM, [S([a('zara', .05, 0, -10, [0, .1, .38, .2, 0])], C('MCU', 'zara.head', 'push', .8, yaw=-4), 1)]), gap=.3)
I('s4', 2, at(KM, [S([a('inaya', 0, 0, 16, 'suspicious')], C('MCU', 'inaya.head', 'push', .8, yaw=6), 1)]), gap=.45)
I('s4', 3, at(KM, [S([a('zara', 0, 0, -8, 'smile')], C('CU', 'zara.head', 'push', .6, yaw=-4), 1)]), gap=.7)
I('s4', 4, at(KM, [S([a('zara', 0, 0, -8, 'smile', emotion2=[.1, .5, .72, -.05, .02], noblink=True, gaze=[.4, .5], **{'from': .05, 'to': .5})], C('ECU', 'zara.head', 'push', .8, yaw=-2, scale=1.15), 1, fx=X(aberr=.5))]), gap=.5, mood='silence', sfx=[('ghostwind', 0, -14)])
I('s4', 5, at(KM, [S([a('inaya', 0, 0, 12, 'cry')], C('CU', 'inaya.head', 'push', .8, yaw=6), 1)]), gap=.4, mood='sorrow')
I('s4', 6, at(KM, [S(sis('sad', 'calm', pose='reachFwd'), C('MCU', ['inaya.head', 'zara.head'], 'push', .8, scale=1.2), 1)]), gap=.35)
I('s4', 7, at(KM, [S([a('zara', .1, 0, -14, 'closed', pitch=6)], C('MCU', 'zara.head', 'push', .6, yaw=-6), 1)]), gap=.4)
I('s4', 8, S([a('abbu', 0, -1.35, 0, [.0, .5, .5, -.1, 0], pose=dict(rh=[-.20, 1.04, .34], rf=[.1, -.1, 1], rp=[1, 0, 0], curlR=.8))], C('MWS', [0, 1.15, -1.3], 'push', .8, scale=.95, pitch=2), 1, [dict(type='lamp', held='abbu', off=[0, -.02, .02], scale=.95)], set='galiyara', setOpts={'lit': 4}), sfx=[('door_creak', 0, -6)], mood='sorrow')
ab = lambda e, **k: [a('abbu', 0, -1.2, 0, e, **k)]
I('s4', 9, S(ab([.0, .5, .5, .1, 0]), C('MCU', 'abbu.head', 'push', .8, yaw=6), 1, set='galiyara', setOpts={'lit': 4}), gap=.4)
I('s4', 10, at(KM, [S([a('inaya', 0, 0, 10, [.05, .4, .7, .2, 0], pose='choti')], C('MCU', 'inaya.head', 'push', .8, yaw=4), 1)]), gap=.35)
I('s4', 11, S(ab('smile'), C('CU', 'abbu.head', 'push', .7, yaw=-4), 1, set='galiyara', setOpts={'lit': 4}), gap=.8, music=1)
I('s4', 12, S(ab([.0, .3, .6, .1, 0], emotion2=[.2, .8, .75, -.15, .02], noblink=True, gaze=[.4, -.4], **{'from': .1, 'to': .5}), C('ECU', 'abbu.head', 'push', .8, scale=1.2), 1, set='galiyara', setOpts={'lit': 3}, light=dict(hemi=.8, key=.8, face=1.0), fx=X(aberr=.5)), gap=.6, mood='silence')
I('s4', 13, at(KM, [S([a('inaya', 0, 0, 10, 'fear', gaze=[.1, .1])], C('CU', 'inaya.head', 'push', .9, yaw=4), 1)]), gap=.4)
I('s4', 14, S(ab([.0, .4, .45, .05, 0], yaw=0, yaw2=26, pitch2=8), C('MCU', 'abbu.head', 'pull', .8), 1, set='galiyara', setOpts={'lit': 3}, light=dict(hemi=.8, key=.8, face=1.0)), gap=.45, mood='sorrow')
I('s4', 15, at(KM, [S([a('inaya', 0, 0, 0, 'cry', tears=True)], C('CU', 'inaya.head', 'push', .8), 1)]), gap=.5)
BED = lambda who, e='closed', **k: a(who, k.pop('x', -1.25), -1.05, 0, e, y=.93, pose=dict(lean=-1.50, rh=[-.10, 1.0, .20], lh=[.10, 1.02, .20], rf=[.8, -.3, .1], lf=[-.8, -.3, .1], rp=[.1, .1, -1], lp=[-.1, .1, -1]), **k)
RZ = dict(type='razai', pos=[-1.25, .99, -1.40])
I('s4', 16, at(KM, [S([], C('INSERT', [-.52, .30, -1.1], 'push', .8, pitch=8, scale=1.0), 1, fx=X(dim=[0, 2.6])), S([], C('EWS', [-.2, 1.2, -1.6], 'push', .8, scale=.58, pitch=4), 1, light=dict(hemi=.55, key=.12, face=.3, rim=.9)), S([BED('inaya', 'closed', pitch=22)], C('CU', [-1.25, 1.06, -2.50], 'push', .7, pitch=66, yaw=18, scale=1.5), 1.1, [RZ], light=dict(hemi=.6, key=.15, face=.5))]), sfx=[('clock', 0, 2), ('khrr', (1, 1.3), -6), ('khrr2', (2, .4), -3), ('khrr', (2, 1.5), 0)], mood='silence')
I('s4', 17, at(KM, [S([BED('inaya', 'closed', emotion2='shock', pitch=22, **{'from': .1, 'to': .3})], C('ECU', [-1.25, 1.08, -2.50], 'push', .8, pitch=62, yaw=10, scale=1.6), 1, [RZ], light=dict(hemi=.6, key=.18, face=.6))]), gap=.4, mood='dread')
I('s4', 18, at(KM, [S([], C('MS', [-1.25, .95, -2.2], 'truck', 1.5, pitch=18, yaw=24, scale=1.1), 1, [dict(type='razai', pos=[-1.25, .885, -1.35], empty=1)], light=dict(hemi=.7, key=.2, face=.6))]), gap=.5)
KZ = lambda ke='smirk', ze='closed', fl=.55, pose=KB, pose2=KB2, **k: [a('zara', 0, .24, 0, ze, pose='clasp'), a('khala', .07, -.18, 0, ke, y=.08, pitch=k.pop('pitch', 14), roll=6, float=fl, pose=pose, pose2=pose2, noblink=True, **{'from': .1, 'to': .9, **k})]
nl = dict(hemi=.8, key=.35, face=.9)
I('s4', 19, at(KM, [S(KZ('calm'), C('MWS', [.05, 1.12, 0], 'push', .8, yaw=10, scale=1.1), 1.1, [comb('khala')], light=nl), S(KZ('calm', pose=KB2, pose2=KB), C('CU', 'zara.head', 'push', .6, yaw=-14, dx=-.10, scale=1.2), .8, [comb('khala')], light=nl), S([a('inaya', 0, 0, -10, 'shock', noblink=True, pose='hideEyes')], C('CU', 'inaya.head', 'push', .8, yaw=-4), .8, light=nl)]), sfx=[('khrr', .35, 2), ('khrr2', 1.4, 0), ('khrr', (1, .2), 2), ('drone', 0, -10)], mood='dread')
I('s4', 20, at(KM, [S(KZ('closed'), C('MCU', ['zara.head', 'khala.head'], 'orbit', .8, scale=1.15), 1, [comb('khala')], light=nl)]), gap=.6)
I('s4', 21, at(KM, [S([a('inaya', 0, 0, -10, 'cry')], C('MCU', 'inaya.head', 'push', .8, yaw=-4), 1, light=nl)]), gap=.4)
I('s4', 22, at(KM, [S(KZ('smile', pitch=4), C('MCU', 'khala.head', 'push', .8, yaw=4), 1, [comb('khala')], light=nl)]), gap=.45)
I('s4', 23, at(KM, [S([a('inaya', 0, 0, -10, 'fear')], C('CU', 'inaya.head', 'push', .8, yaw=-6), 1, light=nl)]), gap=.45)
I('s4', 24, at(KM, [S(KZ('smirk', pitch=2), C('CU', 'khala.head', 'push', .9, yaw=-4), 1, [comb('khala')], light=nl)]), gap=.6, sfx=[('hair_slide', .3, -2)])
MR = dict(type='aaina', pos=[.72, 1.42, -.75], rot=[0, -8, 0], w=.56, h=.86, oval=0, stand=1, deep=1.3, lit=6.5, inner='#3a443e')
MRK = lambda e='jabra', **k: a('khala_asli', .62, -1.42, 0, e, y=-.02, float=.25, noblink=True, **k)
I('s4', 25, at(KM, [S([*KZ('calm', pitch=16), MRK('calm', yaw=0)], C('MS', [.34, 1.30, -.1], 'push', .8, scale=1.15), 1.2, [comb('khala'), MR], light=nl), S([a('khala_asli', 0, -1.25, 0, 'jabra', y=-.02, float=.5, noblink=True, yaw=-26, yaw2=0, **{'from': .05, 'to': .35})], C('MCU', [0, 1.50, -.6], 'push', 1, scale=.88, pitch=0), 1, [dict(type='aaina', pos=[0, 1.50, -.6], w=.70, h=.92, oval=0, lit=5)], light=nl, fx=X(hit=[.35], aberr=.8))]), sfx=[('riser_el', (1, -2.2), -8), ('jumpscare', (1, .2), -4)], mood='silence')
I('s4', 26, at(KM, [S([a('khala_asli', 0, -1.25, 0, 'jabra', y=-.02, float=.6, noblink=True, pose=LOW, pose2={**CHUP, 'lh': [.34, .95, .16]}, **{'from': .1, 'to': .6})], C('MCU', [0, 1.48, -.6], 'push', .8, scale=.95, pitch=0), 1.2, [dict(type='aaina', pos=[0, 1.50, -.6], w=.70, h=.92, oval=0, lit=5)], light=nl, fx=X(aberr=.5)), S(KZ('smirk', pitch=12, pose=dict(KB, lh=[.05, 1.24, .42], lf=[-.9, .1, .1], lp=[0, .1, -1], curlL=.4), pose2=None), C('INSERT', [-.08, 1.20, .40], 'push', .6, scale=1.0), 1, [comb('khala')], light=nl)]), sfx=[('breath', .2, 0), ('khrr', (1, .3), 0)], mood='silence')
I('s4', 27, at(KM, [S(KZ('calm', pitch=2), C('CU', 'khala.head', 'push', .8, yaw=0), 1, [comb('khala')], light=nl)]), gap=.5, mood='dread')
I('s4', 28, at(KM, [S([a('inaya', 0, 0, 0, 'angry')], C('CU', 'inaya.head', 'push', 1), 1, light=nl)]), gap=.5)
I('s4', 29, at(KM, [S(KZ('calm', pitch=0, pose2=None), C('INSERT', [-.22, 1.22, .40], 'push', .6, scale=.9, yaw=-10), .8, [comb('khala')], light=nl), S([], C('INSERT', [-.52, .32, -1.1], 'push', .8, pitch=8, scale=.9), .8, fx=X(dim=[.1, .7])), S([], C('MS', [0, 1.2, 0], 'static'), 1.2, light=dict(hemi=.02, key=0, face=0, rim=.05), fx=X(black=1))]), sfx=[('ghostwind', (1, .1), -6), ('breath', (2, -.6), 2)], mood='silence')
I('s4', 30, at(KM, [S([], C('MS', [0, 1.2, 0], 'static'), 1, light=dict(hemi=.02, key=0, face=0, rim=.05), fx=X(black=1))]), gap=.35, mood='silence')
KAT = lambda e='jabra', **k: a('khala_asli', k.pop('x', .16), k.pop('z', -.10), k.pop('f', -6), e, float=1, noblink=True, **{'pose': LOW, **k})
I('s4', 31, at(KM, [S([a('inaya', -.26, .22, 40, 'shock', noblink=True), KAT(pose=CLAW, f=-22)], C('MS', [0, 1.40, .1], 'snap', 1.1, scale=1.05), 1.3, flash=[.0, .35], fx=X(hit=[0], aberr=2, fin='flash')), S([KAT(x=0, f=0)], C('ECU', 'khala_asli.head', 'push', 1), .8, flash=[.05], fx=X(aberr=1.5, hit=[0]))]), sfx=[('jumpscare', 0, 4), ('scream', 0, 0), ('thunder', 0, 0)], mood='chase')
I('s4', 32, at(KM, [S([a('inaya', -.30, .22, 40, 'shock', noblink=True), KAT([.3, .9, .85, -.3, .1], f=-20, pose=dict(LOW, lh=[.20, 1.10, .44], lf=[-.3, .2, 1], lp=[-.2, .6, 0]))], C('MCU', ['inaya.head', 'khala_asli.head'], 'push', .9, scale=1.2), 1, light=dict(hemi=1.1, key=.2, face=.9), fx=X(aberr=.6)), S([KAT([.3, 1, .9, -.4, .1], x=0, f=0)], C('CU', 'khala_asli.head', 'push', 1), 1.1, light=dict(hemi=1.0, key=.2, face=1.0), fx=X(aberr=.8))]), pre=.2, gap=.5)
I('s4', 33, at(KM, [S([a('inaya', 0, .1, 0, 'shock')], C('MWS', [0, 1.1, 0], 'pull', .8), .8, flash=[.02], light=dict(hemi=.8, key=.4, face=.6), fx=X(fin='flash')), S([BED('zara', 'closed', pitch=22)], C('MS', [-1.25, 1.0, -2.2], 'push', .8, pitch=56, yaw=24, scale=1.0), 1, [RZ], light=dict(hemi=.8, key=.4, face=.6)), S([], C('MWS', [0, .9, -3.1], 'push', .6, pitch=20, scale=1.0), 1.2, [chain(len=4.2, stairs=1, pins=[dict(at=0, keys=[[0, -.1, 1.75, -4.4], [1.8, .1, .25, -2.2]])], init=[[-.1, 1.8, -4.4], [.0, 1.82, -4.7], [.2, 1.80, -5.0], [.8, 1.8, -5.2]])], set=HV[0], setOpts=HV[1], light=dict(hemi=.7, key=.3))]), sfx=[('gasp', .1, -4), ('chain_stairs', (2, -.7), 2)], mood='suspense')
I('s4', 34, at(KM, [S([a('inaya', 0, 0, 0, 'shock', noblink=True)], C('ECU', 'inaya.head', 'snap', .8, scale=1.1), 1, light=nl)]), gap=.6)

# ============================================================ s5  mera naam kya hai
stairL = dict(hemi=.75, key=.55, face=1.0)
SH = dict(type='joote', held='abbu', off=[.0, .10, .03], grip=False)
SIT = lambda e, **k: a('abbu', .0, -1.78, k.pop('f', 0), e, y=-.44, **{'pose': 'offer', **k})
HV5 = HV
I('s5', 0, at(HV5, [S([a('inaya', .55, .3, 205, 'fear', pose='reachFwd'), SIT([.0, .3, .6, 0, 0], pitch=18)], C('WS', [.1, 1.00, -1.2], 'push', .6, scale=1.16, pitch=3), 1, light=stairL, fx=X(fin='whip'))]), gap=.4, mood='suspense', sfx=[('run_steps', 0, -8)])
I('s5', 1, at(HV5, [S([SIT([.1, .4, .7, 0, 0], pitch=14, pitch2=-2)], C('MCU', 'abbu.head', 'push', .8), 1, light=stairL)]), gap=.6, mood='silence')
I('s5', 2, at(HV5, [S([a('inaya', 0, 0, 0, 'fear', pose='dil', pitch=8)], C('MCU', 'inaya.head', 'push', .8, pitch=-4), 1, light=stairL)]), gap=.5)
I('s5', 3, at(HV5, [S([SIT([.1, .5, .7, 0, 0], emotion2='smile', noblink=True, **{'from': .4, 'to': .8})], C('CU', 'abbu.head', 'push', .8, yaw=4), 1, light=stairL)]), gap=.5, mood='sorrow', music=1)
I('s5', 4, at(HV5, [S([SIT([.0, .4, .5, .0, 0], pitch=20)], C('MS', [0, .80, -1.55], 'push', .8, pitch=8), 1, [SH], light=stairL)]), gap=.4)
I('s5', 5, at(HV5, [S([SIT([.1, .6, .6, -.1, 0], pitch=16)], C('INSERT', [0, .66, -1.38], 'push', .8, pitch=22, yaw=8, scale=.95), .9, [SH], light=stairL), S([SIT([.1, .7, .6, -.1, 0], pitch=12)], C('CU', 'abbu.head', 'push', .6, yaw=-6), 1, light=stairL)]), gap=.5)
I('s5', 6, at(HV5, [S([a('inaya', 0, 0, 0, 'cry', tears=True, pitch=8)], C('CU', 'inaya.head', 'push', .8, pitch=-3), 1, light=stairL)]), gap=.5)
I('s5', 7, at(HV5, [S([SIT([.0, .6, .5, 0, 0], pitch=22, pose=dict(lh=[.09, 1.06, .40], rh=[-.05, 1.16, .44], lf=[-.2, 0, 1], rf=[.3, -.6, .6], lp=[0, 1, 0], rp=[0, -.6, -.6], curlL=.3, curlR=[.05, .8, .8, .8]), pose2=dict(lh=[.09, 1.06, .40], rh=[.03, 1.15, .46], lf=[-.2, 0, 1], rf=[.3, -.6, .6], lp=[0, 1, 0], rp=[0, -.6, -.6], curlL=.3, curlR=[.05, .8, .8, .8]))], C('INSERT', [0, .70, -1.36], 'push', .7, pitch=18, yaw=-10, scale=.9), 1, [SH], light=stairL)]), sfx=[('clock', 0, -6)], mood='sorrow')
I('s5', 8, at(HV5, [S([SIT([.2, 1, .75, -.2, .02], pitch=-6, noblink=True)], C('CU', 'abbu.head', 'push', 1, pitch=2), 1, light=stairL)]), pre=.2, gap=.8, mood='silence')
I('s5', 9, at(HV5, [S([a('inaya', .66, -1.00, 232, 'cry', y=-.46), SIT([.1, .8, .65, -.15, 0])], C('MS', [.26, .93, -1.5], 'push', .7, yaw=-4, scale=1.12), 1, light=stairL)]), gap=.5, mood='sorrow')
I('s5', 10, at(HV5, [S([a('inaya', 0, -.9, 0, 'cry', tears=True, y=-.30)], C('CU', 'inaya.head', 'push', .8, yaw=-4), 1, light=stairL)]), gap=.5)
I('s5', 11, at(HV5, [S([], C('MWS', [0, 2.2, -4.7], 'push', 1.2, pitch=-12, scale=.95), 1, light=dict(hemi=.55, key=.25, face=.3), fx=X(flick=1)), S([a('inaya', 0, -.9, 0, 'cry', emotion2='shock', y=-.30, pitch=0, pitch2=-10, gaze=[0, .8], noblink=True, **{'from': .1, 'to': .4})], C('CU', 'inaya.head', 'push', .8), 1, light=stairL)]), sfx=[('chain_tight', .3, 0), ('riser_el', (1, -.6), -10)], mood='silence')
I('s5', 12, at(HV5, [S([a('inaya', 0, -.9, 0, 'shock', y=-.30, pose='hideEyes', noblink=True)], C('ECU', 'inaya.head', 'push', .9, scale=1.3), 1, light=stairL)]), gap=.6, mood='silence', sfx=[('heartbeat', 0, -4)])
KU = lambda e='jabra', **k: a('khala_asli', k.pop('x', 0), k.pop('z', -4.72), k.pop('f', 0), e, y=k.pop('y', 1.78), float=1, noblink=True, **{'pose': LOW, **k})
HANG = lambda L=2.0, **k: chain(len=L, stairs=1, pins=[dict(at=0, to='khala_asli.handR')], init=[[-.3, 2.8, -4.5], [-.32, 1.9, -4.35], [-.2, 1.5, -3.9], [0, 1.1, -3.4]], **k)
I('s5', 13, at(HV5, [S([KU()], C('MWS', [0, 2.72, -4.7], 'push', 1.0, pitch=-12, scale=1.30), 1, [HANG()], light=dict(hemi=.9, key=.35, face=.6), flash=[.0], fx=X(aberr=.8, flick=1))]), pre=.1, gap=.6, sfx=[('laugh', .1, -2), ('thunder', 0, -4)], mood='chase')

# ============================================================ s6  zanjeer
att = dict(hemi=.95, key=.55, face=.9)
FALL = chain(len=5.2, stairs=1, drag=.998, pins=[dict(at=0, to='khala_asli.handR')], init=[[-.3, 2.8, -4.5], [-.25, 2.2, -4.35], [-.1, 1.95, -4.2], [.15, 1.80, -4.25], [.1, 1.9, -4.0], [-.1, 1.75, -3.8]], settle=0, push=[0, 0, 1.5])
I('s6', 0, at(HV, [S([KU(pose=dict(LOW, rh=[-.34, 1.12, .30]))], C('EWS', [0, 1.55, -3.4], 'push', .8, pitch=-4, scale=.70), 1.1, [FALL], light=att), S([KU()], C('MS', [.05, .75, -2.9], 'craneDown', .8, pitch=8, scale=1.05), 1, [chain(len=4.2, stairs=1, drag=.998, pins=[dict(at=0, to=[-.2, 1.9, -4.3])], init=[[-.2, 1.9, -4.3], [-.15, 1.65, -3.9], [-.05, 1.45, -3.6], [0, 1.25, -3.3], [.05, 1.15, -3.1]], settle=0, push=[0, 0, 3])], light=att), S([a('inaya', -.18, .05, 20, 'shock', y=0), a('abbu', .25, -.05, -10, 'fear')], C('MCU', ['inaya.head', 'abbu.head'], 'push', .8, pitch=4, scale=1.15), .8, light=att)]), sfx=[('chain_stairs', -.3, 4), ('chain_stairs', (1, -.2), 2)], mood='chase')
I('s6', 1, at(HV, [S([a('abbu', .10, .10, 0, 'angry', pose='wide'), a('inaya', -.12, -.32, 10, 'shock')], C('MS', ['abbu.head', 'inaya.head'], 'snap', 1, scale=1.05), 1, light=att, fx=X(shake=1.5))]), gap=.3)
SW = chain(len=3.0, pins=[dict(at=0, to='khala_asli.handR'), dict(at=1, keys=[[0, -1.3, 2.3, -.9], [.35, -.9, 2.8, .2], [.60, .5, 2.0, 1.3], [.85, 1.5, .9, .9]], till=.85)], init=[[-.4, 1.8, -.5], [-.8, 2.1, -.8], [-1.3, 2.3, -.9]])
I('s6', 2, at(HV, [S([a('khala_asli', 0, -.5, 6, 'jabra', float=1, noblink=True, pose=WHIP0, pose2=WHIP1, **{'from': .15, 'to': .55})], C('MWS', [0, 1.25, -.4], 'push', 1.2, pitch=-3, scale=1.1), 1.0, [SW], light=att, fx=X(shake=1.2, hit=[.55])),
    S([], C('MS', [0, 1.1, 0], 'static', scale=1.0), .55, [dict(type='mez'), dict(type='lamp', pos=[0, .95, 0]), chain(len=2.6, pins=[dict(at=0, keys=[[0, -2.7, 3.0, -.5], [.50, -2.1, 2.75, -.4], [.93, -.05, 1.20, .10]])], init=[[-2.7, 3.0, -.5], [-3.3, 3.1, -.6], [-4.1, 3.0, -.7]], settle=0)], light=att, fx=X(shake=2)),
    S([], C('MS', [0, 1.1, 0], 'pull', .8, scale=1.0), .6, [dict(type='mez'), dict(type='phatna', at=[0, 1.05, 0], t=.0), chain(len=2.6, pins=[dict(at=0, keys=[[0, .1, 1.2, .2], [.3, 1.7, .6, .6]])], init=[[.1, 1.2, .2], [-.6, 1.7, .1], [-1.6, 2.2, 0]], settle=0)], light=dict(hemi=1, key=.5), flash=[0], fx=X(hit=[0], aberr=1.5, shake=3)),
    S([a('abbu', .22, -.05, -30, 'shock', pose=GRAB, pos2=[.62, 0, -.1], **{'from': .05, 'to': .6}), a('inaya', -.18, .10, 40, 'shock', pos2=[.30, 0, .10], **{'from': .05, 'to': .6})], C('MS', [.2, 1.25, 0], 'truck', 1.5, scale=1.1), .8, light=att, fx=X(shake=2.5)),
    S([a('khala_asli', 0, -.9, 0, 'jabra', float=1, noblink=True, pose=CLAW)], C('CU', 'khala_asli.head', 'snap', 1.1), .7, light=att, fx=X(aberr=1.5, shake=1.5))]), sfx=[('vaar', (0, .35), 0), ('vaar', (2, -.50), 5), ('lantern_burst', (2, 0), 4), ('scream', (4, -.5), -2), ('chain_rush', (3, 0), 0)], mood='chase')
I('s6', 3, at(HV, [S([a('abbu', 0, .1, -14, 'shock')], C('CU', 'abbu.head', 'snap', 1), 1, light=att, fx=X(shake=2))]), gap=.15)
run_ = lambda who, x, z, f, e='shock', st=2.6, **k: a(who, x, z, f, e, **{'pose': dict(step=st, lift=0, lean=.16, rh=[-.22, 1.05, .32], lh=[.24, 1.02, -.10]), **k})
CR = lambda x0, z0, x1, z1, T=1.4, L=2.6, **k: chain(len=L, floor=.02, pins=[dict(at=0, keys=[[0, x0, .06, z0], [T, x1, .06, z1]])], init=[[x0, .05, z0], [x0 + .3, .02, z0 - .8], [x0 - .2, .02, z0 - 1.7], [x0 + .1, .02, z0 - 2.6]], **k)
I('s6', 4, [S([run_('abbu', .25, -1.6, 6, pos2=[.25, 0, -.4], **{'from': 0, 'to': 1}), run_('inaya', -.25, -1.3, -4, pos2=[-.25, 0, -.1], **{'from': 0, 'to': 1})], C('MWS', [0, 1.0, -.9], 'pull', 1, scale=1.05), 1, set='galiyara', setOpts={'lit': 3}, fx=X(shake=3, fin='whip')),
    S([run_('inaya', 0, -.8, 0, pos2=[0, 0, .1], **{'from': 0, 'to': 1})], C('INSERT', [0, .20, -.3], 'pull', .8, pitch=6, scale=1.1), .7, set='galiyara', setOpts={'lit': 3}, fx=X(shake=3.5)),
    S([], C('INSERT', [0, .12, -.6], 'push', 1, pitch=10, scale=1.5), .8, [CR(-.3, -2.2, .35, .9, L=3.2)], set='galiyara', setOpts={'lit': 3}, fx=X(shake=3)),
    S([a('khala_asli', 0, -3.6, 0, 'jabra', float=1, noblink=True, pose=CLAW, pos2=[0, .05, -1.5], **{'from': 0, 'to': 1})], C('MS', [0, 1.35, -1.6], 'static', scale=1.15), 1.0, set='galiyara', setOpts={'lit': 3}, fx=X(shake=2.5, aberr=1, hit=[1.0])),
    S([run_('abbu', .3, -.6, -40), run_('inaya', -.1, -.4, -36, yaw=50)], C('MCU', ['inaya.head', 'abbu.head'], 'truck', 2.5, scale=1.3), .8, set=HV[0], setOpts=HV[1], light=att, fx=X(shake=3, fout='whip'))], sfx=[('run_steps', 0, 3), ('chain_rush', (2, -2.2), 3), ('growl_el', (3, 0), 1), ('run_steps', (4, 0), 1)], mood='chase', beds=[('rain_inside', .2)])
I('s6', 5, door('MS', y=1.42, cast=[a('inaya', -.14, -1.05, 168, 'shock', pose='push'), a('abbu', .52, -.95, 196, 'fear', pose='push')], yaw=22, rattle=1.6, amt=.8, scale=1.5, fx=X(shake=2)), gap=.25, sfx=[('door_shake', 0, 0), ('latch', .4, -4)])
I('s6', 6, [door('MCU', y=1.45, cast=[a('inaya', -.12, -1.12, 20, 'shock', yaw=10)], amt=.6, scale=1.4, fx=X(shake=1.5)), door('MCU', 1.3, y=1.45, cast=[a('inaya', -.26, -1.12, 20, 'closed', roll=-14)], amt=.6, scale=1.4, move='static', fx=X(hit=[.02], aberr=2, shake=3))], sfx=[('vaar', (1, -.48), 4), ('wood_smash', (1, 0), 6)], mood='chase')
W['s6', 6]['shots'][1]['props'] = [dict(type='khapach', at=[.22, 1.55, -1.55], t=.02), chain(len=2.6, pins=[dict(at=0, to=[.22, 1.55, -1.58]), dict(at=1, keys=[[0, 1.6, 1.9, .9], [1.6, 1.5, 1.7, .9]])], init=[[.22, 1.55, -1.58], [.7, 1.7, -.6], [1.6, 1.9, .9]], settle=20)]
I('s6', 7, at(HV, [S([a('khala_asli', 0, -.7, 0, [-.2, -.6, .95, -.2, .05], float=1, noblink=True)], C('MS', 'khala_asli.head', 'push', 1, pitch=-6, scale=1.1), 1, [chain(len=1.8, pins=[dict(at=0, to='khala_asli.handR')])], light=att, fx=X(aberr=.6))]), pre=.2, gap=.5)
I('s6', 8, at(HV, [S([a('khala_asli', 0, -.7, 0, [.3, 1, .8, -.5, .03], float=.7, noblink=True, gaze=[-.3, -.4])], C('CU', 'khala_asli.head', 'push', .8, yaw=-6), 1, light=dict(hemi=.9, key=.5, face=1.0))]), gap=.6, mood='sorrow', music=1)
THR = dict(rh=[-.30, 1.55, -.10], rf=[0, 1, -.2], rp=[0, 0, 1], curlR=.8, chTw=-20); THR2 = dict(rh=[-.04, 1.30, .58], rf=[0, .2, 1], rp=[0, -1, 0], curlR=.1, chTw=20)
I('s6', 9, at(HV, [S([a('abbu', 0, 0, 0, 'angry', pose=THR, pose2=THR2, **{'from': .25, 'to': .6})], C('MS', 'abbu.head', 'push', .8, scale=1.15), .9, [dict(type='lamp', held='abbu', off=[0, .05, .02])], light=att, fx=X(shake=1.5)),
    S([a('khala_asli', 0, -.8, 0, 'hot', float=1, noblink=True, pose='hideEyes')], C('MS', [0, 1.3, -.7], 'static', scale=1.15), 1.1, [dict(type='phatna', at=[.05, 1.35, -.45], t=.06), dict(type='burst', at=[0, .1, -.8], t0=.1, dur=1.4, kind='ember', size=1.2)], light=dict(hemi=1, key=.8), fx=X(hit=[.06], aberr=1.5, shake=2.5, fire=[.06, 2])),
    S([a('khala_asli', 0, -.8, 0, 'hot', float=1, noblink=True, roll=14, pose='hideEyes')], C('CU', 'khala_asli.head', 'push', 1), .8, [dict(type='burst', at=[0, .1, -.8], t0=-.4, dur=1.6, kind='ember', size=1.2)], light=dict(hemi=1, key=.9), fx=X(aberr=2, shake=2.5, fire=[0, 2]))]), sfx=[('whoosh', .4, -2), ('fire_burst', (1, 0), 5), ('scream', (1, .15), 4), ('growl_el', (2, .2), 0)], mood='chase')
I('s6', 10, [S([dict(run_('abbu', .22, -2.7, 180), pos=[.22, .42, -2.7], pos2=[.20, .85, -3.6], **{'from': 0, 'to': 1.6}), dict(run_('inaya', -.22, -2.4, 180), pos=[-.22, .29, -2.4], pos2=[-.20, .72, -3.3], **{'from': 0, 'to': 1.6})], C('MS', [0, 2.05, -2.9], 'push', .9, pitch=-4, scale=1.12), .8, set=HV[0], setOpts=HV[1], light=att, fx=X(shake=2.5)),
    S([run_('abbu', .30, -1.1, 178, pos2=[.30, 0, -2.4], **{'from': 0, 'to': 1}), run_('inaya', -.25, -.9, 178, pos2=[-.25, 0, -2.2], **{'from': 0, 'to': 1})], C('EWS', [0, 1.2, -2.6], 'push', 1.4, scale=.62), 1.2, set='galiyara', setOpts={'lit': 4}, fx=X(shake=2.5)),
    S([], C('MS', [0, 1.25, -5.15], 'push', 1.2, scale=1.2), .8, set='galiyara', setOpts={'lit': 4}, fx=X(shake=1))], sfx=[('run_steps', 0, 2), ('riser_el', (1, 0), -8)], mood='chase')
W['s6', 10]['shots'][0]['cast'][0]['pos'][1] = .55; W['s6', 10]['shots'][0]['cast'][1]['pos'][1] = .42
G4 = ('galiyara', {'lit': 4})
wl = lambda ae, ie, **k: [a('abbu', .28, -4.35, k.pop('af', -8), ae, **k), a('inaya', -.28, -4.25, 12, ie)]
I('s6', 11, at(G4, [S(wl([.2, .8, .75, -.1, .02], 'shock', pose='push', af=176), C('MS', ['abbu.head', 'inaya.head'], 'push', .7, scale=1.15), .7), S([a('abbu', 0, -4.3, 0, [.2, .8, .75, -.1, .02])], C('CU', 'abbu.head', 'push', .7, yaw=6), .9)]), gap=.4, mood='suspense')
I('s6', 12, at(G4, [S([a('inaya', 0, -4.3, 8, 'fear')], C('MCU', 'inaya.head', 'push', .8), 1)]), gap=.5)
FAR = lambda e='jabra', z=2.0, **k: a('khala_asli', 0, z, 180, e, float=.9, noblink=True, **{'pose': LOW, **k})
KF_ = lambda e='jabra', z=-3.3, **k: a('khala_asli', 0, z, 0, e, float=.9, noblink=True, **{'pose': LOW, **k})
I('s6', 13, at(G4, [S([], C('INSERT', [0, .10, -.6], 'pull', .8, pitch=10, scale=1.4), .9, [CR(-.2, -2.0, .15, .2, T=1.3, L=2.8)]), S([KF_(z=-3.0)], C('EWS', [0, 1.25, -2.6], 'static', scale=.60), 1.2, [chain(len=2.6, pins=[dict(at=0, to='khala_asli.handR')], init=[[-.3, 1, -2.8], [-.35, .03, -2.4], [.1, .02, -1.6]])], fx=X(flick=1)), S([a('inaya', -.16, -4.2, 6, 'fear', noblink=True), a('abbu', .22, -4.35, -6, 'fear', noblink=True)], C('MCU', ['inaya.head', 'abbu.head'], 'push', .8, scale=1.2), .9)]), sfx=[('chain_drag', -.4, 2), ('chain_tight', (1, 0), 0), ('heartbeat', (1, .6), -2)], mood='silence')
I('s6', 14, at(G4, [S([KF_('fear', z=-3.0)], C('MWS', [0, 1.2, -3.0], 'push', .9), 1)]), gap=.4)
I('s6', 15, at(G4, [S([KF_([.4, 1, .95, -.3, .08], z=-2.6, gaze=[.2, .1])], C('CU', 'khala_asli.head', 'push', .8), 1)]), gap=.5, mood='sorrow')
I('s6', 16, at(G4, [S([], C('MS', [0, 1.25, -5.15], 'push', .9, scale=.95), 1.1, fx=X(hit=[.45, 1.17])), S([a('abbu', .2, -4.2, -6, 'shock', yaw=0, yaw2=34, noblink=True), a('inaya', -.2, -4.1, 8, 'shock', yaw=0, yaw2=30, noblink=True)], C('MCU', ['inaya.head', 'abbu.head'], 'push', .7, scale=1.2), .9), S([KF_('shock', z=-2.8)], C('CU', 'khala_asli.head', 'push', .8), .9, fx=X(hit=[.4]))]), sfx=[('dastak_deewar', .45, 6)], mood='silence')
I('s6', 17, at(G4, [S([KF_([.1, .2, 1, -.4, .1], z=-2.8, pose=CLAW)], C('MS', [0, 1.34, -2.8], 'push', .8, scale=1.22), 1, light=dict(face=1.2))]), gap=.35, mood='dread')
I('s6', 18, at(G4, [S([KF_('hot', z=-2.6, pose=CLAW)], C('ECU', 'khala_asli.head', 'snap', 1.2), 1, fx=X(aberr=3, shake=4, hit=[0]), flash=[0])]), gap=.35, sfx=[('scream', 0, 4), ('jumpscare', 0, 0)], mood='chase')
storm = lambda lit, z, w, **k: S([KF_('jabra', z=z, pose=CLAW, pos2=[0, .1, z + .9], **{'from': 0, 'to': 1})], C('WS', [0, 1.3, z + .4], 'push', .6, scale=k.pop('scale', .95)), w, set='galiyara', setOpts={'lit': lit}, fx=X(shake=3, aberr=1, hit=[0]), **k)
I('s6', 19, [storm(4, -4.0, .7, scale=1.2), storm(3, -3.4, .6, scale=1.1), storm(2, -2.8, .55), storm(1, -2.2, .5, scale=.85), S([a('abbu', .25, -.2, -24, 'shock', pose=GRAB, pos2=[-.35, 0, .1], **{'from': 0, 'to': .8}), a('inaya', -.10, .1, 20, 'shock', pos2=[-.6, 0, .35], **{'from': 0, 'to': .8})], C('MS', [-.15, 1.2, 0], 'truck', -2, scale=1.2), .8, set='galiyara', setOpts={'lit': 1}, fx=X(shake=4)), S([a('abbu', .2, -2.5, 20, 'shock', y=.7, pos2=[.4, .05, -1.2], roll=20, pose=dict(GRAB, tilt=.5), **{'from': 0, 'to': .9}), a('inaya', -.25, -2.3, -16, 'closed', y=.55, pos2=[-.2, .02, -1.0], roll=-20, pose=dict(tilt=-.5), **{'from': 0, 'to': .9})], C('WS', [0, .9, -1.9], 'static', scale=1.05, roll=[-8, 6]), .9, set=HV[0], setOpts=HV[1], light=att, fx=X(shake=4, fout='black'))], sfx=[('chain_rush', 0, 3), ('growl_el', .4, 2), ('lantern_burst', (1, 0), -4), ('lantern_burst', (3, 0), -4), ('whoosh', (4, 0), 2), ('scream', (4, -.5), -4), ('boom', (5, .55), 2)], mood='chase')
NC = ('neeche', {}); IN = lambda e, **k: a('inaya', k.pop('x', -.20), k.pop('z', -.10), k.pop('f', 24), e, y=k.pop('y', -.45), **k); AB = lambda e, **k: a('abbu', k.pop('x', .24), k.pop('z', -.16), k.pop('f', -22), e, y=k.pop('y', -.50), **k)
low = dict(hemi=2.0, key=1.5, face=1.9)
passing = lambda x0, x1, T, **k: [a('khala_asli', x0, 1.05, 90, 'jabra', float=1, noblink=True, pos2=[x1, 0, 1.05], **{'from': 0, 'to': 1})]
I('s6', 20, at(NC, [S([IN('fear', noblink=True), AB('fear', noblink=True)], C('MS', [0, .90, -.1], 'push', .8, scale=1.05), 1, light=dict(hemi=1.4, key=1.0, face=1.2), fx=X(fin='black', sin=.9)),
    S([IN('shock', noblink=True, pose='hideEyes'), *passing(-1.9, 1.7, 3)], C('MWS', [.0, .86, .5], 'static', pitch=2, scale=1.0), 1.4, [chain(len=3.0, floor=.02, pins=[dict(at=0, to='khala_asli.handR')], init=[[-1.7, 1.0, .9], [-1.9, .04, .9], [-2.6, .02, 1.0], [-3.4, .02, .95]])], light=dict(hemi=1.5, key=1.3, face=1.2)),
    S([], C('INSERT', [0, .10, .9], 'static', pitch=8, scale=1.2), 1, [chain(len=3.0, floor=.02, pins=[dict(at=0, keys=[[0, -.6, .04, .95], [2.2, 1.6, .04, .95]])], init=[[-.6, .04, .95], [-1.0, .02, .9], [-1.9, .02, 1.0], [-3.2, .02, .92]]), dict(type='lat', path=[[1.6, .02, .75], [.9, .02, .85], [.2, .02, .72], [-.5, .02, .82], [-1.2, .02, .75]], grow=[[0, .55], [2.2, 1.0]], floor=.004, flat=.35, r=.05, n=170)], light=dict(hemi=1.6, key=1.4)),
    S([IN('shock', noblink=True)], C('ECU', 'inaya.head', 'push', .8, yaw=10), .9, light=dict(hemi=1.4, key=1.0, face=1.2))]), sfx=[('heartbeat', 0, 2), ('chain_drag', (1, -.5), 5), ('hair_slide', (2, .2), 0), ('breath', (3, -1.2), 0)], mood='silence')
TN = dict(mood='tender', music=1)
two = lambda ie, ae, **k: [IN(ie, **k), AB(ae)]
I('s6', 21, at(NC, [S(two('fear', [.0, .4, .6, .1, 0], tears=True), C('MCU', ['inaya.head', 'abbu.head'], 'push', .7, scale=1.2), 1, light=low)]), gap=.5, **TN)
I('s6', 22, at(NC, [S([IN('cry', tears=True)], C('CU', 'inaya.head', 'push', .7, yaw=14), 1, light=low)]), gap=.5, **TN)
I('s6', 23, at(NC, [S([AB([.0, .5, .55, -.05, 0])], C('CU', 'abbu.head', 'push', .7, yaw=-12), 1, light=low)]), gap=.6, **TN)
I('s6', 24, at(NC, [S([AB([.1, 1, .55, -.35, .02], tears=True, gaze=[-.2, -.4])], C('CU', 'abbu.head', 'push', .9, yaw=-6, scale=.92), 1, light=low)]), gap=.6, **TN)
I('s6', 25, at(NC, [S([IN('cry', tears=True, pose='reachFwd'), AB([.1, .8, .55, -.1, 0], tears=True)], C('MS', ['inaya.head', 'abbu.head'], 'push', .7, scale=.95), 1, light=low)]), gap=.6, **TN)
I('s6', 26, at(NC, [S([AB([.05, .5, .6, .3, 0], tears=True)], C('CU', 'abbu.head', 'orbit', .7, yaw=-14), 1, light=low)]), gap=.45, **TN)
I('s6', 27, at(NC, [S([AB([.05, .5, .55, .55, .02], tears=True)], C('ECU', 'abbu.head', 'push', .6, yaw=-8, scale=1.2), 1, light=low)]), gap=.6, **TN)
I('s6', 28, at(NC, [S(two('cry', [.0, .5, .55, .2, 0], tears=True), C('MCU', ['inaya.head', 'abbu.head'], 'push', .7, scale=1.1, yaw=-8), 1, light=low)]), gap=.5, **TN)
I('s6', 29, at(NC, [S([IN([.1, 1, .5, -.6, .12], tears=True, yaw=10, yaw2=-10)], C('CU', 'inaya.head', 'push', .9, yaw=10), 1, light=low)]), gap=.55, **TN)
I('s6', 30, at(NC, [S([IN('cry', tears=True, x=0, z=-.05, f=0, pose=dict(rh=[-.07, 1.22, .25], lh=[.07, 1.24, .26])), a('abbu', .50, .10, -50, [.0, .5, .5, .2, 0], y=-.50, pose=dict(rh=[.01, .69, .345], rf=[-.57, .10, .83], rp=[-.25, .95, -.2], curlR=.30))], C('INSERT', [.10, .33, .10], 'push', .7, yaw=8, pitch=8, scale=.80), 1, light=low)]), gap=.6, **TN)
I('s6', 31, at(NC, [S([IN('cry', tears=True)], C('ECU', 'inaya.head', 'push', .7, yaw=16, scale=1.2), 1, light=low)]), gap=.55, **TN)
I('s6', 32, at(NC, [S([AB([.0, .5, .55, .3, 0], tears=True)], C('CU', 'abbu.head', 'push', .6, yaw=-10), 1, light=low)]), gap=.35, **TN)
I('s6', 33, at(NC, [S(two('cry', 'closed', tears=True), C('MCU', ['inaya.head', 'abbu.head'], 'push', .8, scale=1.05), 1, light=low)]), gap=.9, **TN)
LK = lambda **k: dict(type='lat', path=[[.02, 1.75, .02], [.05, 1.5, .03], [-.02, 1.25, .04], [.04, 1.02, .05], [.0, .85, .07], [.05, .72, .08]], r=.020, wig=.02, **k)
I('s6', 34, at(NC, [S(two('sad', 'closed', noblink=True), C('MS', [0, 1.02, -.05], 'push', .8, scale=.95), 1.2, [LK(grow=[[0, .03], [2.1, .75]])], light=dict(hemi=.8, key=.6, face=.9)), S([IN('fear', noblink=True, gaze=[.5, .5], x=-.14)], C('CU', 'inaya.head', 'push', .7, yaw=12), 1, [LK(grow=[[0, .75], [1.8, 1]])], light=dict(hemi=.8, key=.5, face=.9))]), sfx=[('hair_slide', .3, 3), ('drip', 1.6, -4), ('breath', (1, -.6), 2)], mood='silence', beds=[])
UP = lambda y0, y1, **k: a('khala_asli', .02, .06, 0, 'jabra', y=y0, pos2=[.02, y1, .06], pose='hang', noblink=True, **{'from': 0, 'to': .28, **k})
I('s6', 35, at(NC, [S([IN('shock', noblink=True, x=-.47, y=-.28), AB('shock', noblink=True, x=.53, y=-.37), UP(-.34, -.60)], C('MS', [.02, .99, 0], 'snap', 1.1, scale=1.14), 1, light=dict(hemi=1.1, key=.8, face=1.2), flash=[0], fx=X(hit=[0], aberr=3, shake=3, fin='flash'))]), sfx=[('jumpscare', 0, 6), ('scream', 0, 2)], mood='chase')
I('s6', 36, at(NC, [S([UP(-.60, -.62)], C('CU', [.02, .76, .06], 'push', .7, scale=1.1), 1, light=dict(hemi=1, key=.8, face=1.6), fx=X(aberr=1.2, shake=1))]), pre=.1, gap=.45, mood='silence')
PX = lambda who, x, f, e, **k: a(who, x, -.1, f, e, **k)
HD = dict(rh=[-.06, 1.12, .54], rf=[0, .1, 1], rp=[.9, .3, 0], lh=[.08, 1.02, .52], lf=[-.1, .1, 1], lp=[-.9, .3, 0], curl=.55)
GRIP = lambda x0=0: [a('inaya', -.52 + x0, 0, 76, 'cry', pose=HD, tears=True), a('abbu', .50 + x0, 0, -76, 'shock', pose=HD, tears=True)]
PULL = lambda **k: [dict(type='kada', to='abbu.handL', axis=[1, .15, .1], r=.050), chain(len=2.3, pins=[dict(at=0, to='abbu.handL'), dict(at=1, to=[2.3, 1.9, -.6])], **k)]
I('s6', 37, at(HV, [S([a('abbu', .1, 0, 0, 'shock', pose=dict(lh=[.22, 1.15, .44], lf=[.1, .3, 1], lp=[-1, 0, 0], curlL=.3))], C('INSERT', 'abbu.handL', 'push', .7, scale=1.14, dy=.10), .8, [dict(type='kada', to='abbu.handL', axis=[.1, .3, 1], r=.050, t0=.05, wrap=.45), chain(len=2.0, pins=[dict(at=0, to='abbu.handL'), dict(at=1, to=[1.9, 1.9, -.4])])], light=att, fx=X(shake=2, hit=[.5])), S(GRIP(), C('MS', [0, 1.19, 0], 'truck', .8, scale=1.24), 1.2, PULL(), light=att, fx=X(shake=2.5)), S(GRIP(), C('INSERT', [0, 1.05, .02], 'push', .6, scale=.95), .9, PULL(), light=att, fx=X(shake=2.5))]), sfx=[('vaar', 0, 4), ('chain_tight', (1, -.3), 4), ('chain_rush', (2, -.6), 2)], mood='chase')
I('s6', 38, at(HV, [S([a('inaya', -.40, 0, 48, [.2, 1, .9, -.6, .2], pose=HD, tears=True)], C('CU', 'inaya.head', 'push', .8, yaw=26), 1, light=att, fx=X(shake=3))]), gap=.2)
I('s6', 39, at(HV, [S([a('abbu', .42, 0, -50, [.1, 1, .9, -.4, .2], pose=HD, tears=True)], C('CU', 'abbu.head', 'push', .8, yaw=-28), 1, PULL(), light=att, fx=X(shake=3))]), gap=.3)
I('s6', 40, at(HV, [S([a('khala_asli', 0, -.8, 0, 'jabra', float=1, noblink=True, pose=dict(LOW, rh=[-.24, 1.30, .36], rf=[.2, .4, .8], curlR=.85))], C('MCU', 'khala_asli.head', 'push', .9, scale=1.15), 1.1, light=att, fx=X(aberr=1, shake=1)), S([a('khala_asli', 0, -.8, 0, 'jabra', float=1, noblink=True)], C('ECU', 'khala_asli.head', 'push', 1), 1, light=att, fx=X(aberr=1.8, shake=1.5))]), gap=.3, sfx=[('whispers', 0, 0)])
SLIP = lambda g0, g1, **k: [a('inaya', -.52 - g0, 0, 76, 'cry', pose=HD, tears=True, pos2=[-.52 - g1, 0, 0], **{'from': 0, 'to': 1}), a('abbu', .50 + g0, 0, -76, 'shock', pose=HD, tears=True, pos2=[.50 + g1, 0, 0], **{'from': 0, 'to': 1})]
I('s6', 41, at(HV, [S(SLIP(0, .05), C('INSERT', [0, 1.06, .02], 'push', .6, scale=.80), 1, PULL(), light=att, fx=X(shake=2)), S(SLIP(.05, .16), C('INSERT', [0, 1.06, .02], 'static', scale=.80, yaw=8), 1.1, PULL(), light=att, fx=X(shake=1.5)), S([a('abbu', .5, -.4, -30, [.1, .8, .8, .1, .1], pose='reachR', tears=True, pos2=[1.3, .1, -1.6], **{'from': .1, 'to': 1})], C('MS', [.7, 1.2, -.8], 'push', .5, scale=1.15), 1, [chain(len=2.2, pins=[dict(at=0, to='abbu.handL'), dict(at=1, to=[2.2, 2.0, -2.4])]), dict(type='lat', path=[[2.4, 2.2, -.2], [1.6, 1.7, .0], [.9, 1.3, .1], [.2, 1.2, .1], [-.4, 1.5, .1]], grow=[[0, .1], [1.3, 1]], r=.16, n=240, thick=1.6, wig=.05), dict(type='lat', path=[[2.4, .3, -.2], [1.6, .7, .0], [.9, 1.0, .12], [.2, .8, .12], [-.4, .5, .12]], grow=[[0, .1], [1.3, 1]], r=.16, n=240, thick=1.6, wig=.05, seed=9)], light=att, fx=X(shake=2.5, fout='hair', sout=.45))]), sfx=[('chain_tight', 0, 2), ('heartbeat', .2, 2), ('chain_rush', (2, -.4), 5), ('whoosh', (2, .5), 2)], mood='chase')
I('s6', 42, at(HV, [S([a('inaya', 0, 0, 0, [.2, 1, 1, -.6, .3], tears=True, pose='reachFwd')], C('MCU', 'inaya.head', 'pull', 1.4, scale=.9), 1, light=att, fx=X(shake=1.5))]), gap=1.0, mood='silence', sfx=[('jumpscare', .9, -10)])
I('s6', 43, at(HV, [S([a('inaya', -.35, -.5, 6, 'sad', y=-.42, tears=True, pitch=14)], C('WS', [0, .60, -.4], 'push', .6, pitch=10, scale=.95), 1.2, [dict(type='joote', pos=[.25, 0, .15], rot=[0, 128, 0], fall=1.2, turn=.5, color='#452612')], light=dict(hemi=.8, key=.45, face=.7), fx=X(fin='fade')), S([], C('INSERT', [.25, .06, .15], 'push', 1, pitch=24, yaw=14, scale=.72), 1.2, [dict(type='joote', pos=[.25, 0, .15], rot=[0, 128, 0], fall=1.2, turn=.5, color='#452612')], light=dict(hemi=.8, key=.5, face=.8))]), sfx=[('clock', 0, -8)], mood='sorrow', music=1)
I('s6', 44, at(HV, [S([a('inaya', 0, -.3, 0, 'sad', tears=True, y=-.40, noblink=True), a('khala_asli', .75, -3.4, -10, 'jabra', float=1, noblink=True, y=.55)], C('MCU', 'inaya.head', 'push', .8, scale=1.2, dx=.12), 1, light=dict(hemi=.8, key=.4, face=.8), fx=X(fout='black', sout=1.0))]), pre=.3, gap=1.4, mood='dread', sfx=[('chain_drag', 1.5, -2)])

# ============================================================ s7  kaun abbu
M6 = dict(phuppi=(-1.30, .05, 60, -.42), inaya=(-.62, -.58, 10, -.40), zara=(-.04, -.60, 0, -.32), khala=(.56, -.58, -10, -.42), ammi=(1.28, .05, -60, -.42), nani=SEAT['nani'])
def T3(who, e='calm', **k): x, z, f, y = M6[who]; k.setdefault('y', y); return a(who, x + k.pop('dx', 0), z + k.pop('dz', 0), f + k.pop('df', 0), e, **k)
K3 = lambda e='smile', **k: T3('khala', e, float=k.pop('fl', .22), **k)
MO = dict(mood='tender')
TM = lambda **k: TABLE(lit=False, **k)
allm = lambda ie='shock': [T3('phuppi', 'closed', pitch=10), T3('inaya', ie), T3('zara', 'grin'), K3(), T3('ammi', 'grin')]
I('s7', 0, at(HM, [S([], C('MS', [.1, .42, 0], 'truck', 2, pitch=24, yaw=-10, scale=1.05), 1, [TM()], fx=X(fin='white', sin=1.2)), S(allm('calm'), C('WS', [0, .74, -.2], 'push', .8, pitch=10, scale=.98), 1.3, [TM()])]), sfx=[('morning_el', 0, -2), ('dinner', .4, -8)], beds=[('morning_el', .5)], **MO)
MB = [('morning_el', .5), ('dinner', .35)]
I('s7', 1, at(HM, [S([], C('INSERT', [-.2, .42, .1], 'truck', 3, pitch=26, yaw=8), 1.1, [TM()]), S([T3('ammi', 'grin', pose=dict(rh=[-.16, 1.02, .42], rf=[-.1, -.1, 1], rp=[0, -1, 0], curlR=[.02, .9, .9, .9]))], C('MCU', 'ammi.head', 'push', .8, yaw=-42), 1.2)]), gap=.3, beds=MB, **MO)
I('s7', 2, at(HM, [S([T3('ammi', 'grin', noblink=True)], C('CU', 'ammi.head', 'push', .7, yaw=-46), 1)]), gap=.5, beds=MB, **MO)
I('s7', 3, at(HM, [S([T3('inaya', 'suspicious', yaw=0, yaw2=20, gaze=[.4, -.1]), T3('zara', 'smile')], C('MCU', 'inaya.head', 'push', .8, yaw=4, scale=1.1), 1)]), gap=.4, beds=MB, mood='suspense')
I('s7', 4, at(HM, [S([], C('MS', [0, .40, 0], 'craneUp', .8, pitch=62, scale=1.35), 1, [TM()])]), gap=.6, beds=MB)
I('s7', 5, at(HM, [S([T3('inaya', 'fear', yaw=24, gaze=[.5, 0])], C('CU', 'inaya.head', 'push', .8, yaw=14), 1)]), gap=.5, beds=MB, mood='silence')
I('s7', 6, at(HM, [S([T3('ammi', 'smile', pose=dict(rh=[-.10, 1.06, .42], rf=[.2, -.5, .8], rp=[0, -1, 0], curlR=.7), pose2=dict(rh=[-.16, 1.10, .44], rf=[.2, -.5, .8], rp=[0, -1, 0], curlR=.7), pitch=12)], C('INSERT', [1.02, .56, .18], 'push', .7, yaw=-26, pitch=14, scale=1.1), 1, [TM()])]), beds=MB, sfx=[('glass', .5, -22)])
I('s7', 7, at(HM, [S([T3('ammi', 'grin', noblink=True)], C('CU', 'ammi.head', 'push', 1, yaw=-40), 1, fx=X(aberr=.5))]), pre=.15, gap=.7, beds=[('morning_el', .3)], mood='silence', sfx=[('sting', 0, -8)])
I('s7', 8, at(HM, [S([a('inaya', -.4, -.5, 16, 'cry', tears=True, pose='plead')], C('MS', 'inaya.head', 'snap', .8, yaw=4), 1.1, fx=X(shake=1)), S([a('inaya', -.4, -.5, 16, 'cry', tears=True)], C('CU', 'inaya.head', 'push', .8, yaw=10), 1, fx=X(shake=1))]), gap=.4, beds=[('morning_el', .3)], mood='sorrow')
I('s7', 9, at(HM, [S([T3('zara', 'grin', yaw=-14), K3('smirk', yaw=-24)], C('MS', ['zara.head', 'khala.head'], 'push', .8, scale=.9), 1)]), gap=.3, beds=MB)
I('s7', 10, at(HM, [S([T3('ammi', 'smile', roll=8, noblink=True)], C('MCU', 'ammi.head', 'push', .8, yaw=-38), 1)]), gap=.5, beds=MB)
PM = lambda *q, **k: PH(*q, **k)
I('s7', 11, [PH('five', scale=.75, x=-.10), S([a('inaya', 0, 0, 0, 'shock', tears=True, noblink=True), a('khala', .32, -.32, -14, 'smile', float=.25, noblink=True, pose=dict(rh=[-.16, 1.20, .30], rf=[.3, -.3, .9], rp=[0, -1, 0], curlR=.3))], C('MCU', ['inaya.head', 'khala.head'], 'push', .8, scale=1.15), 1.1, set=HM[0], setOpts=HM[1])], sfx=[('riser_el', 0, -10)], mood='silence', beds=[('morning_el', .2)])
W['s7', 11]['shots'][0]['light'] = dict(hemi=1.4, key=1.4, face=1.3)
I('s7', 12, at(HM, [S([a('inaya', 0, 0, 0, 'cry', tears=True)], C('CU', 'inaya.head', 'push', .8, yaw=-6), 1)]), gap=.5, mood='sorrow', beds=[('morning_el', .3)], music=1)
MK = lambda y, w=1, sc=.45, **k: S([a('inaya', 0, .1, 0, 'cry', tears=True, **({'pose': DOWN} if sc > .9 else {'pose': SIDE} if y < .8 else {}))], C('INSERT', [.092, y, .24], 'push', .9, yaw=10, pitch=3, scale=sc), w, **k)
I('s7', 13, at(HM, [S([a('inaya', 0, .1, 0, 'cry', tears=True, pitch=14, pose=dict(rh=[.02, 1.18, .27], rf=[.7, -.5, .2], rp=[0, .2, -1], curlR=.4), pose2=dict(rh=[.03, .98, .30], rf=[.7, -.5, .2], rp=[0, .2, -1], curlR=.4))], C('MS', [.02, 1.16, .1], 'push', .7, scale=.9), 1.3), MK(1.04, .8), MK(.87, .7), MK(.71, .9)]), mood='tender', beds=[('morning_el', .3)], music=1)
I('s7', 14, at(HM, [MK(.87, sc=1.0)]), gap=.45, mood='tender', beds=[('morning_el', .3)], music=1)
I('s7', 15, at(HM, [MK(.71, .9), S([a('inaya', 0, 0, 0, 'cry', tears=True)], C('ECU', 'inaya.head', 'push', .6, scale=1.2), 1.1)]), gap=.8, mood='tender', beds=[('morning_el', .3)], music=1)
WV = dict(rh=[.12, 1.16, .34], rf=[.6, .2, .4], rp=[.2, .3, -1], lh=[.24, 1.08, .32], lf=[-.7, .2, .4], lp=[-.2, .3, -1], curl=.5)
I('s7', 16, at(HM, [S([K3('smirk', pose=WV, pose2=dict(WV, rh=[.14, 1.08, .35], lh=[.22, 1.16, .32]), pitch=10, noblink=True)], C('INSERT', [.72, .95, -.24], 'push', .7, scale=1.35, yaw=8), 1, [dict(type='lat', path=[[.70, .92, -.26], [.70, .80, -.22], [.74, .68, -.20], [.72, .56, -.18]], grow=[[0, 1], [9, 1]], r=.004, n=16, thick=1.4, wig=.01, pale=1)]), S([K3('smirk', pose=WV, pitch=6, noblink=True)], C('MCU', 'khala.head', 'push', .8, yaw=-4), 1)]), sfx=[('hair_slide', .2, 0), ('drone', 0, -10)], mood='dread', beds=[('morning_el', .2)])
I('s7', 17, at(HM, [S([K3('smile', noblink=True, yaw=-10, fl=.35)], C('CU', 'khala.head', 'push', .9, yaw=-14), 1, fx=X(aberr=.4))]), gap=.6, beds=[('morning_el', .2)])
I('s7', 18, at(HM, [S([T3('phuppi', 'closed', emotion2=[.1, .9, .6, -.3, 0], tears=True, pitch=14, pitch2=0, noblink=True, **{'from': .1, 'to': .5})], C('CU', 'phuppi.head', 'push', .7, yaw=42), 1), S([T3('phuppi', [.1, .9, .6, -.3, 0], tears=True, noblink=True, pose='clasp', pose2=CHUP, **{'from': .1, 'to': .6})], C('MCU', 'phuppi.head', 'push', .8, yaw=46), 1.1)]), sfx=[('heartbeat', .3, -4)], mood='silence', beds=[('morning_el', .15)])
I('s7', 19, S([], C('EWS', [0, 3.0, -8], 'push', 1.0, pitch=-5, scale=1.9, fov=34), 1, set='haveli_bahar', setOpts={'window': 2}, fx=X(fin='black', sin=.6), flash=[.6]), pre=.4, gap=.6, mood='dread', sfx=[('thunder', 1.0, -4)])
I('s7', 20, [S([], C('INSERT', [0, .07, -.2], 'push', .6, pitch=7, scale=1.35), 1.2, [chain(len=3.4, floor=.02, pins=[dict(at=0, keys=[[0, -.05, .03, -1.0], [4, .06, .03, 1.3]])], init=[[-.05, .02, -1.0], [.12, .02, -1.7], [-.14, .02, -2.7], [.1, .02, -4.2]])], set='galiyara', setOpts={'lit': 1})], sfx=[('chain_drag', 0, 4), ('heartbeat', 0, -2)], mood='silence')
I('s7', 21, S([a('khala_asli', 0, -1.6, 0, 'jabra', float=1, noblink=True, pos2=[0, 0, -.3], **{'from': 0, 'to': 1})], C('CU', [0, 1.66, -.6], 'push', .45, pitch=2, scale=1.2), 1, set='galiyara', setOpts={'lit': 1}, fx=X(aberr=.8, fout='cut')), gap=.35, mood='dread', sfx=[('whispers', 0, -2)])
I('s7', 22, S([], C('MS', [0, 1.2, 0], 'static'), 1, set='galiyara', setOpts={'lit': 0}, light=dict(hemi=.02, key=0, face=0, rim=.05), fx=X(black=1, title='JAARI HAI', sub='EPISODE 2  ·  RUKHSANA')), sfx=[('jumpscare', 0, 2), ('chain_tight', .8, -2)], mood='silence', beds=[])

# ============================================================ put together
MOVE = {}
for s in SC:
    n = len(s['items']); have = sorted(i for q, i in W if q == s['id']); assert have == list(range(n)), (s['id'], n, 'missing', sorted(set(range(n)) - set(have)), 'extra', sorted(set(have) - set(range(n))))
    for i, it in enumerate(s['items']):
        w = W[s['id'], i]; b = {'id': f"{s['id']}_{i:02d}", 'mood': w.get('mood'), 'shots': w['shots'], 'sfx': w['sfx']}
        if b['mood'] is None: b.pop('mood')
        for k in ('pre', 'gap', 'cut'):
            if k in w: b[k] = w[k]
        if w.get('music'): b['music'] = 1
        if 'beds' in w:
            for x in b['shots']: x['beds'] = w['beds']
        if 'who' in it: b['line'] = {'who': {'khala_mask': 'khala', 'khala': 'khala_asli'}.get(it['who'], it['who']), 'sub': it['sub'], 'say': it['say'], **({'vo': True} if it['mode'] == 'vo' else {'behind': True} if it['mode'] == 'b' else {})}
        else: b['dur'] = round(it['dur'] * 1.06, 2)
        B.append(b)
F = {'title': 'Khala Aa Gayi, Episode 1', 'fps': 24, 'size': [1600, 900], 'grid': 1, 'gain': {'s1': 1.1, 's3': 1.12, 's5': 1.35, 's6': 1.35}, 'photos': {k: f'photos/{k}.jpg' for k in ('six', 'seven', 'five')}, 'cast': CAST, 'beats': B, 'tail': .6}
F = modern(F)
if __name__ == '__main__':
    json.dump(F, open('film.json', 'w'), ensure_ascii=False); n = sum(len(b['shots']) for b in B); mv = [x['cam'].get('move', 'push') for b in B for x in b['shots']]; print(len(B), 'beats', n, 'shots; push/snap %.0f %%' % (100 * sum(m in ('push', 'snap') for m in mv) / n), 'static', mv.count('static'))
