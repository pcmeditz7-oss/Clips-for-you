import sys,json,subprocess,numpy as np
S='/tmp/claude-0/s/047056935246/scratchpad/';from scipy.signal import butter,sosfilt
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',S+'aw/out/voice.wav','-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
x=sosfilt(butter(3,[180,3200],'band',fs=16000,output='sos'),x);T=json.load(open(S+'aw/out/timeline.json'));N=int(T['duration']*24)+2;m=np.zeros(N)
for i in range(N):
    a=int((i/24-.025)*16000);q=x[max(0,a):max(1,a+900)];m[i]=np.sqrt((q**2).mean()) if len(q) else 0
o=np.zeros(N)
for l in T['lines']:
    a,b=int(l['start']*24),int(l['end']*24)+1;p=np.percentile(m[a:b],92);v=np.clip((m[a:b]/p-.16)/.84,0,1.1)**.8
    o[a:b]=v
o=np.convolve(o,[.2,.6,.2],'same');json.dump([round(float(v),3) for v in o],open(S+'ep/kit/data/lip.json','w'));print(N,o.mean())
