import sys,glob,os
from PIL import Image,ImageDraw
a,b=int(sys.argv[1]),int(sys.argv[2]);d=sys.argv[4] if len(sys.argv)>4 else '/tmp/claude-0/s/047056935246/scratchpad/ep/st'
ids=range(a,b);W=480;H=270;c=4;r=(len(ids)+c-1)//c;I=Image.new('RGB',(W*c,H*r))
for n,i in enumerate(ids):
    f=f'{d}/{i:03d}_0.jpg'
    if os.path.exists(f): I.paste(Image.open(f).resize((W,H)),(n%c*W,n//c*H))
    ImageDraw.Draw(I).text((n%c*W+6,n//c*H+4),str(i),fill=(255,255,0))
I.save(sys.argv[3],quality=88)
