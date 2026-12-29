#!/bin/bash
# join all 2D shots with the finished sound -> 1080p film (captions are already drawn in the shots)
set -e
cd "$(dirname "$0")"; : > list.txt
for i in $(seq -f %03g 0 256); do [ -f v/$i.mp4 ] || { echo missing $i; exit 1; }; echo "file 'v/$i.mp4'" >> list.txt; done
A="volume=2dB,aresample=192000,alimiter=limit=0.80:level=false,aresample=48000"
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i ../aw/out/mix.wav -map 0:v -map 1:a -vf "scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset ${P:-medium} -crf 19 -maxrate 8M -bufsize 16M -g 48 -af "$A" -c:a aac -b:a 256k -ar 48000 -movflags +faststart ${1:-aakhri_pehra_2d_1080p.mp4}
