from PIL import Image, ImageFilter, ImageEnhance
import numpy as np
im=Image.open('up_6680.png').convert('RGB')  # 1872x1052
W,H=im.size
# tighten: crop 92% around center-right
cw=int(W*0.86); ch=int(cw*9/16); x0=int(W*0.03); y0=H-ch
im=im.crop((x0,y0,x0+cw,y0+ch)).resize((1280,720),Image.LANCZOS)
a=np.array(im).astype(float)/255
a=np.clip((a-0.04)*1.25,0,1)*np.array([1.04,0.93,0.97])            # lift contrast/black point
lum=a.mean(-1,keepdims=True)
warm=np.array([1.08,1.0,0.86]); teal=np.array([0.85,1.0,1.08])
a=a*(lum*warm+(1-lum)*teal)               # split tone
a=np.clip(0.5+(a-0.5)*1.12,0,1)
o=Image.fromarray((np.clip(a,0,1)**0.92*255).astype('uint8'))
o=ImageEnhance.Color(o).enhance(1.25).filter(ImageFilter.UnsharpMask(1.4,90,2))
o.save('g_6680.png')
