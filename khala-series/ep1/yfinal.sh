#!/bin/bash
# yfinal.sh SHOT SPP THREADS -> ep1/yt/fin/s_SHOT.exr in full size
cd "$(dirname "$0")/.."; export PUPPET_NM=$PWD/node_modules; i=$1; d=ep1/yt/fin/x$i; rm -rf $d; mkdir -p $d; cp ep1/out/work/tl_y.json ep1/out/work/tl_yf$i.json
node export.cjs ep1/out/work/tl_yf$i.json $d $i $i >$d.log 2>&1; venv/bin/python bl.py $d $d/o --shot $i --frames $((i*24+12)) --res 1 --size 1920x1080 --spp $2 --threads $3 >>$d.log 2>&1; mv $(ls $d/o/*.exr | head -1) ep1/yt/fin/s_$i.exr && rm -rf $d; rm ep1/out/work/tl_yf$i.json; echo "$i done"; tail -1 $d.log
