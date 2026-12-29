#!/bin/bash
# stills.sh from to frac -> contact sheets of 24
cd "$(dirname "$0")"; F=${3:-.6}; for k in 0 1 2 3; do node run.js s $F st $(seq $(($1+k)) 4 $2) & done | grep -vE "^[0-9]+ open" ; wait
python3 - $1 $2 <<'P'
import sys
from PIL import Image,ImageDraw
a,b=map(int,sys.argv[1:3]);L=list(range(a,b+1))
for p in range(0,len(L),24):
    im=Image.new('RGB',(4*480,6*270));d=ImageDraw.Draw(im)
    for i,n in enumerate(L[p:p+24]):
        try:q=Image.open(f'st/{n:03d}_0.jpg').resize((480,270))
        except Exception as e:continue
        x,y=i%4*480,i//4*270;im.paste(q,(x,y));d.rectangle((x,y,x+34,y+14),fill=0);d.text((x+3,y+1),str(n),fill='yellow')
    im.save(f'st/sheet_{L[p]:03d}.jpg',quality=88)
P
