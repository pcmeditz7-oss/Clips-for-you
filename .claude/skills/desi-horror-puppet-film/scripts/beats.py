#!/usr/bin/env python3
"""Find the beat of a song, and write a ready dance film for it.
python3 beats.py song.mp3                                  -> first beat, seconds per beat, strong hits, silences
python3 beats.py song.mp3 --write dance/film.json --lead khala --crew noor,rehan,nani,chaiwala --set bhootmahal --dance mehfil"""
import argparse, json, os, shutil, subprocess
import numpy as np
SR = 22050; H = 128
def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
def flux(x, bands):
    w = np.hanning(1024); n = 1 + (len(x) - 1024) // H; S = np.stack([np.abs(np.fft.rfft(x[i * H:i * H + 1024] * w)) for i in range(n)], 1); f = np.fft.rfftfreq(1024, 1 / SR); o = []
    for a, b in bands: L = np.log1p(20 * S[(f >= a) & (f < b)]); d = np.maximum(0, L[:, 2:] - L[:, :-2]).mean(0); d = np.r_[0, 0, d]; o.append(d / (np.percentile(d, 99.5) + 1e-9))
    return o, S
def measure(p):
    x = load(p); (low, mid, high), S = flux(x, ((30, 140), (180, 1500), (1500, 6000))); o = low * 1.4 + mid * .6 + high * .7; o = np.maximum(0, o - np.convolve(o, np.ones(200) / 200, 'same')); fr = SR / H; best = (-1,)
    t = np.arange(len(o)) / fr; sm = np.convolve(o, np.hanning(9) / 4, 'same')
    def comb(T, b):  # mean onset strength on the grid, minus what lies between the grid points
        k = np.arange(b, t[-1], T); g = lambda s: np.interp(k + s, t, sm).mean(); return g(0) + .25 * g(T / 2) - .35 * (g(T / 4) + g(3 * T / 4))
    for T in np.arange(.33, .86, .0025):  # 70 - 180 beats a minute, slightly in favour of walking and dancing speed
        for b in np.arange(0, T, .02): v = comb(T, b) * np.exp(-.5 * (np.log2(T / .55) / .75) ** 2); best = max(best, (v, T, b))
    _, T, b = best
    for st in (.0006, .00015):
        c = [(comb(T + i * st, b + j * .004), T + i * st, b + j * .004) for i in range(-6, 7) for j in range(-6, 7)]; _, T, b = max(c)
    LAG = 512 / SR; b = (b + LAG) % T; hits = [round(float(i / fr + LAG), 2) for i in range(4, len(low) - 4) if low[i] > .75 and low[i] == low[max(0, i - 25):i + 26].max()]
    r = np.sqrt(np.convolve(x ** 2, np.ones(2048) / 2048, 'same'))[::H][:len(o)]; q = r < .12 * np.percentile(r, 90); gaps = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if (j - i) / fr > .22 and i / fr > .5: gaps.append([round(i / fr + LAG, 2), round(j / fr + LAG, 2)])
            i = j
        else: i += 1
    return dict(dur=round(len(x) / SR, 2), beat=[round(float(b), 3), round(float(T), 4)], bpm=round(60 / T, 1), hits=hits, silences=gaps)
CAMS = [dict(frame='WS', scale=.98, dy=.07, pitch=7, yaw=-8, move='push', amt=1.1), dict(frame='MWS', scale=1.05, dy=.02, pitch=4, yaw=7, move='orbit'), dict(frame='WS', scale=.95, dy=.07, pitch=4, yaw=0, move='push', amt=1.6, roll=[-2, 2]), dict(frame='MS', pitch=1, yaw=-6, move='push'),
        dict(frame='WS', scale=1.02, dy=.08, pitch=9, yaw=12, move='pull'), dict(frame='MWS', pitch=3, yaw=-10, move='push', roll=[2, -2]), dict(frame='WS', scale=.98, dy=.07, pitch=11, yaw=4, move='craneDown'), dict(frame='MCU', yaw=5, move='push', amt=1.4)]
def film(M, a):
    b0, T = M['beat']; n = int((M['dur'] - b0) / T); st = 4 if T > .5 else 8; crew = [w for w in a.crew.split(',') if w]; B = []; k = 0; i = 0
    while k < n:
        e = min(n, k + st); e = n if n - e < st / 2 else e; c = CAMS[i % len(CAMS)]; close = c['frame'] in ('MCU', 'MS')
        B.append(dict(id=f'd{i + 1:02d}', until=e, shots=[dict(cast=[dict(who=a.lead, dance=a.dance)], crew=dict(who=crew, dance=a.dance), cam=dict(on=a.lead + ('.head' if c['frame'] == 'MCU' else '.chest' if close else '.body'), punch='bar', **c))])); k = e; i += 1
    return dict(title=a.dance, fps=30, size=[1080, 1920] if a.tall else [1920, 1080], tail=round(max(0, M['dur'] - b0 - n * T), 2), subtitles=False, song=dict(file='song' + os.path.splitext(a.song)[1], beat=M['beat']), cast={w: dict(preset=w) for w in [a.lead, *crew]}, beats=[dict(B[0], set=a.set), *B[1:]])
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('song'); p.add_argument('--write'); p.add_argument('--lead', default='khala'); p.add_argument('--crew', default='noor,rehan,nani,chaiwala,masterji,chowkidar'); p.add_argument('--set', default='bhootmahal'); p.add_argument('--dance', default='mehfil'); p.add_argument('--wide', dest='tall', action='store_false'); a = p.parse_args(); M = measure(a.song); print(json.dumps(M))
    if a.write:
        os.makedirs(os.path.dirname(os.path.abspath(a.write)), exist_ok=True); F = film(M, a); d = os.path.join(os.path.dirname(os.path.abspath(a.write)), F['song']['file'])
        if os.path.abspath(a.song) != d: shutil.copy(a.song, d)
        json.dump(F, open(a.write, 'w'), ensure_ascii=False, indent=1); print('wrote', a.write, len(F['beats']), 'scenes')
