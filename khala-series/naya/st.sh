#!/bin/bash
# st.sh DATA OUT COLS shot:frame ... -> quick stills 1280x720, two at a time, one sheet
cd "$(dirname "$0")"; D=$1; O=$2; C=$3; shift 3; rm -rf $O; mkdir -p $O
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'IFS=: read s f <<< "{}"; timeout 160 ../venv/bin/python bl.py '$D' '$O' --shot $s --frames $f --res 1 --size 1280x720 --spp 2 --threads 2 --quick 2>&1 | grep -i "error\|Trace" '
i=0; for x in "$@"; do IFS=: read s f <<< "$x"; ../venv/bin/python ../ep1/look/show.py $O/$(printf z%02d.jpg $i) ${SET:-haveli} $O/$(printf f%05d.exr $f) & i=$((i+1)); [ $((i%4)) = 0 ] && wait; done; wait; ffmpeg -v error -y -i $O/z%02d.jpg -vf "scale=960:-2,tile=${C}x$(( (i+C-1)/C ))" -frames:v 1 -update 1 $O/sheet.jpg
