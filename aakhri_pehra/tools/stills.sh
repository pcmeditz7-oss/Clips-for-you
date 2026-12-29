#!/bin/bash
# stills.sh w h fractions idx... : 4 at a time
S=/tmp/claude-0/s/047056935246/scratchpad; cd $S/ep; mkdir -p st; w=$1;h=$2;f=$3;shift 3; A=($@)
for k in 0 1 2 3; do L=(); for((i=k;i<${#A[@]};i+=4));do L+=(${A[i]});done; [ ${#L[@]} -gt 0 ] && timeout 1700 node ../tools/film.js kit st $w $h 24 s$f ${L[@]} > st/log$k.txt 2>&1 & done; wait; grep -h "FAIL\|ERR\|LOG" st/log?.txt | cut -c1-300; echo done
