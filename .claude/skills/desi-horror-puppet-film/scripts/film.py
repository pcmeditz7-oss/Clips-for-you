#!/usr/bin/env python3
"""film.json -> finished MP4.   python3 film.py <step> film.json [--out out]
steps: voices | timeline | sheet | render | sound | mux | qa | all        (all = every step in order)
Audio comes first: each line's recorded length decides how long its shots last, so voices must exist before the timeline."""
import argparse, json, os, re, shutil, subprocess, sys, urllib.request
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth as S
SR = S.SR
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VDIR = os.environ.get('PUPPET_VOICES', os.path.expanduser('~/.cache/puppet-film/voices'))
PIPER = {'hi_IN-priyamvada-medium': 'hi/hi_IN/priyamvada', 'hi_IN-pratham-medium': 'hi/hi_IN/pratham', 'hi_IN-rohan-medium': 'hi/hi_IN/rohan', 'ur_PK-aegis_female-medium': 'ur/ur_PK/aegis_female', 'ur_PK-fasih-medium': 'ur/ur_PK/fasih'}
# role presets: model, semitones, tempo, rasp (0-1), expressiveness. Rough match to the pitch measured in the reference film.
ROLE = {'girl': ('hi_IN-priyamvada-medium', 1.5, 1.04, 0, .8), 'narrator': ('hi_IN-priyamvada-medium', -.5, 1.06, 0, .6), 'sister': ('hi_IN-priyamvada-medium', 4.0, 1.0, 0, .7), 'mother': ('hi_IN-priyamvada-medium', -2.5, .93, 0, .6),
        'lady': ('hi_IN-priyamvada-medium', -3.5, 1.02, .05, .8), 'witch': ('hi_IN-priyamvada-medium', -6, .86, .5, .6), 'man': ('hi_IN-pratham-medium', 0, 1.06, 0, .8), 'elder': ('hi_IN-pratham-medium', -2.5, .95, .1, .7)}
ROOM = {'house': 'room', 'courtyard': 'yard', 'bluedoor': 'room', 'bridge': 'yard', 'underbridge': 'cave', 'alley': 'yard', 'dawn': 'yard'}
BED = {'house': [('rain_inside', .30)], 'courtyard': [('rain', .42)], 'bluedoor': [('rain_inside', .30)], 'bridge': [('rain', .38), ('water', .3)], 'underbridge': [('water', .8), ('wind', .3)], 'alley': [('rain', .42), ('wind', .3)], 'dawn': [('morning', .8)]}

def run(*c, **k): return subprocess.run([str(x) for x in c], check=True, **k)
def die(m): sys.exit('ERROR: ' + m)
def load(p):
    if not os.path.exists(p): die(f'{p} not found')
    F = json.load(open(p)); F.setdefault('fps', 30); F.setdefault('size', [1280, 720]); st = None; so = None
    if not F.get('beats'): die('film.json needs a "beats" list')
    for i, b in enumerate(F['beats']):
        b.setdefault('id', f'b{i + 1:03d}')
        if not b.get('shots'): die(f'beat {b["id"]} has no shots (use {{"hold":true}} to keep the previous shot running)')
        if not b.get('line') and not b.get('dur'): die(f'beat {b["id"]} has neither a line nor a "dur" in seconds')
        for s in b['shots']:
            if s.get('hold'): continue
            if 'set' in s or 'set' in b: st, so = s.get('set', b.get('set', st)), s.get('setOpts', b.get('setOpts'))
            if not st: die(f'beat {b["id"]}: no "set" given yet')
            s['set'] = st
            if s.get('setOpts', so): s['setOpts'] = s.get('setOpts', so)
            for c in s.get('cast', []):
                if c.get('who') not in F['cast']: die(f'beat {b["id"]}: "{c.get("who")}" is not in cast')
        l = b.get('line')
        if l:
            if l.get('who') not in F['cast']: die(f'beat {b["id"]}: speaker "{l.get("who")}" is not in cast')
            if not l.get('sub'): die(f'beat {b["id"]}: line needs "sub" (Roman Urdu/Hindi subtitle)')
    if len({b['id'] for b in F['beats']}) != len(F['beats']): die('beat ids must be unique')
    return F

