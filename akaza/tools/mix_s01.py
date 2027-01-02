"""mix_s01.py <out.wav>   voice + repo sound effects + synthesised paper tear, wind and coins."""
import sys, subprocess, pathlib, numpy as np
R = pathlib.Path(__file__).resolve().parents[1]; SR = 48000; DUR = 5.5; N = int(SR * DUR)
def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
bus = np.zeros(N, np.float32); rng = np.random.default_rng(5)
def put(x, t, peak):
    x = x / (np.abs(x).max() + 1e-9) * peak; i = int(t * SR); j = min(N, i + len(x)); bus[i:j] += x[:j - i]
def band(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F, len(x)).astype(np.float32)
sfx = R.parent / 'episode1/sfx'; imp, who, ris = (load(sfx / f'{k}.mp3') for k in ('impact', 'whoosh', 'riser'))
hitfx = imp * np.exp(-np.arange(len(imp)) / SR / .13)                                                          # short thud, no rumble over the words
put(band(rng.standard_normal(N), 120, 700) * (1 + .5 * np.sin(np.arange(N) / SR * 2.2)), 0, .035)         # wind bed
put(who, .0, .16); put(hitfx, .80, .42); put(ris[-int(1.1 * SR):], 1.75, .12)
L = int(.95 * SR); t = np.arange(L) / L                                                                      # paper rip
grain = np.repeat(rng.random(L // 90 + 1) ** 4, 90)[:L]; env = np.minimum(1, t * 9) * (1 - t) ** .6 * (.35 + 1.1 * np.exp(-((t - .55) / .2) ** 2))
rip = band(rng.standard_normal(L), 900, 9000) * (.25 + grain) * env; put(np.tanh(rip / rip.std() * .9), 84 / 30, .30)
put(who, 95 / 30, .14); C = 129 / 30; put(hitfx, C - .07, .46)
for k in range(9):                                                                                           # coin jingle
    m = int(.35 * SR); q = np.arange(m) / SR; f0 = 3100 + rng.random() * 2600
    put(sum(np.sin(2 * np.pi * f0 * r * q) for r in (1, 1.52, 2.31)) * np.exp(-q * 16), C + .06 + k * .075 + rng.random() * .03, .05 * (1 - k * .07))
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(R / 'audio/s01.mp3'), '-af', 'highpass=f=70,acompressor=threshold=-26dB:ratio=3.5:attack=4:release=90:makeup=3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy(); v = v / np.abs(v).max() * .8; voice = np.zeros(N, np.float32); i = int(.2 * SR); voice[i:i + len(v)] = v[:N - i]
e = np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same'); duck = 1 - .6 * np.clip(e / .08, 0, 1)
mix = voice + bus * duck; k = int(.18 * SR); mix[-k:] *= np.linspace(1, 0, k)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9', '-ar', str(SR), '-ac', '2', sys.argv[1]], input=mix.astype(np.float32).tobytes(), check=True)
