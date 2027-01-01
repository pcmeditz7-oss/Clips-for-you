# Finds single frames that jump out of the finished film (brightness, colour or picture).  python ep1/flick.py FILM
import subprocess, sys, json, numpy as np
W,H=160,90; p=subprocess.Popen(['ffmpeg','-v','error','-i',sys.argv[1],'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
a=[]; 
while len(b:=p.stdout.read(W*H*3))==W*H*3: a.append(np.frombuffer(b,np.uint8).reshape(H,W,3))
A=np.stack(a).astype(np.float32); T=json.load(open('ep1/out/work/timeline.json'))['shots']; F=[round(s['t0']*24) for s in T]; print(len(A),'frames')
cut=set(F); blk=0; out=[]
n=(A.mean((1,2,3))<1.2); print('black frames',int(n.sum()))
r=[]; s=None
for i,v in enumerate(list(n)+[False]):
    if v and s is None: s=i
    if not v and s is not None: r.append((s,i-s)); s=None
print('black runs (frame, length):',r)
for f in range(1,len(A)-1):
    if f in cut or f+1 in cut: continue
    d1=np.abs(A[f]-A[f-1]).mean(); d2=np.abs(A[f]-A[f+1]).mean(); d=np.abs(A[f+1]-A[f-1]).mean()
    m=min(d1,d2)-d; l=A[f].mean()-(A[f-1].mean()+A[f+1].mean())/2
    if m>.6 or abs(l)>1.5: out.append((round(float(m),2),round(float(l),2),f,int(np.searchsorted(F,f,'right')-1)))
out.sort(reverse=True); print(len(out),'jumps'); print(out[:60])
