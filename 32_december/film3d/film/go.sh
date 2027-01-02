#!/bin/bash
# go.sh module count procs : full quality render of a scene, can be started again any time (finished shots are kept)
cd /tmp/film3d/b3; export PYTHONPATH=/tmp/film3d/bpylib
M=$1; C=$2; N=${3:-4}; mkdir -p f3/$M; rm -f f3/$M/*/lock
for w in $(seq 0 $((N-1))); do (sleep $((w*2)); nice -n 8 python3 film.py $M $(seq -s, 0 $((C-1))) 1 q > f3/$M/log_$w.txt 2>&1) & done; wait
grep -a -h -A6 Traceback f3/$M/log_*.txt | tail -12; ls f3/$M/*/done | wc -l
