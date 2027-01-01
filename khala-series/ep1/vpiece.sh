#!/bin/bash
# vpiece.sh K FRAME: makes the start of part K again up to FRAME (must be a key picture of the finished part) and joins the rest on unchanged
set -e; cd "$(dirname "$0")/.."; K=$1; F=$2; T=$(python3 -c "print($F/24)"); ${J:+env J=$J} venv/bin/python ep1/vert.py $K:0:$F; cd ep1/v/parts
ffmpeg -v error -y -ss $T -i part_$K.mp4 -map 0:v -c copy -avoid_negative_ts make_zero -video_track_timescale 12288 tail_$K.mp4; printf "file part_${K}_piece.mp4\nfile tail_$K.mp4\n" > l$K.txt; ffmpeg -v error -y -f concat -safe 0 -i l$K.txt -c copy -video_track_timescale 12288 new_$K.mp4
h(){ ffmpeg -v error -i $1 -vf "select=gte(n\,$F),scale=135:240" -fps_mode passthrough -f md5 -; }; [ "$(h part_$K.mp4)" = "$(h new_$K.mp4)" ] && mv new_$K.mp4 part_$K.mp4 && rm tail_$K.mp4 part_${K}_piece.mp4 l$K.txt && echo "part $K: start made again, the rest is unchanged"
