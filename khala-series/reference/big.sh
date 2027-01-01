#!/bin/bash
# big.sh out res spp shot:frame ... : clean stills, two at a time
cd "$(dirname "$0")"; O=$1; R=$2; N=$3; shift 3
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'IFS=: read s f <<< "{}"; ../venv/bin/python bl.py data '$O' --shot $s --frames $f --res '$R' --spp '$N' --threads 2 2>&1 | grep "^frame"'
L=(); for x in "$@"; do IFS=: read s f <<< "$x"; L+=("$O/$(printf f%05d.exr $f):$f:$s"); done; ../venv/bin/python post.py $O "${L[@]}"; echo done
