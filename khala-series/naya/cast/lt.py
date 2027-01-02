import json, sys; sys.path.insert(0, 'cast'); from cast import CAST
E = {'inaya': [.35, .5, .85, -.1, 0], 'khala': 'smirk', 'nani': 'sad', 'abbu': 'smile'}; B = []
def b(k, n, **s): B.append({'id': k + n, 'dur': .4, 'set': 'haveli', 'setOpts': {'chair': 0}, 'shots': [{'cast': [{'who': k, 'emotion': E[k], 'face': -4}], 'cam': {'frame': 'MCU', 'on': k + '.head', 'amt': .05, 'yaw': 4, 'roll': [0, 0]}, **s}]})
b('inaya', 'a', light=dict(hemi=1.15, key=.62, face=.62)); b('inaya', 'b', light=dict(hemi=1.4, key=.42, face=.62)); b('khala', 'a', light=dict(hemi=1.15, key=.62, face=.62)); b('nani', 'a', light=dict(hemi=1.3, key=.5, face=.5)); b('abbu', 'a', light=dict(hemi=1.15, key=.62, face=.62)); b('abbu', 'b')
json.dump({'title': 'sheet', 'fps': 30, 'grid': 2, 'life': 1, 'size': [1920, 1080], 'cast': CAST, 'beats': B}, open(sys.argv[1], 'w'))
