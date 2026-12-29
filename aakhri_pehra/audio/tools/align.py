import json,re,difflib,subprocess,sys
S='/tmp/claude-0/s/047056935246/scratchpad/aw/';R=S+'raw/'
SP={'रघु काका':'raghu','भूरी दादी':'dadi','सरला':'sarla','किशन':'kishan','ठाकुर':'thakur','बाँके जोकर':'banke','मुन्नी':'munni','भैरों':'bhairon','नेहा':'neha'}
def norm(w): return re.sub(r'[^\u0905-\u0939]','',w.replace('़','')) or w
lines=[];sc=0
for l in open('/home/user/Clips-for-you/aakhri_pehra/script_10min_sadak.md'):
    m=re.match(r'## सीन (\d+)',l)
    if m: sc=int(m[1])
    m=re.match(r'\*\*(.+?):\*\*\s*(.*)',l)
    if m and sc and m[1]!='नाम':
        t=re.sub(r'\[[^\]]*\]\s*','',m[2]).strip()
        lines.append(dict(id=len(lines),scene=sc,who=m[1],src=SP.get(m[1]) or f'a{min(sc,8)}',text=t))
tag=re.compile(r'\[|\]')
for src in dict.fromkeys(l['src'] for l in lines):
    try:
        w=[];intag=False
        for x in json.load(open(R+src+'.words.json')):
            t=x['text']
            if t.startswith('['): intag=True
            if not intag: w.append([t,x['start'],x['end']])
            if t.endswith(']'): intag=False
    except FileNotFoundError:
        w=json.load(open(R+src+'.wh.json'))
        for a,b in {'a1':[(47,60)],'a5':[(29,49.3)],'a8':[(41,57.1),(57,74)]}.get(src,[]):
            g=json.load(open(f'{R}{src}.gap{a}.json'))[2]
            g=[q for q in g if q[2]<=b+.3]
            w=[q for q in w if q[2]<=g[0][1]+.05 or q[1]>=max(g[-1][2],b)-.05]+g;w.sort(key=lambda q:q[1])
    L=[l for l in lines if l['src']==src]
    sw=[(l,k,t) for l in L for k,t in enumerate(l['text'].split())]
    A=[norm(t) for *_,t in sw];B=[norm(q[0]) for q in w]
    T=[None]*len(A)
    for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if j2>j1 and i2>i1:
            a,b=w[j1][1],w[j2-1][2];n=i2-i1
            if n==j2-j1:
                for k in range(n): T[i1+k]=[w[j1+k][1],w[j1+k][2]]
            else:
                for k in range(n): T[i1+k]=[a+(b-a)*k/n,a+(b-a)*(k+1)/n]
    miss=[A[i] for i in range(len(A)) if T[i] is None]
    for i in range(len(A)):
        if T[i] is None:
            p=T[i-1][1] if i else 0;j=next((j for j in range(i,len(A)) if T[j]),None);q=T[j][0] if j is not None else p+.4*(len(A)-i);T[i]=[p,p+(q-p)/((j or len(A))-i)]
    dur=float(subprocess.run(['ffprobe','-v','0','-show_entries','format=duration','-of','csv=p=0',R+src+'.mp3'],capture_output=True,text=True).stdout)
    e=subprocess.run(['ffmpeg','-hide_banner','-i',R+src+'.mp3','-af','silencedetect=-40dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    v=[float(x) for x in re.findall(r'silence_(?:start|end): (-?[0-9.]+)',e)];sil=list(zip(v[::2],v[1::2]))
    for l in L: l['words']=[]
    for (l,k,t),tt in zip(sw,T): l['words'].append([t,round(tt[0],2),round(tt[1],2)])
    cut=[0]
    for a,b in zip(L,L[1:]):
        x,y=a['words'][-1][1],b['words'][0][2]   # last word start .. next word end
        c=[s for s in sil if s[1]>x and s[0]<y]
        s=max(c,key=lambda s:s[1]-s[0]) if c else None
        if not s: print('NO SILENCE',src,b['text'][:30]);s=(b['words'][0][1],)*2
        a['b']=min(s[0]+.12,s[1]);b['a']=max(s[1]-.06,s[0])
        a['gap']=round(s[1]-s[0],2)
    L[0]['a']=max(0,(sil[0][1]-.06) if sil and sil[0][0]<.05 else 0);L[-1]['b']=dur
    print(src,'missing:',miss)
json.dump(lines,open(S+'lines.json','w'),ensure_ascii=False,indent=0)
print(len(lines),sum(l['b']-l['a'] for l in lines))
for l in lines: print(l['id'],l['src'],round(l['a'],2),round(l['b'],2),l['text'][:28],'…',l['text'][-14:],l.get('gap'))
