# every raw line -> voice/<beat id>.wav, ready for the film. Khala's true voice gets a second voice one octave below, a breath and a cave; "deep" lines of the beautiful Khala a hint of it.
import sys, os, subprocess, numpy as np, soundfile as sf; sys.path.insert(0, os.path.abspath('../sk/scripts'))
import synth as S, film as F; from script import SC
SR = S.SR; np.random.seed(3)
def pitch(f, st, formant='shifted', tempo=1):
    o = os.path.abspath('.p.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-af', f'aresample={SR},rubberband=pitch={2 ** (st / 12):.4f}:tempo={tempo}:formant={formant}:pitchq=quality', o], check=True); x, _ = sf.read(o); return x
def fit(x, n): return np.pad(x, (0, max(0, n - len(x))))[:n]
def rms(x): return np.sqrt((x ** 2).mean()) + 1e-9
def monster(f, k=1., slow=.92, tail=.5):
    a = pitch(f, -3.2 * k, 'shifted', slow); n = len(a) + int(tail * SR); a = fit(a, n); lo = fit(pitch(f, -13 * k if k == 1 else -12, 'shifted', slow), n); hi = fit(pitch(f, 4.5, 'preserved', slow), n); t = np.arange(n) / SR; br = F.whisperise(a); br = fit(br, n)
    lo = S.flt(lo, 45, 900) * (1 + .35 * np.sin(2 * np.pi * 31 * t)); late = lambda x, ms: np.concatenate([np.zeros(int(ms * SR / 1000)), x])[:n]; r = rms(a)
    m = a + late(lo, 18) * (.80 * k * r / rms(lo)) + late(br, 35) * (.42 * k * r / rms(br)) + late(hi, 60) * (.13 * k * r / rms(hi)); m = np.tanh(m / (np.abs(m).max() + 1e-9) * 2.0) / 1.2
    rev = S.reverb(m, 'cave'); w = fit(rev, n) if rev.ndim == 1 else fit(rev.mean(1), n); return m * .8 + w * .45
if __name__ == '__main__':
    os.makedirs('voice', exist_ok=True)
    for s in SC:
        for k, i in enumerate(s['items']):
            if 'who' not in i: continue
            f = f"voice/line/{s['id']}_{k:02d}.wav"; b = f"voice/{s['id']}_{k:02d}.wav"
            if i['who'] == 'khala': x = monster(f, 1, .86 if len(i['sub'].split()) < 6 else .93)
            elif i['who'] == 'khala_mask' and i['tag'] in ('deep voice', 'cold whispers', 'slowly'): x = monster(f, .45, .94, .35)
            else: x, _ = sf.read(f); x = x if _ == SR else F.decode(f)
            sf.write(b, x / max(1, np.abs(x).max() / .98), SR, subtype='PCM_16')
            if i['who'] == 'khala': print(b, '%.2f s' % (len(x) / SR), i['sub'])
