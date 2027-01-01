# the man is only 50 pixels high in the video: use his better half for both sides, then bring back detail
import cv2, numpy as np, os
from fuse import CAN, TRI
N = 1024; d = np.load('fu_man.npz'); im, V, uv, sz = d['img'], d['V'], d['uv'], d['sz']
mir = np.array([np.argmin(((CAN - c * [-1, 1, 1]) ** 2).sum(1)) for c in CAN]); m = lambda a: a[mir] * [-1, 1, 1]
V0 = V - [(V[234, 0] + V[454, 0]) / 2, 0, 0]; Vs = (V0 + m(V0)) / 2; us = np.c_[Vs[:, 0] / sz + .5, uv[:, 1] * 0 + .5 - (Vs[:, 1] - (V[:, 1].min() + V[:, 1].max()) / 2) / sz]
def warp(src, a, b):  # a: where every point is in src, b: where it shall be
    tid = np.full((N, N), -1, np.int32)
    for i in np.argsort([Vs[t, 2].mean() for t in TRI]): cv2.fillConvexPoly(tid, np.round(b[TRI[i]] * N * 16).astype(np.int32), int(i), lineType=8, shift=4)
    yy, xx = np.nonzero(tid >= 0); T = TRI[tid[yy, xx]]; A, B, C = (b[T[:, k]] * N for k in range(3)); D = (B[:, 1] - C[:, 1]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 1] - C[:, 1]); D = np.where(abs(D) < 1e-6, 1e-6, D)
    l0 = ((B[:, 1] - C[:, 1]) * (xx - C[:, 0]) + (C[:, 0] - B[:, 0]) * (yy - C[:, 1])) / D; l1 = ((C[:, 1] - A[:, 1]) * (xx - C[:, 0]) + (A[:, 0] - C[:, 0]) * (yy - C[:, 1])) / D; q = a[T[:, 0]] * l0[:, None] + a[T[:, 1]] * l1[:, None] + a[T[:, 2]] * (1 - l0 - l1)[:, None]
    mx = np.full((N, N), -9, np.float32); my = mx.copy(); mx[yy, xx] = q[:, 0] * N; my[yy, xx] = q[:, 1] * N; return cv2.remap(src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), (tid >= 0).astype(np.float32)
a, M = warp(im, uv, us); f = a[:, ::-1]; x = np.arange(N) / N; w = np.clip((x - .44) / .16, 0, 1); w = (w * w * (3 - 2 * w) * .92)[None, :, None]; o = a * (1 - w) + f * w
np.savez_compressed('fu_mans.npz', img=o.astype(np.float32), V=Vs, uv=us, M=M, sz=sz); cv2.imwrite('fu_mans.png', np.clip(o + 1.0 * (o - cv2.GaussianBlur(o, (0, 0), 5)), 0, 255).astype(np.uint8) * (M[..., None] > 0).astype(np.uint8))
