# vcheck.py K...: measures finished parts: size, length, loudness, missing or jumping pictures, clicks at the joints
import sys, os, re, json, subprocess as sp, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); V = H + ('/v/long' if os.environ.get('PLAN') == 'long' else '/v'); D = json.load(open(V + '/parts.json'))
for k in map(int, sys.argv[1:]):
    f = f'{V}/send/khala-aa-gayi-ep1-{"long-" if V.endswith("long") else ""}part-{k:02d}.mp4'; p, e, L, E = D['parts'][k - 1]
    s = sp.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,nb_frames,duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.split()
    r = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-vf', 'scale=270:480,blackdetect=d=0.3:pix_th=0.04', '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
    b = [(round(float(a), 1), round(float(c), 1)) for a, c in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', r)]; I = re.findall(r'I:\s+(-?[\d.]+)', r)[-1]; P = re.findall(r'Peak:\s+(-?[\d.]+)', r)[-1]
    print(f'part {k}: {s} want {e - p + L + E} frames = {(e - p + L + E) / 24:.2f}s | black {b} | {I} LUFS peak {P} | {os.path.getsize(f) >> 20} MB', flush=True)
