# scene 1: the radio studio, the warning, the title
from props import *
from film import *
import kit
V=lambda **k:A('veer',(0,0),0,**{**dict(sit=.55,mute=1,look=(0,8)),**k})
def deskphone(k):
    def pre(an,sh):o=make(phone(k,3.4),False);o.matrix_world=frame((0,-.60,.86),(.0,.62,.80),(0,-.8,.62))
    return pre
CP=((.03,-.13,1.20),(0,-.60,.865),42)
SH(0,'studio',((.55,-.35,2.28),(-.02,-2.0,2.47),44),[],zoom=(1.,1.16),fx=[dict(k='mul',a=lambda t,d:(.05 if t<1 else 1. if t<1.1 else .05 if t<1.35 else 1. if t<1.42 else .05 if t<1.6 else 1.)),dict(k='pulse',c='#ff2a14',at=(.5,.45),r=.5,a=lambda t,d:.35 if t>1.6 else 0)])
SH(3.7,'studio',((.62,1.75,1.78),(-.05,-1.3,1.22),25),[V()],zoom=(1.,1.16),focus=(0,-.4,1.3))
SH(w_(0,'phone'),'studio',CP,[],pre=deskphone('s31'),zoom=(1.,1.14),fs=4,fp=(0,-.60,.86),mood=dict(off=1))
SH(w_(0,'एक',0,-.2),'roof',rel('g4',(.52,.20,1.64),(-.10,-.52,1.32),38),[A('g4',(2.0,-5.2),0,pose='phone',emo='grin',look=(-4,16),mute=1)],opt=dict(people=54,free=((2.,-6.5,2.2),)),pre=lambda an,sh:held(sh,make(phone('s1',3.)),'g4','R','eyes',(0,.03,.05),1.25),zoom=(1.,1.10),fs=5,focus=(1.9,-5.6,1.3),fx=[dict(k='flash',a=[(0,.8),(.35,0)],c='#ffd090')],gnear=1.5)
SH(w_(0,'तो',0,-.25),'studio',on('veer','mcu',az=128,el=4,lens=40,ox=.08),[V(look=(0,14))],zoom=(1.02,1.10),fs=3.5,mood=dict(side=-1))
SH(L(1,-.1),'studio',((.14,-.20,1.06),(0,-.60,.865),48),[],pre=deskphone('off'),zoom=(1.,1.1),fs=4,fp=(0,-.60,.86),mood=dict(off=1))
SH(w_(1,'बत्तीस'),'studio',((-.05,-.16,1.16),(0,-.60,.865),44),[],pre=deskphone('s32'),zoom=(1.,1.28),fs=4,fp=(0,-.60,.86),mood=dict(off=1),fx=[dict(k='glitch',a=[(0,1.),(.5,.25)]),dict(k='red',a=[(0,.2),(1.2,.6)])])
SH(w_(1,'तो',0,-.12),'corr',((.15,-7.2,1.55),(0,4,1.35),24),[A('veer',(0,-2.6),180,emo='fear',mute=1,look=(0,0))],zoom=(1.,1.24),fx=[dict(k='flick',a=.55,r=7),dict(k='haze',c='#ff6040',a=1.1)],g='red')
SH(w_(1,'भागते'),'corr',((-.35,-4.9,1.35),(.1,3,1.3),24),[A('myra',lambda t,d:(-.45,-2.6+3.4*t),180,run=1,emo='fear',mute=1,look=[(0,(0,0)),(.5,(50,0),.25)]),A('zara',lambda t,d:(.42,-3.0+3.3*t),180,run=1,ph=.4,emo='fear',mute=1)],camt=.2,zoom=(1.,1.10),fx=[dict(k='shake',a=7),dict(k='flick',a=.5,r=9)],g='red')
SH(w_(1,'उन्हें'),'black',((0,-5.2,1.15),(0,0,1.62),26),[A('battisi',(0,.5),0,ms=.5,mute=1,face=dict(open=[(0,.1),(1.6,.8)]),look='cam',noblink=1),A('aatish',(-1.25,-.1),14,ms=.5,mute=1,look='cam',noblink=1),A('tareekh',(1.25,-.05),-12,ms=.5,mute=1,look='cam',noblink=1),A('rosy',(-2.3,.5),20,ms=.5,mute=1,look='cam',noblink=1),A('compounder',(2.35,.5),-20,ms=.5,mute=1,look='cam',noblink=1)],mood=dict(ke=5,re=90,re2=80,fe=1.,dist=3.,ks=1.2),zoom=(1.,1.20),fx=[dict(k='haze',c='#c03020',a=1.6),dict(k='red',a=[(0,.1),(1.8,.5)])],focus=(0,.3,1.8),g='red')
def bigclock(h,m,z=1.6,R=.95,e=.0,n13=True):
    def pre(an,sh):o=make(clock(R,e,n13,0),False);o.location=(0,0,z);hands(sh,R,(0,0,z),h,m)
    return pre
