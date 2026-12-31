# test film: one waist-up picture and one whole figure of everybody
import json, sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); from cast import CAST, KULSOOM
E = {'khala': [.05,-.12,.60,.62,.0], 'khala_asli': 'jabra', 'inaya': [.42,.62,.80,-.25,.05], 'zara': [.15,.1,.62,.55,0], 'ammi': [.2,.75,.66,-.35,.03], 'phuppi': [-.25,-.45,.58,-.45,0], 'nani': [.2,.8,.62,-.5,.03], 'abbu': [.12,.05,.56,.35,0], 'inaya_khala': [.0,-.2,.58,.7,0]}
PO = {'khala': 'comb', 'khala_asli': 'comb', 'inaya': 'choti', 'zara': 'clasp', 'ammi': 'dil', 'phuppi': 'kamar', 'nani': 'clasp', 'abbu': 'idle', 'inaya_khala': 'comb'}
DY = {'khala_asli': -.14}
B = []
C = lambda k: [{'type': 'comb', 'held': k, 'grip': True, 'scale': 1.4, 'off': [0, .118, .022], 'rot': [0, 0, 180]}]
for k in CAST:  # 0-8: waist up, for the cards
    B.append({'id': k + '_p', 'dur': .5, 'set': 'haveli', 'shots': [{'cast': [{'who': k, 'emotion': E[k], 'face': -10, 'yaw': 6, 'pose': PO[k], 'gaze': [.12, 0]}], 'props': C(k) if 'khala' in k else [], 'cam': {'frame': 'MS', 'on': k + '.head', 'dy': DY.get(k, -.12), 'yaw': 6, 'amt': .1, 'scale': 1.02}}]})
A = lambda who, x, z, face, **m: {'who': who, 'pos': [x, 0, z], 'face': face, 'emotion': E[who], 'pose': PO[who], **m}
F0 = {'pose': 'clasp'}
S = [ # 9: the family photo   10: behind Inaya   11: the comb   12: from the ceiling   13: whole figure   14: the two faces
 ('photo', 'haveli', [A('abbu', -1.30, .02, 12), A('ammi', -.88, -.02, 8), A('inaya', -.44, .06, 5, gaze=[.8, .1], yaw=12), A('khala', .02, -.22, 0, pose='clasp'), A('zara', .42, .08, -4), A('phuppi', .84, -.02, -8), A('nani', 1.28, .02, -12)], [], {'frame': 'WS', 'on': [-.02, .98, 0], 'scale': .93, 'yaw': 0, 'amt': .05, 'roll': [0, 0]}),
 ('peeche', 'kamra', [A('inaya', -.13, .25, 8, yaw=4, gaze=[.75, .1], emotion='fear', pose='choti'), {'who': 'khala_asli', 'pos': [.23, 0, -.10], 'face': -12, 'yaw': -4, 'roll': -9, 'emotion': 'jabra', 'gaze': [-.2, -.1]}], [], {'frame': 'MCU', 'on': ['inaya.head', 'khala_asli.head'], 'scale': .95, 'yaw': 0, 'dy': -.05, 'amt': .05}),
 ('kanghi', 'kamra', [A('zara', 0, .24, 0, emotion=[.1, .1, .5, .55, 0]), {'who': 'khala_asli', 'pos': [.07, .10, -.16], 'face': 0, 'pitch': 14, 'roll': 7, 'emotion': 'jabra', 'gaze': [-.1, -.3], 'pose': {'rh': [-.350, 1.185, .430], 'rf': [.93, -.10, -.05], 'rp': [.05, .15, .98], 'rpole': [-1, -.35, -.2], 'curlR': .34, 'lh': [.150, 1.045, .33], 'lf': [-.15, -.55, .8], 'lp': [-.1, -.8, -.55], 'curlL': .22}}], [{'type': 'comb', 'held': 'khala_asli', 'grip': True, 'scale': 1.25, 'off': [0, .112, .022], 'rot': [0, 0, 180]}], {'frame': 'MS', 'on': ['zara.head', 'khala_asli.head'], 'scale': .92, 'yaw': -4, 'dy': -.04, 'amt': .05}),
 ('chhat', 'kamra', [{'who': 'khala_asli', 'pos': [.1, -.10, -.1], 'pose': 'hang', 'face': 0, 'emotion': 'jabra'}], [], {'frame': 'MS', 'on': 'khala_asli.head', 'amt': .05, 'scale': 1.15, 'dy': -.1}),
 ('puri', 'haveli', [{'who': 'khala_asli', 'emotion': 'jabra', 'face': -12, 'yaw': 6}], [], {'frame': 'WS', 'on': 'khala_asli.body', 'yaw': 4, 'amt': .05}),
 ('sab', 'haveli', [A('inaya', 0, 0, -12, pose='idle')], [], {'frame': 'WS', 'on': 'inaya.body', 'yaw': 4, 'amt': .05})]
for i, st, ca, pr, cam in S: B.append({'id': i, 'dur': .5, 'set': st, 'shots': [{'cast': ca, 'props': pr, 'cam': cam, 'light': {'face': 1.35} if st == 'kamra' else {}}]})
B.append({'id': 'kulsoom_c', 'dur': .5, 'set': 'haveli', 'shots': [{'cast': [{'who': 'kulsoom', 'emotion': 'calm', 'face': 0, 'yaw': 0}], 'cam': {'frame': 'CU', 'on': 'kulsoom.head', 'yaw': 0, 'amt': .02, 'roll': [0, 0]}}]})
json.dump({'title': 'cast', 'fps': 24, 'size': [1920, 1080], 'subtitles': False, 'cast': {**CAST, 'kulsoom': KULSOOM}, 'beats': B}, open(sys.argv[1], 'w'), indent=1)
