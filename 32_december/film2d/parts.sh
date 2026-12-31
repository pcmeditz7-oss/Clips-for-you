#!/bin/bash
# parts.sh n... : cut the finished 16:9 film into its 13 Instagram parts (label at the start, question card after parts 1-12)
# before: python3 parts_plan.py; node parts_cards.js; node run_follow.js v vf 401 (last shot with "follow" in place of "subscribe")
set -e; cd "$(dirname "$0")"; W=parts/w; V="scale=in_color_matrix=bt601:out_color_matrix=bt709"; E=2.75
X="-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset medium -crf 19 -maxrate 8M -bufsize 16M -g 48 -threads 2 -c:a aac -b:a 256k -ar 48000 -movflags +faststart"
LB="[1]format=rgba,fade=in:st=0:d=0.3:alpha=1,fade=out:st=3.2:d=0.45:alpha=1[lb];[0:v]$V,setsar=1,fps=24[m];[m][lb]overlay=0:0:eof_action=pass,format=yuv420p"
for p in "$@"; do read a b S D ED <<< $(python3 -c "import json;q=json.load(open('$W/plan.json'))[$p-1];print(q['a'],q['b'],q['s'],q['d'],q['s']+q['d'])"); : > $W/l$p.txt
 for i in $(seq -f %03g $a $b); do d=v; [ -f vf/$i.mp4 ] && d=vf; echo "file '../../$d/$i.mp4'" >> $W/l$p.txt; done; o=parts/32_december_part_$(printf %02d $p).mp4; L=$(printf %03d $b)
 if [ $p -lt 13 ]; then ffmpeg -nostdin -v error -y -sseof -0.4 -i v/$L.mp4 -update 1 $W/last$p.png
 ffmpeg -nostdin -v error -y -f concat -safe 0 -i $W/l$p.txt -loop 1 -framerate 24 -t 3.7 -i $W/label_$p.png -loop 1 -framerate 24 -t $E -i $W/last$p.png -loop 1 -framerate 24 -t $E -i $W/end_$p.png -ss $S -t $D -i aw/out/master.wav -ss $ED -t $E -i aw/out/bg.wav -filter_complex \
 "$LB[v0];[2]gblur=sigma=22,eq=brightness=-0.08:saturation=0.9,$V,format=yuv420p,setsar=1[bk];[3]format=rgba,fade=in:st=0.1:d=0.35:alpha=1[et];[bk][et]overlay=0:0,format=yuv420p[v1];[v0][v1]concat=n=2:v=1[v];[4]afade=in:d=0.08,aformat=channel_layouts=stereo[a0];[5]volume=1dB,afade=out:st=1.4:d=1.35,aformat=channel_layouts=stereo[a1];[a0][a1]concat=n=2:v=0:a=1,alimiter=limit=0.9:level=disabled[a]" -map "[v]" -map "[a]" $X $o
 else ffmpeg -nostdin -v error -y -f concat -safe 0 -i $W/l$p.txt -loop 1 -framerate 24 -t 3.7 -i $W/label_$p.png -ss $S -t $D -i aw/out/master.wav -filter_complex "$LB[v];[2]afade=in:d=0.08[a]" -map "[v]" -map "[a]" $X $o; fi
 echo part $p start $S len $D $(ffprobe -v error -show_entries stream=nb_frames,duration -show_entries format=size -of csv=p=0 $o | tr '\n' ' ')
done
