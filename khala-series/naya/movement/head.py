# how heads, eyes and mouths move: face points in every frame of some pieces
import cv2, numpy as np, sys, json, os, glob
import mediapipe as mp; from mediapipe.tasks.python import vision, BaseOptions
p, out = sys.argv[1], sys.argv[2]; segs = [tuple(map(float, s.split('-'))) for s in sys.argv[3:]]
mod = [m for m in glob.glob(os.path.expanduser('~/.cache/puppet-film/face/*.task'))][0]
L = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=mod), running_mode=vision.RunningMode.IMAGE, num_faces=1, output_face_blendshapes=True, output_facial_transformation_matrixes=True, min_face_detection_confidence=.3))
c = cv2.VideoCapture(p); fps = c.get(5); R = []
for a, b in segs:
    c.set(1, int(a * fps))
    for f in range(int(a * fps), int(b * fps)):
        ok, im = c.read()
        if not ok: break
        h, w = im.shape[:2]; im = cv2.resize(im, (796, 448), interpolation=cv2.INTER_CUBIC if w < 796 else cv2.INTER_AREA); r = L.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB)))
        if not r.face_landmarks: continue
        q = np.array([[l.x * 796, l.y * 448] for l in r.face_landmarks[0]]); M = np.array(r.facial_transformation_matrixes[0]); rm = M[:3, :3] / np.cbrt(np.linalg.det(M[:3, :3])); bs = {x.category_name: x.score for x in r.face_blendshapes[0]}
        R.append(dict(f=f, c=q.mean(0).tolist(), h=float(q[152, 1] - q[10, 1]), yaw=float(np.degrees(np.arctan2(rm[0, 2], rm[2, 2]))), pit=float(np.degrees(np.arcsin(-rm[1, 2]))), rol=float(np.degrees(np.arctan2(rm[1, 0], rm[1, 1]))), bl=(bs['eyeBlinkLeft'] + bs['eyeBlinkRight']) / 2, jaw=float(np.linalg.norm(q[13] - q[14]) / np.linalg.norm(q[10] - q[152])), brow=bs['browInnerUp'], gx=bs['eyeLookOutLeft'] - bs['eyeLookInLeft'], gy=bs['eyeLookUpLeft'] - bs['eyeLookDownLeft']))
json.dump(dict(fps=fps, R=R), open(out, 'w'))
