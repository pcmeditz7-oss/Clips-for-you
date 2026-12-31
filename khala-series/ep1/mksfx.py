# raw downloads -> film-ready sounds: silence at the start cut away (or the hit put at a known moment), level evened out
import numpy as np, soundfile as sf, subprocess, glob, os
from scipy.signal import butter, sosfilt
SR = 48000; import sys; sys.path.insert(0, '../sk/scripts'); import synth; SR = synth.SR
BED = {'drone': -30, 'clock': -34, 'dinner': -34, 'morning_el': -30, 'rain': -25}   # beds: average level
KEEP = {'chain_whip', 'comb', 'heartbeat', 'wall_knock'}                              # timing inside the file is used by the film
os.makedirs('sfx', exist_ok=True)
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def soft(x, crest):  # bring the loudest needles down until the sound has some body
    for _ in range(12):
        x = x / np.abs(x).max(); r = np.sqrt((x ** 2).mean())
        if 1 / r <= crest: break
        x = np.tanh(x * 1.35)
    return x / np.abs(x).max() * .9
for f in sorted(glob.glob('sfx/raw/*.mp3')):
    n = os.path.basename(f)[:-4]; x = rd(f); x = sosfilt(butter(2, 28, 'hp', fs=SR, output='sos'), x); t = ''
    if n in BED or n == 'farewell':
        if n in BED: x = x * 10 ** (BED[n] / 20) / np.sqrt((x ** 2).mean()); x = np.clip(x, -.95, .95)
        if n != 'farewell':  # loop without a seam
            k = int(.8 * SR); w = np.linspace(0, 1, k); y = x[:-k].copy(); y[:k] = x[:k] * np.sqrt(w) + x[-k:] * np.sqrt(1 - w); x = y
    else:
        if n not in KEEP: i = np.argmax(np.abs(x) > np.abs(x).max() * .05); x = x[max(0, i - int(.02 * SR)):]
        x = soft(x, 7.0); h = SR // 50; e = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)]); last = np.nonzero(e > e.max() * .012)[0][-1]; x = x[:min(len(x), (last + 6) * h)]; w = min(len(x), int(.12 * SR)); x[-w:] *= np.linspace(1, 0, w); t = 'loudest at %.2f s' % (e.argmax() / 50)
    sf.write(f'sfx/{n}.wav', x, SR, subtype='PCM_16'); print(f'{n:14s}{len(x) / SR:6.2f} s  {t}')
x, _ = sf.read('sfx/rain.wav'); x = sosfilt(butter(2, 900, 'lp', fs=SR, output='sos'), np.tile(x, 2)); sf.write('sfx/rain_inside.wav', x[len(x) // 2:] * 1.25, SR, subtype='PCM_16')
# built from the downloads: three slow knocks, one stroke of the comb, the blow of the chain with its hit at 0.50 s
def cut(n, a, b, fo=.08): x, _ = sf.read(f'sfx/{n}.wav'); x = x[int(a * SR):int(b * SR)].copy(); k = int(fo * SR); x[-k:] *= np.linspace(1, 0, k); m = int(.004 * SR); x[:m] *= np.linspace(0, 1, m); return x
def put(n, x): sf.write(f'sfx/{n}.wav', x / np.abs(x).max() * .9, SR, subtype='PCM_16'); print('made', n, '%.2f s' % (len(x) / SR))
def three(x, gap): y = np.zeros(int(gap * 2 * SR) + len(x) + 10); [y.__setitem__(slice(i, i + len(x)), y[i:i + len(x)] + x * g) for i, g in ((0, .8), (int(gap * SR), .9), (int(2 * gap * SR), 1.0))]; return y
put('dastak', three(cut('knock3', .69, 2.4, .5), .72)); put('dastak_deewar', three(cut('wall_knock', .63, 2.2, .5), .72)); put('khrr', cut('comb', 3.55, 4.05)); put('khrr2', cut('comb', 4.60, 5.0)); put('dhak', cut('wall_knock', .63, 2.2, .5))
put('vaar', cut('chain_whip', .86, 2.5))
