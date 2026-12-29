import sys,wave,numpy as np
SR=44100;rng=np.random.default_rng(4)
D=[('s01',50/24),('s02',60/24),('s03',46/24),('s04',60/24),('s05',29/24),('s06',41/24),('s07',19/24),('s08',14/24),('s09',58/24),('s10',53/24),('s11',58/24),('s12',48/24),('s13',36/24),('s14',58/24),('s15',36/24),('s16',48/24),('s17',53/24),('s18',31/24),('s19',50/24),('s20',62/24),('s21',31/24),('s22',67/24),('s23',58/24),('s24',53/24),('s25',58/24),('s26',34/24),('s27',41/24),('s28',24/24),('s29',53/24),('s30',77/24)]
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
def cricket(t0,d,g):
    x=tt(d);c=np.sin(6.2832*4300*x)*(np.sin(6.2832*32*x)>0)*(np.sin(6.2832*1.35*x)>.25);put(c*env(d,.4,.4),t0,g,.35);c=np.sin(6.2832*3850*x)*(np.sin(6.2832*27*x+1)>0)*(np.sin(6.2832*.9*x+2)>.4);put(c*env(d,.4,.4),t0,g*.7,-.4)
def boom(t0,g=1,f0=95):
    x=tt(2.4);put(np.sin(np.cumsum(f0*np.exp(-x*3)+30)/SR*6.2832)*np.exp(-x*2.1),t0,.55*g)
def bell(t0,g,f=196):
    x=tt(4.5);put(sum(a*np.sin(6.2832*f*r*x)*np.exp(-x*k) for r,a,k in((1,1,.9),(2.01,.6,1.3),(2.74,.5,1.8),(4.1,.3,2.8),(5.4,.2,4))),t0,g)
def laugh(t0,k,f0,g,r=6.2):
    for i in range(k):
        x=tt(.15);f=f0*(1+.18*np.sin(i*1.3))*(1-.02*i)*(1.08-.9*x);ph=np.cumsum(f)/SR*6.2832;src=sum(np.sin(h*ph)/h**.7*sum(np.exp(-((h*f0-F)/w)**2)*a for F,w,a in((760,150,1),(1180,190,.7),(2550,320,.35))) for h in range(1,24))
        y=(src+band(len(x),900,4200)*.22)*np.sin(np.pi*x/.15)**.7;put(y,t0+i/r,g*(1-.02*i),.1);put(y,t0+i/r+.19,g*.35,-.5)

def heart(t0,k,g=.3,s=.72):
    for i in range(k):
        for o,q in((0,1),(.2,.66)):
            x=tt(.25);put(np.sin(6.2832*56*x)*np.exp(-x*17),t0+i*s+o,g*q)
def whoosh(t0,g=.2,d=.5):
    x=tt(d);put(band(len(x),300,3200)*np.sin(np.pi*(x/d)**.6)**2,t0-d*.45,g,rng.uniform(-.4,.4))
def flash(t0,g=.16):
    x=tt(.9);put(band(len(x),900,8000)*np.exp(-x*9),t0,g);put(np.sin(6.2832*70*x)*np.exp(-x*6),t0,g*1.3)
def riser(t0,d,g):
    x=tt(d);put(sum(np.sin(np.cumsum(q*(1+.5*(x/d)**2))/SR*6.2832) for q in(311,330,349,466))*(x/d)**2,t0,g)
def sting(t0,g=.055,d=1.4,F=(622,659,698,932,988)):
    x=tt(d);put(sum(np.sin(6.2832*q*x*(1+.004*np.sin(6.2832*7*x))) for q in F)*env(d,.01,d*.85),t0,g)
def glitch(t0,g=.12):
    for i in range(7):
        x=tt(.03);put(np.sign(np.sin(6.2832*rng.uniform(90,1900)*x))*.5+band(len(x),500,8000)*.6,t0+i*.036,g*rng.uniform(.3,1),rng.uniform(-.6,.6))
def step(t0,g,p=0):
    x=tt(.22);put(band(len(x),70,420)*np.exp(-x*22),t0,g,p)
def breathe(t0,g,out=1):
    x=tt(.8);put(band(len(x),700 if out else 1200,2600)*np.sin(np.pi*x/.8)**1.5,t0,g)
A=at;dd=dict(D)
for n in('s01','s02','s03','s10','s11','s12','s13','s14','s15','s16'):cricket(A[n],dd[n],.010)
# opening: two came, one pair of feet
for i in range(4):step(A['s02']+.5+i*.5,.17+.03*i,.2*(-1)**i)
heart(A['s01']+.4,2,.2);flash(A['s03'],.2);boom(A['s03'],1.1,80);bell(A['s03']+.1,.10);glitch(A['s03']+.42,.10)
# drive
flash(A['s04'],.08);dr=A['s07']-A['s04'];x=tt(dr);f=62+16*np.clip((x-2.4)/2.5,0,1);ph=np.cumsum(f)/SR*6.2832
put(((np.sin(ph)+.6*np.sin(2*ph+.4)+.45*np.sin(3*ph)+.3*np.sin(.5*ph))*(1+.25*np.sin(6.2832*11*x))+band(len(x),60,900)*.9)*env(dr,.25,.05),A['s04'],.085)
sting(A['s06']+.2,.06);riser(A['s06'],1.7,.05)
x=tt(1.38);put((np.sin(np.cumsum(1450-300*x+60*np.sin(6.2832*37*x))/SR*6.2832)+.6*np.sin(np.cumsum(2180-400*x)/SR*6.2832)+band(len(x),900,3800)*.8)*env(1.38,.05,.02),A['s07']-.02,.10)
sting(A['s08'],.07,.6,(740,784,1109,1175));glitch(A['s08']+.3,.12)
x=tt(1.5);put(band(len(x),200,7000)*np.exp(-x*6.5),A['s09'],.55);boom(A['s09'],1.2)
for i in range(14):
    x=tt(.4);q=rng.uniform(2600,6200);put(np.sin(6.2832*q*x)*np.exp(-x*20),A['s09']+.12+rng.uniform(0,.8),.012,rng.uniform(-.7,.7))
