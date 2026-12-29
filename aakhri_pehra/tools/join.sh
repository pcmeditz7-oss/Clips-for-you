#!/bin/bash
# join all shots + captions + sound -> final 1080p film
cd "$(dirname "$0")/../ep"; for i in $(seq -f %03g 0 256); do [ -f f1080/$i.mp4 ] || { echo missing $i; exit 1; }; echo "file 'f1080/$i.mp4'"; done > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i ../aw/out/mix.wav -map 0:v -map 1:a -vf "scale=in_color_matrix=bt601:out_color_matrix=bt709,ass=captions.ass:fontsdir=fonts,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset medium -crf 19 -maxrate 14M -bufsize 28M -g 48 -c:a aac -b:a 256k -ar 48000 -movflags +faststart aakhri_pehra_1080p.mp4 && ls -la aakhri_pehra_1080p.mp4