SH(M('title'),'black',((0,-4.3,1.55),(0,0,1.62),40),[],opt=dict(floor=0),pre=bigclock(lambda t,d:-.02*t,lambda t,d:-.22*t),mood=dict(off=0,key='#ff4a30',ke=70,re=60,fe=3,dist=2.,side=-1),focus=(0,-.2,1.6),zoom=(1.0,1.12),fx=[dict(k='mul',a=.42),dict(k='red',a=.35),dict(k='haze',c='#ff4028',a=1.2),dict(k='embers',n=34),dict(k='pic',f=S+'b3/caps/title.png',a=[(.05,0),(.5,1),(2.9,1),(3.4,0)]),dict(k='flash',a=[(0,1.),(.3,0)],c='#ff6040')],nocap=1,par=1)
SH(L(2,-.1),'studio',on('veer','cu',az=152,el=3,lens=55,ox=-.06),[V(look=(0,4))],zoom=(1.,1.10),fs=3)
SH(w_(2,'और'),'studio',((.62,-.36,1.06),(-.02,-.84,.83),48),[],zoom=(1.02,1.12),pan=(-.06,.06,0,0),fs=3.5,fp=(.15,-.72,.83),mood=dict(off=1),fx=[dict(k='pulse',c='#40ff90',at=(.3,.5),r=.16,a=.3),dict(k='pulse',c='#ff4020',at=(.72,.42),r=.14,a=.3)])
SH(w_(2,'आज'),'studio',((.20,.06,1.30),(.02,-.42,1.20),50),[],hide=('chair',),zoom=(1.,1.14),fs=2.8,fp=(.03,-.37,1.2),mood=dict(off=1),fx=[dict(k='pulse',c='#ff2a14',at=(.5,.15),r=.3,a=.35)])
SH(w_(2,'पिछले'),'black',((.5,-2.6,1.9),(0,0,1.6),50),[],opt=dict(floor=0),pre=bigclock(lambda t,d:-.10*t,lambda t,d:-1.3*t,n13=False),mood=dict(key='#ffc880',ke=60,re=50,rim='#ff9040',fe=5,dist=2.),focus=(0,-.2,1.6),zoom=(1.,1.16),fx=[dict(k='dust',n=70,c='#ffe0b0'),dict(k='flash',a=[(0,.5),(.3,0)],c='#ffc080')],g='dial',par=1)
SH(w_(2,'होटल',0,-.15),'street',((2.6,-24,1.3),(-.3,10,12.5),20),[],zoom=(1.18,1.02),pan=(0,0,.05,-.06),mood=dict(off=1),fx=[dict(k='haze',c='#a070ff',a=.8)],g='party')
SIX=dict(dcosta=(-2.1,.25,10),zara=(-1.25,0,6),pihu=(-.52,-.35,3),myra=(.25,.05,-2),kartik=(1.15,-.05,-6),veer=(2.0,.15,-12))
def sixb(emo='calm',only=None,**k):return [A(n,(x,y),r,emo=emo,mute=1,**k) for n,(x,y,r) in SIX.items() if not only or n in only]
SM=dict(key='#ffe8c8',ke=60,re=60,re2=50,fe=5,dist=3.2,ks=1.2)
SH(L(3),'black',((0,-6.0,1.0),(0,0,1.16),34),sixb(),mood=SM,focus=(0,0,1.5),zoom=(1.,1.10),fx=[dict(k='haze',c='#90a0ff',a=1.),dict(k='fade',a=[(0,0),(.35,1)])])
SH(w_(3,'ये'),'black',on(('zara','pihu','myra'),1.05,az=0,el=2,lens=42),sixb('worried',('zara','pihu','myra','dcosta'),look='cam'),mood={**SM,'dist':2.},zoom=(1.04,1.16),focus='pihu',fs=5.6)
SH(w_(3,'हम',1,-.12),'black',on('kartik','mcu',az=-8,lens=46,ox=.05),sixb('smile',('kartik',),look='cam'),mood={**SM,'dist':1.6},zoom=(1.,1.18),al=lambda t,d:1 if t<.55 else 0 if t>d-1 else .25+.75*((int(t*14)*37%11)/11),fx=[dict(k='glitch',a=lambda t,d:.9 if .5<t<d-.9 else 0),dict(k='haze',c='#90a0ff',a=1.)],end=M('title',22.15))
