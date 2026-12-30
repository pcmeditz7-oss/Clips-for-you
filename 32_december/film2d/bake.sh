#!/bin/bash
# bake.sh [ids...]  paints the places
cd "$(dirname "$0")"; ids=("$@"); [ ${#ids[@]} = 0 ] && ids=($(seq 0 21)); for k in 0 1 2 3; do L=(); for((i=k;i<${#ids[@]};i+=4));do L+=(${ids[i]});done; [ ${#L[@]} -gt 0 ] && node run.js bake ${L[@]} & done; wait
