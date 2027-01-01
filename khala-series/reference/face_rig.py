#!/usr/bin/env python3
"""Turn a front-facing portrait into a moving half-real puppet face (skin picture + mesh that blinks, talks, frowns).
python3 face_rig.py portrait.png faces/zoya [--soft 0.5]        writes faces/zoya.json and faces/zoya.jpg
Needs: pip install mediapipe opencv-python-headless numpy. The mesh and landmark model are downloaded once (4 MB)."""
import argparse, json, os, urllib.request, cv2, numpy as np
C = os.path.expanduser('~/.cache/puppet-film/face'); os.makedirs(C, exist_ok=True)
def get(url, name):
    f = os.path.join(C, name)
    if not os.path.exists(f): urllib.request.urlretrieve(url, f + '.tmp'); os.replace(f + '.tmp', f)
    return f
R_UP = [246,161,160,159,158,157,173]; R_LO = [7,163,144,145,153,154,155]; L_UP = [466,388,387,386,385,384,398]; L_LO = [249,390,373,374,380,381,382]
R_UP2 = [247,30,29,27,28,56,190]; L_UP2 = [467,260,259,257,258,286,414]; R_LO2 = [25,110,24,23,22,26,112]; L_LO2 = [255,339,254,253,252,256,341]
LIP_LO = [[95,88,178,87,14,317,402,318,324],[96,89,179,86,15,316,403,319,325],[77,90,180,85,16,315,404,320,307],[146,91,181,84,17,314,405,321,375]]
LIP_UP = [[191,80,81,82,13,312,311,310,415],[183,42,41,38,12,268,271,272,407],[184,74,73,72,11,302,303,304,408],[185,40,39,37,0,267,269,270,409]]
EYE = [{33,133,*R_UP,*R_LO}, {263,362,*L_UP,*L_LO}]; MOUTH = {78,308,*LIP_LO[0],*LIP_UP[0]}
OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
RIGID = [10,152,33,133,263,362,1,168,6,234,454,61,291,127,356,151,9]

KEEP = False  # leave every mark on the skin as it is

def landmarks(im):
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    m = get('https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task', 'face_landmarker.task')
    d = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=m)))
    r = d.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB))); d.close()
    if not r.face_landmarks: raise SystemExit('no face found: use a straight, evenly lit portrait')
    h, w = im.shape[:2]; return np.array([[p.x * w, p.y * h, p.z * w] for p in r.face_landmarks[0]])

