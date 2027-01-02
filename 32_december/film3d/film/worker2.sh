#!/bin/bash
# worker.sh n : takes the next open shot of the next ready scene, again and again, until the whole film is done
cd /tmp/film3d/b3; export PYTHONPATH=/tmp/film3d/bpylib; W=$1; sleep $((W*3))
while [ ! -f o/stopfull ]; do
 left=0; did=0
 for m in ${2:-sc03 sc01 sc02 sc11 sc10 sc12 sc04 sc05 sc06 sc07 sc08 sc09}; do
  [ -f o/stopfull ] && break
  if [ ! -f ok/$m ]; then left=1; continue; fi
  n=$(cat ok/$m); c=$(ls f3/$m/*/done 2>/dev/null | wc -l); [ $c -ge $n ] && continue; left=1
  open=0; for i in $(seq 0 $((n-1))); do d=f3/$m/$(printf %03d $i); [ -f $d/done ] || [ -f $d/lock ] || open=1; done
  [ $open -eq 0 ] && continue
  mkdir -p f3/$m; echo "== w$W $m $c/$n $(date +%T)"; nice -n 8 python3 film.py $m $(seq -s, 0 $((n-1))) 1 q >> f3/$m/log_$W.txt 2>&1; grep -a -A7 Traceback f3/$m/log_$W.txt | tail -8; did=1; break
 done
 [ $left -eq 0 ] && break
 if [ $did -eq 0 ]; then find f3/sc*/[0-9]* -name lock -mmin +40 -delete 2>/dev/null; sleep 20; fi
done; echo "w$W end"
