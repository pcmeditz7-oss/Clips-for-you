#!/bin/bash
# join all shots with the finished sound -> 1080p film (captions are already drawn in the shots)
set -e
cd "$(dirname "$0")"; : > list.txt
for i in $(seq -f %03g 0 401); do [ -f v/$i.mp4 ] || { echo missing $i; exit 1; }; echo "file 'v/$i.mp4'" >> list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i aw/out/master.wav -map 0:v -map 1:a -vf "scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset ${P:-medium} -crf ${Q:-22} -maxrate 8M -bufsize 16M -g 48 -c:a aac -b:a 256k -ar 48000 -movflags +faststart ${1:-32_december_1080p.mp4}
