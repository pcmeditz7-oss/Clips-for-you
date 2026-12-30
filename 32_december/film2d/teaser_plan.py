# teaser: list of picture pieces and voice pieces -> tz/plan.json (all in 24 fps frames)
import json
F=24;T0=json.load(open('data/t0.json'))+[947.2]
P=[];V=[];C=[]            # pictures {id,T,n}, voice {a,b,at}, own captions [t0,t1,'Cap',text]
now=lambda:sum(p['n'] for p in P)/F
def film(a,b):            # a stretch of the film as it is
    a,b=round(a*F),round(b*F);V.append(dict(a=a/F,b=b/F,at=now(),bg=1))
    f=a
    while f<b:
        i=max(k for k in range(len(T0)-1) if round(T0[k]*F)<=f);e=min(b,round(T0[i+1]*F));P.append(dict(id=i,T=f/F,n=e-f,film=1));f=e
def say(a,b,off=0,caps=()):
    V.append(dict(a=a,b=b,at=now()+off,bg=0))
    for x,y,t in caps: C.append([round(now()+off+x-a,3),round(now()+off+y-a,3),'Cap',t])
def pic(i,T,n,**k): P.append(dict(id=i,T=T,n=n,**k))
M={}
film(3.96,15.584);film(105.25,110.9)
M['reveal']=now();film(148.54,150.8)
M['monsters']=now()
say(213.41,216.6,caps=[(213.45,216.45,'बत्तीस दिसंबर में आपका स्वागत है।')]);pic(91,212.6,28,cut=1);pic(88,205.4,40)
M['aatish']=now();say(171.93,173.05,caps=[(171.95,173.2,'पानी है?')]);pic(74,171.92,31)
M['battisi']=now();say(430.15,431.95,caps=[(430.15,431.9,'एक... दे दो।')]);pic(181,430.14,42)
M['scream']=now();pic(205,497.29,26);pic(206,498.6,8);M['glass']=now();pic(207,499.41,13)
M['rule']=now();say(237.5,241.1,caps=[(237.5,238.88,'तेरह बज गए...'),(238.9,241.0,'तो आप कभी थे ही नहीं।')]);pic(102,238.05,30);M['comp']=now();pic(260,629.64,13);M['name']=now();pic(121,283.35,41)
M['run']=now();say(765.60,770.62,caps=[(765.62,766.5,'भागो।'),(766.7,769.15,'मुझे भागते हुए लोग...'),(769.17,770.7,'बहुत पसंद हैं।')]);pic(312,761.9,18)
M['chase']=now()
for i,T,n in((316,772.2,10),(317,773.5,17),(318,774.86,13),(319,775.64,13),(320,776.52,12)): pic(i,T,n)
pic(315,769.06,46);M['black']=now();pic(397,932.3,14);M['title']=now();pic(-1,0,98)
json.dump(dict(pics=P,voice=V,caps=C,marks=M,dur=now()),open('tz/plan.json','w'),ensure_ascii=False)
print('length',now());print({k:round(v,2) for k,v in M.items()});print(len(P),[(p['id'],p['n']) for p in P])