# ------------------------------------------------------------------ voices
def model(name):
    if name not in PIPER: die(f'unknown Piper voice {name}; use one of {list(PIPER)}')
    os.makedirs(VDIR, exist_ok=True); f = f'{VDIR}/{name}.onnx'
    for e in ('.json', ''):
        if not os.path.exists(f + e):
            u = f'https://huggingface.co/rhasspy/piper-voices/resolve/main/{PIPER[name]}/medium/{name}.onnx{e}'; print('downloading voice', name + e)
            urllib.request.urlretrieve(u, f + e + '.tmp'); os.replace(f + e + '.tmp', f + e)
    return f
def decode(p):
    r = run('ffmpeg', '-v', 'error', '-i', p, '-ac', 1, '-ar', SR, '-f', 'f32le', '-', capture_output=True); return np.frombuffer(r.stdout, np.float32).astype(np.float64)
def whisperise(x, n=1024, h=256):  # keep the spectrum of the voice, scramble its phase: turns speech into breath
    w = np.hanning(n); o = np.zeros(len(x) + n)
    for i in range(0, len(x) - n, h): o[i:i + n] += np.fft.irfft(np.abs(np.fft.rfft(x[i:i + n] * w)) * np.exp(2j * np.pi * np.random.rand(n // 2 + 1))) * w
    return o[:len(x)] * .75
def trim(x, th=.012, pad=.03):
    e = np.convolve(np.abs(x), np.ones(480) / 480, 'same'); k = np.where(e > th * e.max() * 4)[0]
    return x if not len(k) else x[max(0, k[0] - int(pad * SR)):k[-1] + int(pad * 2 * SR)]
def level(x, db=-19.0):
    e = np.sqrt(np.convolve(x ** 2, np.ones(4800) / 4800, 'same')); a = e[e > .25 * e.max()]; x = x * 10 ** (db / 20) / (np.sqrt((a ** 2).mean()) + 1e-9)
    return np.tanh(x * 1.1) / 1.1
def voices(F, P, W):
    os.makedirs(f'{W}/voice', exist_ok=True); from concurrent.futures import ThreadPoolExecutor
    for m in {F['cast'][b['line']['who']].get('preset', 'girl') for b in F['beats'] if b.get('line') and not own(P, 'voice/' + b['id'])}: model(ROLE.get(m, ROLE['girl'])[0])  # download once, before the parallel part
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex: made = sum(ex.map(lambda b: voice(b, F, P, W), [b for b in F['beats'] if b.get('line')]))
    print(f'voices: {made} made, rest reused')
def voice(b, F, P, W):
        l = b['line']
        out = f'{W}/voice/{b["id"]}.wav'; mine = own(P, 'voice/' + b['id'])
        c = F['cast'][l['who']]; v = c.get('voice', {}); v = {'role': v} if isinstance(v, str) else dict(v); role = 'narrator' if l.get('vo') and v.get('role', c.get('preset')) == 'girl' else v.get('role', c.get('preset', 'girl'))
        m, st, tempo, rasp, ex = ROLE.get(role, ROLE['girl']); m, st, tempo, rasp = v.get('model', m), v.get('pitch', st) + l.get('pitch', 0), v.get('speed', tempo) * l.get('speed', 1), l.get('rasp', v.get('rasp', rasp)); say = l.get('say') or l['sub']
        key = json.dumps([mine and os.path.getmtime(mine), say, m, st, tempo, rasp, l.get('whisper'), l.get('behind')]); kf = out + '.key'
        if os.path.exists(out) and os.path.exists(kf) and open(kf).read() == key: return 0
        if mine: x = level(trim(decode(mine)))
        else:
            if re.fullmatch(r'[\x00-\x7f‘’“”…—–]+', say): die(f'beat {b["id"]}: the free voices need "say" in Devanagari (hi_IN voices) or Urdu script (ur_PK voices), not Roman letters')
            raw = out + '.raw.wav'; run(sys.executable, '-m', 'piper', '-m', model(m), '-f', raw, '--length-scale', round(1 / tempo, 3), '--noise-scale', round(.45 + .35 * ex, 2), '--noise-w-scale', round(.6 + .4 * ex, 2), input=say.encode(), stderr=subprocess.DEVNULL)
            tmp = out + '.p.wav'; run('ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'aresample={SR},rubberband=pitch={2 ** (st / 12):.4f}:formant=shifted:pitchq=quality', tmp); x = level(trim(decode(tmp)))
            if rasp:
                t = np.arange(len(x)) / SR; run('ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'aresample={SR},rubberband=pitch={2 ** ((st - 7) / 12):.4f}', tmp); lo = trim(decode(tmp)); lo = np.pad(lo, (0, max(0, len(x) - len(lo))))[:len(x)]; lo *= .06 / (lo.std() + 1e-9)
                x = level(x * (1 - .35 * rasp) * (1 + .4 * rasp * np.sin(2 * np.pi * 43 * t)) + whisperise(x) * 1.0 * rasp + lo * .55 * rasp)
            os.remove(raw); os.remove(tmp)
        if l.get('whisper'): x = level(whisperise(x) * .9 + x * .6, -20)
        if l.get('behind'): x = level(S.reverb(S.flt(x, 180, 1500), 'room'), -20)  # heard through a door or wall
        sf.write(out, x, SR, subtype='PCM_16'); open(kf, 'w').write(key); return 1

# ------------------------------------------------------------------ timeline
def split_sub(s, a, b, mx=46):
    if len(s) <= mx: return [dict(t0=a, t1=b, text=s)]
    w = s.split(); best = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(s) / 2) - (9 if w[i - 1][-1] in ',.?!…' else 0)); p, q = ' '.join(w[:best]), ' '.join(w[best:]); m = a + (b - a) * len(p) / len(s)
    return split_sub(p, a, m, mx) + split_sub(q, m, b, mx)
def timeline(F, P, W):
    fps = F['fps']; t = 0.0; shots, subs, labels, lines, moods, cues = [], [], [], [], [], []; q = lambda x: round(x * fps) / fps; mood = 'dread'; segs = []
    for b in F['beats']:
        l = b.get('line'); a = t + b.get('pre', 0); end = t + b.get('dur', 0)
        if l:
            x, _ = sf.read(f'{W}/voice/{b["id"]}.wav'); d = len(x) / SR; end = max(end, a + d + b.get('gap', .23)); lines.append(dict(id=b['id'], who=l['who'], vo=bool(l.get('vo') or l.get('behind')), t0=a, t1=a + d, set=None)); subs += split_sub(l['sub'], a, max(a + d + .06, a + .8)); segs.append((a, x))
        end = max(q(end), t + 3 / fps); mood = b.get('mood', mood); moods.append((t, end, mood))
        if b.get('label'): labels.append(dict(t0=t + .1, t1=t + b.get('labelDur', 2.6), text=b['label'].upper()))
        ss = [dict(s) for s in b['shots']]; tot = sum(s.get('w', 1) for s in ss); c = t; first = len(shots)
        for k, s in enumerate(ss):
            n = t + (end - t) * sum(z.get('w', 1) for z in ss[:k + 1]) / tot; n = end if k == len(ss) - 1 else q(n)
            if s.get('hold'):
                if not shots: die('the first shot of the film cannot be "hold"')
                shots[-1]['t1'] = n
            else:
                s.pop('w', None); s.update(id=f'{b["id"]}.{k + 1}', t0=c, t1=n, mood=mood); shots.append(s)
            c = n
        cut = b.get('cut', 0)  # J/L cut: move this beat's opening cut earlier (-) or later (+) than its sound
        if cut and first and first < len(shots): z = q(min(max(t + cut, shots[first - 1]['t0'] + .2), shots[first]['t1'] - .2)); shots[first - 1]['t1'] = shots[first]['t0'] = z
        for e in b.get('sfx', []): e = {'name': e} if isinstance(e, str) else e; cues.append(dict(name=e['name'], t=t + e.get('at', 0), gain=e.get('gain', -8), args=e.get('args', {})))
        t = end
    t = q(t + F.get('tail', .8)); shots[-1]['t1'] = t; moods[-1] = (moods[-1][0], t, moods[-1][2])
    for i in range(len(subs) - 1): subs[i]['t1'] = min(subs[i]['t1'], subs[i + 1]['t0'])
    for i, s in enumerate(shots):
        if s['t1'] - s['t0'] < 1.5 / fps: die(f'shot {s["id"]} is shorter than two frames; raise its weight "w"')
        for f in s.get('flash', []): cues.append(dict(name='thunder', t=s['t0'] + (f * (s['t1'] - s['t0']) if 0 <= f <= 1 else f), gain=-7, args={}))
        if s.get('boom') or (i and shots[i - 1]['mood'] != s['mood'] and s['mood'] in ('dread', 'chase')): cues.append(dict(name='boom', t=s['t0'], gain=-9, args={}))
    for l in lines: l['set'] = next(s['set'] for s in shots if l['t0'] < s['t1'])
    n = int(round(t * fps)) + 2; env = np.zeros(n)
    for a, x in segs:  # mouth opening per frame, from the voice itself
        h = SR // fps; r = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, max(1, len(x) - h), h)]); r = np.clip(r / (np.percentile(r, 92) + 1e-9), 0, 1.1); r = np.where(r < .12, 0, r) ** .75; i0 = int(round(a * fps)); m = min(len(r), n - i0); env[i0:i0 + m] = np.maximum(env[i0:i0 + m], r[:m])
    env = np.maximum(env, np.concatenate([[0], env[:-1]]) * .45)
    T = dict(fps=fps, size=F['size'], cast=F['cast'], shots=shots, lines=lines, subs=subs, labels=labels, env=[round(float(v), 3) for v in env], moods=moods, cues=cues, dur=t)
    for k in ('exposure', 'grade', 'subtitles'):
        if k in F: T[k] = F[k]
    for a in ('textures',):
        if os.path.isdir(f'{P}/{a}') and not os.path.exists(f'{W}/{a}'): os.symlink(os.path.abspath(f'{P}/{a}'), f'{W}/{a}')
    json.dump(T, open(f'{W}/timeline.json', 'w'), ensure_ascii=False, indent=1); print(f'timeline: {t:.1f} s, {len(shots)} shots, {len(lines)} lines'); return T

# ------------------------------------------------------------------ sound
def own(P, n): return next((f'{P}/{n}{e}' for e in ('.wav', '.mp3', '.m4a', '.ogg') if os.path.exists(f'{P}/{n}{e}')), None)
def fit(x, n): return np.pad(x, (0, max(0, n - len(x))))[:n]
def sound(F, P, W):
    T = json.load(open(f'{W}/timeline.json')); N = int(T['dur'] * SR); vo = np.zeros(N); fx = np.zeros(N); bed = np.zeros(N)
    for l in T['lines']: x, _ = sf.read(f'{W}/voice/{l["id"]}.wav'); S.mixin(vo, x if l['vo'] else S.reverb(x, ROOM.get(l['set'], 'room')), l['t0'])
    for c in T['cues']:
        o = own(P, 'sfx/' + c['name'])
        if not o and c['name'] not in S.SFX: die(f'unknown sfx "{c["name"]}"; built in: {sorted(S.SFX)}; or add {P}/sfx/{c["name"]}.wav')
        S.mixin(fx, S.norm(decode(o)) if o else S.SFX[c['name']](**c['args']), c['t'], 10 ** (c['gain'] / 20))
    runs = []  # weather/room beds follow the sets, with 0.12 s crossfades at the cuts
    for s in T['shots']:
        k = json.dumps(s.get('beds', BED.get(s['set'], []) if not (s['set'] == 'bluedoor' and (s.get('setOpts') or {}).get('open')) else [('rain', .34)])); any(p.get('type') == 'torch' for p in s.get('props', [])) and (k := json.dumps(json.loads(k) + [('fire', .55)]))
        if runs and runs[-1][2] == k: runs[-1][1] = s['t1']
        else: runs.append([s['t0'], s['t1'], k])
    cache = {}
    for a, b, k in runs:
        for n, g in json.loads(k):
            if n not in cache: o = own(P, 'sfx/' + n); L = min(T['dur'] + 1, 40.0); y = decode(o) * .5 if o else S.BEDS[n](L); cache[n] = np.tile(y, int(np.ceil(N / len(y))) + 1)
            i, j = max(0, int((a - .12) * SR)), min(N, int((b + .12) * SR)); w = np.minimum(1, np.minimum(np.arange(j - i), np.arange(j - i)[::-1]) / (.12 * SR)); bed[i:j] += cache[n][i:j] * w * g * .5
    mu = own(P, 'music'); music = fit(decode(mu) * .5, N) if mu else S.score(T['dur'], [tuple(m) for m in T['moods']])
    e = np.convolve(np.abs(vo), np.ones(SR // 8) / (SR // 8), 'same'); e = np.clip(e / .045, 0, 1); d = lambda db: 10 ** (-(db * e) / 20)
    g = F.get('mix', {}); m = vo * 10 ** (g.get('voice', 0) / 20) + music * d(4.5) * 10 ** (g.get('music', -3) / 20) + bed * d(3) * 10 ** (g.get('bed', 0) / 20) + fx * d(2) * 10 ** (g.get('sfx', 0) / 20)
    k = int(.004 * SR); sd = S.flt(music + bed, 500); side = np.concatenate([np.zeros(k), sd])[:N] * .22; f = np.minimum(1, np.arange(N)[::-1] / (.5 * SR)); st = np.stack([(m + side) * f, (m - side) * f], 1)
    for n, x in (('voice', vo), ('music', music), ('sfx', fx + bed)): sf.write(f'{W}/stem_{n}.wav', np.clip(x, -1, 1), SR, subtype='PCM_16')
    sf.write(f'{W}/premix.wav', st * .5, SR, subtype='FLOAT'); gain = 0
    for _ in range(6):  # gain into a limiter until the programme sits at -14 LUFS
        run('ffmpeg', '-v', 'error', '-y', '-i', f'{W}/premix.wav', '-af', f'highpass=f=28,volume={gain}dB,acompressor=threshold=-16dB:ratio=2.2:attack=8:release=160,alimiter=limit=0.86:attack=3:release=60:level=0', '-ar', SR, '-c:a', 'pcm_s16le', f'{W}/mix.wav'); I, tp = loud(f'{W}/mix.wav'); gain += (-14.0 - I) * 1.3
        if abs(I + 14) < .4: break
    print(f'sound: {I:.1f} LUFS, true peak {tp:.1f} dBTP')
def loud(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = r[r.rindex('Summary'):]; return float(re.search(r'I:\s+(-?[\d.]+)', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+|-inf)', s)[1])

# ------------------------------------------------------------------ picture, mux, qa
def node(W, *a): run('node', f'{SKILL}/engine/render.js', '--tl', f'{W}/timeline.json', *a)
def qa(F, W, O):
    T = json.load(open(f'{W}/timeline.json')); L = np.array([s['t1'] - s['t0'] for s in T['shots']]); words = [len(b['line']['sub'].split()) for b in F['beats'] if b.get('line')]; talk = sum(l['t1'] - l['t0'] for l in T['lines']); gaps = [b['t0'] - a['t1'] for a, b in zip(T['lines'], T['lines'][1:])]; mv = [s.get('cam', {}).get('move', 'push') for s in T['shots']]; ins = [s for s in T['shots'] if s.get('cam', {}).get('frame') == 'INSERT']; rep = []
    def row(n, v, ok, want): rep.append((ok, f'{"ok  " if ok else "LOOK"}  {n:<34}{v:<16} reference: {want}'))
    row('average shot', f'{L.mean():.2f} s', 1.2 <= L.mean() <= 2.7, '1.85 s (1.4 chase - 2.6 confession)'); row('longest shot', f'{L.max():.1f} s', L.max() <= 6, '5.8 s'); row('words per line, median', f'{np.median(words):.0f}', np.median(words) <= 7, '4 (max 12)'); row('longest line', f'{max(words)} words', max(words) <= 13, '12 words')
    row('gap between lines, median', f'{np.median(gaps) if gaps else 0:.2f} s', (np.median(gaps) if gaps else 0) < .8, '0.23 s'); row('longest silence', f'{max(gaps) if gaps else 0:.1f} s', (max(gaps) if gaps else 0) <= 7, '6.2 s'); row('speaking speed', f'{sum(words) / talk:.1f} words/s', 1.7 <= sum(words) / talk <= 3.4, '2.3 - 2.85'); row('first line starts at', f'{T["lines"][0]["t0"]:.1f} s', T['lines'][0]['t0'] < 1.5, '0.0 s, no intro')
    row('push-in share', f'{sum(m in ("push", "snap") for m in mv) / len(mv):.0%}', .35 <= sum(m in ('push', 'snap') for m in mv) / len(mv) <= .9, '64%'); row('locked-off shots', f'{mv.count("static") / len(mv):.0%}', mv.count('static') / len(mv) <= .12, '3%'); row('hand/feet/object inserts', f'{len(ins) / len(mv):.0%}', .08 <= len(ins) / len(mv) <= .45, 'about 25%')
    row('lightning flashes', f'{sum(len(s.get("flash", [])) for s in T["shots"]) / T["dur"] * 60:.1f}/min', True, '2.5/min, only on turns'); f = f'{O}/film.mp4'
    if os.path.exists(f):
        p = json.loads(run('ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,duration', '-of', 'json', f, capture_output=True, text=True).stdout)['streams']; v = next(s for s in p if s['codec_type'] == 'video'); a = next((s for s in p if s['codec_type'] == 'audio'), None); I, tp = loud(f); row('picture vs plan', f'{float(v["duration"]):.2f} s', abs(float(v['duration']) - T['dur']) < .1, f'{T["dur"]:.2f} s'); row('sound vs picture', f'{float(a["duration"]):.2f} s' if a else 'missing', bool(a) and abs(float(a['duration']) - T['dur']) < .15, 'same length'); row('loudness', f'{I:.1f} LUFS', abs(I + 14) < 1, '-14.2'); row('true peak', f'{tp:.1f} dBTP', tp <= -.5, 'below -1')
        r = run('ffmpeg', '-v', 'error', '-i', f, '-vf', 'fps=2,scale=160:90,format=gray', '-f', 'rawvideo', '-', capture_output=True).stdout; y = np.frombuffer(r, np.uint8).reshape(-1, 90 * 160).mean(1); row('mean brightness', f'{y.mean():.0f}/255', 22 <= y.mean() <= 62, '29 - 49'); row('darkest sampled frame', f'{y.min():.0f}/255', y.min() > 6, 'above 6 (no black frames)')
    txt = '\n'.join(r for _, r in rep); open(f'{O}/qa.txt', 'w').write(txt + '\n'); print(txt); print('all within range' if all(o for o, _ in rep) else 'rows marked LOOK are outside the reference range: fix them or have a reason')
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('step', choices='voices timeline sheet render sound mux qa all'.split()); a.add_argument('film'); a.add_argument('--out'); a.add_argument('--workers', default='3'); a.add_argument('--scale', default='1'); a.add_argument('--range'); a = a.parse_args()
    P = os.path.dirname(os.path.abspath(a.film)); O = os.path.abspath(a.out or f'{P}/out'); W = f'{O}/work'; F = load(a.film); os.makedirs(W, exist_ok=True); do = lambda s: a.step in (s, 'all')
    if do('voices'): voices(F, P, W)
    if a.step in ('timeline', 'sheet', 'all'): voices(F, P, W) if a.step == 'sheet' else None; timeline(F, P, W)
    if do('sheet'): node(W, '--sheet', f'{O}/sheet.jpg', '--cols', 4, '--tw', 480); print('contact sheet:', f'{O}/sheet.jpg')
    if do('sound'): sound(F, P, W)
    if do('render'): node(W, '--out', f'{W}/video.mp4', '--workers', a.workers, '--scale', a.scale, *(['--range', a.range] if a.range else []))
    if do('mux'): run('ffmpeg', '-v', 'error', '-y', '-i', f'{W}/video.mp4', '-i', f'{W}/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', 21, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', f'{O}/film.mp4'); print('film:', f'{O}/film.mp4')
    if do('qa'): qa(F, W, O)
if __name__ == '__main__': main()
