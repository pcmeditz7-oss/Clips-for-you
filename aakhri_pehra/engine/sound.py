import sys,wave,numpy as np
SR=44100;rng=np.random.default_rng(4)
D=[('drive',7),('brake',3.6),('gaadi',6.6),('awaaz',4.2),('raghu',6.4),('dadi',6.8),('ghar',7.2),('haveli',5.6),('shamshan',5.6),('mela',4.4),('hansi',2.6),('title',3.4)]
at={};t=0
for n,d in D: at[n]=t;t+=d
N=int(t*SR);L=np.zeros(N);R=np.zeros(N);T=np.arange(N)/SR
def band(n,lo,hi,seed=None):
    f=np.fft.rfft(rng.standard_normal(n));q=np.fft.rfftfreq(n,1/SR);f*=np.exp(-(np.maximum(0,lo-q)/(lo*.4+1))**2)*np.exp(-(np.maximum(0,q-hi)/(hi*.4))**2);x=np.fft.irfft(f,n);return x/np.abs(x).max()
def put(x,t0,g=1,pan=0):
    i=int(t0*SR);x=x[:max(0,N-i)];L[i:i+len(x)]+=x*g*(1-max(0,pan));R[i:i+len(x)]+=x*g*(1+min(0,pan))
def tt(d): return np.arange(int(d*SR))/SR
def env(d,a,r):
    x=tt(d);return np.minimum(1,x/a)*np.minimum(1,(d-x)/r)
# wind everywhere, low drone
for ch,s in((L,0),(R,1.3)):
    ch+=band(N,120,520)*.10*(.6+.4*np.sin(T*.55+s))
    ch+=(np.sin(6.2832*43.6*T+s)+.7*np.sin(6.2832*46.2*T)+.4*np.sin(6.2832*65*T+2*np.sin(T*.4)))*.055
# crickets on outdoor scenes
def cricket(t0,d,g):
    x=tt(d);c=np.sin(6.2832*4300*x)*(np.sin(6.2832*32*x)>0)*(np.sin(6.2832*1.35*x)>.25);put(c*env(d,.4,.4),t0,g,.35);c=np.sin(6.2832*3850*x)*(np.sin(6.2832*27*x+1)>0)*(np.sin(6.2832*.9*x+2)>.4);put(c*env(d,.4,.4),t0,g*.7,-.4)
for n,d in D:
    if n in('gaadi','raghu','dadi','shamshan'):cricket(at[n],d,.011)
# car engine, then screech and hit
x=tt(9.8);f=62+14*np.clip((x-7)/2.6,0,1);ph=np.cumsum(f)/SR*6.2832;e=(np.sin(ph)+.6*np.sin(2*ph+.4)+.45*np.sin(3*ph)+.3*np.sin(.5*ph))*(1+.25*np.sin(6.2832*11*x))+band(len(x),60,900)*.9
put(e*env(9.8,.5,.05),0,.085)
x=tt(1.0);s=np.sin(np.cumsum(1450-380*x+60*np.sin(6.2832*37*x))/SR*6.2832)+.6*np.sin(np.cumsum(2180-500*x)/SR*6.2832)+band(len(x),900,3800)*.8;put(s*env(1.0,.05,.03),at['brake']+2.1,.10)
def boom(t0,g=1,f0=95):
    x=tt(2.4);put(np.sin(np.cumsum(f0*np.exp(-x*3)+30)/SR*6.2832)*np.exp(-x*2.1),t0,.55*g)
x=tt(1.4);put(band(len(x),200,7000)*np.exp(-x*7),at['brake']+3.08,.6);boom(at['brake']+3.08,1.1)
x=tt(3.6);put(band(len(x),2600,7000)*env(3.6,.3,2),at['gaadi']+.1,.035)  # steam
# joker sting
x=tt(1.5);put(sum(np.sin(6.2832*q*x*(1+.004*np.sin(6.2832*7*x))) for q in(622,659,698,932,988))*env(1.5,.02,1.2),at['brake']+.35,.055)
# bells and braams on cuts
def bell(t0,g,f=196):
    x=tt(4.5);put(sum(a*np.sin(6.2832*f*r*x)*np.exp(-x*k) for r,a,k in((1,1,.9),(2.01,.6,1.3),(2.74,.5,1.8),(4.1,.3,2.8),(5.4,.2,4))),t0,g)
