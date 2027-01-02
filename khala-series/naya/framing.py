# framing.py : in which shots is a face cut off, and when?
import json; S=json.load(open('ep1/out/work/timeline.json'))['shots']
for i,s in enumerate(S):
    try: D=json.load(open(f'ep1/out/heads/{i}.json'))['F']
    except FileNotFoundError: print('no data',i); continue
    if (s.get('fx') or {}).get('black') or not D: continue
    R={}
    for k,F in enumerate(D):
        for o in F:
            n,x,y,z,r,cx,cy=o[:7]
            if z>=1 or not -.02<x<1.02: continue
            head=y<r*.55 and .08<cy<1 and .1<cx<.9      # eyes near or over the upper edge, body in the picture
            low=y+r*.75>1 and y<1
            if head: R.setdefault((n,'oben'),[]).append(k)
            elif low: R.setdefault((n,'unten'),[]).append(k)
    for (n,w),K in R.items():
        if len(K)>.25*len(D): print(i,s['id'],s['cam'].get('frame'),str(s['cam'].get('on'))[:22],s['cam'].get('move'),'|',n,w,f'{len(K)/len(D):.0%}','from',round(K[0]/len(D),2),'to',round(K[-1]/len(D),2))
