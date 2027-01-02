# puts the layers together: smooth in-between pictures, camera moves, light, grain, captions -> one mp4 per shot
import sys,os,json,math,subprocess,time
sys.path.insert(0,'/tmp/film3d/pylib')
import cv2,numpy as np
cv2.setNumThreads(1)
import importlib,film
from film import sst,num,LIP,FPS,F3,S
W,H=1920,1080;CAP=json.load(open(S+'b3/caps/caps.json'))
rng=np.random.default_rng(5);f32=np.float32
GR=[cv2.GaussianBlur(rng.normal(size=(H,W)).astype(f32),(0,0),.8)*1.7 for _ in range(6)]
YY,XX=np.mgrid[0:H,0:W].astype(f32);R2=((XX-W/2)/(W/2))**2*.55+((YY-H/2)/(H/2))**2*.55;VIG=(1-.50*np.clip(R2,0,1.2)**1.5)[...,None].astype(f32)
def smoke(seed):
    r=np.random.default_rng(seed);n=np.zeros((540,1920),f32)
    for k,q in ((3,.5),(7,.28),(15,.15),(31,.07)):a=r.random((k+1,k*3+1)).astype(f32);a[:,-1]=a[:,0];n+=cv2.resize(a,(1920,540),interpolation=cv2.INTER_CUBIC)*q
    return np.clip((n-.42)*2.6,0,1)
SMK=[smoke(1),smoke(2)]
def hsh(n):s=math.sin(n*127.1+311.7)*43758.5453;return s-math.floor(s)
def rgb(c):c=c.lstrip('#');return np.array([int(c[i:i+2],16)/255 for i in (4,2,0)],f32)
def screen(a,b):return a+b-a*b
def glowspot(img,x,y,r,c,a):
    """soft light in picture"""
    if a<=.003:return img
    x0,x1,y0,y1=int(max(0,x-r)),int(min(W,x+r)),int(max(0,y-r)),int(min(H,y+r))
    if x1<=x0 or y1<=y0:return img
    d=((XX[y0:y1,x0:x1]-x)**2+(YY[y0:y1,x0:x1]-y)**2)/(r*r);g=np.clip(1-d,0,1)**2.2*a;img[y0:y1,x0:x1]=screen(img[y0:y1,x0:x1],np.clip(g[...,None]*rgb(c),0,1));return img
DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def prem(k):k=k.astype(f32)/255;k[...,:3]*=k[...,3:];return k
def gray(k):return (np.clip((k[...,:3].mean(2)+(1-k[...,3])*.35)**.6,0,1)*255).astype(np.uint8)
def flow(a,b):
    h,w=a.shape;s=.5 if max(h,w)>500 else 1;A,B=(cv2.resize(q,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else q for q in (a,b));f=DIS.calc(A,B,None);f=cv2.GaussianBlur(f,(0,0),1.2);return cv2.resize(f,(w,h))/s if s<1 else f
class Keys:
    def __init__(s,D,m):s.D=D;s.K=m['K'];s.c={};s.f={}
    def k(s,i):
        if i not in s.c:
            s.c={q:v for q,v in s.c.items() if q>=i-1};s.c[i]=prem(cv2.imread(s.D+f'k{s.K[i]:04d}.png',-1))
        return s.c[i]
    def at(s,f):
        K=s.K;i=max(j for j in range(len(K)) if K[j]<=f)
        if K[i]==f or i==len(K)-1:return s.k(i)
        u=(f-K[i])/(K[i+1]-K[i]);a,b=s.k(i),s.k(i+1)
        if i not in s.f:s.f={i:(flow(gray(a),gray(b)),flow(gray(b),gray(a)))}
        fab,fba=s.f[i];h,w=a.shape[:2];x,y=np.meshgrid(np.arange(w,dtype=f32),np.arange(h,dtype=f32));g=fba*u*(1-u)*0
        A=cv2.remap(a,x+fba[...,0]*u,y+fba[...,1]*u,cv2.INTER_LINEAR);B=cv2.remap(b,x+fab[...,0]*(1-u),y+fab[...,1]*(1-u),cv2.INTER_LINEAR);D=cv2.GaussianBlur(np.abs(A-B).max(2),(0,0),2.5);q=np.clip((D-.10)/.16,0,1);q=q*q*(3-2*q);v=(u+(float(u>.5)-u)*q)[...,None];return A*(1-v)+B*v   # no double pictures: where the two do not agree take the nearer one
def part(t,n,seed,fn):
    for i in range(n):fn(i,hsh(i*3+seed),hsh(i*5+seed+1),hsh(i*7+seed+2))
def fx(img,sh,t,d,T,i,when):
    for e in sh.get('fx',[]):
        k=e['k'];a=num(e.get('a',1.),t,d)
        if when=='light':
            if k=='bulb':
                q=int(T*9);v=1-.10*hsh(q)-(.45 if hsh(q*3+1)>.94 else 0);img*=v*e.get('v',1.)
            elif k=='flick':
                q=int(T*e.get('r',6));v=1-a*(1. if hsh(q+i)>.62 else .15*hsh(q*2));img*=v
            elif k=='red':
                if a>.003:g=np.clip(.15+R2,0,1)[...,None]*a;img[:]=img*(1-g*.55)+screen(img,np.broadcast_to(rgb('#ff1408'),img.shape))*g*.33
            elif k=='pulse':img=glowspot(img,e['at'][0]*W,e['at'][1]*H,e['r']*W,e['c'],a*(.6+.4*math.sin(T*6)))
            elif k=='glow':img=glowspot(img,num(e['at'][0],t,d)*W,num(e['at'][1],t,d)*H,e['r']*W,e['c'],a*(1-e.get('fl',.25)*hsh(int(T*10))))
            elif k=='voice':
                v=LIP[min(int(T*24),len(LIP)-1)]*.55*a;img=glowspot(img,e['at'][0]*W,e['at'][1]*H,.33*W,e['c'],v)
            elif k=='torch':
                x,y=num(e['at'][0],t,d)*W+math.sin(t*1.7)*18,num(e['at'][1],t,d)*H+math.sin(t*2.3)*14;r=e['r']*W;q=np.clip(1.15-((XX-x)**2+(YY-y)**2)/(r*r),0,1)**1.3;img*=(1-a+a*q)[...,None]
            elif k=='sat':g=img.mean(2,keepdims=True);img[:]=g+(img-g)*a
            elif k=='mul':img*=a
        else:
            if k=='spark':
                f=int(t*7+e['s'])
                if hsh(f*3+e['s'])>.55:
                    x,y=e['at'][0]*W+(hsh(f)-.5)*120,e['at'][1]*H+(hsh(f+9)-.5)*120;L=np.zeros((H,W,3),f32)
                    for q in range(9):
                        p=np.array([x,y]);an=hsh(q+f)*6.28
                        for z in range(3):n=p+np.array([math.cos(an),math.sin(an)+.5*z])*(10+hsh(q*3+z+f)*26);cv2.line(L,tuple(int(v) for v in p),tuple(int(v) for v in n),(.55,.85,1.),2,cv2.LINE_AA);p=n;an+=(hsh(q+z)-.5)
                    img=screen(img,np.clip(L,0,1));img=glowspot(img,x,y,190,'#ffc060',.75)
            elif k=='embers':
                def f(q,a1,b1,c1):
                    u=(T*(.10+.12*a1)+b1)%1;x=(c1+.05*math.sin(T*1.3+q))*W*1.1-60;y=H*(1.08-1.2*u);z=(2+5*a1)*e.get('z',1);cv2.circle(img,(int(x),int(y)),max(1,int(z)),(.25,.62*(1-.4*u),1.),-1,cv2.LINE_AA)
                    if a1>.6:glowspot(img,x,y,z*9,'#ff7a20',.45)
                part(T,int(e.get('n',30)),e.get('s',3),f)
            elif k=='dust':
                L=np.zeros((H//2,W//2),f32)
                def f(q,a1,b1,c1):x=((a1+T*.008*(1+b1))%1)*W/2;y=((b1+.02*math.sin(T*.5+q)+T*.006)%1)*H/2;cv2.circle(L,(int(x*8),int(y*8)),int((.5+1.3*c1)*8),.25+.5*hsh(q*11),-1,cv2.LINE_AA,3)
                part(T,int(e.get('n',60)),e.get('s',8),f);L=cv2.GaussianBlur(cv2.resize(L,(W,H)),(0,0),1.1);img=screen(img,L[...,None]*rgb(e.get('c','#cfd8d0'))*a*.5)
            elif k=='ash':
                def f(q,a1,b1,c1):u=(T*(.05+.05*a1)+b1)%1;x=(c1+.04*math.sin(T+q))*W*1.1-60;y=H*(-.05+1.15*u);cv2.circle(img,(int(x),int(y)),int(1+3*a1),(.66,.66,.68),-1,cv2.LINE_AA)
                part(T,int(e.get('n',50)),e.get('s',5),f)
            elif k=='haze':
                o=int(T*e.get('sp',14))%1920;q=np.roll(SMK[0],-o,1);q2=np.roll(SMK[1],o//2+300,1);h=cv2.resize((q*q2)**.7,(W,H),interpolation=cv2.INTER_LINEAR);img=screen(img,(h*a*.16)[...,None]*rgb(e.get('c','#8fb0b8')))
            elif k=='flash':img=screen(img,np.broadcast_to(np.array([a]*3,f32)*rgb(e.get('c','#ffffff')),img.shape).copy()) if a>.01 else img
            elif k=='tear':
                pass
            elif k=='glitch':
                q=int(T*12)
                if a>.02 and hsh(q*3)<a*1.3:
                    o=img.copy()
                    for z in range(8):y=int(hsh(q*7+z)*H);h=int(10+hsh(q+z*3)*90);dx=int((hsh(q*3+z*5)-.5)*220*a);o[y:y+h]=np.roll(img[y:y+h],dx,1)
                    o[...,2]=np.roll(o[...,2],int(9*a)+2,1);o[...,0]=np.roll(o[...,0],-int(9*a)-2,1);img=o
            elif k=='pages':
                P=pages_();v=e.get('v',1.);
                def f(q,a1,b1,c1):
                    u=(T*(.07+.06*a1)*v+b1)%1;z=(.35+.9*a1**2)*e.get('z',1);x=(c1*1.2-.1)*W+math.sin(T*.8+q*2)*60;y=H*(-.15+1.3*u);im=P[q%len(P)];w=max(8,int(im.shape[1]*z*abs(math.cos(T*1.7*v**.3+q))));h=int(im.shape[0]*z);r=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA);M_=cv2.getRotationMatrix2D((w/2,h/2),math.sin(T*.9+q)*35+q*40,1);s_=int(math.hypot(w,h))+2;M_[:,2]+=(s_/2-w/2,s_/2-h/2);r=cv2.warpAffine(r,M_,(s_,s_));
                    if a1>.72:r=cv2.GaussianBlur(r,(0,0),2+10*(a1-.72)*z)
                    blit(img,r*np.array([1,1,1,1],f32),int(x-s_/2),int(y-s_/2),e.get('b',.55))
                part(T,int(e.get('n',20)),e.get('s',4),f)
            elif k=='num':   # countdown number pops up
                im=pic_(num_(e['n']));z=1+.5*math.exp(-t*9);h,w=im.shape[:2];r=cv2.resize(im,(int(w*z),int(h*z)));blit(img,r,int(e.get('x',.76)*W-w*z/2),int(.46*H-h*z/2),1.,min(1,t*10)*(1-sst(d-.18,d,t)))
            elif k=='vf':    # picture of Kartik's camera: corners, REC
                im=pic_(vf_());blit(img,im,0,0,1.,.85)
                if int(T*2)%2:cv2.circle(img,(150,118),15,(.08,.08,.95),-1,cv2.LINE_AA)
                q=int(T*24);cv2.putText(img,'00:%02d:%02d'%(q//24%60,q%24),(W-330,136),cv2.FONT_HERSHEY_DUPLEX,1.1,(.9,.9,.9),2,cv2.LINE_AA);img*=(1-.05*((YY//3)%2))[...,None]
            elif k=='drip':
                x,y,h=e['at'][0]*W,e['at'][1]*H,e.get('h',.5)
                if t<h:v=y-.34*H*(1-(t/h)**2);cv2.ellipse(img,(int(x),int(v)),(6,11),0,0,360,(1,.95,.9),-1,cv2.LINE_AA)
                else:
                    u=t-h
                    for z in range(3):
                        rr=u*190-z*30
                        if rr>0:L_=np.zeros_like(img);cv2.ellipse(L_,(int(x),int(y)),(int(rr),int(rr*.28)),0,0,360,(1,.95,.9),3,cv2.LINE_AA);img=img+L_*max(0,.8-u*.7)
            elif k=='pburst' and t>=e['t']:   # a person turns into flying calendar pages
                P=pages_();u=t-e['t']
                for q in range(e.get('n',70)):
                    an=hsh(q)*6.283;sp=.16+.5*hsh(q*3);x=e['at'][0]*W+(hsh(q*5)-.5)*.16*W+math.cos(an)*sp*W*u*.62;y=e['at'][1]*H+(hsh(q*7)-.5)*.62*H+math.sin(an)*sp*W*u*.5+u*u*.30*H;z=.6+1.1*hsh(q*9)+u*.5;im=P[q%len(P)];w=max(6,int(im.shape[1]*z*(.12+.88*abs(math.cos(q+u*7)))));h=int(im.shape[0]*z);r=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA);s_=int(math.hypot(w,h))+2;M_=cv2.getRotationMatrix2D((w/2,h/2),q*40+u*260*(hsh(q*2)-.5),1);M_[:,2]+=(s_/2-w/2,s_/2-h/2);r=cv2.warpAffine(r,M_,(s_,s_))
                    if z>1.3:r=cv2.GaussianBlur(r,(0,0),3.5*(z-1.2)+1)
                    blit(img,r,int(x-s_/2),int(y-s_/2),e.get('b',.6),max(0,min(1,1.9-u)))
            elif k=='streak':   # lamps of the tunnel run over the car
                v=(T*e.get('v',1.6))%1
                for q in (0,.5):w_=(v+q)%1;img=glowspot(img,(.5+(w_-.5)*1.9)*W,e.get('y',.16)*H,.28*W,e.get('c','#d0fff0'),a*.5*math.sin(w_*3.14))
            elif k=='rec':
                if (T*1.1)%1<.5:x,y=e['at'][0]*W,e['at'][1]*H;img=glowspot(img,x,y,.07*W,'#ff2a1a',a);cv2.circle(img,(int(x),int(y)),e.get('r',9),(.1,.15,1.),-1,cv2.LINE_AA)
            elif k=='static':   # snow of a bad signal
                q=int(T*24);r=np.random.default_rng(q);n=cv2.resize(r.random((270,480)).astype(f32),(W,H),interpolation=cv2.INTER_NEAREST);img=img*(1-a*.5)+(n[...,None]**2)*a*.34*np.array([1.05,1.,.92],f32)
                for z in range(7):y=int(hsh(q*3+z)*H);h=int(3+hsh(q+z*5)*26);img[y:y+h]=img[y:y+h]*.35+.35*hsh(q*7+z)*a
                y=int(((T*.4)%1)*1300)-120;y0,y1=max(0,y),max(0,min(H,y+90));img[y0:y1]+=.10*a
            elif k=='title' and t>=e.get('t',0):
                im=pic_(title_());u=min(1,(t-e.get('t',0))/.5);z=1.10-.10*sst(0,1,u)+.008*t;h,w=im.shape[:2];r=cv2.resize(im,(int(w*z),int(h*z)));blit(img,r,int(W/2-w*z/2),int(H/2-h*z/2),1.,sst(0,1,u))
            elif k=='fade':
                img=img*a
            elif k=='pic':
                im=pic_(e['f']);blit(img,im,0,0,1.,a)
    return img
def num_(n):
    f=S+f'b3/stex/num{n}.png'
    if not os.path.exists(f):
        from PIL import Image,ImageDraw,ImageFilter
        import kit
        im=Image.new('RGBA',(620,760),(0,0,0,0));d=ImageDraw.Draw(im);d.text((310,390),str(n),font=kit.fnt('BalooCap.ttf',640),fill=(255,120,40,255),anchor='mm');im=im.filter(ImageFilter.GaussianBlur(26));d=ImageDraw.Draw(im);d.text((310,390),str(n),font=kit.fnt('BalooCap.ttf',600),fill=(255,244,222,255),anchor='mm');im.save(f)
    return f
def title_():
    f=S+'b3/stex/endtitle.png'
    if not os.path.exists(f):
        from PIL import Image,ImageDraw,ImageFilter
        import kit
        im=Image.new('RGBA',(1500,620),(0,0,0,0));F=lambda q:kit.fnt('BalooCap.ttf',q)
        def tx(d,c1,c2):d.text((750,250),'32 दिसंबर',font=F(300),fill=c1,anchor='mm');d.text((750,500),'बाक़ी है... अभी रात',font=F(86),fill=c2,anchor='mm')
        tx(ImageDraw.Draw(im),(255,30,10,255),(255,60,20,200));im=im.filter(ImageFilter.GaussianBlur(24));q=Image.new('RGBA',im.size,(0,0,0,0));tx(ImageDraw.Draw(q),(255,236,214,255),(255,170,130,255));im.alpha_composite(q);im.save(f)
    return f
def vf_():
    f=S+'b3/stex/vf.png'
    if not os.path.exists(f):
        from PIL import Image,ImageDraw
        import kit
        im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);c=(240,240,240,230)
        for x,y,a,b in ((90,70,1,1),(W-90,70,-1,1),(90,H-70,1,-1),(W-90,H-70,-1,-1)):d.line([(x+a*110,y),(x,y),(x,y+b*90)],fill=c,width=5)
        d.text((182,118),'REC',font=kit.fnt('BalooCap.ttf',46),fill=c,anchor='lm');d.line([(W/2-30,H/2),(W/2+30,H/2)],fill=c,width=2);d.line([(W/2,H/2-30),(W/2,H/2+30)],fill=c,width=2);d.rounded_rectangle((W-200,H-132,W-120,H-98),5,outline=c,width=4);d.rectangle((W-194,H-126,W-150,H-104),fill=c);d.text((130,H-115),'KARTIK VLOGS',font=kit.fnt('BalooCap.ttf',34),fill=c,anchor='lm');im.save(f)
    return f
ASH=None
def ashes(L_,al,u,t):
    """a person falls to ash: holes grow, the rim glows"""
    global ASH
    if ASH is None:
        r=np.random.default_rng(3);n=np.zeros((H,W),f32)
        for k,q in ((6,.30),(16,.28),(50,.24),(160,.18)):n+=cv2.resize(r.random((k,int(k*1.78))).astype(f32),(W,H),interpolation=cv2.INTER_CUBIC)*q
        n=(n-n.min())/(n.max()-n.min());ASH=np.clip(n*.75+.25*(1-YY/H)*0+.25*np.clip(1-XX/W,0,1),0,1)
    th=-.06+1.1*u;m=np.clip((ASH-th)/.035,0,1)[...,None];rim=np.clip(1-np.abs(ASH-th-.03)/.035,0,1)[...,None]*al*min(1,u*8);g=L_[...,:3].mean(2,keepdims=True);c=L_[...,:3]*(1-min(1,u*1.6))+g*.55*min(1,u*1.6);return c*m+rim*np.array([.08,.38,1.],f32),al*np.maximum(m,rim*.8)
PG=[]
def pages_():
    if not PG:
        from PIL import Image,ImageDraw
        import kit
        for n in (31,14,32,7,23,1):
            im=Image.new('RGBA',(120,150),(226,214,186,255));d=ImageDraw.Draw(im);d.rectangle([0,0,120,30],fill=(140,18,16,255));d.text((60,92),str(n),font=kit.fnt('BalooCap.ttf',78),fill=(36,22,20,255),anchor='mm');a=np.asarray(kit.old(im,n,.5))[...,[2,1,0,3]];PG.append(prem(a))
    return PG
PC={}
def pic_(f):
    if f not in PC:PC[f]=prem(cv2.imread(f,-1))
    return PC[f]
def blit(img,r,x,y,b=1.,al=1.):
    h,w=r.shape[:2];x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0:return
    q=r[y0-y:y1-y,x0-x:x1-x];img[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-q[...,3:]*al)+q[...,:3]*b*al
def capt(img,T):
    for j,c in enumerate(CAP):
        if c[0]<=T<c[1]:
            k=(j,)
            if k not in PC:
                for q in [q for q in PC if isinstance(q,tuple) and q[0]<j-3]:PC.pop(q)
                im=cv2.imread(S+f'b3/caps/{j}.png',-1);ys,xs=np.nonzero(im[...,3]);b=(xs.min(),ys.min(),xs.max()+1,ys.max()+1) if len(xs) else (0,0,2,2);PC[k]=(prem(im[b[1]:b[3],b[0]:b[2]]),b[0],b[1])
            im,x,y=PC[k];a=min(1,(T-c[0])/.12,(c[1]-T)/.08+.3) if c[2]=='Cap' else min(1,(T-c[0])/.5,(c[1]-T)/.5);blit(img,im,int(x),int(y),1,max(0,a))
GRADE=dict(steel=((1.02,1.0,.97),(.010,.012,.006)),cold=((1.06,1.,.95),(.016,.008,.0)),red=((.94,.97,1.07),(.004,.0,.014)),party=((.98,.98,1.04),(.012,.0,.010)),morgue=((1.05,1.03,.93),(.016,.014,.0)),dial=((.92,1.,1.06),(.0,.006,.012)),studio=((.98,.97,1.05),(.010,.0,.008)),none=((1,1,1),(0,0,0)))
def shot(i,out=None,prev=False):
    sh=film.SHOTS[i];D=F3+f'{i:03d}/';m=json.load(open(D+'meta.json'));N=m['n'];T0=m['t0']/FPS;t0=sh['t'];d=N/FPS
    pl=cv2.cvtColor(cv2.imread(D+'plate.png',-1),cv2.COLOR_BGR2BGRA)[...,:3].astype(f32)/65535;ph,pw=pl.shape[:2];ky=Keys(D,m) if m['live'] else None;rw,rh=m['res'];g=GRADE[sh.get('g') or film.importlib.import_module('pl_'+sh['pl']).MOOD.get('g','none')];par=sh.get('par',.62 if m['live'] else 1)
    out=out or f'{F3}out/{i:03d}.mp4';os.makedirs(os.path.dirname(out),exist_ok=True)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','veryfast','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out+'.part.mp4'],stdin=subprocess.PIPE)
    zz=sh.get('zoom',(1.,1.06));pan=sh.get('pan',(0,0,0,0));pan=(*pan,0,0,0,0)[:4]
    for f in range(N):
        t=f/FPS;T=T0+t;u=t/d;e=.35*u+.65*sst(0,1,u) if not callable(zz) else 0;z=zz(t,d) if callable(zz) else zz[0]+(zz[1]-zz[0])*e;z*=sh.get('zk',1.02);px,py=(pan(t,d) if callable(pan) else (pan[0]+(pan[1]-pan[0])*e,pan[2]+(pan[3]-pan[2])*e))
        # hand held
        hh=sh.get('hand',.0022);px+=hh*film.nz(T,.55,3);py+=hh*film.nz(T,.48,8);q=0
        for x in sh.get('fx',[]):
            if x['k']=='shake':q+=num(x['a'],t,d)
        px+=q*(hsh(f*3+i)-.5)/W*2;py+=q*(hsh(f*5+i)-.5)/H*2;z*=1+q*.0009;zb=1+(z-1)*par;lim=lambda v,z:max(-(1-1/z)/2,min((1-1/z)/2,v))
        def warp(im,sc,z,x0=0,y0=0,par_=1.,flag=cv2.INTER_LINEAR):
            a=sc*z;qx,qy=lim(px*par_,z),lim(py*par_,z);return cv2.warpAffine(im,np.array([[a,0,W/2-(W/2+qx*W)*z+x0*a],[0,a,H/2-(H/2+qy*H)*z+y0*a]],f32),(W,H),flags=flag,borderMode=cv2.BORDER_REPLICATE if im.shape[2]==3 else cv2.BORDER_CONSTANT)
        img=warp(pl,W/pw,zb,par_=par,flag=cv2.INTER_CUBIC)
        if sh.get('bgfx'):img=sh['bgfx'](img,t,d,T)
        if ky:
            k=ky.at(f);c=m['crop'];L_=warp(k,W/rw,z,c[0],c[1],flag=cv2.INTER_CUBIC);b=cv2.GaussianBlur(L_[...,:3],(0,0),1.4);L_[...,:3]=np.clip(L_[...,:3]+(L_[...,:3]-b)*.45,0,1);al=np.clip(L_[...,3:],0,1)*num(sh.get('al',1.),t,d)
            C_=L_[...,:3]
            if sh.get('ash'):C_,al=ashes(L_,al,sst(sh['ash'][0],sh['ash'][1],t)*.5+.5*min(1,max(0,(t-sh['ash'][0])/(sh['ash'][1]-sh['ash'][0]))),t)
            img=img*(1-al)+C_*num(sh.get('al',1.),t,d)
        img=np.clip(img,0,1);img=fx(img,sh,t,d,T,i,'light')
        # glow of bright parts
        s=cv2.resize(img,(480,270),interpolation=cv2.INTER_AREA);h=np.clip((s-.62)*1.8,0,1);h=cv2.GaussianBlur(h,(0,0),7)+.6*cv2.GaussianBlur(h,(0,0),24);img=screen(img,np.clip(cv2.resize(h,(W,H)),0,1)*.5)
        img=fx(img,sh,t,d,T,i,'over');img*=VIG;img=img*np.array(g[0],f32)+np.array(g[1],f32)*(1-img)
        ex=num(sh.get('ex2',1.),t,d)
        if ex!=1:img=img*ex
        img+=(GR[int(hsh(f+i*31)*6)]*.021)[...,None]*(1-.5*img)
        if not sh.get('nocap'):capt(img,T)
        o=(np.clip(img,0,1)*255+.5).astype(np.uint8)
        if prev and f==prev-1:cv2.imwrite(F3+f'out/{i:03d}.jpg',o)
        p.stdin.write(o.tobytes())
    p.stdin.close()
    if p.wait():raise SystemExit('ffmpeg failed')
    os.replace(out+'.part.mp4',out)
if __name__=='__main__':
    for x in sys.argv[1].split(','):importlib.import_module(x)
    F3+=sys.argv[1]+'/'
    for i in [int(x) for x in sys.argv[2].split(',')]:
        if os.path.exists(F3+f'out/{i:03d}.mp4') and 'force' not in sys.argv:continue
        t=time.time();shot(i);n=json.load(open(F3+f'{i:03d}/meta.json'))['n'];print('COMP',i,n,'frames',round((time.time()-t)/n*1000),'ms each',flush=True)
