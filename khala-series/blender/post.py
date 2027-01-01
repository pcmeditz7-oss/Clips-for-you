# EXR frame from Blender -> finished film frame: exposure, film curve, glow, colour, edges, grain, titles.
import sys, os, json, numpy as np, OpenEXR, cv2
D = os.path.dirname(os.path.abspath(__file__)); G = json.load(open(D + '/grade.json')); TD = os.environ.get('TITLES_DIR', D + '/titles'); TT = json.load(open(TD + '/titles.json')) if os.path.exists(TD + '/titles.json') else {'all': [], 'subs': [], 'labels': []}; _t = {}
def read(p):
    ch = OpenEXR.File(p, separate_channels=True).channels(); k = {n.split('.')[-1] if 'Combined' in n else n: v.pixels for n, v in ch.items()}
    z = next((v for n, v in k.items() if 'Depth' in n or n.endswith('.Z')), None); return np.dstack([k['R'], k['G'], k['B']]).astype(np.float32), z
def aces(x):  # the same film curve as the first version, so night stays night
    a = np.array([[.59719, .35458, .04823], [.07600, .90834, .01566], [.02840, .13383, .83777]], np.float32); b = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]], np.float32); x = x @ a.T; x = (x * (x + .0245786) - .000090537) / (x * (.983729 * x + .4329510) + .238081); return np.clip(x @ b.T, 0, 1)
def srgb(x): return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def title(i, H):
    if (i, H) not in _t: im = cv2.imread(f'{TD}/title{i}.png', -1); _t[i, H] = cv2.resize(im, (H * 16 // 9, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 if im.shape[0] != H else im.astype(np.float32) / 255
    return _t[i, H]
def finish(p, f, shot, H=None, titles=True, fps=24, flash=0., after=None, gain=1.):
    x, z = read(p); g = {**G['all'], **G.get(shot, {})}; h, w = x.shape[:2]
    if z is not None and g.get('fog'): c, a, b, m = g['fog']; k = np.clip((z - a) / (b - a), 0, 1)[..., None] * m; x = x * (1 - k) + np.array(c, np.float32) * k
    x = np.nan_to_num(x * g['exposure'] * gain * np.array(g.get('wb', [1, 1, 1]), np.float32))
    s = h / 1080; l = np.minimum(np.maximum(x - g['glow_at'], 0), 6); gl = sum(cv2.GaussianBlur(l, (0, 0), r * s) * k for r, k in ((6, .30), (22, .30), (70, .28))); x = x + gl * g['glow']
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot((xx - w / 2), (yy - h * .49)) / w; v = np.clip((d - .24) / .40, 0, 1); x = x * ((1 - g['vig'] * (v * v * (3 - 2 * v))) ** 2)[..., None]
    y = srgb(aces(x / .6)); 
    if H and H != h: y = np.clip(cv2.resize(y.astype(np.float32), (H * 16 // 9, H), interpolation=cv2.INTER_CUBIC), 0, 1); h, w = y.shape[:2]
    l = (y @ np.array([.2126, .7152, .0722], np.float32))[..., None]; y = l + (y - l) * g['sat']; y = (y - .5) * g['contrast'] + .5 + g['lift']; y = y + flash * .30 * np.array([.73, .80, .96], np.float32) * (1 - y)
    r = np.random.default_rng(f); n = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), .7 * max(1, h / 1080)); y = y + (n * g['grain'] * (.35 + np.clip(1 - np.abs(l[..., 0] * 2 - .7), 0, 1)))[..., None]
    y = np.clip(y, 0, 1)[..., ::-1]
    if after: y = after(np.ascontiguousarray(y, np.float32))
    return ends(y, f, h, titles, fps)
def ends(y, f, h, titles=True, fps=24):  # subtitles and labels, then whole numbers
    if titles:
        t = f / fps
        for i, (tx, k) in enumerate(TT['all']):
            q = TT['subs'][i] if i < len(TT['subs']) else TT['labels'][i - len(TT['subs'])]
            if q['t0'] <= t < q['t1']: a = min(1, (t - q['t0']) / (.10 if k == 's' else .25) + .001, (q['t1'] - t) / (.12 if k == 's' else .25)); im = title(i, h); al = im[..., 3:] * a; y = y * (1 - al) + im[..., :3] * al
    return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == '__main__':
    out, *P = sys.argv[1:]; os.makedirs(out, exist_ok=True)
    for q in P: f, shot = q.split(':')[1:]; q = q.split(':')[0]; cv2.imwrite(f'{out}/{os.path.basename(q)[:-4]}.jpg', finish(q, int(f), shot, H=int(os.environ.get('H', 0)) or None, titles=False), [1, 94])
