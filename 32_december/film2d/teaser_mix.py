# sound of the teaser: voices cut from the film + fresh music and hits (no new recordings)
import numpy as np,subprocess,json
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;TAU=2*np.pi;P=json.load(open('tz/plan.json'));M=P['marks'];END=P['dur'];N=int(END*SR)+1;rng=np.random.default_rng(3)
def dec(p,ss=None,d=None):
    a=['ffmpeg','-v','error']+(['-ss',f'{ss:.4f}','-t',f'{d:.4f}'] if ss is not None else [])+['-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'];return np.frombuffer(subprocess.run(a,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).T.copy()
db=lambda g:10**(g/20);tt=lambda d:np.arange(int(d*SR))/SR
flt=lambda x,k,f:sosfilt(butter(4,f,k,fs=SR,output='sos'),x).astype(np.float32)
voice,film,music,sfx=[np.zeros((2,N),np.float32) for _ in range(4)]
def put(b,x,t,g=0):
    x=np.repeat(x[None],2,0) if x.ndim==1 else x;i=int(t*SR);n=min(x.shape[1],N-i)
    if n>0: b[:,i:i+n]+=x[:,:n]*np.float32(db(g))
def edge(x,a=.012,b=.03):
    i,j=int(a*SR),int(b*SR);x[:,:i]*=np.linspace(0,1,i);x[:,-j:]*=np.linspace(1,0,j);return x
for v in P['voice']:
    put(voice,edge(dec('aw/out/voice.wav',v['a'],v['b']-v['a'])),v['at'])
    if v['bg']: put(film,edge(dec('aw/out/bg.wav',v['a'],v['b']-v['a']),.02,.05),v['at'])
S={}
for k in 'm_chase m_dread s_scare s_scream s_glass s_teeth s_burn s_paper s_gears s_chase s_giggle s_saw'.split(): x=dec(f'aw/raw/{k}.mp3');S[k]=x*db(-20)/np.sqrt((x**2).mean())
S['m_box']=dec('aw/raw/m_box.wav');S['m_box']*=db(-20)/np.sqrt((S['m_box']**2).mean())
def one(k,t,g,d=None,off=0,fi=.005,fo=.3,b=None):
    x=S[k][:,int(off*SR):].copy();x=x[:,:int(d*SR)] if d else x;put(sfx if b is None else b,edge(x,fi,min(fo,x.shape[1]/SR/2)),t,g)
def boom(t,g=-6,f=90): x=tt(2.6);put(sfx,(np.sin(np.cumsum(f*np.exp(-x*3)+32)/SR*TAU)*np.exp(-x*1.8)).astype(np.float32),t,g)
def whoosh(t1,d=1.0,g=-12): x=tt(d);n=rng.standard_normal(len(x));e=(x/d)**3;put(sfx,((flt(n,'low',500)*(1-e)+flt(n,'high',900)*e*.7)*e).astype(np.float32),t1-d,g)
def riser(a,b,g=-14): d=b-a;x=tt(d);put(music,(sum(np.sin(TAU*np.cumsum(f*2**(1.6*(x/d)**2))/SR+p) for f,p in((110,0),(116.5,1),(123,2),(174,3),(185,.5)))*(x/d)**2.5/2).astype(np.float32),a,g)
x=tt(6);BELL=(sum(a*np.sin(TAU*98*r*x+p)*np.exp(-x*k) for r,a,k,p in((.5,.7,.35,0),(1,1,.45,1),(1.19,.6,.6,2),(1.5,.45,.8,0),(2,.6,.9,1),(2.74,.4,1.5,2),(3.76,.25,2.4,0),(5.2,.15,4,1)))).astype(np.float32);BELL[:200]*=np.linspace(0,1,200)
boom(M['reveal']+1.05,-6);one('s_scare',M['reveal']+1.03,-9,2)
m,bk=M['monsters'],M['black']
one('m_chase',m-.05,-10.5,M['rule']-m+.1,6,.05,.12,music);one('m_dread',M['rule'],-9,M['run']-M['rule']+.05,26,.05,.1,music);one('m_chase',M['chase']-.7,-9.5,bk-M['chase']+.7,20,.05,.03,music);riser(M['chase'],bk,-13)
for t,g in((m,-5),(m+28/24,-9),(M['aatish'],-5),(M['battisi'],-5),(M['scream'],-3),(M['glass'],-4),(M['rule'],-6),(M['comp'],-8),(M['name'],-9),(M['run'],-4)): boom(t-.01,g)
one('s_burn',M['aatish'],-8,1.35,2);one('s_teeth',M['battisi']+.1,-7,1.6);one('s_scare',M['battisi'],-11,1.5);one('s_scream',M['scream'],-1,2.0,fo=.35);one('s_glass',M['glass'],-2,2.2,fo=1.2);one('s_scare',M['scream'],-8,1.5)
one('s_paper',M['name'],-9,1.75,2);one('s_saw',M['comp'],-10,.6,1);one('s_gears',M['run'],-12,.8,2);one('s_scare',M['chase'],-8,2);one('s_chase',M['chase'],-9,2.8,1)
at=M['chase']
for n in(10,17,13,13,12): boom(at,-7,110);at+=n/24
whoosh(M['glass'],1.2,-10);whoosh(bk,1.3,-6)
t=M['title'];boom(t,-1,110);one('s_scare',t,-5,3,fo=1.2);put(sfx,BELL,t,-15);one('m_box',t+.9,-15,3.1,0,.3,1.0,music);one('s_giggle',t+2.5,-15,1.4)
env=np.abs(voice).max(0);k=480;e=env[:N//k*k].reshape(-1,k).max(1)>.02;g=np.zeros(len(e));c=0
for i,a in enumerate(e): c=a+(c-a)*(np.exp(-1/12) if a>c else np.exp(-1/40));g[i]=c
g=np.interp(np.arange(N),np.arange(len(g))*k,g).astype(np.float32);music*=db(-7*g);sfx*=db(-6*g)
bg=music+sfx
for a,b in((bk,t-.005),):
    i,j=int(a*SR),int(b*SR);r=int(.02*SR);w=np.zeros(j-i,np.float32);w[:r]=np.linspace(1,0,r);bg[:,i:j]*=w
A=np.abs(bg);bg=np.where(A>.5,np.sign(bg)*(.5+.42*np.tanh((A-.5)/.42)),bg).astype(np.float32);out=film+bg+voice
i=int(.9*SR);out[:,-i:]*=np.linspace(1,0,i)**1.3;out[:,:480]*=np.linspace(0,1,480)
sv=lambda n,x:subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-']+(['-af','aresample=192000,alimiter=limit=0.86:level=false,aresample=48000'] if n=='teaser' else [])+['-c:a','pcm_s24le',f'tz/{n}.wav'],input=out.T.astype(np.float32).tobytes() if x is None else x.T.astype(np.float32).tobytes(),check=True)
sv('teaser',None)
sp=lambda b:flt(flt(b.mean(0),'high',300),'low',4000);v,b=sp(voice),sp(film+bg)
for q in P['voice']:
    i,j=int(q['at']*SR),int((q['at']+q['b']-q['a'])*SR);r=lambda z:20*np.log10(np.sqrt((z[i:j]**2).mean())+1e-9);print(round(q['a'],1),'voice over background',round(float(r(v)-r(b)),1),'dB')