for i in range(2):
    x=tt(.05);put(band(len(x),1800,5000)*np.exp(-x*90),A['s09']+.25+i*.35,.12)
x=tt(3.2);put(band(len(x),2600,7000)*env(3.2,.2,2),A['s10'],.03);whoosh(A['s10'],.16)
breathe(A['s11']+.3,.035);breathe(A['s11']+1.5,.03,0)
bell(A['s12']+.55,.12);boom(A['s12']+1.1,.45,70)
whoosh(A['s13'],.18)
for i in range(6):
    x=tt(.3);put((np.sin(6.2832*2350*x)+.6*np.sin(6.2832*3170*x))*np.exp(-x*16),A['s13']+.2+i*.62,.011,-.3)
for i in range(6):step(A['s14']+.1+i*.45,.16+.03*i,.2*(-1)**i)
boom(A['s14'],.5,70);riser(A['s14']+.9,1.6,.045);boom(A['s15']+.15,1.0,88);sting(A['s15']+.6,.05,1)
flash(A['s16'],.13);bell(A['s16']+.2,.07,147)
# house
whoosh(A['s17'],.18);heart(A['s17']+.5,4,.26);riser(A['s17']+.8,A['s19']+1.3-A['s17']-.8,.04)
for o,g in((0,.12),(.7,.10),(1.35,.2)):flash(A['s19']+o,g)
boom(A['s19']+1.35,1.1,90);bell(A['s19']+1.35,.09,175)
# haveli
boom(A['s20'],.5,66);sting(A['s20']+.15,.04,2,(523,554,740,784,1047))
whoosh(A['s21'],.2);heart(A['s21']+.1,3,.3,.45)
flash(A['s22'],.12);boom(A['s22']+1.35,.6,75)
heart(A['s23'],2,.34,.7)   # and then it stops
x=tt(1.6);put((np.sin(6.2832*3100*x))*env(1.6,.4,.5),A['s23']+1.2,.010)
i0,i1=int((A['s23']+1.5)*SR),int((A['s24']+.02)*SR);L[i0:i1]*=.35;R[i0:i1]*=.35
for n,g in(('s17',.026),('s18',.026),('s19',.02),('s22',.07),('s23',.05)):
    m=int(dd[n]*SR);c=np.zeros(m)
    for i in rng.integers(0,m-900,int(dd[n]*26)):c[i:i+500]+=rng.standard_normal(500)*np.exp(-np.arange(500)/70)*rng.uniform(.2,1)
    put((c*.5+band(m,90,700)*.8)*env(dd[n],.08,.08),A[n],g)
# fair wakes: relay clunks, boom, music box
for o in(.12,.28):
    x=tt(.25);put(band(len(x),100,3000)*np.exp(-x*30),A['s24']+o,.35)
boom(A['s24']+.28,1.0,85)
notes=[76,79,84,83,79,76,77,81,84,80,77,74,76,79,84,85,79,75,74,71,68,67];tn=A['s24']+.4;dt=.31;i=0
while tn<A['s29']+1.2:
    k=notes[i%len(notes)]-(1 if tn>A['s28'] else 0);x=tt(1.8);f=440*2**((k-69)/12)*(1+.006*np.sin(6.2832*3*x));y=(np.sin(6.2832*f*x)+.35*np.sin(6.2832*2*f*x)+.18*np.sin(6.2832*5.4*f*x)*np.exp(-x*9))*np.exp(-x*3.2)
    put(y,tn,.07,.25);put(y,tn+.16,.028,-.4);tn+=dt*(1+(.03*max(0,i-14)));i+=1
breathe(A['s26']+.4,.05);heart(A['s26']+.2,2,.3,.75)
whoosh(A['s27'],.24);boom(A['s27'],.8,80);riser(A['s27'],1.8,.05)
flash(A['s28']+.15,.2);boom(A['s28']+.15,1.0,95);breathe(A['s28']+.2,.10,0)
whoosh(A['s29'],.2);riser(A['s29']+.2,1.9,.06);sting(A['s29']+1.2,.07,.95,(587,622,880,932))

laugh(A['s29']+1.15,7,235,.30);glitch(A['s29']+1.78,.16);laugh(A['s30']+1.3,6,205,.07,5)
boom(A['s30'],1.2,85);bell(A['s30']+.2,.12,147)
def echo(x):
    y=x.copy()
    for d,g in((.083,.22),(.137,.17),(.211,.12),(.317,.08)):
        k=int(d*SR);y[k:]+=x[:-k]*g
    return y
L,R=echo(L),echo(R);i=int((A['s29']+2.13)*SR);j=int(A['s30']*SR);L[i:j]*=.08;R[i:j]*=.08
f=np.clip((t-T)/1.4,0,1);A=np.stack([L*f,R*f],1);A=np.tanh(A*1.7);A/=np.abs(A).max()/.92
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((A*32767).astype('<i2').tobytes());print(t,at)
