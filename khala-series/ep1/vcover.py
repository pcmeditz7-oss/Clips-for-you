"""Cover pictures 1080x1920 of the parts: vcover.py K:FRAME[:pixels moved up] ... -> ep1/v/send/cover-KK.jpg. Everything that matters lies in the middle 3:4, which is what the profile page shows."""
import sys, os; A = sys.argv[1:]; sys.argv = sys.argv[:1]; from vert import *; from vcards import worn, HOOK, LONG as HL
LINE = {1: 'Raat ko baal baandh lena', **(HL if LONG else HOOK)}; os.makedirs(VD + '/send', exist_ok=True)
X.cards = {}  # the film's own title card never shows on a cover
for a in A:
    k, f, up_ = (list(map(int, a.split(':'))) + [0])[:3]; i = next(j for j, (x, z) in enumerate(SH) if x <= f < z); own(k); S[i]['fx'] = {q: v for q, v in (S[i].get('fx') or {}).items() if q not in ('fin', 'fout')}
    y = np.ascontiguousarray(shot(f), B).copy(); y = np.vstack([y[up_:], np.repeat(y[-1:], up_, 0)]) if up_ else y; y *= (1 - ease(np.clip((np.arange(H)[:, None, None].astype(B) - (H - up_ - 260)) / 250, 0, 1))) if up_ else 1; l = float(np.percentile(y[300:1200], 97)); y = np.clip(y * min(1.5, max(1, .78 / max(l, .2))), 0, 1)  # dark pictures a little lighter: a cover is seen thumb sized
    t = np.linspace(0, 1, H)[:, None, None].astype(B); y *= 1 - .86 * ease(np.clip((t - .54) / .22, 0, 1)) - 0; y *= 1 - .45 * ease(np.clip((.20 - t) / .14, 0, 1))
    y = put(y, worn([('KHALA', 196, 1190, 'big'), ('AA GAYI', 168, 1370, 'big'), (f'PART {k}', 78, 1510, 'small'), (LINE[k], 50, 1606, 'small')], W, H, 170, 20 + k).astype(B) / 255, 1); cv2.imwrite(f'{VD}/send/{"long-" if LONG else ""}cover-{k:02d}.jpg', np.clip(y, 0, 1) * 255, [1, 93]); print(k, f, round(l, 2))
