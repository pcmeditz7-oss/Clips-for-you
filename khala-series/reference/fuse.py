# many small pictures of the same face -> one clean frontal skin picture + the shape of the face
import sys, os, json, cv2, numpy as np
os.environ['GLOG_minloglevel'] = '3'
SEED = dict(zoya=[210, 9414, 4716, 2607, 9393, 7401, 4980, 963], ammi=[96, 117, 2460, 1479, 1305, 6540, 7209, 1296, 9699], lady=[4698, 4734, 4563, 4509, 14697, 6465, 14124, 4635], sana=[6768, 6744, 7050, 7524, 7503, 5148, 6711], khala=[10158, 10146, 10020, 10002, 5262, 6072, 6042, 5247], khalaw=[10158, 10146, 10020, 10002], khalab=[5262, 6072, 6042, 5247, 5232])
CEN = {12310: (220, 85), 12330: (219, 91), 12350: (217, 93), 12370: (217, 94), 12390: (215, 100)}
SEED['man'] = list(CEN); SEED['ladyn'] = [4563, 4509, 4488, 14697, 14124, 6465, 4386, 6432]; SEED['khalac'] = [15036, 15048, 15060]
SK = dict(ladyn='#c49470', khalac='#8d8a88', man='#b98a68', zoya='#c8987a', ammi='#c89a80', lady='#c49470', sana='#cda083', khala='#8d8a88', khalaw='#8d8a88', khalab='#8d8a88')
CAN = np.array([[float(x) for x in l.split()[1:4]] for l in open(os.path.expanduser('~/.cache/puppet-film/face/canon.obj')) if l.startswith('v ')])
TRI = np.array([[int(x.split('/')[0]) - 1 for x in l.split()[1:4]] for l in open(os.path.expanduser('~/.cache/puppet-film/face/canon.obj')) if l.startswith('f ')])
RIG = [10,152,33,133,263,362,1,168,6,234,454,127,356,151,9,5,4]
N = 1024
def land():
    import mediapipe as mp; from mediapipe.tasks.python import vision, BaseOptions
    d = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=os.path.expanduser('~/.cache/puppet-film/face/face_landmarker.task')), num_faces=2, min_face_detection_confidence=.3, min_face_presence_confidence=.3, output_face_blendshapes=True))
    def f(im, k=3, c=None):
        o = np.zeros(3)
        if c is not None: x, y = int(max(0, c[0] - 60)), int(max(0, c[1] - 60)); im = im[y:y + 120, x:x + 120]; o = np.array([x, y, 0]); k = 6
        g = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); r = d.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(g, cv2.COLOR_BGR2RGB))); h, w = im.shape[:2]
        return [(np.array([[p.x * w, p.y * h, p.z * w] for p in L]) + o, {s.category_name: s.score for s in B}) for L, B in zip(r.face_landmarks, r.face_blendshapes)]
    return f
def front(P):  # straighten and bring to one size
    q = P[:468] * [1, -1, -1]; a, b = q[RIG], CAN[RIG]; ma, mb = a.mean(0), b.mean(0); U, S, Vt = np.linalg.svd((a - ma).T @ (b - mb)); D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]); R = Vt.T @ D @ U.T; s = np.trace(np.diag(S) @ D) / ((a - ma) ** 2).sum(); return (R @ (q - ma).T).T * s + mb, R
