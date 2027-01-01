#!/bin/bash
# look.sh outdir res spp shot:frame ...   -> stills + one sheet
cd "$(dirname "$0")"; O=$1; R=$2; N=$3; shift 3; rm -rf $O; mkdir -p $O
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'IFS=: read s f <<< "{}"; timeout 160 ../venv/bin/python bl.py data '$O' --shot $s --frames $f --res '$R' --spp '$N' --threads 2 2>&1 | grep -v "Saved\|CUEW\|^$\|  hair"'
L=(); for x in "$@"; do IFS=: read s f <<< "$x"; L+=("$O/$(printf f%05d.exr $f):$f:$s"); done; ../venv/bin/python post.py $O "${L[@]}"
i=0; for x in "$@"; do IFS=: read s f <<< "$x"; cp $O/$(printf f%05d.jpg $f) $O/$(printf z%02d.jpg $i); i=$((i+1)); done; ffmpeg -v error -y -i $O/z%02d.jpg -vf "scale=960:-2,tile=${COLS:-2}x$(( (i+${COLS:-2}-1)/${COLS:-2} ))" -frames:v 1 -update 1 $O/sheet.jpg
