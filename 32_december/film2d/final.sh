#!/bin/bash
# check the finished film: streams, frames at the key moments, loudness
cd "$(dirname "$0")"; f=$1; mkdir -p fc; rm -f fc/*
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,r_frame_rate,color_space -show_entries format=duration,size -of csv $f
(ffmpeg -hide_banner -nostats -i $f -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3) &
(ffmpeg -v error -xerror -threads 2 -skip_frame nokey -i $f -an -f null - && echo decode ok) &
for t in 19.2 110.2 308.5 309.9 438.8 497.6 499.6 512.3 628.2 654.6 793.0 802.6 835.0 842.1 847.6 911.4 919.2 932.2 935.2 939.4 944.0; do ffmpeg -v error -ss $t -i $f -frames:v 1 -vf scale=480:270,drawtext=text=$t:fontsize=22:fontcolor=yellow:x=6:y=6 fc/$(printf %07.1f $t).png; done
wait; montage fc/*.png -tile 5x -geometry +2+2 fc/all.jpg 2>/dev/null || python3 - <<'P'
import glob;from PIL import Image
F=sorted(glob.glob('fc/*.png'));im=Image.new('RGB',(5*480,-(-len(F)//5)*270))
for i,f in enumerate(F):im.paste(Image.open(f),(i%5*480,i//5*270))
im.save('fc/all.jpg')
P
