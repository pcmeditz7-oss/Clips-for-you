#!/bin/bash
# vtest.sh SHOT:FRAME ... -> ep1/v/t_SHOT_FRAME.jpg, two at a time
cd "$(dirname "$0")/.."; export PUPPET_NM=$PWD/node_modules UPRIGHT=1 TITLES_DIR=$PWD/ep1/out/titles
one(){ i=${1%%:*}; f=${1##*:}; d=ep1/v/x$i; rm -rf $d; mkdir -p $d; node export.cjs ep1/out/work/tl_v.json $d $i $i >/dev/null; venv/bin/python bl.py $d $d/o --shot $i --frames $f --res 1 --size 720x1280 --spp 2 --threads 2 --quick >/dev/null 2>&1; e=$(ls $d/o/*.exr | head -1); mv $e ep1/v/t_${i}_$f.exr; rm -rf $d; }
export -f one; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}'
