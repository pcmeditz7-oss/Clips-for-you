#!/bin/bash
# the whole film, scene after scene, as soon as a scene is marked ready (ok/<module> holds its number of shots)
cd /tmp/film3d/b3; mkdir -p ok
while :; do
 left=0
 for m in sc03 sc01 sc02 sc04 sc05 sc06 sc07 sc08 sc09 sc10 sc11 sc12; do
  [ -f ok/$m.end ] && continue; left=1; [ -f ok/$m ] || continue
  n=$(cat ok/$m); c0=$(ls f3/$m/*/done 2>/dev/null | wc -l); echo "== $m $n $(date +%T)"; ./go.sh $m $n 4; c=$(ls f3/$m/*/done | wc -l); echo "$m $c/$n $(date +%T)"; if [ $c -ge $n ]; then touch ok/$m.end; elif [ $c -le $c0 ]; then mv ok/$m ok/$m.fail; echo "FAIL $m"; fi; break
 done
 [ $left -eq 0 ] && break; sleep 5
done; echo ALL DONE
