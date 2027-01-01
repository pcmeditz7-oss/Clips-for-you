# test film: the people of the user's own video, near and whole
import json, sys
CAST = {
 'zoya': {'preset': 'girl', 'name': 'Zoya', 'mask': 'o_zoya', 'color': '#84200f', 'eye': '#6a3217', 'motif': 'rib', 'trim': '#d9802a', 'border': '#d9802a', 'stripe': '#d9842f,#b9601f', 'cord': '#b9832a'},
 'ammi': {'preset': 'mother', 'name': 'Ammi', 'mask': 'o_ammi', 'color': '#0c4436', 'nosering': False, 'stripe': '#b5c49c,#87a888', 'cord': '#b9832a'},
 'lady': {'preset': 'lady', 'name': 'Lady', 'mask': 'o_lady', 'color': '#4a1a54', 'eye': '#5a2a14', 'veilColor': '#7a2a72', 'stripe': '#dc9fae,#bd7c94', 'cord': '#b9832a'},
 'sana': {'preset': 'sister', 'name': 'Sana', 'mask': 'o_sana', 'color': '#96691a', 'eye': '#5e2c15', 'sash': '#7a3414', 'stripe': '#e0a83c,#9a6414', 'veilColor': '#a8701a'},
 'man': {'preset': 'man', 'name': 'Guard', 'mask': 'o_man', 'wear': False, 'vest': None, 'tache': 0, 'tint': '#fbe3c8', 'eye': '#4a2412', 'color': '#1c3a68', 'capColor': '#1f4076', 'trim': '#c79a2c'},
 'khala': {'preset': 'witch', 'name': 'Khala', 'mask': 'o_khala', 'color': '#0c0d13', 'teeth': 'grin', 'tint': '#a9c0da', 'ringScarf': 5}}
for c in CAST.values(): c['orig'] = True
for c in CAST.values(): c['face'] = {}; c['look'] = {}
E = {'zoya': [.35, .5, .85, -.1, 0], 'ammi': [.1, .1, .62, .25, 0], 'lady': [-.1, .1, .8, -.15, 0], 'sana': [.3, .4, .85, 0, 0], 'khala': [0, -.2, .8, .9, .55], 'man': [.3, .3, .8, 0, .1]}
B = []
for k in CAST: B.append({'id': k + '_n', 'dur': .5, 'set': 'bluedoor', 'shots': [{'cast': [{'who': k, 'emotion': E[k], 'face': -4, 'yaw': 2, 'gaze': [0, 0]}], 'cam': {'frame': 'CU', 'on': k + '.head', 'dy': -.02, 'yaw': 2, 'amt': .05, 'scale': 1.25}}]})
for k in CAST: B.append({'id': k + '_g', 'dur': .5, 'set': 'bluedoor', 'shots': [{'cast': [{'who': k, 'emotion': E[k], 'face': -10}], 'cam': {'frame': 'WS', 'on': k + '.body', 'yaw': 3, 'amt': .05}}]})
B.append({'id': 'khala_r', 'dur': .5, 'set': 'bluedoor', 'setOpts': {'night': True}, 'shots': [{'cast': [{'who': 'khala', 'emotion': [0, -.2, .8, .7, .6], 'face': -4, 'yaw': 2}], 'cam': {'frame': 'CU', 'on': 'khala.head', 'dy': -.02, 'yaw': 2, 'amt': .05, 'scale': 1.1}}]})
B.append({'id': 'khala_e', 'dur': .5, 'set': 'bluedoor', 'setOpts': {'night': True}, 'shots': [{'cast': [{'who': 'khala', 'emotion': [0, -.2, .8, .8, .75], 'face': -4, 'yaw': 2}], 'cam': {'frame': 'CU', 'on': 'khala.head', 'yaw': 2, 'amt': .05, 'scale': .72}}]})
A = lambda who, x, z, face, **m: {'who': who, 'pos': [x, 0, z], 'face': face, 'emotion': E[who], **m}
B.append({'id': 'sab', 'dur': .5, 'set': 'bluedoor', 'shots': [{'light': {'hemi': 2.2, 'face': 1.9, 'key': 1.1}, 'cast': [A('man', -1.15, -.25, 10), A('lady', -.70, .05, 8), A('zoya', -.24, .22, 4), A('sana', .26, .22, -4), A('ammi', .72, .05, -8), A('khala', 1.18, -.25, -10)], 'cam': {'frame': 'WS', 'on': [0, 1.06, 0], 'scale': .86, 'yaw': 0, 'amt': .05, 'roll': [0, 0]}}]})
json.dump({'title': 'sheet', 'fps': 24, 'size': [1920, 1080], 'cast': CAST, 'beats': B}, open(sys.argv[1], 'w'), indent=1)
