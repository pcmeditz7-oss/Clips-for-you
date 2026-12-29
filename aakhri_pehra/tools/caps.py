# captions: timeline.json -> captions.ass + captions.srt
import json,sys,re
T,out=sys.argv[1:3];L=json.load(open(T))['lines']
COL={'अमन':'&H00F2F6FF','नेहा':'&H00D8E08A','रघु काका':'&H0078C8FF','बाँके जोकर':'&H005050FF','भूरी दादी':'&H00E6D2C8','सरला':'&H0090B0FF','किशन':'&H00FFD29A','ठाकुर':'&H004FA5F0','मुन्नी':'&H00F5C8E6','भैरों':'&H003C8CE8'}
ts=lambda t:f'{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}'
def sr(t):ms=round(t*1000);return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
C=[]
for l in L:
    tk=l['text'].split();W=l['words'];assert len(tk)==len(W),(l['id'],len(tk),len(W))
    cur=[]
    def flush():
        global cur
        if cur:C.append([cur[0][1],cur[-1][2],' '.join(x[0] for x in cur),l['who'],l['id']]);cur=[]
    for i,(w,q) in enumerate(zip(tk,W)):
        cur.append((w,q[1],q[2]));left=len(tk)-i-1
        if re.search(r'[।?!…]["”]?$|\.\.\.["”]?$',w) or re.search(r'[,"]$',w) and len(cur)>=3 or len(cur)>=6 and left>1 or i+1<len(W) and W[i+1][1]-q[2]>.55:flush()
    flush()
# join very short pieces to a neighbour of the same line
i=0
while i<len(C)-1:
    a,b=C[i],C[i+1]
    if a[4]==b[4] and b[0]-a[1]<.5 and len((a[2]+b[2]).split())<=6 and (a[1]-a[0]<.8 or b[1]-b[0]<.8):C[i]=[a[0],b[1],a[2]+' '+b[2],a[3],a[4]];del C[i+1]
    else:i+=1
for i,c in enumerate(C):
    n=C[i+1][0] if i+1<len(C) else 1e9;c[1]=n if n-c[1]<.35 else min(c[1]+.3,n-.05)
H='''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,BalooCap,74,&H00FFFFFF,&H00FFFFFF,&H00100A0A,&H90000000,0,0,0,0,100,100,0,0,1,4,2,2,160,160,58,1
Style: Loc,BalooCap,54,&H00B4DFF6,&H00FFFFFF,&H00100A0A,&H90000000,0,0,0,0,100,100,0,0,1,3,2,7,100,100,80,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
P=[(12.7,16.2,'जंगल की सड़क','रात 11:40'),(111.2,114.6,'धनौली गाँव','रात को सोना मना है'),(245.6,249.0,'11 साल पहले','ठाकुर का मेला'),(326.7,329.6,'ठाकुर की हवेली','आधी रात से पहले'),(376.8,380.2,'श्मशान','नदी किनारे'),(465.3,468.7,'जला हुआ मैदान','रात 12:00'),(582.9,586.2,'सुबह','जंगल की सड़क'),(621.5,624.8,'एक साल बाद','वही सड़क, रात 11:40')]
with open(out+'/captions.ass','w') as f:
    f.write(H)
    for a,b,t,w,_ in C:f.write(f'Dialogue: 1,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\c{COL[w]}\\fad(60,50)}}{t}\n')
    for a,b,t,u in P:f.write(f'Dialogue: 0,{ts(a)},{ts(b)},Loc,,0,0,0,,{{\\fad(400,500)}}{t}\\N{{\\fs38\\c&H008A9CFF}}{u}\n')
with open(out+'/captions.srt','w') as f:
    for i,(a,b,t,w,_) in enumerate(C):f.write(f'{i+1}\n{sr(a)} --> {sr(b)}\n{t}\n\n')
D=[c[1]-c[0] for c in C];print(len(C),'captions; shortest',round(min(D),2),'longest',round(max(D),2),'most chars',max(len(c[2]) for c in C),'overlaps',sum(C[i][1]>C[i+1][0]+.001 for i in range(len(C)-1)));print([c[2] for c in C if c[1]-c[0]<.6])
