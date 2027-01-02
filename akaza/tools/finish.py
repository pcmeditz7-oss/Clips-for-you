"""finish.py <frames_dir> <n_frames> <mix.wav> <out.mp4>   (or: finish.py --still in.png out.png)
Gouache mottling, light bloom, dark storybook corners and diagonal-lit cold-press emboss. Grain size and
strength were measured from the reference frames of the paper-cutout-video-engine skill (Powered by Tech Unlocked)."""
import sys, subprocess, numpy as np
from PIL import Image, ImageFilter
from multiprocessing import Pool
H, W = 1920, 1080
def blur(a, r): return np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(r)), np.float32)
def noise(seed, r, h=H, w=W):
    n = blur((np.random.default_rng(seed).random((h, w)) * 255).astype(np.uint8), r); n -= n.mean(); return n / n.std()
def relief(seed):                                   # height map lit along the main diagonal
    h = noise(seed, 1.5) + .4 * noise(seed + 9, 2.8); e = h - np.roll(np.roll(h, 2, 0), 2, 1); return np.clip(e / e.std(), -3, 3)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt(((xx - W / 2) / (W * .72)) ** 2 + ((yy - H * .47) / (H * .62)) ** 2)
VIG = (1 - .62 * np.clip((d - .55) / .62, 0, 1) ** 1.6)[:, :, None]
def up(seed, r, k): return np.asarray(Image.fromarray(noise(seed, r, H // k, W // k)).resize((W, H), Image.BICUBIC), np.float32)
MOT = (1 + .030 * up(21, 9, 4) + .022 * up(22, 2.5, 4))[:, :, None]                     # uneven paint
BASE = relief(1); TEX = [(BASE * .9 + relief(s) * .25)[:, :, None] for s in (2, 3, 4)]   # fixed paper, slight boil
def paint(im, f, ui=None):
    small = np.asarray(im.resize((W // 4, H // 4), Image.BILINEAR), np.float32)
    hi = np.clip(small - 168, 0, 255).astype(np.uint8)
    glow = np.asarray(Image.fromarray(hi).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC), np.float32)
    a = np.asarray(im, np.float32); a = a + glow * .42 * (1 - a / 255)
    a = a * MOT * VIG; t = TEX[int(f // 2.5) % 3]
    a = a * (1 + .055 * t) + 1.6 * t
    if ui is not None:                                # banner and captions stay crisp, with only a hint of grain
        u = np.asarray(ui, np.float32); k = u[:, :, 3:] / 255; a = a * (1 - k) + (u[:, :, :3] * (1 + .012 * t)) * k
    return Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8))
def one(a): return paint(Image.open(f'{a[0]}/{a[1]:04d}.jpg').convert('RGB'), a[1], Image.open(f'{a[0]}/u{a[1]:04d}.png').convert('RGBA')).tobytes()
if __name__ == '__main__':
    if sys.argv[1] == '--still': p = sys.argv[2].rsplit('/', 1); paint(Image.open(sys.argv[2]).convert('RGB'), 0, Image.open(f'{p[0]}/u{p[1][:4]}.png').convert('RGBA')).save(sys.argv[3]); sys.exit()
    src, n, mix, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', mix, '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
        '-c:v', 'libx264', '-preset', 'faster', '-crf', '24', '-maxrate', '7M', '-bufsize', '14M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', str(n / 30), out], stdin=subprocess.PIPE)
    with Pool(4) as ex:
        for b in ex.imap(one, [(src, i) for i in range(n)], 2): p.stdin.write(b)
    p.stdin.close(); sys.exit(p.wait())
