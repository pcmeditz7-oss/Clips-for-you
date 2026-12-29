#!/bin/bash
# parts.sh n... : cut the 16:9 film into its Instagram parts (part label at the start, end card after parts 1-8)
set -e; cd "$(dirname "$0")"; C=(0 34 64 93 120 148 180 209 238 257)
V="scale=in_color_matrix=bt601:out_color_matrix=bt709"
for p in "$@"; do a=${C[$((p-1))]}; b=$((${C[$p]}-1)); W=parts/w; : > $W/l$p.txt
 for i in $(seq -f %03g $a $b); do echo "file '../../v/$i.mp4'" >> $W/l$p.txt; done
 read S N <<< $(awk -v a=$a -v b=$b '{split($2,q,",");i=$1+0;if(i<a)s+=q[3];else if(i<=b)n+=q[3]}END{print s+0,n}' cnt.txt)
 T0=$(python3 -c "print($S/24)"); D=$(python3 -c "print($N/24)"); L=$(printf %03d $b); E=0; [ $p -lt 9 ] && E=2.75
 ED=$(python3 -c "print($S/24+$N/24)")
 if [ $p -lt 9 ]; then ffmpeg -v error -y -sseof -0.4 -i v/$L.mp4 -update 1 $W/last$p.png
 ffmpeg -v error -y -f concat -safe 0 -i $W/l$p.txt -loop 1 -framerate 24 -t 3.2 -i $W/label_$p.png -loop 1 -framerate 24 -t $E -i $W/last$p.png -loop 1 -framerate 24 -t $E -i $W/end_$p.png -ss $T0 -t $D -i $W/mix.wav -ss $ED -t $E -i $W/bg.wav -filter_complex \
 "[1]format=rgba,fade=in:st=0:d=0.3:alpha=1,fade=out:st=2.7:d=0.45:alpha=1[lb];[0:v]$V,setsar=1,fps=24[m];[m][lb]overlay=0:0:eof_action=pass,format=yuv420p[v0];[2]gblur=sigma=22,eq=brightness=-0.08:saturation=0.9,$V,format=yuv420p,setsar=1[bk];[3]format=rgba,fade=in:st=0.1:d=0.35:alpha=1[et];[bk][et]overlay=0:0,format=yuv420p[v1];[v0][v1]concat=n=2:v=1[v];[4]afade=in:d=0.08,aformat=channel_layouts=stereo[a0];[5]afade=out:st=1.4:d=1.35,aformat=channel_layouts=stereo[a1];[a0][a1]concat=n=2:v=0:a=1[a]" -map "[v]" -map "[a]" $O \
 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset medium -crf 18 -maxrate 9M -bufsize 18M -g 48 -threads 2 -c:a aac -b:a 256k -ar 48000 -movflags +faststart parts/aakhri_pehra_part_$p.mp4
 else ffmpeg -v error -y -f concat -safe 0 -i $W/l$p.txt -loop 1 -framerate 24 -t 3.2 -i $W/label_$p.png -ss $T0 -t $D -i $W/mix.wav -filter_complex "[1]format=rgba,fade=in:st=0:d=0.3:alpha=1,fade=out:st=2.7:d=0.45:alpha=1[lb];[0:v]$V,setsar=1,fps=24[m];[m][lb]overlay=0:0:eof_action=pass,format=yuv420p[v];[2]afade=in:d=0.08[a]" -map "[v]" -map "[a]" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset medium -crf 18 -maxrate 9M -bufsize 18M -g 48 -threads 2 -c:a aac -b:a 256k -ar 48000 -movflags +faststart parts/aakhri_pehra_part_$p.mp4; fi
 echo part $p start $T0 len $D
done
