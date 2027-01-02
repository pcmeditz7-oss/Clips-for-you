#!/bin/bash
# quick look: mid.sh module from to  -> o/pv_<module>.jpg
echo 15 > /proc/self/autogroup 2>/dev/null; cd /tmp/film3d/b3; export PYTHONPATH=/tmp/film3d/bpylib
M=$1; A=$2; B=$3; N=${4:-4}
IDS=${5}
for w in $(seq 0 $((N-1))); do
 ids=$(seq -s, $((A+w)) $N $B); [ -n "$IDS" ] && ids=$(echo $IDS | tr ',' '\n' | awk "NR%$N==$w" | paste -sd,)
 [ -n "$ids" ] && (nice -n 15 python3 film.py $M $ids 1 mid > o/mid_${M}_$w.log 2>&1) &
done; wait
grep -a -h -A6 Traceback o/mid_${M}_*.log | tail -12
PYTHONPATH=/tmp/film3d/pylib python3 pvsheet.py $M $A $B o/pv_$M.jpg
