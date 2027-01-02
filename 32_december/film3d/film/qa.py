# qa.py out.jpg cols newer_than_epoch : one sheet of the clips made since then, 3 moments each
import sys,glob,os
sys.path.insert(0,'/tmp/film3d/pylib')
import cv2,numpy as np
B='/tmp/film3d/b3/';out,cols,t0=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]);T=[]
fr=[float(x) for x in (sys.argv[4].split(',') if len(sys.argv)>4 else ('.08','.5','.92'))];lim=int(sys.argv[5]) if len(sys.argv)>5 else 24;sk=int(sys.argv[6]) if len(sys.argv)>6 else 0
L=[f for f in sorted(glob.glob(B+'f3/sc*/out/*.mp4')) if os.path.getmtime(f)>t0 and f[-7:-4].isdigit()]
print(len(L),'clips new');L=L[sk:sk+lim]
for f in L:
    c=cv2.VideoCapture(f);n=int(c.get(7));m=f.split('/')[-3]
    for u in fr:
        c.set(1,int(min(n-1,n*u)));ok,g=c.read();g=np.zeros((270,480,3),'u1') if not ok else cv2.resize(g,(480,270),interpolation=cv2.INTER_AREA);cv2.putText(g,m[2:]+' '+f[-7:-4],(6,22),0,.65,(0,255,255),2);T.append(g)
while len(T)%cols:T.append(np.zeros_like(T[0]))
cv2.imwrite(B+out,np.vstack([np.hstack(T[i:i+cols]) for i in range(0,len(T),cols)]),[1,86])
