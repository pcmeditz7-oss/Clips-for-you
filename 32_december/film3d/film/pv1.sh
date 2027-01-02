#!/bin/bash
# previews, one process, only what is missing: pv1.sh module:count ...
echo -4 > /proc/self/autogroup 2>/dev/null; cd /tmp/film3d/b3; export PYTHONPATH=/tmp/film3d/bpylib
for a in "$@"; do m=${a%:*}; n=${a#*:}; ids=""
 for i in $(seq 0 $((n-1))); do [ -f pv/$m/$(printf %03d $i)/done ] || ids="$ids,$i"; done; ids=${ids#,}
 [ -n "$ids" ] && nice -n 15 python3 film.py $m $ids 1 mid > o/mid_${m}_0.log 2>&1; echo "$m $(ls pv/$m/*/done | wc -l)/$n $(date +%T)"; grep -a -A7 Traceback o/mid_${m}_0.log | tail -8
done
