"""Two or three short parts become one long part: only the pictures at the joints, the label and the end card are made again, the rest is copied from the finished short parts.
PLAN=long python ep1/vlong.py [K...]  -> ep1/v/long/parts/part_K.mp4     --plan only shows what has to be made, --check compares every copied picture with the short part it came from"""
import os, sys, json, subprocess as sp, hashlib; os.environ['PLAN'] = 'long'; A = [int(a) for a in sys.argv[1:] if a.isdigit()]; PL = '--plan' in sys.argv; CH = '--check' in sys.argv; sys.argv = sys.argv[:1]
import vert as v; H = v.H_; os.makedirs(v.VD + '/parts', exist_ok=True); O = json.load(open(H + '/v/parts.json'))['parts']; VP = H + '/v/parts/'; LP = v.VD + '/parts/'; json.dump(dict(fps=24, parts=[[*v.part(k), *v.ends(k)] for k in range(1, v.N + 1)]), open(v.VD + '/parts.json', 'w'))
def keys(j): r = sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-skip_frame', 'nokey', '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', f'{VP}part_{j}.mp4'], capture_output=True, text=True).stdout.replace(',', ' ').split(); return [round(float(x) * 24) for x in r]
def plan(k):  # copied pieces [(short part, first, last)] counted in its own pictures, and what is left to make, counted in the long part
    p, e = v.part(k); L, E = v.ends(k); C = []; off = p - L
    if k == 1: return [(1, 102, e + E, 102, e + E)], [(0, 102)], e + E  # the same part 1, only without the number of parts on its label
    for j, (a, b, l, t) in enumerate(O, 1):
        if b <= p or a >= e or j == 1: continue
        K = keys(j); f = lambda q: q + a - l; lo = max(a + 84 - l, p - L + 86 if v.LABELT.get(k, 3) == 3 else p + 55); hi = min(b, e); hi = hi if (hi == 14816) else hi - 24 if hi == b else hi - 24
        u = next(q for q in K if f(q) >= lo); w = [q for q in K if f(q) <= hi][-1] if hi != 14816 else b - a + l + t; C.append((j, u, w, f(u) - off, f(w) - off))
    M = []; at = 0
    for c in C: M += [(at, c[3])] if c[3] > at else []; at = c[4]
    n = e - p + L + E; M += [(at, n)] if at < n else []; return C, M, n
def build(k):
    C, M, n = plan(k); J = os.environ.get('J', '4'); sp.run([sys.executable, H + '/vert.py'] + [f'{k}:{a}:{b}' for a, b in M], check=True, env={**os.environ, 'J': J}); parts = [(a, f'part_{k}_{a}.mp4') for a, b in M]
    for j, u, w, a, b in C:
        o = f'copy_{k}_{a}.mp4'; sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{u / 24 + 5e-7:.6f}', '-i', f'{VP}part_{j}.mp4', '-map', '0:v', '-c', 'copy', '-frames:v', str(w - u), '-avoid_negative_ts', 'make_zero', '-video_track_timescale', '12288', LP + o], check=True); parts.append((a, o))
    parts.sort(); open(f'{LP}l{k}.txt', 'w').write(''.join(f'file {x}\n' for _, x in parts)); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{LP}l{k}.txt', '-c', 'copy', '-video_track_timescale', '12288', f'{LP}part_{k}.mp4'], check=True)
    for _, x in parts + [(0, f'l{k}.txt')]: os.remove(LP + x)
    print('long part', k, n, 'pictures', round(n / 24, 1), 's, made again', sum(b - a for a, b in M), flush=True)
def sums(f): r = sp.run(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:v', '-vf', 'scale=270:480:flags=area', '-f', 'framemd5', '-'], capture_output=True, text=True).stdout; return [x.split(',')[-1].strip() for x in r.splitlines() if x and x[0] != '#']
def check(k):
    C, M, n = plan(k); a = sums(f'{LP}part_{k}.mp4'); bad = 0
    for j, u, w, x, y in C: b = sums(f'{VP}part_{j}.mp4'); bad += sum(p != q for p, q in zip(a[x:y], b[u:w])) + abs(len(b[u:w]) - (y - x))
    print('part', k, 'pictures', len(a), 'want', n, 'copied', sum(c[4] - c[3] for c in C), 'different', bad, flush=True)
if __name__ == '__main__':
    for k in A or range(2, v.N + 1):
        if PL: C, M, n = plan(k); print(k, 'film', v.part(k), v.ends(k), n, f'{n / 24:.1f}s', 'copy', C, 'make', M, sum(b - a for a, b in M))
        elif CH: check(k)
        else: build(k)
