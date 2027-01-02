# The eight people of "Khala Aa Gayi", played by the people of the user's own video. Nani and Khala's beautiful face are not in that video:
# they keep the faces they had, but wear the same kind of cap, scarf and veil.
import json, sys
O = dict(orig=True, face={}, look={})
KF = {'wide': -.02, 'jaw': -.10, 'bone': .85, 'hollow': .35, 'noseL': .18, 'noseW': -.08, 'hump': .25, 'chin': -.10, 'eye': .22, 'lip': .10, 'mouthW': .04, 'cheek': .10, 'droop': -.45}
CAST = {
 'inaya': {**O, 'preset': 'girl', 'name': 'inaya', 'mask': 'o_zoya', 'tint': '#fbe2cc', 'color': '#84200f', 'eye': '#6a3217', 'motif': 'rib', 'trim': '#d9802a', 'border': '#d9802a', 'stripe': '#d9842f,#b9601f', 'cord': '#b9832a', 'height': 1.0,
   'braid': {'side': 1, 'len': .62, 'tie': ['#8a0c18', '#d09a30'], 'knots': [[.56, '#d8cfb8'], [.69, '#b01824'], [.82, '#d8a030']], 'out': .052, 'r': 1.15}, 'voice': {'role': 'girl'}},
 'zara': {**O, 'preset': 'sister', 'name': 'zara', 'mask': 'o_sana', 'color': '#96691a', 'eye': '#5e2c15', 'sash': '#7a3414', 'stripe': '#e0a83c,#9a6414', 'veilColor': '#a8701a', 'height': .91, 'voice': {'role': 'sister'}},
 'ammi': {**O, 'preset': 'mother', 'name': 'ammi', 'mask': 'o_ammi', 'color': '#0c4436', 'nosering': False, 'stripe': '#b5c49c,#87a888', 'cord': '#b9832a', 'feet': 'forward', 'anklet': False, 'height': 1.0, 'voice': {'role': 'mother'}},
 'phuppi': {**O, 'preset': 'lady', 'name': 'phuppi', 'mask': 'o_lady', 'color': '#4a1a54', 'eye': '#5a2a14', 'veilColor': '#7a2a72', 'stripe': '#dc9fae,#bd7c94', 'cord': '#b9832a', 'height': .99, 'voice': {'role': 'lady', 'pitch': -1.5}},
 'abbu': {**O, 'preset': 'man', 'name': 'abbu', 'mask': 'o_man', 'wear': False, 'vest': None, 'tache': 0, 'tint': '#fbe3c8', 'eye': '#4a2412', 'color': '#1c3a68', 'capColor': '#1f4076', 'trim': '#c79a2c', 'height': 1.05, 'voice': {'role': 'man', 'pitch': -1.5}},
 'khala_asli': {**O, 'preset': 'witch', 'name': 'khala_asli', 'mask': 'o_khala', 'color': '#0c0d13', 'teeth': 'grin', 'tint': '#a9c0da', 'ringScarf': 5, 'height': 1.09, 'voice': {'role': 'witch', 'pitch': -7, 'rasp': .6}},
 'khala': {'orig': True, 'preset': 'girl', 'name': 'khala', 'mk': 'beauty', 'skin': '#cdb09a', 'eye': '#1a0f0a', 'color': '#0d0d12', 'motif': 'rib', 'trim': '#c08a2c', 'border': '#c08a2c', 'veilColor': '#0e0e14', 'stripe': '#c08a2c,#6e4a18', 'cord': '#c08a2c', 'height': 1.05, 'feet': 'reversed', 'strip': {'color': '#50321f', 'n': 190, 'len': .86}, 'strands': [{'color': '#cfc8bb', 'n': 12}, {'color': '#b0481c', 'n': 14}, {'color': '#7a4a28', 'n': 14}],
   'face': KF, 'look': {'lips': '#7a1a22', 'brow': 1.05, 'blush': .35}, 'mkx': {'under': '#a89a94', 'shadow': '#6a4a48', 'shadow2': '#2a1a1c', 'bindi': 'none', 'wing': .8, 'thick': 1.0, 'kajal': .9, 'k': .8}, 'voice': {'role': 'lady', 'pitch': -4.0}},
 'nani': {'orig': True, 'preset': 'girl', 'name': 'nani', 'mk': 'sada', 'skin': '#c69a78', 'eye': '#6a6a66', 'age': 1, 'color': '#8f897c', 'motif': 'rib', 'trim': '#6f777e', 'border': '#6f777e', 'veilColor': '#b0aa9e', 'stripe': '#6f777e,#8d949a', 'cord': '#8d949a', 'height': .93, 'bald': True, 'hair': 'white', 'strip': {'color': '#b9b6ae', 'n': 230, 'len': .30, 'w': .62, 'inner': '#77736b'},
   'face': {'wide': -.01, 'jaw': .0, 'jowl': 1.3, 'droop': 1.2, 'noseW': .16, 'noseL': .55, 'hook': .4, 'lip': -.45, 'eye': -.06, 'cheek': .0, 'hollow': .9, 'bone': .8, 'chin': .25}, 'look': {'brow': .6, 'bags': .8, 'blush': .6, 'browHair': '176,170,160'}, 'voice': {'role': 'mother', 'pitch': -4.5, 'speed': .86}},
}
# Zara at night, hood off, when Khala combs her hair
CAST['zara_khuli'] = {**CAST['zara'], 'name': 'zara_khuli', 'noveil': True, 'long3': {'len': .96, 'wild': .05, 'clumps': 140, 'short': .82, 'stray': 0, 'out': .045, 'dark': 1.25, 'pal': 'black', 'col': '#e0d0c0', 'thick': 7, 'w': .0042}}
if __name__ == '__main__': json.dump(CAST, open(sys.argv[1], 'w'), indent=1)
