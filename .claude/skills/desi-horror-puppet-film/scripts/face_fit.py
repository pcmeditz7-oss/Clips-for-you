#!/usr/bin/env python3
"""Warp a front-facing portrait onto the puppet head template.
python3 face_fit.py portrait.png textures/zoya.png --eyes x1,y1,x2,y2 --mouth x,y      (pixels in the portrait: both pupils, mouth centre)"""
import argparse, os, cv2, numpy as np
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('src'); a.add_argument('dst'); a.add_argument('--eyes', required=True); a.add_argument('--mouth', required=True); a = a.parse_args()
im = cv2.imread(a.src)
if im is None: raise SystemExit('cannot read ' + a.src)
e = [float(v) for v in a.eyes.split(',')]; m = [float(v) for v in a.mouth.split(',')]; p, q = sorted([e[:2], e[2:]]); N = 1024
T = np.float32([[N * (.5 - .1875), N * .4775], [N * (.5 + .1875), N * .4775], [N * .5, N * .770]])  # where engine/puppet.js places eyes and mouth
o = cv2.warpAffine(im, cv2.getAffineTransform(np.float32([p, q, m]), T), (N, N), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
os.makedirs(os.path.dirname(os.path.abspath(a.dst)), exist_ok=True); cv2.imwrite(a.dst, o); print('wrote', a.dst)
