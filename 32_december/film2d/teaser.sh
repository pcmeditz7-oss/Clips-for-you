#!/bin/bash
# plan -> pictures + sound -> send/32_december_teaser.mp4
cd "$(dirname "$0")"; python3 teaser_plan.py; rm -f tz/*.mp4; for k in 0 1 2; do node teaser.js v $k 3 > log/t$k.txt 2>&1 & done; python3 teaser_mix.py; wait
n=$(python3 -c "import json;print(len(json.load(open('tz/plan.json'))['pics']))"); [ $(ls tz/*.mp4 | wc -l) = $n ] || { echo missing pieces; exit 1; }
for f in $(ls tz/[0-9]*.mp4 | sort); do echo "file '$(basename $f)'"; done > tz/list.txt; mkdir -p send
ffmpeg -v error -y -f concat -safe 0 -i tz/list.txt -i tz/teaser.wav -map 0:v -map 1:a -vf "scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset medium -crf 18 -maxrate 10M -bufsize 20M -g 48 -c:a aac -b:a 256k -ar 48000 -movflags +faststart send/32_december_teaser.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -show_entries format=size -of csv send/32_december_teaser.mp4; echo done
