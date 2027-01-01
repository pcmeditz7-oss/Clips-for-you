# the few wide shots that are made again in Blender as 9:16 pictures: own camera  -> ep1/out/work/tl_v.json
import json, os; H = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(H + '/out/work/timeline.json'))
V = {52: dict(scale=1.25, on=[0, 1.55, -1.6]), 54: dict(scale=1.2, on=[0, 1.5, -1.6]), 60: dict(scale=1.25, on=[0, 1.45, -1.6]), 62: dict(scale=1.0, on=[0, 1.4, -1.6]), 64: dict(scale=1.2, on=[0, 1.5, -1.6]), 80: dict(scale=1.25, on=[0, 1.5, -1.6]),
     84: dict(scale=1.05, on=[0, 1.4, -.7]), 113: dict(scale=1.5), 292: dict(scale=1.3, on=[0, 1.62, -1]), 215: dict(scale=2.0, on=[.07, 1.5, -1.6]),
     8: {}, 12: {}, 13: {}, 16: dict(scale=1.8), 47: dict(scale=1.75), 94: dict(scale=1.8), 197: {}, 198: {}, 202: {}, 211: {}, 219: {}, 228: {}, 230: {}, 235: {}, 237: {}, 238: {}, 239: {}, 240: {}, 279: dict(scale=1.8), 307: {}, 0: dict(scale=1.5), 1: dict(scale=1.5), 73: dict(scale=1.5, yaw=24, on=[-.165, 1.36, -1.6])}
if __name__ == '__main__':
    for i, c in V.items(): T['shots'][i]['cam'].update(c)
    json.dump(T, open(H + '/out/work/tl_v.json', 'w'))
