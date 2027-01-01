# every face in the film: time, size, turn, mouth, eyes, colour of the clothes
import sys, cv2, json, numpy as np, os
os.environ['GLOG_minloglevel']='3'
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
k, n = int(sys.argv[1]), int(sys.argv[2]); m = os.path.expanduser('~/.cache/puppet-film/face/face_landmarker.task')
d = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=m), num_faces=3, min_face_detection_confidence=.35, min_face_presence_confidence=.35, output_face_blendshapes=True))
c = cv2.VideoCapture('ref.mp4'); N = int(c.get(7)); a, b = N * k // n, N * (k + 1) // n; c.set(1, a); out = []
for f in range(a, b):
    ok, im = c.read()
    if not ok: break
    if f % 3: continue
    g = cv2.resize(im, None, fx=2.5, fy=2.5, interpolation=cv2.INTER_CUBIC); r = d.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(g, cv2.COLOR_BGR2RGB)))
    for L, B in zip(r.face_landmarks, r.face_blendshapes):
        P = np.array([[p.x * 398, p.y * 224, p.z * 398] for p in L]); h = np.linalg.norm(P[10] - P[152]); w = np.linalg.norm(P[234] - P[454]); q = P * [1, -1, -1]; x = q[454] - q[234]; y = q[10] - q[152]; z = np.cross(x, y); z /= np.linalg.norm(z); bs = {s.category_name: round(s.score, 2) for s in B if s.category_name in ('jawOpen', 'eyeBlinkLeft', 'eyeBlinkRight', 'browInnerUp', 'mouthSmileLeft')}
        cx, cy = P[152, :2]; box = im[int(min(223, cy + h * .25)):int(min(224, cy + h * .6)) + 1, int(max(0, cx - w * .4)):int(min(398, cx + w * .4)) + 1]; col = np.median(box.reshape(-1, 3), 0).tolist() if box.size else [0, 0, 0]
        out.append(dict(f=f, t=round(f / 30, 2), h=round(float(h), 1), yaw=round(float(np.degrees(np.arctan2(z[0], z[2]))), 1), pitch=round(float(np.degrees(np.arcsin(z[1]))), 1), c=[round(float(v), 1) for v in P[:, :2].mean(0)], col=col, **bs))
json.dump(out, open(f'f{k}.json', 'w')); print(k, len(out))
