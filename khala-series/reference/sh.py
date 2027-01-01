import sys,cv2,numpy as np
c=cv2.VideoCapture('ref.mp4'); T=[]
for f in map(int,sys.argv[2:]): c.set(1,f); T.append(cv2.putText(cv2.resize(c.read()[1],(480,270),interpolation=2),str(f),(4,16),0,.5,(0,255,255),1))
while len(T)%4: T.append(T[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+4]) for i in range(0,len(T),4)]),[1,90])
