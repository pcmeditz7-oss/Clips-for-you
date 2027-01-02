#!/bin/bash
# turns every finished shot into a clip; keeps looking for new ones. stop: touch o/stopcomp
cd /tmp/film3d/b3; export PYTHONPATH=/tmp/film3d/bpylib; W=$1; N=$2
while [ ! -f o/stopcomp ]; do
 did=0
 for d in f3/sc[0-9][0-9]/[0-9]*/done; do
  p=${d%/done}; i=$(basename $p); m=$(basename $(dirname $p)); o=f3/$m/out/$i.mp4; n=$((10#$i))
  [ $((n%N)) -eq $W ] || continue
  if [ ! -f $o ] || [ $o -ot $d ]; then nice -n 6 python3 comp.py $m $n force > o/comp_$W.log 2>&1; grep -a COMP o/comp_$W.log | sed "s/^/$m /"; grep -a -A8 Traceback o/comp_$W.log && sleep 20; did=1; [ -f o/stopcomp ] && break; fi
 done
 [ $did -eq 0 ] && sleep 15
done
