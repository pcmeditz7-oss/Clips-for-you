"""finish.py <frames_dir> <n_frames> <mix.wav> <out.mp4>
Paper tooth (soft-light, stepped at 12fps) + light sharpening, then H.264 encode.
Paper finish adapted from the paper-cutout-video-engine skill (Powered by Tech Unlocked)."""
import sys, subprocess, numpy as np
from PIL import Image, ImageFilter
from concurrent.futures import ThreadPoolExecutor
src, n, mix, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
H, W = 1920, 1080
def tooth(seed):
    r = np.random.default_rng(seed); acc = np.zeros((H, W), np.float32)
    for blur, amp in ((.7, 1.0), (1.8, 1.1), (4.5, .7)):
        a = Image.fromarray((r.random((H, W)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
        a = np.asarray(a, np.float32); e = a - np.roll(np.roll(a, 1, 0), 1, 1); acc += amp * e / e.std()
    acc /= acc.std()
    return np.clip(.5 + acc * .085, 0, 1)[:, :, None]
base = tooth(1); tex = [base * .7 + tooth(s) * .3 for s in (2, 3, 4)]   # mostly fixed paper, slight boil
def one(f):
    b = np.asarray(Image.open(f'{src}/{f:04d}.png').convert('RGB'), np.float32) / 255
    t = tex[int(f // 2.5) % 3]; s = (1 - 2 * t) * b * b + 2 * t * b
    im = Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8))
    return im.filter(ImageFilter.UnsharpMask(1.2, 45, 2)).tobytes()
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', mix,
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', str(n / 30), out], stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
    for i in range(0, n, 8):
        for d in ex.map(one, range(i, min(n, i + 8))): p.stdin.write(d)
p.stdin.close(); sys.exit(p.wait())
