#!/bin/bash
# go.sh DATA : cast.py -> film -> timeline -> Blender data (first frame of every shot)
cd "$(dirname "$0")"; export PUPPET_NM=${PUPPET_NM:-$PWD/node_modules} FIRST=1
python3 cast/sheet.py cast/film.json && python3 sk/scripts/film.py timeline cast/film.json --out cast/out | tail -1; mkdir -p $1; timeout 110 node export.cjs cast/out/work/timeline.json $1 $2 $3 2>&1 | grep -v "^shot"
