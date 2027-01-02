#!/bin/bash
# mvt.sh : quick moving test (three.js, 640x360) -> measure heads, eyes, mouths, camera
cd "$(dirname "$0")"; export PUPPET_NM=$PWD/node_modules; rm -f t1/mv/done; node web/engine/render.js --tl t1/mv/out/work/timeline.json --out t1/mv/v.mp4 --workers 4 --every 30
export GLOG_minloglevel=3; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 t1/mv/v.mp4); H=$(python3 -c "print(round($D/2,1))")
../../ai/bin/python ../mv/head.py t1/mv/v.mp4 t1/mv/h0.json 0-$H 2>/dev/null & ../../ai/bin/python ../mv/head.py t1/mv/v.mp4 t1/mv/h1.json $H-$D 2>/dev/null & wait
sed "s#'mv/he0.json', 'mv/he1.json'#'rl/t1/mv/h0.json', 'rl/t1/mv/h1.json'#; /camera speed inside/,\$d" ../mv/hs.py > t1/mv/hs.py; cd ..; ../ai/bin/python rl/t1/mv/hs.py; touch rl/t1/mv/done