if __name__ == '__main__':
    who = sys.argv[1]; L = land(); cap = cv2.VideoCapture('ref.mp4'); IM, PP, VV, W, OP = [], [], [], [], []; fs = json.load(open('faces.json'))
    for s in SEED[who]:
        c0 = CEN[s] if s in CEN else min(fs, key=lambda a: abs(a['f'] - s) + (0 if a['h'] > 60 else 500))['c']; cap.set(1, max(0, s - 9)); last = None; row = {}
        for f in range(max(0, s - 9), s + 10): row[f] = cap.read()[1]
        for f in sorted(row, key=lambda f: abs(f - s)):
            im = row[f]; R_ = [r for r in L(im, 3, c0 if who == 'man' else None) if np.linalg.norm(r[0][:, :2].mean(0) - c0) < (25 if who == 'man' else 45)]
            if not R_: continue
            P, B = R_[0]; v, R = front(P); h = np.linalg.norm(P[10, :2] - P[152, :2]); yaw = abs(np.degrees(np.arctan2(R[0, 2], R[2, 2])))
            if B['eyeBlinkLeft'] > .45 and 'khala' not in who: continue
            IM.append(im); PP.append(P[:468]); VV.append(v); OP.append(B['jawOpen'] + .5 * B['mouthSmileLeft'] * ('khala' not in who)); W.append((h / 100) ** 2 * max(.1, 1 - yaw / 30))
    W = np.array(W); OP = np.array(OP); VV = np.array(VV); calm = OP <= np.quantile(OP, .35); V = np.median(VV[calm], 0); print(who, len(IM), 'pictures', int(calm.sum()), 'calm')
    x0, x1, y0, y1 = V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(); sz = max(x1 - x0, y1 - y0) * 1.08; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; uv = np.c_[(V[:, 0] - cx) / sz + .5, .5 - (V[:, 1] - cy) / sz]  # 0..1, y down
    tid = np.full((N, N), -1, np.int32); order = np.argsort([V[t, 2].mean() for t in TRI])
    for i in order: cv2.fillConvexPoly(tid, np.round(uv[TRI[i]] * N * 16).astype(np.int32), int(i), lineType=8, shift=4)
    yy, xx = np.nonzero(tid >= 0); T = TRI[tid[yy, xx]]; a, b, c = (uv[T[:, k]] * N for k in range(3)); p = np.c_[xx, yy] + .0; d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); d = np.where(np.abs(d) < 1e-6, 1e-6, d); l0 = ((b[:, 1] - c[:, 1]) * (p[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (p[:, 1] - c[:, 1])) / d; l1 = ((c[:, 1] - a[:, 1]) * (p[:, 0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (p[:, 1] - c[:, 1])) / d; l2 = 1 - l0 - l1
    M = (tid >= 0).astype(np.float32); big = 110
    def warp(im, P):
        q = P[T[:, 0], :2] * l0[:, None] + P[T[:, 1], :2] * l1[:, None] + P[T[:, 2], :2] * l2[:, None]; mx = np.full((N, N), -9, np.float32); my = mx.copy(); mx[yy, xx] = q[:, 0]; my[yy, xx] = q[:, 1]; return cv2.remap(im, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    blur = lambda z, s: cv2.resize(cv2.GaussianBlur(cv2.resize(z, (256, 256), interpolation=cv2.INTER_AREA), (0, 0), s / 4), (N, N), interpolation=cv2.INTER_LINEAR)
    wm = blur(M, big) + 1e-3
    def flat(t):  # take the lamp out of the picture
        t = t.astype(np.float32) + 2; lo = blur(t * M[..., None], big) / wm[..., None]; return np.clip(t / np.maximum(lo, 6), 0, 3)
    X = [flat(warp(i, P)) for i, P in zip(IM, PP)]
    # drop blurred ones
    sh = np.array([cv2.Laplacian(cv2.GaussianBlur(x.mean(2), (0, 0), 3), cv2.CV_32F)[300:700, 300:700].std() for x in X]); keep = np.argsort(-sh * np.sqrt(W))[:int(os.environ.get('TOP', 48))]; X = [X[i] for i in keep]; w = W[keep] * sh[keep] / sh[keep].max(); print('  used', len(X))
    mean = np.average(np.stack(X[:12]), 0, weights=w[:12]); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g8 = lambda z: np.clip(z.mean(2) * 110, 0, 255).astype(np.uint8); gx, gy = np.meshgrid(np.arange(N, dtype=np.float32), np.arange(N, dtype=np.float32))
    for it in range(2):
        Y = []
        for x in X:
            fl = dis.calc(cv2.GaussianBlur(g8(mean), (0, 0), 3), cv2.GaussianBlur(g8(x), (0, 0), 3), None); fl = np.clip(cv2.GaussianBlur(fl, (0, 0), 14), -14, 14); Y.append(cv2.remap(x, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR))
        S = np.stack(Y); med = np.median(S, 0); rw = w[:, None, None] * np.exp(-((S - med).mean(3) / .13) ** 2); mean = (S * rw[..., None]).sum(0) / (rw.sum(0)[..., None] + 1e-6)
    sk = np.array([int(SK[who][i:i + 2], 16) for i in (5, 3, 1)], np.float32); out = np.clip(mean * sk, 0, 255); np.savez_compressed(f'fu_{who}.npz', img=out.astype(np.float32), V=V, uv=uv, M=M, sz=sz)
    s1 = out + 1.1 * (out - cv2.GaussianBlur(out, (0, 0), 3.2)) + .5 * (out - cv2.GaussianBlur(out, (0, 0), 8)); cv2.imwrite(f'fu_{who}.png', np.clip(s1, 0, 255).astype(np.uint8) * (M[..., None] > 0))
