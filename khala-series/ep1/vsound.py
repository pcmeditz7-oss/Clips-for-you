"""Sound of the 9:16 parts and joining it to the picture.   vsound.py K...   -> ep1/v/parts/sound_K.wav    with --join also ep1/v/send/khala-aa-gayi-ep1-part-KK.mp4"""
import sys, os, json, subprocess, re, numpy as np, soundfile as sf; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_]
A = [a for a in sys.argv[1:] if a[0] != '-']; J = '--join' in sys.argv; sys.argv = sys.argv[:1]
VD = H_ + ('/v/long' if os.environ.get('PLAN') == 'long' else '/v'); D = json.load(open(VD + '/parts.json')); FPS, N = D['fps'], len(D['parts']); part = lambda k: D['parts'][k - 1][:2]; ends = lambda k: D['parts'][k - 1][2:]  # written by vert.py --list
SR = 48000; W = H_ + '/out/work/'; g10 = lambda d: 10 ** (d / 20)
def sfx(n, s):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H_}/audio/sfx/{n}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; x = np.frombuffer(r, np.float32).copy()[:int(s * SR)]; return x / max(1e-6, np.abs(x).max())
def loud(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = r[r.rindex('Summary'):]; return float(re.search(r'I:\s+(-?[\d.]+)', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+|-inf)', s)[1])
def rd(n, a, b): return sf.read(W + n + '.wav', start=max(0, a), stop=b, always_2d=True)[0]
def make(k):
    p, e = part(k); L, E = ends(k); a, b = p * SR // FPS, e * SR // FPS; l, t = L * SR // FPS, E * SR // FPS; y = rd('mix', a, b)
    if k == N: y = rd('mix', a, sf.info(W + 'mix.wav').frames)[:b - a]
    rms = lambda x: float(np.sqrt((x ** 2).mean())) + 1e-5
    def bed(i, j, ref):  # only the music, as loud as it is inside the mix there
        m = rd('stem_music', i, j); q = rms(rd('mix', *ref)) / rms(rd('premix', *ref)); return np.repeat(m * .5 * g10(-3) * min(q, 4), 2, 1)
    f = int(.012 * SR); y[:f] *= np.linspace(0, 1, f)[:, None]; out = [y]
    if L: m = bed(a - l, a + f, (a, a + 3 * SR)); m[:l] *= np.linspace(0, 1, l)[:, None] ** 2; m[l:] *= np.linspace(1, 0, f)[:, None]; y[:f] += m[l:]; out.insert(0, m[:l])
    if E:
        x = int(.03 * SR); m = bed(b, b + t, (b - 4 * SR, b)); u = np.arange(len(m)) / SR; m *= np.clip((t / SR - u) / 1.1, 0, 1)[:, None] ** 1.5
        r = np.linspace(0, 1, x)[:, None]; r = r * r * (3 - 2 * r); m[:x] = m[:x] * r + rd('mix', b, b + x) * (1 - r)  # no click where the film stops
        h = sfx('dhak', 1.9); at = int(.46 * SR); h = h[:len(m) - at] * np.minimum(1, np.arange(min(len(h), len(m) - at))[::-1] / (.35 * SR)); m[at:at + len(h)] += h[:, None] * .5
        c = sfx('chain_drag', 1.5); at = int(.75 * SR); c = c[:len(m) - at] * np.minimum(1, np.arange(min(len(c), len(m) - at))[::-1] / (.5 * SR)) * np.minimum(1, np.arange(min(len(c), len(m) - at)) / (.2 * SR)); m[at:at + len(c)] += c[:, None] * .10; out.append(m)
    y = np.vstack(out); o = f'{VD}/parts/sound_{k}'; sf.write(o + '_raw.wav', y, SR, subtype='FLOAT'); I, _ = loud(o + '_raw.wav'); d = 0
    for _ in range(4):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o + '_raw.wav', '-af', f'volume={-14 - I + d:.2f}dB,aresample=192000,alimiter=limit=0.66:attack=3:release=60:level=false', '-ar', str(SR), '-c:a', 'pcm_s16le', o + '.wav'], check=True); Q, tp = loud(o + '.wav')
        if abs(Q + 14) < .25: break
        d += -14 - Q
    os.remove(o + '_raw.wav'); print('part', k, 'seconds', round(len(y) / SR, 2), 'was', I, 'now', Q, 'peak', tp, 'gain', round(-14 - I + d, 1), flush=True)
def join(k):
    os.makedirs(VD + '/send', exist_ok=True); o = f'{VD}/send/khala-aa-gayi-ep1-{"long-" if VD.endswith("long") else ""}part-{k:02d}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{VD}/parts/part_{k}.mp4', '-i', f'{VD}/parts/sound_{k}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', o], check=True); print(o, os.path.getsize(o) >> 20, 'MB', loud(o))
for k in map(int, A):
    make(k)
    if J: join(k)
