"""Turn Myra's half-spoken lullaby line into a real melody (WORLD vocoder), plus a matching music box."""
import json,subprocess,sys,numpy as np,pyworld as pw
S=sys.argv[1].rstrip('/')+'/';SR=48000;rng=np.random.default_rng(3)
def dec(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
l=[q for q in json.load(open(S+'lines.json')) if q['id']==75][0];x=dec(S+'raw/myra.mp3')
a=l['words'][0][1]-.06;b=l['words'][-1][2]+.12;y=x[int(a*SR):int(b*SR)].astype(np.float64)
FP=5.0;f0,t=pw.harvest(y,SR,f0_floor=110,f0_ceil=520,frame_period=FP);f0=pw.stonemask(y,f0,t,SR);sp=pw.cheaptrick(y,f0,t,SR);ap=pw.d4c(y,f0,t,SR)
# word -> list of (midi note, seconds). C sharp minor, slow
T=.80
M={0:[(59,1)],1:[(57,.5),(59,.5)],2:[(56,2)],3:[(57,1)],4:[(56,.5),(57,.5)],5:[(54,2)],6:[(56,.75)],7:[(57,.75)],8:[(59,.5)],9:[(56,2)],10:[(57,1)],11:[(56,.5),(54,.5)],12:[(52,1),(49,3)]}
idx=[];pitch=[];words=[];clock=0;notes=[]
for k,(w,s,e) in enumerate(l['words']):
    end=l['words'][k+1][1] if k+1<len(l['words']) else e
    i0,i1=int((s-a)*1000/FP),min(len(f0)-1,int((min(e,s+.62)-a)*1000/FP))   # keep the sung part of the word
    D=sum(d for _,d in M[k])*T;n=int(D*1000/FP);m=i1-i0
    # consonant edges at natural speed, only the vowel middle is held
    vv=np.flatnonzero(f0[i0:i1]>0)+i0;r=np.split(vv,np.flatnonzero(np.diff(vv)>2)+1);r=max(r,key=len) if len(vv) else np.arange(i0,i1)
    r0,r1=r[0]+min(4,len(r)//5),r[-1]-min(6,len(r)//4);head=np.arange(i0,r0);tail=np.arange(r1,min(i1,r[-1]+8));head=head[-min(len(head),30):];tail=tail[:min(len(tail),24)]
    mid=np.linspace(r0,r1,max(2,n-len(head)-len(tail)));tr=np.concatenate([head,mid,tail])[:n]
    idx.append(tr);p=[]
    for note,d in M[k]: p+= [note]*int(d*T*1000/FP);notes.append((clock+sum(dd for _,dd in M[k][:M[k].index((note,d))])*T,note,d*T))
    p=(p+[p[-1]]*n)[:len(tr)];pitch+=p;words.append([w,round(clock,3),round(clock+D*.92,3)]);clock+=D
idx=np.concatenate(idx);pitch=np.array(pitch,float)
g=np.hanning(27);g/=g.sum();pitch=np.convolve(np.pad(pitch,13,'edge'),g,'valid')            # glide between notes
tm=np.arange(len(pitch))*FP/1000;vib=.28*np.sin(6.2832*5.1*tm+rng.normal(0,.01,len(tm)).cumsum())
hold=np.ones_like(tm);wob=.10*np.interp(tm,np.arange(0,tm[-1]+1,.7),rng.normal(0,1,len(np.arange(0,tm[-1]+1,.7))))
F=440*2**((pitch+vib*hold+wob-69)/12)
i=np.clip(idx,0,len(f0)-1);lo=i.astype(int);hi=np.minimum(lo+1,len(f0)-1);fr=(i-lo)[:,None]
SP=np.exp(np.log(sp[lo])*(1-fr)+np.log(sp[hi])*fr);AP=ap[lo]*(1-fr)+ap[hi]*fr;v=f0[lo]>0
# held notes stay voiced
z=pw.synthesize(np.where(v,F,0),SP.copy(order='C'),np.clip(AP*1.0,0,1).copy(order='C'),SR,FP).astype(np.float32);z=z/np.abs(z).max()*.5
z[:480]*=np.linspace(0,1,480);z[-9600:]*=np.linspace(1,0,9600)
def save(p,x): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-',p],input=x.astype(np.float32).tobytes(),check=True)
save(S+'raw/song.wav',z)
# music box, one octave and a fifth above, slightly out of tune
N=int((clock+3)*SR);mb=np.zeros(N,np.float32)
def pluck(t0,m,amp):
    f=440*2**((m-69+rng.normal(0,.10))/12);u=np.arange(int(2.6*SR))/SR;s=sum(A*np.sin(6.2832*f*r*u)*np.exp(-u*k) for r,A,k in((1,1,2.2),(2.76,.35,5),(5.4,.18,9),(8.9,.07,16)));s[:60]*=np.linspace(0,1,60);j=max(0,int(t0*SR));n=min(len(s),N-j);mb[j:j+n]+=s[:n]*amp
for t0,m,d in notes: pluck(t0+rng.normal(0,.012),m+24,.5)
for q in range(int(clock/T/2)): pluck(q*2*T+T,[73,69,66,68][q%4],.22)
save(S+'raw/m_box.wav',mb)
json.dump(dict(words=words,dur=len(z)/SR,T=T,notes=notes),open(S+'song.json','w'),ensure_ascii=False)
print('song',round(len(z)/SR,1),'s voiced',round(float(v.mean()),2),words)
