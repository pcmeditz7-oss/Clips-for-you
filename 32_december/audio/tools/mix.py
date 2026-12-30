"""32 December: voices + music + SFX -> timed mix. Usage: mix.py ROOT (raw/, lines.json, song.json inside; writes out/)"""
import json,re,subprocess,sys,unicodedata,numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import fftconvolve,butter,sosfilt
S=sys.argv[1].rstrip('/')+'/';SR=48000;rng=np.random.default_rng(32);db=lambda x:10**(x/20);TAU=2*np.pi
def dec(p,ch):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(SR),'-ac',str(ch),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    return x.reshape(-1,ch).T.copy() if ch>1 else x.copy()
def K(w): return re.sub('[^\u0900-\u0963]','',unicodedata.normalize('NFD',w)) or re.sub('[^a-z0-9-]','',w.lower())
def tt(d): return np.arange(int(d*SR))/SR
def flt(x,kind,f,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x).astype(np.float32)
def rms(x):
    x=np.atleast_2d(x).mean(0);k=2400;r=np.sqrt((x[:len(x)//k*k].reshape(-1,k)**2).mean(1)+1e-12);return np.sqrt((r[r>r.max()*.12]**2).mean())
def ff(x,af,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',af,'-f','f32le','-'],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).copy()
def ir(d,dark,pre=.018):
    out=[]
    for _ in range(2):
        x=tt(d);n=rng.standard_normal(len(x))*np.exp(-6.9*x/d);n[:int(pre*SR)]=0;n=flt(flt(n,'low',dark),'high',220);out.append(n/np.sqrt((n**2).sum()))
    return out
ROOM,BOX,HALL,VOID,METAL=ir(.6,3500),ir(.35,2400,.006),ir(2.2,4200),ir(4.2,2800,.03),ir(1.3,6500,.01)
# pitch, tempo, bass dB, reverb, wet, longest pause kept inside a line
V={'n':(.95,1.08,4,ROOM,.07,.48),'veer':(1,1.04,1,ROOM,.10,.42),'kartik':(1,1.03,0,ROOM,.10,.45),'myra':(1,1.03,0,ROOM,.12,.42),'zara':(.98,1.04,1,ROOM,.10,.38),'pihu':(1.04,1.03,0,ROOM,.12,.45),
'dcosta':(.92,1.03,3,ROOM,.13,.48),'girdhari':(.96,1.0,1,BOX,.30,.6),'tareekh':(.92,.93,2,VOID,.36,.9),'battisi':(.84,.95,5,HALL,.24,.8),'aatish':(.82,.9,6,HALL,.30,.9),
'compounder':(.90,.95,4,METAL,.28,.7),'ghadi':(.80,.95,6,HALL,.26,.7),'ginni':(1.24,.97,0,VOID,.34,.7)}
LAYER={'battisi':(.5,-13),'aatish':(.5,-9),'ghadi':(.5,-10),'tareekh':(1.03,-7),'ginni':(1.06,-9)}          # second voice: pitch, dB
BOXY={82:(380,4600),84:(380,4200),127:(520,2500),118:(90,900)}                                                  # phone, phone, radio, through a door
WET={14:(ROOM,.05),55:(VOID,.42),58:(VOID,.60),74:(HALL,.22),72:(HALL,.18),70:(HALL,.16),73:(HALL,.22),75:(VOID,.55),86:(METAL,.4),89:(METAL,.2),91:(METAL,.24),53:(ROOM,.07),
56:(HALL,.3),57:(HALL,.3),60:(HALL,.2),65:(HALL,.24),67:(HALL,.2),118:(BOX,.4),127:(VOID,.35),96:(HALL,.18),100:(HALL,.18),103:(HALL,.2),98:(HALL,.25),108:(HALL,.18),110:(HALL,.3),111:(HALL,.3),112:(HALL,.3),115:(HALL,.25),116:(HALL,.2),130:(BOX,.05)}
LV={0:-2,1:-2,3:-1,5:1,7:1,14:-3,20:-2,22:2,24:1.5,39:-2,40:2,41:1,55:-1,58:-3,56:-2,60:-3,62:-1,63:1,67:-3,71:0,74:2,75:1,82:-1,84:-2,86:2.5,98:2,102:0,104:-2,105:3,108:2,110:1.5,111:1.5,112:1.5,118:1,127:-3,129:-2,130:2}
AFTER={0:.8,1:5.0,2:.7,3:1.4,4:.3,5:.35,6:.3,7:.5,8:.45,9:.35,10:.6,11:.4,12:.7,13:3.0,14:1.7,15:1.0,16:1.3,17:.5,18:.5,19:3.6,20:1.4,21:1.1,22:1.2,23:2.4,24:1.0,
25:.7,26:2.2,27:1.0,28:.5,29:.4,30:.6,31:.35,32:.6,33:1.3,34:1.4,35:.9,36:2.0,37:.6,38:2.0,39:.4,40:.7,41:.8,42:.7,43:6.0,44:.7,45:.8,46:.9,47:1.6,48:1.3,49:1.2,50:.45,51:1.0,52:1.0,
53:1.3,54:1.4,55:.6,56:.35,57:1.2,58:1.8,59:1.4,60:3.2,61:1.6,62:2.0,63:1.4,64:1.5,65:2.4,66:2.6,67:.9,68:1.2,69:1.2,70:7.0,71:2.6,72:.5,73:.35,74:1.6,75:1.8,76:2.4,
77:1.0,78:.9,79:1.4,80:2.2,81:1.8,82:.9,83:1.3,84:1.8,85:.7,86:.5,87:3.6,88:2.8,89:.7,90:.8,91:2.6,92:1.4,93:2.2,94:1.8,95:.7,96:.9,97:.35,98:.6,99:3.0,100:.7,101:1.3,102:1.4,103:1.2,104:1.0,105:.8,
106:1.0,107:1.4,108:.5,109:3.0,110:.15,111:.1,112:.5,113:.5,114:.7,115:.6,116:1.3,117:1.5,118:5.0,119:2.2,120:.8,121:1.1,122:1.4,123:1.4,124:1.4,125:1.5,126:3.0,127:1.6,128:1.6,129:5.2}
AFTER={k:(v*.7 if v<=2.8 else v*.88 if k not in(87,129) else v) for k,v in AFTER.items()}
lines=json.load(open(S+'lines.json'));song=json.load(open(S+'song.json'))
raw={s:dec(f'{S}raw/{s}.mp3',1) for s in {l['src'] for l in lines}};raw['song']=dec(S+'raw/song.wav',1)
def rev(y,rv,wet):
    d=np.concatenate([y,np.zeros(len(rv[0]),np.float32)]);return np.stack([d+fftconvolve(d,c)[:len(d)]*wet for c in rv]).astype(np.float32)
def make(l):
    i=l['id'];key='n' if re.fullmatch(r'n\d+',l['src']) else l['src'];pit,tempo,bass,rv,wet,CAP=V[key];rv,wet=WET.get(i,(rv,wet))
    if i==75:
        y=flt(raw['song'].copy(),'high',150);y*=db(-19+LV[i])/rms(y);l['w']=[list(w) for w in song['words']];l['dur']=len(y)/SR;l['st']=rev(y,rv,wet);return l
    a,b=l['a'],l['b'];x=raw[l['src']][int(a*SR):int(b*SR)].copy()
    k=240;e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')[::k]);quiet=e<max(.0045,e.max()*.012);sil=[];j0=0
    while j0<len(quiet):
        if quiet[j0]:
            j=j0
            while j<len(quiet) and quiet[j]: j+=1
            if j*k<len(x) and j0>0 and (j-j0)*k/SR>.12: sil.append((j0*k/SR,j*k/SR))
            j0=j
        else: j0+=1
    ops=[((s+e2)/2,min(0,CAP-(e2-s))) for s,e2 in sil];out=[];p=0;F=int(.008*SR)
    for m,d in ops:
        seg=x[int(p*SR):int((m+d/2)*SR)].copy();p=m-d/2
        if len(seg)>2*F and d<0: seg[-F:]*=np.linspace(1,0,F)
        out.append(seg)
    out.append(x[int(p*SR):]);x=np.concatenate(out);x[:F]*=np.linspace(0,1,F);x[-F:]*=np.linspace(1,0,F)
    mp=lambda t:max(0,(t-a+sum(d for m,d in ops if m<t-a)))/tempo
    l['w']=[[w[0],mp(w[1]+.01),mp(w[2]-.01)] for w in l['words']]
    rb=lambda q:f'rubberband=tempo={tempo}:pitch={q}:formant=shifted:pitchq=quality'
    y=ff(x,f'{rb(pit)},highpass=f=65,bass=g={bass}:f=130,deesser,acompressor=threshold=-22dB:ratio=3:attack=8:release=160')
    if key in LAYER:
        q,g=LAYER[key];z=ff(x,rb(pit*q));n=min(len(y),len(z));y=y[:n]+z[:n]*db(g)
    if i>=125 and key=='n': z=ff(x,rb(pit*.5));n=min(len(y),len(z));y=y[:n]+z[:n]*db(-15 if i<130 else -8)     # the thing behind Veer's voice
    if i in BOXY: lo,hi=BOXY[i];y=flt(flt(y,'high',lo,3),'low',hi,3)
    if key=='girdhari': y=y/np.abs(y).max();y=flt(flt(np.tanh(y*2.6),'high',330,3),'low',3300,3)                  # lift speaker
    if key=='compounder': y=flt(y,'low',2600,1)                                                                      # surgical mask
    y*=db(-19+LV.get(i,0))/rms(y);l['dur']=len(y)/SR;l['st']=rev(y,rv,wet);return l
crowd=[l for l in lines if l.get('crowd')];solo=[l for l in lines if not l.get('crowd')]
with ThreadPoolExecutor(4) as ex: list(ex.map(make,solo))
def chorus(i):
    """many people from three takes: every word on a shared beat, several pitches"""
    L=[l for l in crowd if l['id']==i];W=L[0]['text'].split();G=1.0 if i==13 else 2.2;C=[[0,len(W)-1]] if i!=13 else [[k,k] for k in range(len(W))]
    buf=np.zeros((2,int((len(C)*G+1.2)*SR)),np.float32)
    for l in L:
        for c,(p,q) in enumerate(C):
            a,b=l['words'][p][1]-.03,l['words'][q][2]+(.02 if i==13 else .1);x=raw[l['src']][int(a*SR):int(b*SR)]
            for pit in(.80,.88,.95,1,1.07,1.15):
                y=ff(x,f'rubberband=pitch={pit}:tempo={rng.uniform(.94,1.05)}:formant=shifted');lead=pit==1;y=y/max(rms(y),1e-4)*(.10 if lead else .026);t=int((c*G+(0 if lead else rng.uniform(.01,.06)))*SR);pan=rng.uniform(.25,1,2);n=min(len(y),buf.shape[1]-t);buf[:,t:t+n]+=y[:n]*pan[:,None]
    wet=np.stack([buf[c]+fftconvolve(buf[c],HALL[c])[:buf.shape[1]]*.22 for c in(0,1)]);wet*=db(-13)/rms(wet)
    l=dict(L[0]);l['w']=[[w,k*1.0,k*1.0+.7] for k,w in enumerate(W)] if i==13 else [[w,k*.5,k*.5+.45] for k,w in enumerate(W)]
    l['dur']=5.0 if i==13 else 1.9;l['st']=wet.astype(np.float32);return l
lines=sorted(solo+[chorus(13),chorus(119)],key=lambda l:l['id']);L={l['id']:l for l in lines}
t=4.0;scene=1
for l in lines:
    if l['scene']!=scene: t+=2.3;scene=l['scene']
    l['t']=t;t+=l['dur']+AFTER.get(l['id'],.4)
END=t+8.0;N=int(END*SR);voice,music,sfx=(np.zeros((2,N),np.float32) for _ in range(3))
def put(bus,x,t0,g=0,pan=0):
    x=np.atleast_2d(x);x=np.repeat(x,2,0) if len(x)==1 else x;o=max(0,int(-t0*SR));i=max(0,int(t0*SR));n=min(x.shape[1]-o,N-i)
    if n>0: bus[:,i:i+n]+=x[:,o:o+n]*db(g)*np.array([[1-max(0,pan)],[1+min(0,pan)]],np.float32)
for l in lines: put(voice,l['st'],l['t'])
def at(i,word=None,end=False,nth=0):
    l=L[i]
    if word is None: return l['t']+(l['dur'] if end else 0)
    m=[w for w in l['w'] if K(w[0])==K(word)];assert m,(i,word,[w[0] for w in l['w']]);return l['t']+m[nth][2 if end else 1]
S0=lambda s:min(l['t'] for l in lines if l['scene']==s)-2.2
S1=lambda s:max(l['t']+l['dur']+AFTER.get(l['id'],0) for l in lines if l['scene']==s)+.4
silence=[]
# ---------- sources
SRC={k:dec(f'{S}raw/{k}.mp3',2) for k in 'm_dread m_chase s_party s_cheer s_burn s_lift s_door s_car s_paper s_rip s_stairs s_teeth s_tooth s_scream s_glass s_morgue s_drawer s_saw s_gears s_chase s_bang s_scare s_speaker s_giggle'.split()}
SRC['m_box']=np.repeat(dec(S+'raw/m_box.wav',1)[None],2,0)
def stretch(x,r,win=.32,semi=0):
    """very slow smear of a sound (random phase), good for beds of dread"""
    n=int(win*SR)//2*2;w=np.sin(np.pi*np.arange(n)/n)**2;H=n//2;T=int(x.shape[1]*r/H)-3;out=np.zeros((2,(T+2)*H),np.float32);R=np.random.default_rng(5)
    for k in range(T):
        p=int(k*H/r)
        if p+n>x.shape[1]: break
        for c in(0,1):
            X=np.abs(np.fft.rfft(x[c,p:p+n]*w));out[c,k*H:k*H+n]+=np.fft.irfft(X*np.exp(1j*R.uniform(0,TAU,len(X))),n)*w
    return out
with ThreadPoolExecutor(4) as ex:
    f=[ex.submit(stretch,SRC['m_dread'][:,int(8*SR):int(50*SR)],4),ex.submit(stretch,SRC['m_chase'][:,int(4*SR):int(16*SR)],7),ex.submit(stretch,np.repeat(raw['song'][None],2,0),6),ex.submit(stretch,SRC['s_scream'][:,int(.6*SR):int(3.6*SR)],14)]
    A,B,C,D=[q.result() for q in f]
SRC['m_deep']=flt(A,'low',900);SRC['m_ice']=flt(B,'high',700);SRC['m_ghost']=flt(flt(C,'high',250),'low',2600);SRC['m_scr']=flt(flt(D,'high',400),'low',5000)
x=tt(60);SRC['m_sub']=np.stack([sum(a*np.sin(TAU*f*x+p)*(1+.4*np.sin(TAU*r*x+q)) for f,a,r,p,q in((34.65,1,.07,0,c),(34.95,.8,.05,1,c),(51.9,.45,.11,2,c+1),(69.3,.3,.09,3,c+2))) for c in(0,1.3)]).astype(np.float32)
def pad(notes,d):
    x=tt(d);o=np.zeros((2,len(x)),np.float32)
    for m in notes:
        f=440*2**((m-69)/12)
        for c in(0,1):
            for det in(-.12,.07,.15):
                g=f*2**(det*(1 if c else -1)/12);o[c]+=(np.sin(TAU*g*x+rng.uniform(0,6))+.35*np.sin(TAU*2*g*x+rng.uniform(0,6))+.12*np.sin(TAU*3*g*x))*(1+.25*np.sin(TAU*rng.uniform(.08,.2)*x))
    return o
def seq(ch,each,X=2.0):
    n=int((len(ch)*each+X)*SR);o=np.zeros((2,n),np.float32)
    for k,c in enumerate(ch):
        p=pad(c,each+X);r=int(X*SR);p[:,:r]*=np.linspace(0,1,r)**.7;p[:,-r:]*=np.linspace(1,0,r)**.7;i=int(k*each*SR);o[:,i:i+p.shape[1]]+=p
    return o
SRC['m_sad']=flt(seq([(49,56,64),(45,57,64),(52,56,59),(47,54,59),(49,56,61),(45,52,57),(47,54,63),(49,56,64)],5.5),'low',1800)
def party(bars=16,bpm=124):
    b=60/bpm;n=int(bars*4*b*SR);o=np.zeros(n+SR,np.float32)
    def add(t,s,g): i=int(t*SR);m=min(len(s),len(o)-i);o[i:i+m]+=s[:m]*g
    u=tt(.3);kick=np.sin(np.cumsum(120*np.exp(-u*28)+48)/SR*TAU)*np.exp(-u*11);h=tt(.06);hat=flt(rng.standard_normal(len(h)),'high',7000)*np.exp(-h*70);q=tt(.18);clap=flt(rng.standard_normal(len(q)),'high',1100)*np.exp(-q*26)
    roots=[45,41,48,43];lead=[69,72,76,72,74,72,69,67,65,69,72,69,67,69,71,72]
    for k in range(bars*4):
        add(k*b,kick,.95);add((k+.5)*b,hat,.30);add((k+.25)*b,hat,.12);add((k+.75)*b,hat,.12)
        if k%2: add(k*b,clap,.4)
        r=roots[(k//4)%4];z=tt(b*.45);f=440*2**((r-69)/12);bs=np.tanh(3*np.sin(TAU*f*z))*np.exp(-z*3)
        add((k+.5)*b,bs,.34)
        for j in(0,.5):
            z=tt(b*.5);f=440*2**((lead[int(k*2+j*2)%16]-69)/12);add((k+j)*b,(np.sin(TAU*f*z)+.5*np.sign(np.sin(TAU*f*z))*.4)*np.exp(-z*9),.20)
    o=o[:n];return np.stack([o,np.roll(o,240)])
P=party();SRC['m_party']=flt(P,'low',3200);SRC['m_party_far']=flt(P,'low',420)
def static(d):
    n=flt(flt(rng.standard_normal((2,int(d*SR))),'high',500),'low',5200);e=np.interp(tt(d),np.arange(0,d+1,.21),rng.uniform(.35,1,len(np.arange(0,d+1,.21))));w=.25*np.sin(TAU*np.cumsum(900+500*np.sin(TAU*.31*tt(d)))/SR);cr=(rng.random(int(d*SR))>.9997)*rng.uniform(-3,3,int(d*SR));return ((n*1.4+w+cr)*e).astype(np.float32)
SRC['s_static']=static(20)
w=rng.standard_normal((2,30*SR));u=np.interp(tt(30),np.arange(0,31,1.7),rng.uniform(.25,1,19));SRC['s_wind']=(flt(flt(w,'low',620),'high',120)*u).astype(np.float32)
for k in SRC: SRC[k]=SRC[k]*db(-20)/rms(SRC[k])
def bed(bus,k,t0,t1,g,fi=2,fo=2,off=0):
    x=SRC[k][:,int(off*SR):];n=int((t1-t0)*SR);X=min(int(1.5*SR),x.shape[1]//3)
    if n<=0: print('empty bed',k,t0,t1);return
    y=np.zeros((2,n+x.shape[1]),np.float32);p=0
    while p<n:
        q=x.copy();q[:,-X:]*=np.sqrt(np.linspace(1,0,X))
        if p: q[:,:X]*=np.sqrt(np.linspace(0,1,X))
        y[:,p:p+q.shape[1]]+=q;p+=q.shape[1]-X
    y=y[:,:n];a,b=min(n//2,int(fi*SR)),min(n//2,int(fo*SR))
    if a: y[:,:a]*=np.linspace(0,1,a)**1.5
    if b: y[:,-b:]*=np.linspace(1,0,b)**1.5
    put(bus,y,t0,g)
def one(k,t0,g,pan=0,d=None,fo=.5,off=0,bus=None,r=None):
    x=SRC[k][:,int(off*SR):].copy()
    if d: x=x[:,:int(d*SR)]
    f=min(int(fo*SR),x.shape[1]);x[:,-f:]*=np.linspace(1,0,f)
    if r: x=np.stack([np.concatenate([x[c],np.zeros(len(r[c]),np.float32)])+fftconvolve(x[c],r[c])*np.float32(.9) if 0 else fftconvolve(x[c],r[c])*.9+np.concatenate([x[c],np.zeros(len(r[c])-1,np.float32)])*.35 for c in(0,1)]).astype(np.float32)
    put(sfx if bus is None else bus,x,t0,g,pan)
def boom(t0,g=-9,f0=90): x=tt(2.8);put(sfx,np.sin(np.cumsum(f0*np.exp(-x*3)+32)/SR*TAU)*np.exp(-x*1.8),t0,g)
_x=tt(9);BELL=sum(a*np.sin(TAU*98*r*_x+p)*np.exp(-_x*k) for r,a,k,p in((.5,.7,.35,0),(1,1,.45,1),(1.19,.6,.6,2),(1.5,.45,.8,0),(2,.6,.9,1),(2.74,.4,1.5,2),(3.76,.25,2.4,0),(5.2,.15,4,1)));BELL[:200]*=np.linspace(0,1,200);BELL=rev(BELL.astype(np.float32),HALL,.6)
def bell(t0,g=-14): put(sfx,BELL,t0,g)
def heart(t0,n,g=-13,s=.85):
    for i in range(n):
        for o,q in((0,1),(.22,.66)): x=tt(.3);put(sfx,np.sin(TAU*54*x)*np.exp(-x*15)*q*np.minimum(1,x/.004),t0+i*s+o,g)
def tock(t0,g=-26,k=0): x=tt(.12);f=(1900,1450)[k%2];put(sfx,(flt(rng.standard_normal(len(x)),'high',900)*np.exp(-x*130)*.6+np.sin(TAU*f*x)*np.exp(-x*95)+.8*np.sin(TAU*160*x)*np.exp(-x*45)),t0,g,(-.25,.25)[k%2])
def clock(t0,t1,g=-30,s=1.0,s1=None):
    k=0
    while t0<t1:
        tock(t0,g,k);k+=1;t0+=s if s1 is None else s
        if s1: s=max(s1,s*.985)
def drip(t0,g=-20):
    x=tt(.16);f=900+900*x/.16;put(sfx,rev((np.sin(TAU*np.cumsum(f)/SR)*np.exp(-x*32)).astype(np.float32),METAL,.8),t0,g,rng.uniform(-.5,.5))
def whoosh(t0,d=1.6,g=-14,up=True):
    x=tt(d);n=rng.standard_normal(len(x));e=(x/d)**3 if up else (1-x/d)**2;y=(flt(n,'low',500)*(1-e)+flt(n,'high',900)*e*.7)*e;put(sfx,y,t0,g)
def riser(t0,t1,g=-14):
    d=t1-t0;x=tt(d);y=sum(np.sin(TAU*np.cumsum(f*2**(1.6*(x/d)**2))/SR+p) for f,p in((110,0),(116.5,1),(123,2),(174,3),(185,.5)))*(x/d)**2.5/2;put(music,y,t0,g)
def clunk(t0,g=-10): x=tt(.35);put(sfx,flt(rng.standard_normal(len(x)),'low',1800)*np.exp(-x*24),t0,g)
def scare(t0,g=-4): one('s_scare',t0,g);boom(t0,g-2,110)
# ---------- 1 studio
bed(music,'m_sub',0,S1(1),-19,3,1.5);bed(sfx,'s_static',.4,3.4,-26,.6,1.2);bed(music,'m_deep',1.2,at(1,end=True)+.4,-15,3,.4,0)
heart(at(1),7,-16,.9);tl=at(1,end=True)+.9;scare(tl,-5);bell(tl,-12);bed(music,'m_dread',tl,at(3,end=True)+2.2,-13,.2,2.5,18);boom(at(3,'छह',nth=1)-.05,-11);clock(at(2),at(3,end=True)+1.5,-36)
# ---------- 2 rooftop
cut=at(13)+4.72                                                             # "एक!" and the world stops
bed(music,'m_party',S0(2)-.6,cut,-16,1.5,.01);bed(sfx,'s_party',S0(2)-.8,cut,-13.5,1.5,.01);whoosh(cut-1.6,1.6,-9);one('s_cheer',cut-.25,-7,d=.25,fo=.01)
boom(cut-.02,-3,70);silence.append((cut+.35,at(14)-.1))
bed(music,'m_sub',at(14)-.6,S1(2),-15,1.5,1);bed(music,'m_ice',at(14),at(18),-21,2,2);bed(music,'m_deep',at(15)-.5,at(19),-13,3,2,40);bed(sfx,'s_wind',at(15),S1(2),-27,3,1.5)
heart(at(16,'आँखें')-.2,9,-14,.85);one('s_scare',at(16,'जाग')-.05,-13);boom(at(17,'चिपक')-.05,-11)
st=at(19,end=True)+.7;clunk(st-.35,-14);bell(st,-9);boom(st,-6);clock(st+1,at(23,end=True),-24)
bed(sfx,'s_burn',at(20)-.4,at(24)+.5,-14,2.5,1.5);bed(music,'m_dread',at(20)-.6,at(24)+1.5,-11,2,1.5,24);boom(at(21)-.1,-11);boom(at(22,'पानी')-.1,-9)
one('s_cheer',at(23,'राख')-.3,-60);whoosh(at(23,'राख')-.1,2.0,-11,False);bed(sfx,'s_paper',at(23,'राख'),at(23,end=True)+2,-16,.1,1.4);scare(at(24)-.5,-9)
bed(music,'m_chase',at(24)-.4,S1(2)-.3,-14,.2,.6,6);one('s_stairs',at(24)+.3,-12,d=3)
# ---------- 3 lift
one('s_door',S0(3)-1.6,-8);bed(sfx,'s_lift',S0(3)+.4,S1(3)-.6,-13,1,.2);bed(music,'m_sub',S0(3),S1(3),-16,1,1);bed(music,'m_deep',at(25)+1,at(28),-14,3,1,90)
riser(at(26,end=True)-.6,at(27)-.05,-20);one('s_scare',at(27)-.12,-10);boom(at(25,'बत्तीस')-.05,-10);heart(at(27),9,-17,.95);bed(sfx,'s_static',at(28)-.35,at(30,end=True)+.2,-31,.05,.1);bed(sfx,'s_static',at(33)-.3,at(33,end=True)+.2,-30,.05,.1)
bed(music,'m_ice',at(28),at(34),-24,3,2,8);boom(at(33,'कभी')-.1,-9);silence.append((at(33,end=True)+.25,at(34)-.15));e=at(34,'झटके');clunk(e,-6);boom(e,-6);one('s_door',e+1.1,-14,off=2.4)
# ---------- 4 car + frozen road
one('s_car',S0(4)+.4,-8,d=9.5,fo=2);bed(music,'m_chase',at(35)-1.2,at(35,'जमा'),-15,1,2,2);bed(music,'m_deep',at(35,'जमा')-.6,at(39),-12,2,2,10);bed(sfx,'s_wind',at(35,'जमा'),S1(4),-20,2,2)
for k in range(3): boom(at(36,'तीन',nth=0)+k*1.0,-15+k*2)
one('s_scare',at(36,'gate',nth=1)-.05,-15);bed(sfx,'s_paper',at(36,end=True)+.3,at(41,'कार्तिक')-.2,-13,2,1);bed(music,'m_ice',at(37)-1,at(43),-20,3,1,20);boom(at(38,'मिट')-.05,-12)
hit=at(38,end=True)+.75;scare(hit,-8);bed(music,'m_dread',hit+.3,at(43)+.4,-13,1,.5,2);bed(sfx,'s_paper',at(41),at(43,end=True),-21,1,.4,4);heart(at(41),14,-15,.8);clock(at(41),at(41,end=True),-26)
boom(at(41,'था')-.05,-8);rp=at(43,end=True)+.12;one('s_rip',rp-.15,6,off=2.1,d=1.25,fo=.1);cr=rp+1.05;boom(cr,-5,70);clunk(cr+1.5,-14);silence.append((cr+.45,at(44)-.1))
bed(music,'m_sad',at(46)-.4,at(49)-.3,-17,2,2);bed(music,'m_sub',at(47,end=True),S1(4),-15,2,1);bed(music,'m_deep',at(49),S1(4),-14,2,1,120);boom(at(49,'जवाब')-.1,-12);clock(at(50)-.5,S1(4),-31)
# ---------- 5 stairs
bed(sfx,'s_stairs',S0(5)+.3,at(54,'पुकारा'),-14,1.5,.4);bed(sfx,'s_stairs',at(57)+1,at(59,end=True)+1,-18,1,1.5);bed(music,'m_sub',S0(5),S1(5),-16,1,1);bed(music,'m_deep',S0(5),at(54),-14,2,1,60);clock(S0(5)+1,at(54),-32)
for w in('एक','दो','दस'): boom(at(53,w)-.05,-17)
boom(at(53,'तेरह')-.05,-9);one('s_scare',at(53,'तेरह')-.05,-18);bed(music,'m_ghost',at(54)+1,at(59),-23,3,2,6);heart(at(54),7,-17,.9);bed(music,'m_sad',at(57,end=True),S1(5),-14,1.5,1.5);bed(sfx,'s_wind',at(54),S1(5),-26,2,2)
# ---------- 6 red corridor
bed(music,'m_sub',S0(6),S1(6),-15,1,1.5);bed(music,'m_deep',S0(6),at(61),-15,2,1,30)
for k in range(3): clunk(at(60,end=True)+.5+k*.8,-13);tock(at(60,end=True)+.5+k*.8,-13,k)
one('s_teeth',at(60,end=True)+.45,-9,.3);bed(music,'m_dread',at(61)-.4,at(63,end=True)+1.4,-13,1.5,1,30);one('s_teeth',at(61,'माला')-.1,-13,-.3);boom(at(61)+.2,-10);boom(at(61,'आँखें')-.1,-13)
heart(at(62)-.2,16,-13,.78);drip(at(62,'टप'),-6);silence.append((at(62,'टप',True)+.35,at(63)-.3));one('s_scare',at(63)-.25,-9);one('s_teeth',at(63,end=True)+.05,-12)
bed(music,'m_ice',at(64),at(65),-19,1,.6,30);one('s_tooth',at(64,'खींच')-.05,2);boom(at(64,'खींच'),-9);one('s_tooth',at(65,end=True)+1.0,-2);one('s_teeth',at(65,end=True)+1.2,-9);one('s_teeth',at(66,end=True)+.4,-18,.5);boom(at(66,'झूठ')-.1,-11)
bed(music,'m_box',at(66,end=True)+.5,at(67)+4,-22,.4,2);one('s_giggle',at(66,end=True)+1.0,-15,.6,r=VOID);bed(music,'m_ghost',at(67),S1(6),-18,2,1.5,20);boom(at(68,'सफ़ेद')-.05,-9)
# ---------- 7 mirrors
bed(music,'m_sub',S0(7),S1(7),-16,1,1);bed(music,'m_ice',S0(7),at(70),-19,2,2,14);bed(music,'m_deep',at(69),at(70,end=True)+1,-15,2,1,100);boom(at(69,'पल')-.05,-13)
sc=at(70,end=True)+2.3;riser(at(70,end=True)-1.4,sc,-13);bed(music,'m_scr',at(70)+2,sc,-26,3,.05);one('s_scream',sc,0,fo=.6);one('s_scream',sc+.03,-8,fo=.6,r=VOID);gl=sc+2.1;one('s_glass',gl,-1);boom(gl,-3,120);one('s_scare',gl,-6)
bed(music,'m_deep',at(71)+1,at(75)-.5,-14,2,1,140);fl=at(71,end=True)+.55;scare(fl,-3);heart(at(71,'अँधेरे'),7,-14,.8);bed(sfx,'s_scare',fl,fl+.01,-60,0,0) if 0 else None
one('m_box',at(75),-17,bus=music,r=HALL);bed(music,'m_sad',at(75)+1,S1(7),-19,3,2);one('m_box',at(76)+1.0,-24,bus=music,r=VOID);boom(at(76,'कभी')-.1,-10)
far=lambda t0,g:put(sfx,flt(L[75]['st'],'low',1500),t0,g)
far(at(76)+.5,-17)
# ---------- 8 morgue
bed(sfx,'s_morgue',S0(8),S1(8),-13,1.5,1);bed(music,'m_sub',S0(8),S1(8),-17,1,1);far(S0(8)-1,-27);bed(music,'m_deep',at(78),at(81),-14,3,2,20)
for k in range(9): drip(S0(8)+1.2+k*4.7+rng.uniform(-.6,.6),-24)
for w in('ज़ारा','पीहू','मायरा','वीर'): clunk(at(79,w)-.08,-17)
boom(at(79,'कार्तिक')-.08,-9);one('s_scare',at(79,'कार्तिक')-.05,-16);one('s_drawer',at(80,'खोली')-2.2,-11,d=3.0,fo=.4);bed(music,'m_ice',at(80),at(81),-20,3,.3,40);boom(at(80,'मैं',nth=0)-.1,-8);one('s_scare',at(80,'मैं',nth=0)-.12,-13);heart(at(80,'चेहरा'),6,-15,.8)
pl=at(82)-.8;clunk(pl,-22);bed(sfx,'s_static',pl,at(82,end=True)+.5,-34,.1,.1);bed(music,'m_party_far',pl,at(82,end=True)+.6,-18,.2,.1);bed(sfx,'s_static',at(84)-.4,at(84,end=True)+.5,-32,.1,.1);bed(music,'m_party_far',at(84)-.3,at(84,end=True)+.5,-21,.2,.1)
bed(music,'m_sad',at(83)-.5,at(84)-.4,-17,1,.5,11);boom(at(83,'कभी')-.1,-12);boom(at(84,end=True)+.5,-8);riser(at(85)-.4,at(86)-.05,-16);heart(at(85),6,-13,.62);one('s_drawer',at(87,'बाहर')-.2,-10,off=2.8)
op=at(87,end=True)+.7;one('s_drawer',op,-5,d=2.6,fo=.3);bed(music,'m_dread',op,at(91,end=True)+.4,-12,.5,.3,22);bed(sfx,'s_saw',at(88)-.4,at(89)-.1,-10,.6,.1,1);scare(at(87,end=True)+2.6,-9)
boom(at(91,'मौत')-.1,-9);sd=at(91,end=True)+.8;clunk(sd,2);one('s_saw',sd,-6,d=.8,off=2.4,fo=.6);bed(music,'m_sad',at(92)-.6,at(93)+1,-15,1.5,2,22);one('s_drawer',at(93,'बंद')-1.0,-7,off=2.6)
# ---------- 9 clock tower
bed(sfx,'s_gears',S0(9)-.5,S1(9),-14,1.5,1);bed(music,'m_sub',S0(9),S1(9),-14,1,1);bed(music,'m_deep',S0(9),at(96),-13,2,2,50);clock(S0(9)+.5,at(105),-23);boom(at(94,'घड़ीमुँहा')-.1,-6);bell(at(94,'घड़ीमुँहा')-.1,-13)
for i in(95,97,99,105):
    for q,w in enumerate(L[i]['w']): tock(L[i]['t']+w[1],-19,q)
boom(at(95,'अकेला')-.1,-10);bed(music,'m_sad',at(96)-.3,at(97)-.2,-13,1.5,1);boom(at(97,'पूरे')-.1,-8);bed(music,'m_ice',at(97),at(100),-21,2,2,50);one('s_giggle',at(99,end=True)+.7,-11,.5,r=VOID)
bed(music,'m_sad',at(100)-.6,at(102)-.2,-12,1.5,1,11);one('m_box',at(102)-.2,-17,bus=music,r=VOID);bed(music,'m_dread',at(102),at(103)-.2,-14,2,1,6);boom(at(102,'छब्बीस')-.1,-8);bed(music,'m_sad',at(103)-.6,at(104),-12,1,1,33);bed(music,'m_ghost',at(104)-.3,at(105)-.2,-17,1,.3,30)
scare(at(105)-.25,-5);bed(music,'m_dread',at(105),at(105,'भागो'),-10,.5,.1,30);boom(at(105,'भागो')-.05,-4);bed(music,'m_chase',at(105,'भागो'),at(107)-1.2,-12,.1,.5,4)
# ---------- 10 lift again
bed(sfx,'s_chase',S0(10)-.6,at(107)-.7,-12.5,.6,.6);bed(sfx,'s_burn',S0(10),at(107)-.8,-17,1,.5);bed(sfx,'s_paper',at(106)+1,at(107)-.8,-16,1,.5);one('s_teeth',at(106,'दाँत'),-7,-.4);far(S0(10)+.5,-22);clock(S0(10),at(107)-1,-22,.5)
bed(sfx,'s_lift',at(107)-1.2,at(118,end=True)+.5,-20,1,.3);bed(sfx,'s_static',at(107)-.3,at(107,end=True)+.1,-30,.05,.05);riser(at(107,end=True),at(108)-.02,-17);boom(at(108)-.05,-9)
pz=at(109,'खींचा');bed(music,'m_chase',at(109)-.4,at(109,end=True)+.4,-15.5,.4,.5,14);one('s_speaker',pz,-4);boom(pz,-6);one('s_rip',at(109,'टूटे')-.4,-10,off=2.6,d=1);one('s_chase',at(109,'घसीटता'),-14,d=3)
lb=at(109,end=True)+1.1;clunk(lb,-9);bell(lb,-20);one('s_door',lb+.5,-9,off=0);bed(music,'m_chase',at(110)-.8,at(113)-.1,-11,.5,.2,20);one('s_stairs',at(110)-1.2,-10,d=6)
clock(at(113),at(117),-19,.5,.32);heart(at(113),int((at(117)-at(113))/.55),-14,.55);bed(music,'m_dread',at(113),at(116)-.2,-13,1,.6,10);riser(at(114,end=True),at(117)-.1,-18);bed(music,'m_sad',at(116)-.2,at(117),-15,.8,.6)
boom(at(117,'याद')-.1,-8);dc=at(117,end=True)+.45;one('s_door',dc,-5,off=2.2);bed(sfx,'s_bang',dc+.9,at(118,end=True)+1.6,-9,.1,.8);bed(music,'m_deep',dc,at(118,end=True)+1.5,-13,.5,.4,80)
bb=at(118,end=True)+1.5;bell(bb,-7);boom(bb,-3);whoosh(bb+.4,2.6,-8)
# ---------- 11 rooftop again
back=at(119)-.12;one('s_cheer',back,-9,d=6,fo=4);bed(sfx,'s_party',back,at(121,end=True)+1,-15,.05,3);bed(music,'m_party',back,at(120,'ख़ाली'),-17,.05,2.5);boom(back,-7);bed(music,'m_party_far',at(120,'ख़ाली')-1,at(122),-20,1.5,2)
bed(music,'m_deep',at(120,'ख़ाली'),S1(11),-15,3,1,60);boom(at(121,'कौन')-.1,-11);bed(music,'m_sad',at(122)-.3,at(122,'पीहू',True),-15,1,.3);boom(at(122,'t-shirt')-.1,-8);bed(music,'m_ice',at(122,'पीहू'),S1(11),-19,1,.6,44)
# ---------- 12 studio
bed(music,'m_sub',S0(12),at(129,end=True)+.4,-15,1,.2);bed(sfx,'s_static',S0(12),at(125),-38,1,1);bed(music,'m_deep',at(123),at(126),-14,2,1,10);clock(S0(12)+.5,at(129),-33);boom(at(124,'असली')-.1,-9)
one('s_scare',at(125)-.3,-13);heart(at(125),10,-15,.85);bed(music,'m_dread',at(125),at(126,'सुनो')-.2,-15,2,.5,40);boom(at(125,'शीशे')-.1,-8)
rs=at(126,end=True)+.5;bed(sfx,'s_static',rs,at(127,end=True)+.45,-17,.1,.02);far(rs+.4,-17);bed(sfx,'s_bang',at(127)+.4,at(127,end=True)+.3,-26,.2,.05);kn=at(127,end=True)+.45;clunk(kn,-11);bed(music,'m_deep',kn+.6,at(129),-15,2,1,110);boom(at(128,'शीशा')-.1,-9)
heart(at(129)-.2,8,-13,.62);dk=at(129,end=True)+.35;boom(dk,-5,70);clunk(dk,-8);silence.append((dk+.5,dk+2.6));bell(dk+2.8,-9);boom(dk+2.8,-6);bed(music,'m_ice',dk+2.9,at(130,end=True)+.2,-23,1,.05)
fin=at(130,end=True)+.12;scare(fin,-1);one('s_scream',fin,-8,d=1.4,fo=.5);bed(music,'m_box',fin+2.0,END,-20,.5,2);bed(music,'m_sub',fin+1,END,-16,1.5,2.5);one('s_giggle',fin+3.6,-19,.4,r=VOID)
marks=dict(title=tl,freeze=cut,clock_starts=st,rip=rp,kartik_gone=cr,tooth=at(64,'खींच'),rosy_scream=sc,mirrors_break=gl,fake_flash=fl,drawer_opens=op,saw_drops=sd,button_pulled=pz,button_1_lit=lb,doors_shut=dc,thirteen=bb,back_to_life=back,radio_voice=rs,knob=kn,black=dk,phone_lights=dk+2.8,final_scare=fin)
# ---------- ducking under voices, scripted silences, sum
v=np.abs(voice).max(0);k=480;env=v[:N//k*k].reshape(-1,k).max(1);act=(env>.02).astype(float);up=np.exp(-1/12);dn=np.exp(-1/45);g=np.zeros_like(act);c=0
for i,a in enumerate(act): c=a+(c-a)*(up if a>c else dn);g[i]=c
g=np.interp(np.arange(N),np.arange(len(g))*k,g).astype(np.float32);music*=db(-8*g);sfx*=db(-5*g)
for a,b in silence:
    i,j=int(a*SR),int(b*SR);r=min(int(.12*SR),(j-i)//3);w=np.full(j-i,.0,np.float32);w[:r]=np.linspace(1,0,r);w[-r:]=np.linspace(0,1,r)
    for bus in(music,sfx): bus[:,i:j]*=w
bg=music+sfx;A=np.abs(bg);bg=np.where(A>.5,np.sign(bg)*(.5+.42*np.tanh((A-.5)/.42)),bg).astype(np.float32);mix=voice+bg   # soft ceiling on the hits
def save(n,x):
    p=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',S+'out/'+n],input=x.T.astype(np.float32).tobytes());assert p.returncode==0
import os;os.makedirs(S+'out',exist_ok=True)
pk=np.abs(mix).max();print('peak before limiting',round(float(pk),2));h=1.0
with ThreadPoolExecutor(3) as ex: list(ex.map(lambda q:save(*q),[('voice.wav',voice*h),('bg.wav',bg*h),('mix.wav',mix*h)]))
json.dump(dict(duration=round(END,3),scale=float(h),marks={a:round(float(b),3) for a,b in marks.items()},silence=[[round(float(a),2),round(float(b),2)] for a,b in silence],lines=[dict(id=l['id'],scene=l['scene'],who=l['who'],start=round(l['t'],3),end=round(l['t']+l['dur'],3),text=l['text'],words=[[w,round(l['t']+a,3),round(l['t']+b,3)] for w,a,b in l['w']]) for l in lines]),open(S+'out/timeline.json','w'),ensure_ascii=False,indent=1)
print('end',round(END,1),'=',f'{int(END//60)}:{int(END%60):02d}','scenes',{s:round(S0(s),1) for s in range(1,13)})
def spc(b): return flt(flt(b[:,:].mean(0),'high',300),'low',4000)
sv,sb=spc(voice),spc(bg);low=[]
for l in lines:
    i,j=int(l['t']*SR),int((l['t']+l['dur'])*SR);m=lambda b:20*np.log10(np.sqrt((b[i:j]**2).mean())+1e-9);r=m(sv)-m(sb)
    if r<9: low.append((l['id'],l['who'],round(float(r),1),l['text'][:24]))
print('voice less than 9 dB above background:',low)
