#!/bin/bash
# ex.sh NAME script.py args… -> t/NAME: film, timeline, 3D data of the first frame of every shot (FIRST=0: all frames)
cd "$(dirname "$0")"; export PUPPET_NM=$PWD/node_modules; [ "${FIRST:-1}" = 1 ] && export FIRST=1 || unset FIRST; n=$1; shift; rm -rf t1/$n; mkdir -p t1/$n; python3 $1 t1/$n/film.json "${@:2}" && python3 sk/scripts/film.py timeline t1/$n/film.json --out t1/$n/out | tail -1 && timeout 300 node export.cjs t1/$n/out/work/timeline.json t1/$n/data 2>&1 | grep -v "^shot"; python3 -c "
import json;print(*[f'{i}:{round(s[\"t0\"]*30)}' for i,s in enumerate(json.load(open('t1/$n/out/work/timeline.json'))['shots'])])"
