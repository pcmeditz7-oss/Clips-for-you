# one.sh NAME ID...  : preview pictures of single shots (ids as in the timeline, e.g. s3b_00.1), several moments with AT="0.2 0.8"
cd "$(dirname "$0")"; n=$1; shift; python3 ../sk/scripts/film.py timeline film.json --out out >/dev/null || exit 1; python3 - $n ${AT:-.6} -- "$@" <<'P'
import json, sys, copy
n = sys.argv[1]; i = sys.argv.index('--'); at = [float(x) for x in sys.argv[2:i]]; ids = sys.argv[i + 1:]; T = json.load(open('out/work/timeline.json')); f = []
L = [s for q in ids for s in T['shots'] if s['id'] == q or s['id'].startswith(q + '.')]; assert L, 'no such shot'; L.sort(key=lambda s: s['t0'])
for s in L: f += [round((s['t0'] + (s['t1'] - s['t0']) * a) * 24) for a in at]
T['size'] = [960, 540]; json.dump(T, open(f'out/work/tl_{n}.json', 'w')); open(f'out/work/tl_{n}.txt', 'w').write(','.join(map(str, f))); print(len(f), 'pictures', [s['id'] for s in L])
P
rm -rf pv/$n; mkdir -p pv/$n; PUPPET_NM=../node_modules node ../web/engine/render.js --tl out/work/tl_$n.json --stills $(cat out/work/tl_$n.txt) --out pv/$n --workers ${WK:-2} | tail -2; c=$(ls pv/$n | wc -l); ffmpeg -v error -y -i pv/$n/f%04d.jpg -frames:v 1 -vf "scale=640:-2,tile=3x$(( (c+2)/3 ))" pv/$n.jpg
