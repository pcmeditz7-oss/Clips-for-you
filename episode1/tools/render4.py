#!/usr/bin/env python3
"""Fast-cut render: continuous narration, short zooming clips, flashes, SFX, no music.

edl.json: {"segments": [{"id", "audio"?, "len"?, "pad", "shots": [[a,b],...],
            "cards": [{png, at, dur}], "flash": bool,
            "sfx": [{"f": name, "at": sec or "NN%", "db": target_mean_db, "loop": dur?}]}],
           "sfx_dir": path, "shot_len": 2.0, "out": path}
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

S = '/tmp/claude-0/s/489504999880/scratchpad'
SRC = S + '/src/source.mp4'
WORK = S + '/render4'
CROP = 'crop=936:526:10:62'
FPS = 30
ZOOM = 0.06
os.makedirs(WORK, exist_ok=True)


def dur(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'csv=p=0', path], capture_output=True, text=True)
    return float(r.stdout.strip())


def mean_db(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if 'mean_volume' in line:
            return float(line.split(':')[1].split()[0])
    return -20.0


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(' '.join(cmd)[:3000] + '\n' + r.stderr[-3000:] + '\n')
        raise SystemExit(1)


def render_shot(job):
    out, start, length, speed, flash, zin = job
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return out
    src_len = length * speed
    z = f'(1+{ZOOM}*t/{length:.3f})' if zin else f'(1+{ZOOM}-{ZOOM}*t/{length:.3f})'
    fx = ',fade=t=in:st=0:d=0.3:color=white' if flash else ''
    vf = (f'{CROP},scale=1920:1080:flags=lanczos,setpts=(PTS-STARTPTS)/{speed},fps={FPS},'
          f"scale=w='trunc(1920*{z}/2)*2':h='trunc(1080*{z}/2)*2':eval=frame:flags=bicubic,"
          f'crop=1920:1080,unsharp=5:5:0.6{fx},format=yuv420p')
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{start:.3f}', '-t', f'{src_len + 0.2:.3f}',
         '-i', SRC, '-an', '-vf', vf, '-t', f'{length:.3f}',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-threads', '2', out])
    return out


def main(edl_path):
    edl = json.load(open(edl_path))
    shot_len = edl.get('shot_len', 2.0)
    jobs, concat_list, timeline = [], [], []
    t = 0.0
    nshot = 0
    for seg in edl['segments']:
        a = dur(seg['audio']) if seg.get('audio') else 0.0
        total = seg.get('len') or (a + seg.get('pad', 0.3))
        if 'pieces' in seg:
            frames_total = round(total * FPS)
            for i, (start, length, speed) in enumerate(seg['pieces']):
                flash = i == 0 and seg.get('flash', False)
                zin = nshot % 2 == 0
                nshot += 1
                out = f"{WORK}/{seg['id']}_{i:02d}_{int(start*100)}_{int(length*1000)}_{int(speed*100)}_{int(flash)}{int(zin)}.mp4"
                jobs.append((out, start, length, speed, flash, zin))
                concat_list.append(out)
            timeline.append({'id': seg['id'], 'start': t, 'len': total, 'audio': seg.get('audio'),
                             'cards': seg.get('cards', []), 'sfx': seg.get('sfx', []),
                             'flash': seg.get('flash', False)})
            t += sum(round(p[1] * FPS) for p in seg['pieces']) / FPS
            continue
        shots = seg['shots']
        avail = sum(b - x for x, b in shots)
        speed = min(1.0, avail / total)
        if speed < 0.6:
            print(f"WARNING {seg['id']}: windows {avail:.1f}s for {total:.1f}s (speed {speed:.2f})", flush=True)
        frames_total = round(total * FPS)
        n_all = max(1, round(total / shot_len))
        # distribute n_all pieces over windows by length
        pieces, acc = [], 0.0
        for (x, b) in shots:
            f0 = round(acc / avail * frames_total); acc += b - x
            f1 = round(acc / avail * frames_total)
            n = max(1, round((f1 - f0) / frames_total * n_all))
            edges = [f0 + round((f1 - f0) * k / n) for k in range(n + 1)]
            for k in range(n):
                length = (edges[k + 1] - edges[k]) / FPS
                if length <= 0:
                    continue
                src_len = length * speed
                centre = x + (k + 0.5) * (b - x) / n
                start = min(max(x, centre - src_len / 2), max(x, b - src_len))
                pieces.append((start, length))
        for i, (start, length) in enumerate(pieces):
            flash = i == 0 and seg.get('flash', False)
            zin = nshot % 2 == 0
            nshot += 1
            out = f"{WORK}/{seg['id']}_{i:02d}_{int(start*100)}_{int(length*100)}_{int(speed*100)}_{int(flash)}{int(zin)}.mp4"
            jobs.append((out, start, length, speed, flash, zin))
            concat_list.append(out)
        timeline.append({'id': seg['id'], 'start': t, 'len': total, 'audio': seg.get('audio'),
                         'cards': seg.get('cards', []), 'sfx': seg.get('sfx', []),
                         'flash': seg.get('flash', False)})
        t += frames_total / FPS
    print(f'{len(jobs)} shots, total {t/60:.2f} min', flush=True)
    with ThreadPoolExecutor(2) as ex:
        for i, _ in enumerate(ex.map(render_shot, jobs)):
            if i % 25 == 0:
                print(f'shot {i}/{len(jobs)}', flush=True)
    lst = WORK + '/concat.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in concat_list))
    video = WORK + '/video_only.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', video])

    # audio: narration + sfx
    inputs, filt, labels = [], [], []
    for i, seg in enumerate(timeline):
        if seg['audio']:
            inputs += ['-i', seg['audio']]
            d = int(seg['start'] * 1000)
            filt.append(f'[{len(labels)}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={d}|{d}[a{len(labels)}]')
            labels.append(f'[a{len(labels)}]')
    sfx_dir = edl['sfx_dir']
    levels = {}
    for seg in timeline:
        for e in seg['sfx']:
            f = f"{sfx_dir}/{e['f']}.mp3"
            if f not in levels:
                levels[f] = mean_db(f)
            at = e['at']
            if isinstance(at, str) and at.endswith('%'):
                at = seg['len'] * float(at[:-1]) / 100
            st = max(0.0, seg['start'] + at)
            gain = e['db'] - levels[f]
            k = len(labels)
            if e.get('loop'):
                ld = min(e['loop'], seg['start'] + seg['len'] - st)
                inputs += ['-stream_loop', '-1', '-i', f]
                chain = (f'atrim=0:{ld:.3f},afade=t=in:d=0.6,afade=t=out:st={max(ld-0.8,0):.3f}:d=0.8,')
            else:
                inputs += ['-i', f]
                chain = ''
            d = int(st * 1000)
            filt.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,{chain}'
                        f'volume={gain:.1f}dB,adelay={d}|{d}[a{k}]')
            labels.append(f'[a{k}]')
    filt.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,apad,atrim=0:{t:.3f},'
                'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[mix]')
    mix = WORK + '/mix.wav'
    run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(filt),
         '-map', '[mix]', mix])

    # final: video + cards
    cmd = ['ffmpeg', '-v', 'error', '-stats', '-y', '-i', video, '-i', mix]
    vf, idx, cur = [], 2, '[0:v]'
    for seg in timeline:
        for c in seg['cards']:
            cmd += ['-loop', '1', '-t', f"{c['dur']:.2f}", '-i', c['png']]
            st = seg['start'] + c.get('at', 0)
            vf.append(f"[{idx}:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1,"
                      f"fade=t=out:st={c['dur']-0.4:.2f}:d=0.4:alpha=1,setpts=PTS+{st:.3f}/TB[c{idx}]")
            vf.append(f'{cur}[c{idx}]overlay=eof_action=pass:enable=between(t\\,{st:.3f}\\,{st + c["dur"]:.3f})[v{idx}]')
            cur = f'[v{idx}]'
            idx += 1
    vf.append(f'{cur}null[vout]')
    cmd += ['-filter_complex', ';'.join(vf), '-map', '[vout]', '-map', '1:a',
            '-c:v', 'libx264', '-preset', 'medium', '-b:v', '5500k', '-maxrate', '8000k', '-bufsize', '10000k',
            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
            '-t', f'{t:.3f}', edl['out']]
    run(cmd)
    json.dump(timeline, open(WORK + '/timeline.json', 'w'), indent=1, ensure_ascii=False)
    print('done', edl['out'], f'{t/60:.2f} min')


if __name__ == '__main__':
    main(sys.argv[1])
