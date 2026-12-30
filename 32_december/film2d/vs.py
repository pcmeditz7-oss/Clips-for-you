# contact sheet from finished shots: python3 vs.py out.jpg fracs ids...
import sys,subprocess
from PIL import Image,ImageDraw
import io
out,fr=sys.argv[1],[float(x) for x in sys.argv[2].split('/')];ids=[int(i) for i in sys.argv[3:]];W,H=384,216;cw=5
I=[(i,f) for i in ids for f in fr];im=Image.new('RGB',(cw*W,((len(I)+cw-1)//cw)*H));d=ImageDraw.Draw(im)
for k,(i,f) in enumerate(I):
    p=f'v/{i:03d}.mp4'
    try:
        n=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
        b=subprocess.check_output(['ffmpeg','-v','error','-ss',f'{max(0,n*f-.04):.3f}','-i',p,'-frames:v','1','-vf',f'scale={W}:{H}','-f','image2pipe','-c:v','png','-'])
        q=Image.open(io.BytesIO(b))
    except Exception as e: continue
    x,y=k%cw*W,k//cw*H;im.paste(q,(x,y));d.rectangle((x,y,x+34,y+13),fill=0);d.text((x+3,y+1),str(i),fill='yellow')
im.save(out,quality=86)
