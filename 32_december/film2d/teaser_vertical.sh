#!/bin/bash
# the teaser again as 1080x1920 for Instagram (run teaser.sh first: it makes tz/plan.json and tz/teaser.wav)
cd "$(dirname "$0")"; mkdir -p tv send log; rm -f tv/*.mp4; for k in 0 1 2 3; do node teaser_vertical.js v $k 4 > log/tv$k.txt 2>&1 & done; wait
n=$(python3 -c "import json;print(len(json.load(open('tz/plan.json'))['pics']))"); [ $(ls tv/*.mp4 | wc -l) = $n ] || { echo missing pieces; exit 1; }
for f in $(ls tv/[0-9]*.mp4 | sort); do echo "file '$(basename $f)'"; done > tv/list.txt
ffmpeg -v error -y -f concat -safe 0 -i tv/list.txt -i tz/teaser.wav -map 0:v -map 1:a -vf "scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset medium -crf 18 -maxrate 12M -bufsize 24M -g 48 -c:a aac -b:a 256k -ar 48000 -movflags +faststart send/32_december_teaser_instagram_9x16.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -show_entries format=size -of csv send/32_december_teaser_instagram_9x16.mp4; grep -h ERR log/tv?.txt; echo done
