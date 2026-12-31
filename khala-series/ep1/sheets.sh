# sheets.sh SCENE... : one picture per shot of these scenes, 4 across, into pv/<scene>*.jpg
cd "$(dirname "$0")"; for s in "$@"; do python3 - $s <<'P'
import json, sys
s = sys.argv[1]; T = json.load(open('out/work/timeline.json')); T['shots'] = [x for x in T['shots'] if x['id'].startswith(s + '_')]; T['size'] = [960, 540]
json.dump(T, open(f'out/work/tl_{s}.json', 'w'))
P
PUPPET_NM=../node_modules nice -n 5 node ../web/engine/render.js --tl out/work/tl_$s.json --sheet pv/$s.jpg --cols 4 --tw 480 --workers ${WK:-3}; done
