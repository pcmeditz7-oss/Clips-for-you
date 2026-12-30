"""32 December: match script words to the recordings -> lines.json. Usage: align.py ROOT SCRIPT"""
import json,re,difflib,subprocess,sys,os
S=sys.argv[1].rstrip('/')+'/';R=S+'raw/';SCRIPT=sys.argv[2]
NAR={1:'n1',2:'n2',3:'n3',4:'n4',5:'n5',6:'n5',7:'n7',8:'n7',9:'n9',10:'n9',11:'n9',12:'n12'}
SP={'वीर':'veer','पहला वीर':'veer','दूसरा वीर':'veer','असली वीर':'veer','कार्तिक':'kartik','कार्तिक (video)':'kartik','कार्तिक की आवाज़':'kartik','मायरा':'myra','ज़ारा':'zara','पीहू':'pihu','डिकॉस्टा':'dcosta','डिकॉस्टा (video)':'dcosta','गिरधारी':'girdhari','तारीख़न':'tareekh','बत्तीसी':'battisi','आतिश':'aatish','कम्पाउंडर':'compounder','घड़ीमुँहा':'ghadi','गिन्नी':'ginni'}
N=lambda s:__import__('unicodedata').normalize('NFC',s)
SP={N(k):v for k,v in SP.items()}
def norm(w):
    w=__import__('unicodedata').normalize('NFD',w);return re.sub(r'[^\u0904-\u0939]','',w) or re.sub(r'\W','',w.lower()) or w
lines=[];sc=0;vis=[]
for l in open(SCRIPT):
    l=N(l.rstrip('\n'))
    m=re.match(r'## सीन (\d+)',l)
    if m: sc=int(m[1])
    m=re.match(r'\*\*(.+?):\*\*\s*(.*)',l)
    if m and sc:
        t=re.sub(r'\([^)]*\)\s*','',m[2]).strip();w=m[1]
        i=len(lines) and max(x['id'] for x in lines)+1
        if w=='भीड़':
            for s in(('veer','kartik','myra') if 'पाँच' in t else ('kartik','myra')): lines.append(dict(id=i,scene=sc,who=w,src=s,text=t,crowd=1))
        else: lines.append(dict(id=i,scene=sc,who=w,src=SP.get(w) or NAR[sc],text=t))
order=sorted(range(len(lines)),key=lambda k:(lines[k].get('crowd',0),k))   # crowd takes were recorded last
for src in dict.fromkeys(l['src'] for l in lines):
    if not os.path.exists(R+src+'.mp3'): print('no audio',src);continue
    if os.path.exists(R+src+'.words.json'):
        w=[];intag=False
        for x in json.load(open(R+src+'.words.json')):
            t=x['text']
            if t.startswith('['): intag=True
            if not intag: w.append([t,x['start'],x['end']])
            if t.endswith(']'): intag=False
    elif os.path.exists(R+src+'.wh.json'): w=json.load(open(R+src+'.wh.json'))
    else: print('no timings',src);continue
    L=[lines[k] for k in order if lines[k]['src']==src]
    sw=[(l,k,t) for l in L for k,t in enumerate(l['text'].split())]
    A=[norm(t) for *_,t in sw];B=[norm(q[0]) for q in w];T=[None]*len(A)
    for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if j2>j1 and i2>i1:
            a,b=w[j1][1],w[j2-1][2];n=i2-i1
            for k in range(n): T[i1+k]=[w[j1+k][1],w[j1+k][2]] if n==j2-j1 else [a+(b-a)*k/n,a+(b-a)*(k+1)/n]
    miss=[A[i] for i in range(len(A)) if T[i] is None]
    for i in range(len(A)):
        if T[i] is None:
            p=T[i-1][1] if i else 0;j=next((j for j in range(i,len(A)) if T[j]),None);q=T[j][0] if j is not None else p+.4*(len(A)-i);T[i]=[p,p+(q-p)/((j or len(A))-i)]
    dur=float(subprocess.run(['ffprobe','-v','0','-show_entries','format=duration','-of','csv=p=0',R+src+'.mp3'],capture_output=True,text=True).stdout)
    e=subprocess.run(['ffmpeg','-hide_banner','-i',R+src+'.mp3','-af','silencedetect=-40dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    v=[float(x) for x in re.findall(r'silence_(?:start|end): (-?[0-9.]+)',e)];sil=list(zip(v[::2],v[1::2]))
    for l in L: l['words']=[]
    for (l,k,t),tt in zip(sw,T): l['words'].append([t,round(tt[0],2),round(tt[1],2)])
    for a,b in zip(L,L[1:]):
        x,y=a['words'][-1][1],b['words'][0][2]
        c=[s for s in sil if s[1]>x and s[0]<y];s=max(c,key=lambda s:s[1]-s[0]) if c else None
        if not s: print('NO SILENCE',src,b['text'][:30]);s=(b['words'][0][1],)*2
        a['b']=min(s[0]+.12,s[1]);b['a']=max(s[1]-.06,s[0]);a['gap']=round(s[1]-s[0],2)
    L[0]['a']=max(0,(sil[0][1]-.06) if sil and sil[0][0]<.05 else 0);L[-1]['b']=dur
    print(src,'missing:',miss)
json.dump(lines,open(S+'lines.json','w'),ensure_ascii=False,indent=0)
ok=[l for l in lines if 'b' in l and 'a' in l]
print(len(lines),'lines,',len(ok),'timed,',round(sum(l['b']-l['a'] for l in ok)),'s')
for l in ok: print(l['id'],l['src'],round(l['a'],2),round(l['b'],2),round(l['b']-l['a'],1),l['text'][:24],'…',l['text'][-12:],l.get('gap'))
