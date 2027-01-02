import json, sys; sys.path.insert(0, 'cast'); from cast import CAST
E = {'inaya': [.35, .5, .85, -.1, 0], 'ammi': [.1, .1, .62, .25, 0], 'phuppi': [-.1, .1, .8, -.15, 0], 'zara': [.3, .4, .85, 0, 0], 'khala_asli': [0, -.2, .8, .9, .55], 'abbu': [.3, .3, .8, 0, .1], 'khala': 'smirk', 'nani': 'sad'}
B = []
for k in sys.argv[2:]:
    for fr, on, sc in (('MCU', k + '.head', 1.0), ('WS', k + '.body', .95)): B.append({'id': k + fr, 'dur': .5, 'set': 'haveli', 'setOpts': {'chair': 0}, 'shots': [{'cast': [{'who': k, 'emotion': E[k], 'face': -4}], 'cam': {'frame': fr, 'on': on, 'amt': .05, 'scale': sc, 'yaw': 4, 'roll': [0, 0]}}]})
json.dump({'title': 'sheet', 'fps': 30, 'grid': 2, 'life': 1, 'size': [1920, 1080], 'cast': CAST, 'beats': B}, open(sys.argv[1], 'w'))
