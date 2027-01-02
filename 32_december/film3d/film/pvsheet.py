import sys,json,glob,cv2,numpy as np,os
M,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];T=[];IDS=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else range(a,b+1)
for i in IDS:
    D=f'pv/{M}/{i:03d}/'
    if not os.path.exists(D+'plate.png') or not os.path.exists(D+'meta.json'):continue
    p=cv2.imread(D+'plate.png')
    if os.path.exists(D+'done') and os.path.exists(D+'meta.json'):
        try:m=json.load(open(D+'meta.json'))
        except Exception:m={}
        if 'crop' in m:
            k=cv2.imread(D+f"k{m['K'][0]:04d}.png",-1);x0,y0=m['crop'][:2];h,w=k.shape[:2];al=k[...,3:]/255.;h=min(h,360-y0);w=min(w,640-x0);p[y0:y0+h,x0:x0+w]=(p[y0:y0+h,x0:x0+w]*(1-al[:h,:w])+k[:h,:w,:3]*al[:h,:w]).astype(np.uint8)
    cv2.putText(p,str(i),(8,26),0,.8,(0,255,255),2);T.append(p)
c=int(sys.argv[5]) if len(sys.argv)>5 else 3
while len(T)%c:T.append(np.zeros_like(T[0]))
cv2.imwrite(out,np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]),[1,88])
