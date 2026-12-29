#!/bin/bash
# safe audio peak on the master, then a lighter 1080p copy for phone / upload
set -e
cd "$(dirname "$0")/../ep"
A="volume=2dB,aresample=192000,alimiter=limit=0.80:level=false,aresample=48000"
ffmpeg -v error -y -i aakhri_pehra_1080p.mp4 -i ../aw/out/mix.wav -map 0:v -map 1:a -c:v copy -af "$A" -c:a aac -b:a 256k -movflags +faststart master.mp4
ffmpeg -v error -y -i master.mp4 -c:v libx264 -preset veryfast -crf 23 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart light.mp4
ls -la master.mp4 light.mp4
ffmpeg -hide_banner -nostats -i light.mp4 -vn -af loudnorm=print_format=summary -f null - 2>&1 | grep '^Input'
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv light.mp4
