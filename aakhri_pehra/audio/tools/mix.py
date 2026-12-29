"""आख़िरी पहरा: voices + music + SFX -> timed mix. Usage: mix.py ROOT (raw/ and lines.json inside, writes out/)"""
import json,re,subprocess,sys,unicodedata,numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import fftconvolve,butter,sosfilt
S=sys.argv[1].rstrip('/')+'/';SR=48000;rng=np.random.default_rng(7);db=lambda x:10**(x/20)
def dec(p,ch):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(SR),'-ac',str(ch),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    return x.reshape(-1,ch).T.copy() if ch>1 else x.copy()
def K(w): return re.sub('[^\u0900-\u0963]','',unicodedata.normalize('NFD',w))
def tt(d): return np.arange(int(d*SR))/SR
def flt(x,kind,f,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x).astype(np.float32)
def rms(x):
    x=np.atleast_2d(x).mean(0);k=2400;r=np.sqrt((x[:len(x)//k*k].reshape(-1,k)**2).mean(1)+1e-12);return np.sqrt((r[r>r.max()*.12]**2).mean())
def ir(d,dark):
    out=[]
    for _ in range(2):
        x=tt(d);n=rng.standard_normal(len(x))*np.exp(-6.9*x/d);n[:int(.018*SR)]=0;n=flt(flt(n,'low',dark),'high',220);out.append(n/np.sqrt((n**2).sum()))
    return out
ROOM,HALL,VOID=ir(.7,3500),ir(2.0,4200),ir(3.6,3000)
# pitch, tempo, bass dB, reverb, wet
V={'a':(.94,1.11,4,ROOM,.10),'raghu':(.92,1,5,HALL,.26),'bhairon':(.93,1.02,5,HALL,.14),'thakur':(.95,1.02,3,ROOM,.14),'banke':(.96,1.03,3,HALL,.20),
'dadi':(.94,1.04,2,ROOM,.16),'sarla':(1,1,1,ROOM,.10),'kishan':(.98,1,0,HALL,.24),'munni':(.96,.96,0,VOID,.34),'neha':(1,1,0,ROOM,.12)}
LV={0:-1,3:0,8:0,9:-5,26:-1,32:-1,48:0,55:-1,63:1.5,69:2.5,73:1.5,84:0,85:3}     # level per line
WET={9:(VOID,.75),69:(VOID,.42),85:(VOID,.42),84:(HALL,.34),63:(HALL,.25),74:(VOID,.36),79:(HALL,.3)}
HOLD={(4,'एक'):2.3,(4,'सब'):1.0,(20,'एक'):1.5,(38,'लालटेनें'):1.6,(56,'कोई'):.5,(57,'क्योंकि'):.6,(83,'लंबी'):.9}
AFTER={0:2.2,2:.9,3:.9,4:2.2,7:.7,8:1.0,9:1.3,15:.7,18:.5,19:1,29:1.2,32:3.6,36:.4,37:.8,41:1.5,45:.6,48:2.0,49:1,54:1.4,55:1.0,56:.9,57:1.6,59:1,63:.5,69:2.0,70:.8,71:1.0,74:1.4,75:2.4,77:1.0,78:1.0,79:2,80:.8,81:1.2,82:.9,83:1.2,84:.9}
HK={(i,K(w)):v for (i,w),v in HOLD.items()}
lines=json.load(open(S+'lines.json'))
raw={s:dec(f'{S}raw/{s}.mp3',1) for s in {l['src'] for l in lines}}
def make(l):
    key='a' if re.fullmatch(r'a\d',l['src']) else l['src'];pit,tempo,bass,rv,wet=V[key];rv,wet=WET.get(l['id'],(rv,wet))
    a,b=l['a'],l['b'];x=raw[l['src']][int(a*SR):int(b*SR)].copy();CAP=.36
    k=240;e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')[::k]);quiet=e<max(.0045,e.max()*.012)
    sil=[];i=0
    while i<len(quiet):
        if quiet[i]:
            j=i
            while j<len(quiet) and quiet[j]: j+=1
            if j*k<len(x) and i>0 and (j-i)*k/SR>.12: sil.append((i*k/SR,j*k/SR))
            i=j
        else: i+=1
    ops=[]                              # (time, delta seconds) in line-local source time
    for s,e2 in sil:
        d=min(0,CAP-(e2-s));m=(s+e2)/2
        for w in l['words']:
            q=K(w[0])
            if (l['id'],q) in HK and abs((w[1]-a)-e2)<.3: d+=HK[(l['id'],q)];w.append('hold')
        ops.append((m,d))
    out=[];p=0;F=int(.008*SR)
    for m,d in ops:
        if d<0: seg=x[int(p*SR):int((m+d/2)*SR)].copy();p=m-d/2
        else: seg=np.concatenate([x[int(p*SR):int(m*SR)],np.zeros(int(d*SR),np.float32)]);p=m
        if len(seg)>2*F: seg[-F:]*=np.linspace(1,0,F)
        out.append(seg)
    out.append(x[int(p*SR):]);x=np.concatenate(out);x[:F]*=np.linspace(0,1,F);x[-F:]*=np.linspace(1,0,F)
    mp=lambda t:max(0,(t-a+sum(d for m,d in ops if m<t-a)))/tempo
    l['w']=[[w[0],mp(w[1]+.01),mp(w[2]-.01)] for w in l['words']]
    r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'rubberband=tempo={tempo}:pitch={pit}:formant=shifted:pitchq=quality,highpass=f=65,bass=g={bass}:f=130,deesser,acompressor=threshold=-22dB:ratio=3:attack=8:release=160','-f','f32le','-'],input=x.tobytes(),capture_output=True,check=True).stdout
    y=np.frombuffer(r,np.float32).copy();y*=db(-19+LV.get(l['id'],0))/rms(y)
    tail=np.zeros(int(len(rv[0])),np.float32);d=np.concatenate([y,tail]);st=np.stack([d+fftconvolve(d,c)[:len(d)]*wet for c in rv])
    if key=='banke':
        for ch,g,t in((0,.16,.13),(1,.13,.21)): st[ch,int(t*SR):]+=d[:-int(t*SR)]*g
    l['dur']=len(y)/SR;l['st']=st.astype(np.float32);return l
with ThreadPoolExecutor(4) as ex: list(ex.map(make,lines))
missing=[k for k in HOLD if not any(w[-1]=='hold' for w in lines[k[0]]['words'])]
if missing: print('hold not placed',missing)
t=5.0;scene=1
for l in lines:
    if l['scene']!=scene: t+=2.0;scene=l['scene']
    l['t']=t;t+=l['dur']+AFTER.get(l['id'],.36)
END=t+6.5;N=int(END*SR);voice,music,sfx=(np.zeros((2,N),np.float32) for _ in range(3))
def put(bus,x,t0,g=0,pan=0):
    x=np.atleast_2d(x);x=np.repeat(x,2,0) if len(x)==1 else x;i=max(0,int(t0*SR));n=min(x.shape[1],N-i)
    if n>0: bus[:,i:i+n]+=x[:,:n]*db(g)*np.array([[1-max(0,pan)],[1+min(0,pan)]],np.float32)
for l in lines: put(voice,l['st'],l['t'])
def at(i,word=None,end=False,nth=0):
    l=lines[i]
    if word is None: return l['t']+(l['dur'] if end else 0)
    m=[w for w in l['w'] if K(w[0])==K(word)]
    assert m,(i,word,[w[0] for w in l['w']]);return l['t']+m[nth][2 if end else 1]
SRC={k:dec(f'{S}raw/{k}.mp3',2) for k in 'm_dread m_fair m_sad s_crash s_forest s_car s_laugh s_lantern s_knock s_bolts s_collapse s_fire s_lights s_scare s_riser s_kids s_morning s_run'.split()}
for k in SRC: SRC[k]*=db(-20)/rms(SRC[k])
SRC['m_radio']=flt(flt(SRC['m_sad'],'high',500,4),'low',2600,4)*1.6
SRC['m_far']=flt(SRC['m_fair'],'low',900)*1.4
def bed(bus,k,t0,t1,g,fi=2,fo=2,off=0):
    x=SRC[k][:,int(off*SR):];n=int((t1-t0)*SR);X=int(1.5*SR);y=np.zeros((2,n+x.shape[1]),np.float32);p=0
    while p<n:
        q=x.copy();q[:,-X:]*=np.sqrt(np.linspace(1,0,X))
        if p: q[:,:X]*=np.sqrt(np.linspace(0,1,X))
        y[:,p:p+q.shape[1]]+=q;p+=q.shape[1]-X
    y=y[:,:n];a,b=int(fi*SR),int(fo*SR)
    if a: y[:,:a]*=np.linspace(0,1,a)**1.5
    if b: y[:,-b:]*=np.linspace(1,0,b)**1.5
    put(bus,y,t0,g)
def one(k,t0,g,pan=0,d=None,fo=.5,off=0):
    x=SRC[k][:,int(off*SR):].copy()
    if d: x=x[:,:int(d*SR)]
    f=min(int(fo*SR),x.shape[1]);x[:,-f:]*=np.linspace(1,0,f);put(sfx,x,t0,g,pan)
def boom(t0,g=-9,f0=90): x=tt(2.8);put(sfx,np.sin(np.cumsum(f0*np.exp(-x*3)+32)/SR*6.2832)*np.exp(-x*1.8),t0,g)
def bell(t0,g=-24,f=147): x=tt(6);put(sfx,sum(a*np.sin(6.2832*f*r*x)*np.exp(-x*k) for r,a,k in((1,1,.6),(2.01,.6,1),(2.74,.5,1.5),(4.1,.3,2.4),(5.4,.2,4))),t0,g)
def heart(t0,n,g=-13,s=.85):
    for i in range(n):
        for o,q in((0,1),(.22,.66)): x=tt(.3);put(sfx,np.sin(6.2832*54*x)*np.exp(-x*15)*q*np.minimum(1,x/.004),t0+i*s+o,g)
def tick(t0,n,g=-27):
    for i in range(n): x=tt(.05);put(sfx,rng.standard_normal(len(x))*np.exp(-x*160)*.5+np.sin(6.2832*2900*x)*np.exp(-x*140),t0+i,g,.2)
def coin(t0,g=-27): x=tt(1.4);put(sfx,sum(np.sin(6.2832*f*x)*np.exp(-x*k) for f,k in((4180,4),(6730,6),(9120,9))),t0,g)
def clunk(t0,g=-10): x=tt(.35);put(sfx,flt(rng.standard_normal(len(x)),'low',1800)*np.exp(-x*24),t0,g)
S0=lambda s:min(l['t'] for l in lines if l['scene']==s)-1.8
S1=lambda s:max(l['t']+l['dur'] for l in lines if l['scene']==s)+1.2
silence=[]
# 1 road
crash=at(4,'मोड़ी',True)-.15
boom(1.0,-8,80);bed(sfx,'s_forest',0,crash,-18,2,.1);bed(music,'m_dread',.3,crash+.6,-7,3,.6)
bell(at(0,end=True)+.5,-20);boom(at(0,end=True)+.5,-9)
bed(sfx,'s_car',at(1)-1,crash+.3,-15,1.5,.2);bed(music,'m_radio',at(2)-.3,crash+.2,-15,1,.1,20)
one('s_riser',at(3)-4.9,-8);one('s_scare',at(3)-.12,-4);one('s_laugh',at(3,end=True)-.2,-20,.3)
one('s_crash',crash,2);boom(crash+1.65,-5,100)
silence.append((at(4,'सब')-.8,at(4,end=True)+.6))
a=at(5);bed(sfx,'s_forest',at(4,end=True)+.4,S1(1)+1,-18,2,2);bed(music,'m_dread',a,S1(1),-8,5,3,40);heart(a-.9,7,-15)
tick(at(5,'घड़ी')-.2,4);boom(at(5,'सुई'),-15)
boom(at(9)-.1,-12);bell(at(9,end=True),-26);one('s_lantern',at(10),-13,-.2,12);one('s_run',at(11,'मैं'),-17,0,5,1)
# 2 village
bed(sfx,'s_forest',S0(2)-1,S1(2),-17);bed(music,'m_dread',S0(2)-1,S1(2),-9,3,3,95);boom(at(12,'रात'),-12)
boom(at(14,'अंधी'),-13);boom(at(15,'एक'),-14);bed(music,'m_far',at(17,'आज'),at(19)+3,-14,2,3,42);one('s_riser',at(19,'तेरहवीं')-4.4,-13);boom(at(19,end=True),-9)
# 3 sarla
one('s_knock',at(20,'खटखटाया',True)-.1,-7);bed(sfx,'s_fire',at(21)-1,S1(3),-17,2,1);bed(music,'m_dread',S0(3),at(32,end=True)+.1,-10,3,.3,20)
boom(at(22),-15);boom(at(28,end=True),-13);one('s_scare',at(29,'सूखी')-.15,-12);heart(at(30)-.2,5,-14);one('s_riser',at(32)-1.6,-10);one('s_laugh',at(32,end=True)+.25,-5,.25);boom(at(32,end=True)+.25,-10)
# 4 fair, eleven years ago
snap=at(38,'टूट')
bed(music,'m_fair',S0(4),snap,-12,2.5,.15,30);bed(sfx,'s_kids',S0(4)+1,at(34)-.5,-22,1,1);bed(sfx,'s_kids',at(37)-1.5,snap,-19,1,.2)
one('s_collapse',snap,-6,0,22,12);boom(snap+.1,-6,100);bed(sfx,'s_fire',snap+4,S1(4),-13,4,2);bed(music,'m_sad',at(39)-.8,at(40),-13,1.5,1.5,5);bed(music,'m_dread',at(40)-.5,S1(4),-10,1,2,120)
one('s_laugh',at(41,'हँस'),-17,-.3);boom(at(41,end=True),-10)
# 5 haveli
bed(music,'m_dread',S0(5),S1(5),-7,1.5,2,60);bed(sfx,'s_forest',S0(5),S1(5),-18);boom(at(42,'वहाँ'),-10);one('s_run',at(43)-.3,-12,0,7,1)
one('s_knock',at(43,'पीट')-.3,-12,.2,1.1,.2);one('s_knock',at(43,'पीट')+.7,-10,.2,1.1,.2);heart(at(44),6,-16,.7);one('s_riser',at(47)-1.5,-10);one('s_scare',at(47,'सफ़ेद')-.1,-11);boom(at(48)-.2,-11)
one('s_kids',at(48,end=True)-.2,-13,0,8,3,2);one('s_bolts',at(49,'दरवाज़ा')-.3,-6);
for w in('एक','दो','तीन'): clunk(at(49,w,True),-13)
boom(at(49,'नेहा'),-10)
# 6 cremation ground
stop=at(55)-.2
bed(sfx,'s_fire',S0(6),S1(6),-15);bed(sfx,'s_forest',S0(6),S1(6),-19);bed(music,'m_dread',S0(6),stop,-9,3,.3,0);boom(at(52)-.2,-14);boom(at(54,'गाड़ी'),-12)
heart(at(54,'बहन')-.5,int((stop-at(54,'बहन')+.5)/.95),-13,.95);boom(stop-.5,-11,85);bed(music,'m_sad',at(57)-.5,S1(6),-9,3,2,30);boom(at(57,'क्योंकि')-.3,-8);one('s_lantern',at(58)-.5,-13,.3,7);bell(at(59,end=True),-22)
# 7 the fair wakes
mus=at(60,'संगीत');off=at(75,'बुझ')
one('s_lights',at(60,'एक')-1.2,-11,0,8,2);[clunk(at(60,w),-12) for w in('लाल','पीले')];bed(sfx,'s_forest',S0(7),mus+3,-17)
bed(music,'m_fair',mus,at(66)-.6,-10,1.5,1.5,32);bed(music,'m_far',at(66)-.6,at(67),-13,1,2,70);bed(music,'m_sad',at(67)-1.2,at(69)-.4,-8,2,.3,60)
one('s_run',at(62,'मैं'),-14,0,5,1);boom(at(62,'मेरी'),-10);heart(at(61),8,-15,.75);one('s_riser',at(69)-4.9,-14)
boom(at(69)-.05,-5,100);bell(at(69,end=True),-19);bed(music,'m_sad',at(70)-1,at(72),-8,1.5,1.5,95);one('s_collapse',at(72,'झूला'),-14,0,10,5);bed(music,'m_fair',at(72),off,-11,2,.05,95)
one('s_scare',at(73)-.1,-10);boom(at(74)-.2,-8);one('s_kids',at(75)-.5,-15,0,8,2);one('s_riser',off-4.9,-8);clunk(off,-3);boom(off,-6,95)
silence.append((off+.9,at(75,end=True)+1.6))
# 8 morning
bed(sfx,'s_morning',S0(8),at(80)-1.2,-11,2.5,2);bed(music,'m_sad',S0(8)+.5,at(77),-13,3,2,0);bed(music,'m_dread',at(77)-.5,at(78),-11,2,2,30);bed(music,'m_sad',at(78)-.5,at(80)-.8,-14,2,2,125)
boom(at(76,'मैं')-.1,-10);bed(music,'m_far',at(77,'लकड़ी'),at(78)+.5,-14,1,2,50);coin(at(77,'सिक्का',True));bell(at(79,end=True)-.1,-20);boom(at(79,end=True)-.1,-10)
# 9 one year later
last=at(85)
bed(sfx,'s_forest',at(80)-2,END,-18,2,5);bed(sfx,'s_car',at(80)-1.5,at(80,'रोकी',True),-14,1,1);tick(at(80,'घड़ी'),4);bed(music,'m_sad',at(81)-1,at(83)+1,-10,2,2.5,60);one('s_lantern',at(82),-14,-.3,7)
bed(music,'m_dread',at(83),last-.1,-8,2,.1,140);one('s_riser',at(83,'लंबी')-5.0,-13);one('s_scare',at(83,'लंबी')-.15,-4);boom(at(83,'लंबी')-.1,-6);bed(music,'m_far',at(84)-.8,last-.1,-9,.5,.1,42)
one('s_scare',last-.1,-7);boom(last,-5,100);one('s_laugh',at(85,end=True)+.5,-7);bed(music,'m_fair',at(85,end=True)+.4,END,-8,.3,5,32);bell(at(85,end=True)+3,-18);boom(at(85,end=True)+3,-8)
# ducking under voices, scripted silences, sum
v=np.abs(voice).max(0);k=480;env=v[:N//k*k].reshape(-1,k).max(1);act=(env>.02).astype(float)
up=np.exp(-1/12);dn=np.exp(-1/45);g=np.zeros_like(act);c=0
for i,a in enumerate(act): c=a+(c-a)*(up if a>c else dn);g[i]=c
g=np.interp(np.arange(N),np.arange(len(g))*k,g).astype(np.float32);music*=db(-9*g);sfx*=db(-4.5*g)
for a,b in silence:
    i,j=int(a*SR),int(b*SR);r=int(.12*SR);w=np.full(j-i,.03,np.float32);w[:r]=np.linspace(1,.03,r);w[-r:]=np.linspace(.03,1,r)
    for bus in(music,sfx): bus[:,i:j]*=w
from scipy.signal import resample_poly
sp=[flt(flt(resample_poly(b[0],1,1),'high',300),'low',4000) for b in(voice,music+sfx)]
def save(n,x):
    p=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',S+'out/'+n],input=x.T.astype(np.float32).tobytes());assert p.returncode==0
bg=music+sfx;mix=voice+bg
save('voice.wav',voice);save('bg.wav',bg);save('mix.wav',mix)
json.dump(dict(duration=round(END,3),lines=[dict(id=l['id'],scene=l['scene'],who=l['who'],start=round(l['t'],3),end=round(l['t']+l['dur'],3),text=l['text'],words=[[w,round(l['t']+a,3),round(l['t']+b,3)] for w,a,b in l['w']]) for l in lines]),open(S+'out/timeline.json','w'),ensure_ascii=False,indent=1)
print('end',round(END,1),'scenes',{s:round(S0(s),1) for s in range(1,10)})
q=voice[:,::48].mean(0)
for l in lines[::1]:
    i,j=int(l['t']*SR),int((l['t']+l['dur'])*SR);m=lambda b:20*np.log10(np.sqrt((b[i:j]**2).mean())+1e-9);r=m(sp[0])-m(sp[1])
    if r<9: print('LOW VOICE/BG',l['id'],round(r,1),l['text'][:30])
