#!/bin/bash
# still.sh frac ids... -> one sheet '+(__import__('os').environ.get('O','st2/s.jpg'))+' (4 at a time)
cd "$(dirname "$0")"; F=$1; shift; ids=("$@"); rm -f st2/t_*; mkdir -p st2/f; for k in 0 1 2 3; do L=(); for((i=k;i<${#ids[@]};i+=4));do L+=(${ids[i]});done; [ ${#L[@]} -gt 0 ] && node run.js s $F st2/f ${L[@]} & done | grep -vE "^[0-9]+ open"; wait
python3 - "$F" ${ids[@]} <<'P'
import sys
from PIL import Image,ImageDraw
n=len(sys.argv[1].split('/'));I=[(int(i),j) for i in sys.argv[2:] for j in range(n)];cw=2 if len(I)<=6 else 3 if len(I)<=12 else 4;W=1920//cw;H=W*9//16;im=Image.new('RGB',(cw*W,((len(I)+cw-1)//cw)*H));d=ImageDraw.Draw(im)
for k,(i,j) in enumerate(I):
    try:q=Image.open(f'st2/f/{i:03d}_{j}.jpg').resize((W,H))
    except Exception as e:continue
    x,y=k%cw*W,k//cw*H;im.paste(q,(x,y));d.rectangle((x,y,x+44,y+14),fill=0);d.text((x+3,y+1),f'{i}',fill='yellow')
im.save((__import__('os').environ.get('O','st2/s.jpg')),quality=87)
P
