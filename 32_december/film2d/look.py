# look.py out.jpg -> all baked places on one sheet
import glob,sys,re
from PIL import Image,ImageDraw
K={}
for f in sorted(glob.glob('bake/*.png')): K.setdefault(re.sub(r'_\d+\.png$','',f[5:]),[]).append(f)
want=sys.argv[2:] or list(K);n=len(want);cw=3 if n>4 else 2;W=1920//cw;H=W*9//16;im=Image.new('RGB',(cw*W,((n+cw-1)//cw)*H));d=ImageDraw.Draw(im)
for i,k in enumerate(want):
    b=Image.new('RGBA',(W,H),(0,0,0,255))
    for f in K[k]:
        q=Image.open(f).convert('RGBA');w,h=q.size;m=.12/1.12/2;q=q.crop((int(w*m),int(h*m),int(w*(1-m)),int(h*(1-m)))).resize((W,H));b.alpha_composite(q)
    im.paste(b.convert('RGB'),(i%cw*W,i//cw*H));d.text((i%cw*W+6,i//cw*H+4),k,fill='yellow')
im.save(sys.argv[1],quality=88)