bell(at['awaaz']+.9,.13);bell(at['raghu']+3.2,.08,147);bell(at['ghar']+4.9,.10,175)
for n in('awaaz','ghar','haveli','shamshan','title'):boom(at[n],.5,70)
# single footsteps for the one pair of feet, chain of the lantern
for i in range(9):
    x=tt(.22);put(band(len(x),70,420)*np.exp(-x*22),at['raghu']+.35+i*.714,.12+.022*i,.2*(-1)**i)
    x=tt(.3);put((np.sin(6.2832*2350*x)+.6*np.sin(6.2832*3170*x))*np.exp(-x*16),at['raghu']+.65+i*.714,.008+.002*i,-.3)
# heartbeat
for n,d0,k in(('dadi',2.6,5),('ghar',2.8,6),('haveli',.4,6),('hansi',0,4)):
    for i in range(k):
        for o,g in((0,.3),(.2,.2)):
            x=tt(.25);put(np.sin(6.2832*56*x)*np.exp(-x*17),at[n]+d0+i*.8+o,g)
# fires
for n,d,g in(('ghar',7.2,.03),('shamshan',5.6,.075)):
    m=int(d*SR);c=np.zeros(m)
    for i in rng.integers(0,m-900,int(d*26)):c[i:i+500]+=rng.standard_normal(500)*np.exp(-np.arange(500)/70)*rng.uniform(.2,1)
    put((c*.5+band(m,90,700)*.8)*env(d,.4,.3),at[n],g)
# risers
for n,d,g in(('haveli',2.4,.05),('ghar',6.4,.035)):
    x=tt(d);put(sum(np.sin(np.cumsum(q*(1+.5*(x/d)**2))/SR*6.2832) for q in(311,330,349,466))*(x/d)**2,at[n]+.3,g)
x=tt(1.6);put(sum(np.sin(6.2832*q*x) for q in(523,554,740,784,1047))*env(1.6,.01,1.4),at['haveli']+2.75,.045)
# broken music box waltz for the fair, slowing down
m0=at['haveli']+3.9;notes=[76,79,84,83,79,76,77,81,84,80,77,74,76,79,84,85,79,75,74,71,68,67];tn=m0;dt=.33
for i,k in enumerate(notes):
    x=tt(1.8);f=440*2**((k-69)/12)*(1+.006*np.sin(6.2832*3*x)-.012*(i>13)*x);y=(np.sin(6.2832*f*x)+.35*np.sin(6.2832*2*f*x)+.18*np.sin(6.2832*5.4*f*x)*np.exp(-x*9))*np.exp(-x*3.2)
    put(y,tn,.028 if tn<at['mela'] else .075,.25);put(y,tn+.17,.03 if tn>at['mela'] else .012,-.4);tn+=dt*(1+.02*max(0,i-10))
    if tn>at['title']-.2:break
# joker's laugh: throaty pulses through vowel resonances
def laugh(t0,k,f0,g,r=6.2):
    for i in range(k):
        x=tt(.15);f=f0*(1+.18*np.sin(i*1.3))*(1-.02*i)*(1.08-.9*x);ph=np.cumsum(f)/SR*6.2832;src=sum(np.sin(h*ph)/h**.7*sum(np.exp(-((h*f0-F)/w)**2)*a for F,w,a in((760,150,1),(1180,190,.7),(2550,320,.35))) for h in range(1,24))
        y=(src+band(len(x),900,4200)*.22)*np.sin(np.pi*x/.15)**.7;put(y,t0+i/r,g*(1-.02*i),.1);put(y,t0+i/r+.19,g*.35,-.5)
laugh(at['hansi']+.95,9,235,.30);laugh(at['title']+1.7,6,205,.07,5)
x=tt(1.2);put(sum(np.sin(6.2832*q*x) for q in(587,622,880,932))*(x/1.2)**2,at['hansi']+.2,.05)
boom(at['title'],1.2,85)
# room echo
def echo(x):
    y=x.copy()
    for d,g in((.083,.22),(.137,.17),(.211,.12),(.317,.08)):
        k=int(d*SR);y[k:]+=x[:-k]*g
    return y
L,R=echo(L),echo(R);i=int((at['hansi']+2.45)*SR);k=int(.09*SR);L[i:i+k]*=.1;R[i:i+k]*=.1
f=np.clip((t-T)/1.4,0,1);A=np.stack([L*f,R*f],1);A=np.tanh(A*1.7);A/=np.abs(A).max()/.92
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((A*32767).astype('<i2').tobytes());print(t,at)
