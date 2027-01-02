# scene 5: no lift any more, endless stairs, a voice from below
from props import *
from film import *
import kit,pl_stairs as ZS
TR,RI=ZS.TR,ZS.RI;X=ZS.N*TR/2;FL=ZS.N*RI
def st(u,lane=0.):return (-X+u*TR,-.85+lane,max(0,u)*RI)
def climb(u0,v=1.25,lane=0.):return lambda t,d:st(u0+v*t,lane)
HZ=[dict(k='haze',c='#80b0a8',a=.9)]
def Z(t,cam,who=(),**k):k['fx']=k.get('fx',[])+HZ;SH(t,'stairs',cam,who,**k)
def tc(n='veer',off=(0,0)):   # the torch in Veer's hand
    return lambda an,sh:held(sh,make(torch),n,'R','fwd',(.0,.02,.02,-.05),1.15)
W={'walk':.85,'mute':1}
def up(n,u,lane=0,v=1.25,rot=90,**k):return A(n,climb(u,v,lane),rot,**{**W,'emo':'worried',**k})
TP={'R':((-.17,-.44,1.24),(-.6,.5,-.8))}
# the lift is gone
SH(E(52,.5),'park',((.5,5.6,1.6),(0,13,1.35),26),[A('dcosta',(-1.3,9.4),172,emo='worried',mute=1),A('zara',(-.65,9.0),176,emo='worried',mute=1),A('pihu',(-.15,8.7),180,emo='worried',mute=1),A('myra',(.5,9.1),184,emo='worried',mute=1),A('veer',(1.15,9.3),188,emo='worried',mute=1,pose=TP)],opt=dict(veh=0,lift=0),pre=tc(),zoom=(1.,1.12),spp=5,focus=(0,9.2,1.6),mood=dict(dist=2.6,torch=((1.0,9.6,1.5),(0,13.2,1.3),700,46)),fx=[dict(k='fade',a=[(0,0),(.35,1)]),dict(k='haze',c='#90c0b0',a=.7)])
SH(w_(53,'वहाँ'),'park',on('veer','mcu',az=-50,lens=36,ox=-.14),[A('veer',(-.15,12.35),178,emo=[(0,'worried'),(.8,'dread')],mute=1,look=(0,0),pose={'L':((.20,-.56,1.44),(.6,.2,-1),(-30,0,0)),**TP})],opt=dict(veh=0,lift=0),pre=tc(),zoom=(1.,1.10),mood=dict(torch=((.3,11.4,1.5),(0,13.2,1.45),300,50)),fs=4)
# we climb
TL_=dict(torch=((-.9,-1.0,2.6),(3.6,-.5,3.3),900,46))
Z(w_(53,'हम'),((-3.35,-.60,1.25),(.2,-.95,1.75),22),[up('veer',6.6,0,pose=TP,rot=90),up('myra',4.6,.22,ph=.3),up('zara',3.,-.18,ph=.6),up('pihu',1.9,.25,ph=.1),up('dcosta',.2,-.1,ph=.45)],pre=tc(),zoom=(1.,1.08),spp=5,focus='zara',mood=dict(torch=((-.3,-1.0,3.3),(3.6,-.6,3.0),900,46)))
TD=lambda a,b,e=260,g=40:dict(off=1)
def dr(t,cam,**k):Z(t,cam,[],zoom=(1.,1.14),fx=[dict(k='torch',at=(.5+k.pop('tx',0),.46),r=.40,a=.85),dict(k='flash',a=[(0,.5),(.2,0)])]+k.pop('f',[]),**k)
dr(w_(53,'एक',0,-.08),((X+.2,.15,FL+1.6),(X+1.78,0,FL+1.55),30),pre=lambda an,sh:kit.spot((X+.1,0,FL+1.6),(X+1.78,0,FL+1.6),'#eaf4ff',260,50))
dr(w_(53,'दो',0,-.08),((X+.75,-.1,FL+1.3),(X+.95,1.63,FL+1.62),30),roll=6,tx=-.05,pre=lambda an,sh:kit.spot((X+.7,-.2,FL+1.5),(X+.9,1.63,FL+1.6),'#eaf4ff',260,50))
dr(w_(53,'दस',0,-.08),((-X-.35,.12,2*FL+1.7),(-X-1.78,0,2*FL+1.62),36),roll=-7,tx=.04,f=[dict(k='red',a=.35)],pre=lambda an,sh:kit.spot((-X-.3,0,2*FL+1.7),(-X-1.78,0,2*FL+1.6),'#eaf4ff',260,50))
Z(w_(53,'हर'),((2.55,-.30,4.25),(-1.2,-.75,1.3),20),[up('veer',9.4,.1,pose=TP,emo='dread',look=[(0,(0,-10)),(1.2,(-30,-14))]),up('myra',7.4,.2,ph=.3),up('zara',5.6,-.15,ph=.6),up('pihu',4.1,.22,ph=.1),up('dcosta',2.3,-.1,ph=.45)],pre=tc(),zoom=(1.,1.08),spp=5,focus='veer',mood=dict(torch=((.5,-.7,3.4),(3.,-.9,3.2),500,46)))
# somebody calls
DK=dict(k='torch',at=(.5,.56),r=.42,a=.9)
Z(L(54,-.05),((1.9,-.12,3.9),(-2.6,-.45,-.9),24),[],zoom=(1.,1.35),fx=[DK],mood=dict(off=1))
Z(w_(54,'किसी'),on('veer','cu',az=-10,lens=44),[A('veer',st(9),90,emo=[(0,'worried'),(.5,'dread')],mute=1,look=[(0,(0,0)),(.4,(-55,8),.35),(1.3,(-40,16))],pose=TP)],camt=.7,zoom=(1.,1.14),fs=3.2)
GH=dict(key='#9ac8ff',ke=26,rim='#70b0ff',re=60,rim2='#4060ff',re2=50,fill='#4060a0',fe=3)
gho=lambda **k:A('kartik',(-X-.75,-.75),90,**{**dict(emo='cry',mute=1,ms=.6,look='cam',face=dict(open=lambda t,d:.12+.35*abs(math.sin(t*5.1)*math.sin(t*2.3)),blink=.15),drop=('box','glass','ring','rec','cst')),**k})
AL=lambda a:(lambda t,d:a*(1-.35*((int(t*9)*37%11)/11)))
GF=[dict(k='sat',a=.55),dict(k='haze',c='#70a0d0',a=1.6)]
Z(L(55,-.25),((1.4,-.55,3.5),(-X-.7,-.8,1.15),38),[gho()],al=AL(.8),zoom=(1.,1.35),mood={**GH,'dist':1.8},fx=[dict(k='torch',at=(.5,.5),r=.36,a=.9)]+GF)
Z(w_(55,'मुझे'),on('kartik','ms',az=-6,el=8,lens=38),[gho(pose={'R':((.10,-.24,1.20),(-.8,.1,-.7)),'L':((-.10,-.28,1.16),(.8,.1,-.7))},add={'spine03':lambda t,d:(4,0,1.5*math.sin(t*26))})],al=AL(.9),zoom=(1.,1.16),mood=GH,fx=GF)
Z(L(56,-.05),on('myra','cu',az=14,lens=48,ox=-.05),[A('myra',st(7,.15),90,emo='fear',look=[(0,(-50,10)),(1.3,(40,-8),.4)])],zoom=(1.,1.10),fs=3.2)
Z(L(57,-.05),on('veer','cu',az=-14,lens=48,ox=.05),[A('veer',st(9),90,emo=[(0,'worried'),(1.2,'stern')],look=[(0,(-36,10)),(1.1,(0,0),.5)],pose=TP)],zoom=(1.,1.08),fs=3.2)
Z(w_(57,'पीछे'),((-2.3,-.45,1.9),(1.6,-.95,2.75),24),[up('veer',9.8,0,pose=TP,emo='stern'),up('myra',8.,.2,ph=.3),up('zara',6.4,-.18,ph=.6),up('pihu',5.2,.24,ph=.1,look=[(0,(0,0)),(.9,(56,10),.4)]),up('dcosta',3.6,-.1,ph=.45)],pre=tc(),zoom=(1.,1.10),spp=5,focus='pihu',mood=dict(torch=((1.,-1.0,3.8),(3.6,-.6,3.4),700,46)))
Z(L(58,-.2),on('kartik','cu',az=-5,el=6,lens=52),[gho(tilt=(0,8))],al=lambda t,d:AL(.92)(t,d)*(1-sst(d-1.1,d,t)),pre=lambda an,sh:(tear(sh,'kartik',.032,.5,2.4),tear(sh,'kartik',-.030,1.3,3.2)),zoom=(1.,1.18),mood=GH,fx=GF,fs=4)
Z(L(59,-.05),((-X-1.55,-.35,1.25),(1.2,-.95,2.1),22),[up('veer',11.4,0,pose=TP,emo='stern',v=1.),up('myra',9.6,.2,ph=.3,v=1.),up('zara',8.2,-.18,ph=.6,v=1.),up('pihu',7.,.24,ph=.1,v=1.),up('dcosta',5.4,-.1,ph=.45,v=1.)],pre=tc(),zoom=(1.,1.06),spp=5,focus='dcosta',mood=dict(torch=((1.5,-1.0,4.),(3.6,-.6,3.8),700,46)))
Z(w_(59,'और'),((.9,-.45,3.1),(-X-.75,-.75,1.05),42),[gho(pose=[(0,'reach'),(1.4,'low',1.2)])],al=lambda t,d:AL(.85)(t,d)*(1-sst(d*.5,d,t)),zoom=(1.12,1.),mood={**GH,'dist':1.8},fx=[dict(k='torch',at=([(0,.5),(2.6,.9)],[(0,.5),(2.6,.05)]),r=.38,a=.93)]+GF,end=E(59,.55))
