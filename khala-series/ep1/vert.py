"""The film as 9:16 parts for Instagram.   vert.py K...  -> ep1/v/parts/part_K.mp4 (picture only)     vert.py --pic OUT f...  -> single finished pictures
Every shot is a window that follows the people (vpath.py); the shots in ep1/vout were made again in Blender as upright pictures."""
import sys, os, json, math, subprocess, numpy as np, cv2; H_ = os.path.dirname(os.path.abspath(__file__)); K_ = os.path.dirname(H_); sys.path[:0] = [H_, K_]; os.environ.setdefault('TITLES_DIR', H_ + '/out/titles'); cv2.setNumThreads(1)
import post, fx; from vpath import T, S, SH, FPS, WIN, path, ease; from vcam import V
class Quick:  # the wide, soft glows are made on a small picture: same look, far quicker
    def __getattr__(s, n): return getattr(cv2, n)
    def GaussianBlur(s, x, k, sg, *a, **q):
        r = 4 if sg >= 12 else 2 if sg >= 5 else 1
        if r == 1 or x.shape[0] < 300: return cv2.GaussianBlur(x, k, sg, *a, **q)
        h, w = x.shape[:2]; return cv2.resize(cv2.GaussianBlur(cv2.resize(x, (w // r, h // r), interpolation=cv2.INTER_AREA), (0, 0), sg / r), (w, h), interpolation=cv2.INTER_LINEAR).reshape(x.shape)
if not os.environ.get('SLOW'): post.cv2 = fx.cv2 = Quick()
for g in post.G.values():
    for k in ('grain', 'vig'):
        if k in g: g[k] = 0
W, H, B = 1080, 1920, np.float32; LONG = os.environ.get('PLAN') == 'long'; VD = H_ + ('/v/long' if LONG else '/v')  # PLAN=long: part 1 as it is, then four parts of two minutes and more
CUT = [0, 26, 94, 174, 243, 311] if LONG else [0, 26, 60, 94, 121, 151, 182, 208, 243, 278, 311]; FIRST = {4: 173} if LONG else {}  # part 4 begins with the last words of part 3 once more
TAIL, LEAD = 58, 8; FLOOR = (16, 47, 94, 279); LABELY = {1: 1290} if LONG else {1: 1290, 8: 1290}; LABELT = {4: 1.7} if LONG else {}; N = len(CUT) - 1; SUBY = 1465  # the lower fifth and the right edge belong to Instagram's buttons
def first(k): return FIRST.get(k, CUT[k - 1])
def part(k): return SH[first(k)][0], SH[CUT[k] - 1][1]
def ends(k): fin = (S[first(k)].get('fx') or {}).get('fin'); return (LEAD if k > 1 and fin not in ('black', 'white', 'fade') else 0), (TAIL if k < N else 0)  # extra frames before and after the film's own
_q = {}
def own(k):  # a part never begins with the last picture of the part before, nor ends with the first of the next
    if _q.get('k') == k: return
    _q.clear(); _q['k'] = k; q = S[first(k)].get('fx') or {}
    if k == 1: S[0]['fx'] = {**q, 'sin': .4}  # the very first picture is there at once
    if q.get('fin') == 'fade': S[first(k)]['fx'] = {**q, 'fin': 'black', 'sin': .5}
    elif q.get('fin') in ('whip', 'hair'): S[first(k)]['fx'] = {a: b for a, b in q.items() if a != 'fin'}
    if k < N and (S[CUT[k]].get('fx') or {}).get('fin') in ('whip', 'hair'): S[CUT[k]]['fx'] = {}
_p, _g, _v = {}, {}, None
def img(p):
    if p not in _g: _g[p] = cv2.imread(p, -1).astype(B) / 255
    return _g[p]
def put(y, im, a, y0=0):  # picture with its own transparency onto the frame
    if a <= 0: return y
    h = im.shape[0]; al = im[..., 3:] * a; y[y0:y0 + h] = y[y0:y0 + h] * (1 - al) + im[..., :3] * al; return y
def up(y, f, i, own):  # cut the window, enlarge, sharpen, grain, darker edges
    global _v
    if not own:
        if i not in _p: _p.clear(); _p[i] = path(i)
        x, z, _ = _p[i]; h, w = y.shape[:2]; m = w * WIN / z; c = x[min(f - SH[i][0], len(x) - 1)] * w; s = W / m; M = np.float32([[s, 0, W / 2 - c * s], [0, s, H / 2 - h / 2 * s]]); y = cv2.warpAffine(y, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT); r, k = 2.2, .85
    else:
        y = cv2.resize(y, (W, H), interpolation=cv2.INTER_LANCZOS4); r, k = 1.5, .55
        if i in FLOOR: t = np.clip((np.arange(H, dtype=B) / H - .62) / .22, 0, 1)[:, None, None]; y = y * (1 - t * t * (3 - 2 * t))  # in front of the table the floor ends: it sinks into the dark before that
    b = cv2.GaussianBlur(y, (0, 0), r); d = y - b; y = y + np.sign(d) * np.maximum(np.abs(d) - .006, 0) * k
    if _v is None: yy, xx = np.mgrid[0:H, 0:W].astype(B); q = np.hypot((xx - W / 2) / W * .9, (yy - H * .46) / H); q = np.clip((q - .28) / .42, 0, 1); _v = (1 - .42 * q * q * (3 - 2 * q))[..., None]
    n = cv2.GaussianBlur(np.random.default_rng(f).normal(0, 1, (H // 2, W // 2)).astype(B), (0, 0), .6); return np.clip(y * _v + cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * .012, 0, 1)
class VFx(fx.Fx):
    def body(s, y, f, i): return super().body(y, f, i) if y.shape[0] == H else up(super().body(y, f, i), f, i, i in V)
X = VFx(T, {'KHALA AA GAYI': cv2.imread(H_ + '/v/card/title.png', -1), 'JAARI HAI': cv2.imread(H_ + '/v/card/jaari.png', -1)})
def dark(i): return bool((S[i].get('fx') or {}).get('black'))
def raw(f, i, after):
    s = S[i]; lt = f / FPS - s['t0']; fl = 0
    for x in s.get('flash') or []:
        u = lt - (x * (s['t1'] - s['t0']) if 0 <= x <= 1 else x)
        if 0 <= u < .5: fl = max(fl, math.exp(-u * 9) * (1 if u < .05 else .8 + .2 * math.sin(u * 90)))
    k = {}; post.finish(f"{H_}/{'vout' if i in V else 'out'}/frames/f{f:05d}.exr", f, s['set'], titles=False, fps=FPS, flash=fl, gain=(T.get('gain') or {}).get(s['id'].split('_')[0], 1), after=lambda y: k.setdefault('y', after(y))); return k['y']
def shot(f):  # one finished frame without words
    i = next(k for k, (a, b) in enumerate(SH) if a <= f < b)
    def prev():
        if _q.get('i') != i: _q['i'], _q['y'] = i, raw(SH[i][0] - 1, i - 1, lambda y: X.body(y, SH[i][0] - 1, i - 1)).copy()
        return _q['y']
    return X.apply(np.zeros((H, W, 3), B), f, i) if dark(i) else raw(f, i, lambda y: X.apply(y, f, i, prev if i else None))
def one(a):
    k, f = a; p, e = part(k); L = ends(k)[0]
    own(k); i = next((j for j, (x, z) in enumerate(SH) if x <= max(f, p) < z), None)
    if f < p:  # the first picture held for a moment while the light comes up: the first word is never swallowed
        if _q.get('e') != p: _q['e'], _q['l'] = p, np.ascontiguousarray(shot(p), B).copy()
        y = _q['l'] * (.25 + .75 * float(ease((f - p + L + 1) / (L + 1))))
    elif f < e: y = np.ascontiguousarray(shot(f), B)
    else:  # after the last frame: it sinks into the dark, then the card for the next part
        u = (f - e) / FPS
        if u < .5: 
            if _q.get('e') != e: _q['e'], _q['l'] = e, np.ascontiguousarray(shot(e - 1), B).copy()
            z = 1 + .05 * u; y = cv2.warpAffine(_q['l'], cv2.getRotationMatrix2D((W / 2, H * .45), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT) * (1 - ease(u / .5)) ** 1.5
        else: y = np.zeros((H, W, 3), B)
        y = y.astype(B); c = img(f'{VD}/card/next{k + 1}.png'); q = float(ease((u - .45) / .3) * (1 - ease((u - (TAIL / FPS - .25)) / .22))); m = cv2.warpAffine(c, cv2.getRotationMatrix2D((W / 2, 860), 0, 1 + .03 * u), (W, H)); y = put(y, m, q * (.84 + .16 * (fx.wob(u * .5, 3) > -.55)))
    t = f / FPS
    if f < e:
        for n, s in enumerate(T['subs']):
            if s['t0'] <= t < s['t1'] and s['t0'] >= p / FPS - .02: a = min(1, (t - s['t0']) / .08 + .2, (s['t1'] - t) / .10); y = put(y, img(f'{H_}/v/sub/{n}.png'), a, SUBY - 150 + (50 if S[i]['cam'].get('frame') == 'ECU' else 0))
        u = t - (p - L) / FPS; y = put(y, img(f'{VD}/card/label{k}.png'), float(min(1, .35 + u / .25) * (1 - ease((u - LABELT.get(k, 3.0)) / .5))), LABELY.get(k, 232))
    return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8).tobytes()
if __name__ == '__main__':
    from multiprocessing import Pool
    json.dump(dict(fps=FPS, parts=[[*part(k), *ends(k)] for k in range(1, N + 1)]), open(VD + '/parts.json', 'w'))
    if sys.argv[1] == '--list': sys.exit()
    if sys.argv[1] == '--pic':
        R = [cv2.resize(np.frombuffer(one((next(k for k in range(1, N + 1) if part(k)[0] <= f < part(k)[1]), f) if f < 1e5 else (f // 100000, f % 100000)), np.uint8).reshape(H, W, 3), (432, 768), interpolation=cv2.INTER_AREA) for f in map(int, sys.argv[3:])]; C = 6
        while len(R) % C: R.append(np.zeros_like(R[0]))
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(R[j:j + C]) for j in range(0, len(R), C)]), [1, 90]); sys.exit()
    os.makedirs(VD + '/parts', exist_ok=True); J = int(os.environ.get('J', 4))
    for k in sys.argv[1:]:  # K, or K:FIRST:LAST for a piece of a part (counted from its start) -> part_K_FIRST.mp4
        k, *z = map(int, k.split(':')); a, b = part(k); a -= ends(k)[0]; b += ends(k)[1]; p = f'{VD}/parts/part_{k}.mp4'
        if z: a, b, p = a + z[0], a + z[1], f'{p[:-4]}_{z[0]}.mp4'
        w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '12288', p + '.tmp.mp4'], stdin=subprocess.PIPE)
        with Pool(J) as q:
            for x in q.imap(one, [(k, f) for f in range(a, b)], chunksize=3): w.stdin.write(x)
        w.stdin.close(); assert w.wait() == 0; os.replace(p + '.tmp.mp4', p); print('part', k, b - a, 'frames', round((b - a) / FPS, 1), 's', flush=True)
