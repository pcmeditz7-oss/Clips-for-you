#!/usr/bin/env python3
"""Render the documentary from an edit list.

edl.json:
{
  "segments": [
    {"id": "s01", "audio": "/abs/vo/s01.mp3", "pad": 0.6,
     "shots": [[src_start_seconds, weight, speed?], ...],
     "cards": [{"png": "/abs/card.png", "at": 0.3, "dur": 4.0}],
     "fade_in": true}
  ],
  "music": "/abs/music.mp3", "music_db": -20,
  "out": "/abs/out.mp4"
}
A segment's video length = its narration length + pad. Shots share it by weight.
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

S = '/tmp/claude-0/s/489504999880/scratchpad'
SRC = S + '/src/source.mp4'
WORK = S + '/render2'
CROP = 'crop=936:526:10:62'
FPS = 30
os.makedirs(WORK, exist_ok=True)


def dur(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'csv=p=0', path], capture_output=True, text=True)
    return float(r.stdout.strip())


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(' '.join(cmd) + '\n' + r.stderr[-2000:] + '\n')
        raise SystemExit(1)


def render_shot(job):
    out, start, length, speed, fin, fout = job
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return out
    src_len = length * speed
    fades = ''
    if fin:
        fades += ',fade=t=in:st=0:d=0.6'
    if fout:
        fades += f',fade=t=out:st={max(length-0.5,0):.3f}:d=0.5'
    vf = (f'{CROP},scale=1920:1080:flags=lanczos,unsharp=5:5:0.6,'
          f'setpts=(PTS-STARTPTS)/{speed},fps={FPS}{fades},format=yuv420p')
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{start:.3f}', '-t', f'{src_len + 0.2:.3f}',
         '-i', SRC, '-an', '-vf', vf, '-t', f'{length:.3f}',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-threads', '2', out])
    return out


def main(edl_path):
    edl = json.load(open(edl_path))
    jobs, concat_list, timeline = [], [], []
    t = 0.0
    segs = edl['segments']
    for si, seg in enumerate(segs):
        nxt_fade = si + 1 < len(segs) and segs[si + 1].get('fade_in', False)
        a = dur(seg['audio']) if seg.get('audio') else 0.0
        total = a + seg.get('pad', 0.5) + seg.get('lead', 0.0)
        shots = seg['shots']
        avail = sum(b - a for a, b in shots)
        speed = min(1.0, avail / total)
        if speed < 0.55:
            print(f"WARNING {seg['id']}: windows {avail:.1f}s for {total:.1f}s (speed {speed:.2f})", flush=True)
        frames_total = round(total * FPS)
        acc = 0.0
        pieces = []
        for (a, b) in shots:
            f0 = round(acc / avail * frames_total); acc += b - a
            f1 = round(acc / avail * frames_total)
            n = max(1, round((f1 - f0) / FPS / seg.get('shot_len', 4.5)))
            edges = [f0 + round((f1 - f0) * k / n) for k in range(n + 1)]
            for k in range(n):
                length = (edges[k + 1] - edges[k]) / FPS
                src_len = length * speed
                centre = a + (k + 0.5) * (b - a) / n
                start = min(max(a, centre - src_len / 2), max(a, b - src_len))
                pieces.append((start, length))
        for i, (start, length) in enumerate(pieces):
            fin = i == 0 and seg.get('fade_in', False)
            fout = i == len(pieces) - 1 and nxt_fade
            out = f"{WORK}/{seg['id']}_{i:02d}_{int(start*100)}_{int(length*100)}_{int(speed*100)}_{int(fin)}{int(fout)}.mp4"
            jobs.append((out, start, length, speed, fin, fout))
            concat_list.append(out)
        timeline.append({'id': seg['id'], 'start': t, 'len': total, 'audio': seg.get('audio'),
                         'lead': seg.get('lead', 0.0), 'cards': seg.get('cards', []),
                         'fade_in': seg.get('fade_in', False)})
        t += round(total * FPS) / FPS
    print(f'{len(jobs)} shots, total {t/60:.2f} min', flush=True)
    with ThreadPoolExecutor(2) as ex:
        for i, _ in enumerate(ex.map(render_shot, jobs)):
            if i % 20 == 0:
                print(f'shot {i}/{len(jobs)}', flush=True)
    lst = WORK + '/concat.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in concat_list))
    video = WORK + '/video_only.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', video])

    # narration track
    inputs, filt, labels = [], [], []
    for i, seg in enumerate(timeline):
        if not seg['audio']:
            continue
        inputs += ['-i', seg['audio']]
        d = int((seg['start'] + seg['lead']) * 1000)
        filt.append(f'[{len(labels)}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={d}|{d}[n{i}]')
        labels.append(f'[n{i}]')
    filt.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,'
                f'apad,atrim=0:{t:.3f}[narr]')
    narr = WORK + '/narration.wav'
    run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(filt),
         '-map', '[narr]', narr])

    # final: video + cards + fades, narration + music
    cmd = ['ffmpeg', '-v', 'error', '-stats', '-y', '-i', video, '-i', narr]
    vf, idx = [], 2
    cur = '[0:v]'
    for seg in timeline:
        for c in seg['cards']:
            cmd += ['-loop', '1', '-t', f"{c['dur']:.2f}", '-i', c['png']]
            st = seg['start'] + c.get('at', 0)
            vf.append(f"[{idx}:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1,"
                      f"fade=t=out:st={c['dur']-0.6:.2f}:d=0.6:alpha=1,setpts=PTS+{st:.3f}/TB[c{idx}]")
            vf.append(f'{cur}[c{idx}]overlay=eof_action=pass:enable=between(t\\,{st:.3f}\\,{st + c["dur"]:.3f})[v{idx}]')
            cur = f'[v{idx}]'
            idx += 1
    vf.append(f'{cur}null[vout]')
    af = []
    if edl.get('music'):
        cmd += ['-stream_loop', '-1', '-i', edl['music']]
        mdb = edl.get('music_db', -20)
        af.append(f'[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={mdb}dB,'
                  f'atrim=0:{t:.3f},afade=t=in:d=2,afade=t=out:st={t-3:.3f}:d=3[mus]')
        af.append('[1:a]volume=2.0,asplit[nar][key]')
        af.append('[mus][key]sidechaincompress=threshold=0.02:ratio=12:attack=60:release=900[duck]')
        af.append('[nar][duck]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]')
    else:
        af.append('[1:a]anull[aout]')
    cmd += ['-filter_complex', ';'.join(vf + af), '-map', '[vout]', '-map', '[aout]',
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
            '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{t:.3f}', edl['out']]
    run(cmd)
    json.dump(timeline, open(WORK + '/timeline.json', 'w'), indent=1, ensure_ascii=False)
    print('done', edl['out'], f'{t/60:.2f} min')


if __name__ == '__main__':
    main(sys.argv[1])
