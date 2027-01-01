#!/bin/bash
# Makes the files to send out of the joined film and measures them.  bash ep1/deliver.sh   (run in the series folder, after parts.py)
set -e
F=ep1/out/film.mp4; D=ep1/out/send; mkdir -p $D
while pgrep -f "^venv/bin/python parts.py" >/dev/null; do sleep 5; done
[ -f $F ] || { echo "no film"; exit 1; }
ffmpeg -v error -y -i $F -c:v libx264 -preset medium -crf 22 -pix_fmt yuv420p -c:a copy -movflags +faststart $D/khala-aa-gayi-episode-1.mp4 \
  -vf scale=1280:720:flags=lanczos -c:v libx264 -preset medium -crf 25 -pix_fmt yuv420p -c:a copy -movflags +faststart $D/khala-aa-gayi-episode-1-phone-720p.mp4
for f in $D/*.mp4; do ls -la $f; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $f; done
ffmpeg -hide_banner -nostats -i $D/khala-aa-gayi-episode-1.mp4 -vf blackdetect=d=0.3:pix_th=0.03 -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "black_start|I:|Peak:" 
