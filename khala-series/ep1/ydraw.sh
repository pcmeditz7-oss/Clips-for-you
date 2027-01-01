#!/bin/bash
# ydraw.sh RES SPP SHOT[:FRAME] ... -> ep1/yt/s_SHOT.exr (+ .jpg)
cd "$(dirname "$0")/.."; export PUPPET_NM=$PWD/node_modules R=$1 N=$2; shift 2; venv/bin/python ep1/yscene.py
one(){ i=${1%%:*}; f=$((i*24+12)); [[ $1 == *:* ]] && f=${1##*:}; d=ep1/yt/x$i; rm -rf $d; mkdir -p $d; node export.cjs ep1/out/work/tl_y.json $d $i $i >$d.log 2>&1; venv/bin/python bl.py $d $d/o --shot $i --frames $f --res $R --size 1920x1080 --spp $N --threads 2 >>$d.log 2>&1; mv $(ls $d/o/*.exr | head -1) ep1/yt/s_$i.exr && venv/bin/python -c "
import sys,json;sys.argv=['x'];sys.path.insert(0,'.');import post,cv2;S=json.load(open('ep1/out/work/tl_y.json'))['shots'][$i];cv2.imwrite('ep1/yt/s_$i.jpg',post.finish('ep1/yt/s_$i.exr',$f,S['set'],titles=False,gain=1.12),[1,92])" || tail -5 $d.log; rm -rf $d; echo $i done; }
export -f one; printf '%s\n' "$@" | xargs -P ${P:-2} -I{} bash -c 'one {}'