def build(src, dst, soft=.35, eye=.10, N=1024, P=None):
    im = cv2.imread(src)
    if im is None: raise SystemExit('cannot read ' + src)
    k = 1400 / max(im.shape[:2]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC) if k > 1 and P is None else im
    P = landmarks(im) if P is None else P; e0 = np.linalg.norm(P[33, :2] - P[263, :2]); c0 = P[[9, 8, 151], :2].mean(0); yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]; zone = (((xx - c0[0]) / (e0 * .12)) ** 2 + ((yy - c0[1]) / (e0 * .34)) ** 2 < 1)
    lb = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); big = cv2.GaussianBlur(lb, (0, 0), e0 * .07); dot = zone & ((lb[..., 1] - big[..., 1] > 6) | (lb[..., 0] - big[..., 0] < -34)); dot &= (lb[..., 1] - big[..., 1] > 3)
    if dot.sum() > 20 and not KEEP: im = cv2.inpaint(im, cv2.dilate(dot.astype(np.uint8), np.ones((3, 3)), iterations=max(3, int(e0 * .012))), 7, cv2.INPAINT_TELEA); print('  a dot on the forehead removed', int(dot.sum()))
    obj = open(get('https://raw.githubusercontent.com/google-ai-edge/mediapipe/master/mediapipe/modules/face_geometry/data/canonical_face_model.obj', 'canon.obj')).read().splitlines()
    can = np.array([[float(x) for x in l.split()[1:4]] for l in obj if l.startswith('v ')]); tri = [[int(x.split('/')[0]) - 1 for x in l.split()[1:4]] for l in obj if l.startswith('f ')]
    tri = [t for t in tri if not any(set(t) <= s for s in (*EYE, MOUTH))]
    # straighten the head: best rigid fit of the picture's landmarks to the standard face
    q = P * [1, -1, -1]; a, b = q[RIGID], can[RIGID]; ma, mb = a.mean(0), b.mean(0); U, S, Vt = np.linalg.svd((a - ma).T @ (b - mb)); D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]); Rm = Vt.T @ D @ U.T
    s = np.trace(np.diag(S) @ D) / ((a - ma) ** 2).sum(); v = (Rm @ (q - ma).T).T * s + mb; yaw = np.degrees(np.arctan2(Rm[0, 2], Rm[2, 2]))
    if abs(yaw) > 14: print(f'warning: head is turned {yaw:.0f} degrees, a straighter portrait works better')
    v[:468, 2] = .45 * v[:468, 2] + .55 * can[:, 2]; v[:, 0] -= (v[234, 0] + v[454, 0]) / 2
    K = .235 / (v[10, 1] - v[152, 1]); ey = v[[33, 133, 263, 362], 1].mean(); v = np.c_[v[:, 0] * K, (v[:, 1] - ey) * K + .0066, (v[:, 2] - v[4, 2]) * K + .124]
    for c_, sd in ((v[[33, 133]].mean(0), -1), (v[[263, 362]].mean(0), 1)):
        w_ = np.exp(-((((v[:468, 0] - c_[0]) / .031) ** 2 + ((v[:468, 1] - c_[1]) / .023) ** 2) ** 1.35)); v[:468, 0] += (v[:468, 0] - c_[0]) * eye * .6 * w_; v[:468, 1] += (v[:468, 1] - c_[1]) * eye * w_
    n = 468; ch = {c: np.zeros(n) for c in ('jaw', 'lidU', 'lidL', 'lidZ', 'brI', 'brO', 'smX', 'smY', 'frX', 'cheek')}
    for up, lo, u2, l2, s_ in ((R_UP, R_LO, R_UP2, R_LO2, 0), (L_UP, L_LO, L_UP2, L_LO2, 0)):
        for i, (a_, b_, c_, d_) in enumerate(zip(up, lo, u2, l2)):
            h = v[a_, 1] - v[b_, 1]; ch['lidU'][a_] = -h * .93; ch['lidU'][c_] = -h * .42; ch['lidL'][b_] = h * .07; ch['lidZ'][a_] = .0030 * np.sin(np.pi * (i + 1) / 8); ch['lidZ'][c_] = .0012
    # jaw: hard split along the lips, soft on the cheeks
    my = (v[13, 1] + v[14, 1]) / 2; mw = abs(v[291, 0] - v[61, 0]) / 2; mx = (v[291, 0] + v[61, 0]) / 2; x, y = v[:n, 0] - mx, v[:n, 1]
    sm = lambda e0, e1, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - e0) / (e1 - e0), 0, 1))
    ch['jaw'] = sm(my + .012, my - .030, y) * (1 - .55 * sm(.045, .088, np.abs(x)))
    for r, ring in enumerate(LIP_LO):
        for i in ring: ch['jaw'][i] = .34 + .66 * np.sqrt(max(0, 1 - (x[i] / (mw * 1.02)) ** 2))
    for r, ring in enumerate(LIP_UP):
        for i in ring: ch['jaw'][i] = -.07 * np.sqrt(max(0, 1 - (x[i] / mw) ** 2)) if r < 3 else 0
    for i in (61, 291, 76, 306, 62, 292, 78, 308): ch['jaw'][i] = .30
    for r in range(2):
        for i in LIP_LO[r] + LIP_UP[r]: v[i, 2] -= (.0045, .0012)[r]
    for sd, B, E_ in ((-1, [70, 63, 105, 66, 107, 55, 65, 52, 53, 46], (33, 133)), (1, [300, 293, 334, 296, 336, 285, 295, 282, 283, 276], (263, 362))):
        c = v[B].mean(0); wd = abs(v[E_[0], 0] - v[E_[1], 0]); eye = v[list(E_)].mean(0); above = sm(eye[1] + .010, c[1] - .002, y) * (1 - .75 * sm(c[1] + .014, c[1] + .05, y)); side = sm(-.004, .008, sd * v[:n, 0])
        u = np.clip((sd * v[:n, 0] - sd * c[0]) / wd, -1.2, 1.2); ch['brI'] += above * side * (.5 - .5 * np.clip(u, -1, 1)); ch['brO'] += above * side * (.5 + .5 * np.clip(u, -1, 1))
    for sd, i in ((-1, 61), (1, 291)):
        g = np.exp(-(((v[:n, 0] - v[i, 0]) / .026) ** 2 + ((y - v[i, 1]) / .022) ** 2)); ch['smX'] += sd * g; ch['smY'] += g
        ck = v[(205, 425)[sd > 0]]; ch['cheek'] += np.exp(-(((v[:n, 0] - ck[0]) / .024) ** 2 + ((y - ck[1]) / .026) ** 2))
    # picture: crop, even out the lighting, calm the pores a little so it reads as a sculpted mask, fill outside the face with skin
    o = P[OVAL, :2]; x0, y0 = o.min(0) - 30; x1, y1 = o.max(0) + 30; sz = max(x1 - x0, y1 - y0); x0 -= (sz - (x1 - x0)) / 2; y0 -= (sz - (y1 - y0)) / 2; 
    M = np.float32([[N / sz, 0, -x0 * N / sz], [0, N / sz, -y0 * N / sz]]); t = cv2.warpAffine(im, M, (N, N), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); uv = (P[:n, :2] - [x0, y0]) / sz; op = (uv[OVAL] * N).astype(np.int32)
    msk = np.zeros((N, N), np.uint8); cv2.fillPoly(msk, [op], 255); inner = cv2.erode(msk, np.ones((3, 3)), iterations=11)
    lab = cv2.cvtColor(t, cv2.COLOR_BGR2LAB).astype(np.float32); skin = np.median(lab[inner > 0], 0); off = (np.abs(lab - skin) * [.55, 1.6, 1.6]).sum(2) > 62; edge = (inner == 0) | (off & (cv2.erode(msk, np.ones((3, 3)), iterations=38) == 0))
    if KEEP: edge[:] = False
    small = lambda z, m: cv2.resize(z, (256, 256), interpolation=m); fill = cv2.inpaint(small(t, cv2.INTER_AREA), cv2.dilate(small(edge.astype(np.uint8), cv2.INTER_NEAREST), np.ones((3, 3))), 5, cv2.INPAINT_TELEA)
    t = np.where(cv2.GaussianBlur(edge.astype(np.float32), (0, 0), 5)[..., None] > .5, cv2.resize(fill, (N, N), interpolation=cv2.INTER_CUBIC), t)
    f = t.astype(np.float32); w = cv2.GaussianBlur(inner.astype(np.float32) / 255, (0, 0), 60) + 1e-3; low = cv2.GaussianBlur(f.mean(2) * (inner > 0), (0, 0), 60) / w; ref = low[inner > 0].mean(); f *= (np.clip(ref / np.maximum(low, 20), .75, 1.35) ** (0 if KEEP else .6))[..., None]
    f = np.clip(f, 0, 255).astype(np.uint8); sm_ = cv2.bilateralFilter(f, 9, 38, 7); f = cv2.addWeighted(f, 1 - soft, sm_, soft, 0)
    gr = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32); hp = gr - cv2.GaussianBlur(gr, (0, 0), 9); hp *= cv2.GaussianBlur(inner.astype(np.float32) / 255, (0, 0), 8); cv2.imwrite(dst + '_b.jpg', np.clip(128 + hp * 2.2, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
    cv2.imwrite(dst + '.jpg', f, [cv2.IMWRITE_JPEG_QUALITY, 90]); c = np.median(f[inner > 0], 0)[::-1]
    eyes = [dict(c=[round(float(z), 5) for z in v[i]], w=round(float(abs(v[a_, 0] - v[b_, 0])), 5), z=round(float(v[[a_, b_], 2].mean()), 5), h=round(float(v[u_, 1] - v[l_, 1]), 5)) for i, a_, b_, u_, l_ in ((468, 33, 133, 159, 145), (473, 263, 362, 386, 374))]
    r5 = lambda A: [round(float(z), 5) for z in np.ravel(A)]
    json.dump(dict(p=r5(v[:n]), uv=r5(np.c_[uv[:, 0], 1 - uv[:, 1]]), t=[int(z) for z in np.ravel(tri)], ch={k_: r5(z) for k_, z in ch.items()}, eyes=eyes, mouth=[round(float(z), 5) for z in (mx, my, v[13, 2], mw)], ring=294, skin='#%02x%02x%02x' % tuple(int(z) for z in c)), open(dst + '.json', 'w'), separators=(',', ':'))
    print(f'{dst}: head turn {yaw:.0f} deg, eye height {eyes[0]["h"]*1000:.1f} mm, skin #%02x%02x%02x' % tuple(int(z) for z in c))

if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('src'); a.add_argument('dst'); a.add_argument('--soft', type=float, default=.35); a.add_argument('--eye', type=float, default=.10); a = a.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(a.dst)), exist_ok=True); build(a.src, a.dst, a.soft, a.eye)
