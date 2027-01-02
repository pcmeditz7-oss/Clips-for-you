# crop.py OUT.jpg x0 y0 x1 y1 (0..1) SCALE FRAME...  : the same part of many frames beside each other, with frame number (m = made between)
import sys,os,json,cv2,numpy as np
sys.path.insert(0,'.'); import post
T=json.load(open('ep1/out/work/timeline.json')); S=T['shots']; fps=T['fps']
out,x0,y0,x1,y1,k,*F=sys.argv[1:]; x0,y0,x1,y1,k=map(float,(x0,y0,x1,y1,k)); L=[]
for f in map(int,F):
    i=next(n for n,s in enumerate(S) if round(s['t0']*fps)<=f<round(s['t1']*fps)); m=f'ep1/out/frames/made{i:03d}.json'; m=set(json.load(open(m))) if os.path.exists(m) else set()
    y=post.finish(f'ep1/out/frames/f{f:05d}.exr',f,S[i]['set'],titles=False,fps=fps); h,w=y.shape[:2]; c=cv2.resize(y[int(y0*h):int(y1*h),int(x0*w):int(x1*w)],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); cv2.putText(c,f'{f}'+(' m' if f in m else ''),(6,24),0,.8,(0,255,255),2); L.append(c)
n=min(4,len(L)); 
while len(L)%n: L.append(np.zeros_like(L[0]))
cv2.imwrite(out,np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)]),[1,92])
