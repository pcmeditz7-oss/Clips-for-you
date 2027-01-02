#!/bin/bash
# frees the shots of helpers that died (their lock holds the process number)
cd /tmp/film3d/b3
while [ ! -f o/stopfull ]; do
 for l in f3/sc*/[0-9]*/lock; do d=${l%lock}; [ -f ${d}done ] && continue; p=$(cat $l 2>/dev/null); [ -n "$p" ] && ! kill -0 $p 2>/dev/null && rm -f $l && echo "$(date +%T) freed $d"; done; sleep 20
done
