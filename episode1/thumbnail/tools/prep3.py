from PIL import Image, ImageFilter, ImageEnhance
import numpy as np
def load(p,solid_from):
    im=np.array(Image.open(p).convert('RGBA')); a=im[:,:,3].astype(float)
    h=a.shape[0]; y=np.arange(h)[:,None]/h
    hard=np.clip((a-25)*3,0,255); soft=np.clip((a-30)*1.2,0,255)
    w=np.clip((y-solid_from)/0.1,0,1); a=soft*(1-w)+hard*w
    im[:,:,3]=a.astype('uint8'); im=Image.fromarray(im)
    ys,xs=np.where(im.getchannel('A').__array__()>20) if False else np.where(np.array(im)[:,:,3]>20)
    return im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
def fin(im,h,b,c,s,warm):
    w=round(im.width*h/im.height); im=im.resize((w,h),Image.LANCZOS)
    rgb=np.array(im.convert('RGB')).astype(float)/255; a=im.split()[3]
    rgb=np.clip(rgb*b,0,1); rgb=np.clip(0.5+(rgb-0.5)*c,0,1)
    r,g,bb=rgb[...,0],rgb[...,1],rgb[...,2]
    rgb=np.stack([r*0.96,g+(r-g)*warm,bb+(r-bb)*warm*0.35],-1)
    o=Image.fromarray((np.clip(rgb,0,1)*255).astype('uint8'))
    o=ImageEnhance.Color(o).enhance(s).filter(ImageFilter.UnsharpMask(1.5,70,2))
    o=o.convert('RGBA'); o.putalpha(a); return o
fin(load('cutu_115.png',0.55),640,1.55,1.2,1.05,0.28).save('c_lucia.png')
fin(load('cutu_169.png',0.6),730,1.95,1.2,1.0,0.25).save('c_jason.png')
