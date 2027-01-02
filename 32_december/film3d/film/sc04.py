# scene 4: the parking, the frozen city, the gate, Madam Tareekhan
from props import *
from film import *
import kit,dog
def PK(t,cam,who=(),**k):k.setdefault('fx',[]);k['fx']=k['fx']+[dict(k='flick',a=.35,r=8),dict(k='haze',c='#90c0b0',a=.6)];SH(t,'park',cam,who,**k)
def CA(t,cam,who=(),out='street',**k):k.setdefault('opt',dict(out=out));k.setdefault('occ',1);SH(t,'car',cam,who,**k)
def S(t,cam,who=(),pg=18,pv=1.,**k):
    k.setdefault('opt',dict(jam=1));k.setdefault('fx',[]);k['fx']=k['fx']+([dict(k='pages',n=pg,v=pv)] if pg else [])+[dict(k='haze',c='#8fc8e0',a=.6,sp=4)];SH(t,'street',cam,who,**k)
def run_(n,x,y,v=3.4,ph=0,**k):return A(n,lambda t,d:(x,y-v*t),0,run=1,ph=ph,emo='fear',mute=1,**k)
WH={'R':((-.15,-.30,.90),(-.8,.1,-.7)),'L':((.15,-.30,.90),(.8,.1,-.7))}
def drv(**k):return A('kartik',(-.40,.06),0,**{**dict(sit=.56,pose=WH,drop=('hat','pom','cst'),mute=1,emo='stern',look=(0,2)),**k})
def psg(**k):return A('veer',(.40,.06),0,**{**dict(sit=.54,pose={'L':((.13,-.26,.74),(.8,.1,-.6)),'R':((-.11,-.25,.72),(-.8,.1,-.6))},mute=1,emo='worried',look=(0,2)),**k})
def bk(only=('zara','pihu','myra')):return [A(n,(x,.98),0,sit=.54,mute=1,emo='fear',look=l,pose={'L':((.15,-.30,.62),(.8,.1,-.6)),'R':((-.15,-.30,.62),(-.8,.1,-.6))}) for n,x,l in (('zara',-.50,(12,0)),('pihu',.0,(0,0)),('myra',.48,(-14,0))) if n in only]
PK(E(34,.95),((-1.5,1.2,1.0),(.3,12,1.25),24),[run_('dcosta',-.9,10.6,ph=0),run_('kartik',.55,8.6,ph=.3),run_('veer',-.1,9.3,ph=.6),run_('myra',-.5,8.2,ph=.15),run_('zara',1.05,9.7,ph=.5),run_('pihu',.8,7.7,ph=.8)],zoom=(1.,1.08),focus='veer',spp=5,mood=dict(dist=2.5),fx=[dict(k='shake',a=5),dict(k='fade',a=[(0,0),(.3,1)])])
PK(L(35,-.1),((-2.6,-12.2,.75),(.1,-5.5,.85),26),[],zoom=(1.,1.16),fx=[dict(k='shake',a=3),dict(k='pulse',c='#ffe8b0',at=(.5,.6),r=.3,a=.35)])
CA(w_(35,'कार्तिक'),((.10,-1.45,1.42),(-.10,.5,1.10),24),[drv(add={'spine03':lambda t,d:(0,0,3*math.sin(t*5))}),psg(emo='fear',look=[(0,(0,2)),(1.4,'kartik')])]+bk(('pihu',)),out='park',zoom=(1.02,1.10),fx=[dict(k='shake',a=4),dict(k='streak',v=1.7)],focus='kartik')
def go_(c0,v,rot=0,x=-1.7):
    import pl_street as ST
    def pre(an,sh):e=ST.car('#a0121a',0,(0,0),1);[o.__setitem__('live',1) for o in e.children];kit.C();moving(sh,e,lambda t,d:Matrix.Translation((x,c0+v*t,0))@Matrix.Rotation(math.radians(rot),4,'Z'),1.)
    return pre
S(w_(35,'बाहर',0,-.12),((1.4,-5.5,2.6),(-.8,-30,1.),22),[],pg=0,pre=go_(-12,-6.5),zoom=(1.,1.14),mood=dict(off=1),fx=[dict(k='flash',a=[(0,.5),(.3,0)],c='#bfe4ff')],focus=(-1.7,-20,1))
def put_(f,at,rot=0,sc=1.):
    def pre(an,sh):e=make(f,False);e.location=at;e.rotation_euler=(0,0,math.radians(rot));e.scale=(sc,)*3
    return pre
S(w_(35,'छलाँग',0,-.12),((-2.1,-12.3,.95),(-.3,-10.35,1.10),30),[],pg=0,pre=put_(dog.dog,(-.3,-10.2,.42),-62,1.1),zoom=(1.,1.14),pan=(-.02,.03,0,0),focus=(-.5,-10.6,1.3),mood=dict(key='#e0f0ff',ke=90,re=80,re2=70,fe=12,dist=2.),fs=4)
S(w_(35,'प्याली',0,-.12),((6.35,-15.5,1.22),(7.1,-14.1,1.14),46),[],pg=0,pre=put_(dog.tea,(7.1,-14.1,1.0),-28),zoom=(1.,1.20),focus=(7.05,-14.2,1.15),mood=dict(key='#ffe0c0',ke=24,re=40,re2=40,fe=4,dist=1.1),fs=3.5)
# the same gate, again and again
S(L(36,-.02),((.9,-30,2.0),(-.1,0,4.2),26),[],pg=0,pre=go_(-22,6.,180,-.4),zoom=(1.,1.12),mood=dict(off=1),focus=(0,-10,2))
S(w_(36,'होटल',0,-.12),((-1.5,-7.5,1.1),(.2,8,7.2),20),[],pg=0,zoom=(1.,1.18),mood=dict(off=1),fx=[dict(k='pulse',c='#ffe8b0',at=(.5,1.),r=.5,a=.3)])
CA(w_(36,'हम',0,-.12),((-.02,-1.30,1.34),(0,.5,1.16),25),[drv(emo='dread',look=(3,-6)),psg(emo='dread',look=(-3,-6))]+bk(),zoom=(1.,1.10),focus='kartik',fx=[dict(k='pulse',c='#9ad0f0',at=(.5,.3),r=.5,a=.25)])
def gt(t,x,y,z,fl,**k):S(t,((x,y,z),(x*.1,0,3.6),fl),[],pg=0,mood=dict(off=1),zoom=lambda t_,d:1+.75*(t_/d)**2,fx=[dict(k='shake',a=9),dict(k='glitch',a=[(0,.9),(.3,.1)]),dict(k='pulse',c='#ffe8b0',at=(.5,1.),r=.5,a=.35)]+k.pop('f',[]),**k)
gt(w_(36,'तीन',0,-.05),2.6,-19,1.1,20);gt(w_(36,'तीनों',0,-.45),-2.8,-15,1.9,20,roll=-7);gt(w_(36,'वही',1,-.12),0,-12,.8,20,f=[dict(k='red',a=[(0,0),(.6,.55)])])
# it snows paper
Y=-9.5
S(E(36,.5),on('myra','mcu',az=-18,el=-7,lens=38,ox=.06,oz=-.08),[A('myra',(0,Y),0,emo='wonder',look=[(0,(-8,-30)),(1.,(6,-24))],pose=[(0,'low'),(.3,{'R':((-.18,-.44,1.50),(-.6,.2,-1),(60,0,0))},.9)])],zoom=(1.,1.10),fs=3.5,pg=26)
def F5(emo='worried',skip=(),look=None,**k):return [A(n,(x,Y+y),r,emo=emo,mute=1,**({'look':look} if look else {}),**k) for n,x,y,r in (('dcosta',-1.75,.2,14),('zara',-1.0,0,10),('pihu',-.42,-.25,4),('myra',.25,.1,-4),('veer',1.55,0,-14)) if n not in skip]
def parked(an,sh):import pl_street as ST;ST.car('#a0121a',150,(3.0,Y+2.6),1)
S(L(38,-.05),((.35,Y-5.2,1.35),(.1,Y,1.35),28),F5('wonder',look=(0,-24))+[A('kartik',(.9,Y-.1),-8,emo='grin',mute=1,pose={'R':((-.28,-.50,1.62),(-.8,.2,-.8))},look=(-10,-22))],pre=[vl:=lambda an,sh:held(sh,make(vlog),'kartik','R','fwd',(.03,.05,.02),1.25),parked],zoom=(1.,1.12),spp=5,focus='myra',pg=34,mood=dict(dist=2.4))
def onepage(name,t0,t1,w=.34):return lambda an,sh:fading(sh,name,at=(0,Y,1.50),front=(.12,-1,.05),w=w,t0=t0,t1=t1)
S(w_(38,'वो'),((.05,Y-.95,1.50),(.0,Y,1.425),44),[],pre=onepage('सुनीता|राव',90,99),zoom=(1.,1.12),fs=4,focus=(0,Y,1.5),mood=dict(key='#fff0dc',ke=16,re=20,re2=24,fe=5,dist=1.),pg=14)
S(w_(38,'और'),((.0,Y-.72,1.50),(.0,Y,1.46),50),[],pre=onepage('सुनीता|राव',.6,2.9),zoom=(1.,1.22),fs=4,focus=(0,Y,1.5),mood=dict(key='#fff0dc',ke=14,re=20,re2=24,fe=4,dist=1.),pg=12,fx=[dict(k='dust',n=90,c='#302820')])
TK=(0,Y+4.5)
S(E(38,.35),((.5,Y-3.6,1.2),(0,Y+4.5,1.5),34),[A('tareekh',TK,0,ms=.4,mute=1,noblink=1,look='cam',pose='low')],zoom=(1.,1.30),fx=[dict(k='flash',a=[(0,.7),(.3,0)]),dict(k='shake',a=[(0,10),(.8,0)]),dict(k='flick',a=.5,r=9)],mood=dict(key='#dff0ff',re=70,re2=70,dist=2.2),pg=34)
S(L(39,-.05),on('kartik','ms',az=-24,lens=36,ox=.08),[A('kartik',(0,Y),0,emo='grin',pose='cam',look=[(0,(-6,2)),(1.2,'cam',.3)]),A('veer',(.95,Y+.5),-20,emo='fear',mute=1,look='kartik')],pre=lambda an,sh:held(sh,make(vlog),'kartik','R','fwd',(.03,.05,.02),1.25),zoom=(1.,1.08),focus='kartik',fs=4,pg=16)
S(L(40,-.05),on('veer','mcu',az=12,lens=40),[A('veer',(.95,Y+.5),-40,emo=[(0,'fear'),(.6,'angry')],look='cam',pose='reachL',lean=(0,10))],zoom=(1.,1.10),fx=[dict(k='shake',a=4)],fs=3.5,pg=14)
T_=dict(ms=.45,noblink=1,look='cam')
S(L(41,-.05),on('tareekh','ms',az=-8,el=-2,lens=36),[A('tareekh',(0,Y+1.5),0,pose=[(0,'low'),(.6,'chest',1.)],tilt=(-6,6),**T_)],zoom=(1.,1.14),pg=26)
S(w_(41,'जन्म'),on(('tareekh','kartik'),1.4,az=168,el=2,lens=40,ox=.05) if 0 else ((.52,Y-1.35,1.85),(-.10,Y+1.6,1.48),42),[A('kartik',(.25,Y-.35),180,emo='fear',mute=1,look='tareekh',drop=('box','glass','ring','rec')),A('tareekh',(-.25,Y+1.6),6,ms=.45,noblink=1,look='kartik',pose=[(0,'chest'),(1.,'reach',1.1)])],zoom=(1.,1.10),focus='tareekh',pg=20)
S(w_(41,'अच्छा'),on('tareekh','cu',az=10,el=-3,lens=56),[A('tareekh',(0,Y+1.5),0,tilt=[(0,0),(2.2,15)],**T_)],zoom=(1.,1.18),fs=3.5,pg=10)
S(L(42,-.05),on('kartik','cu',az=-10,lens=42),[A('kartik',(0,Y),0,emo=[(0,'worried'),(1.2,'fear')],look=[(0,(6,0)),(2.2,(-6,0),.2)],tilt=lambda t,d:3*math.sin(t*6)*(t>1.5))],zoom=(1.,1.12),fx=[dict(k='shake',a=[(0,0),(3,4)])],fs=3.5,pg=16)
def pg_hand(an,sh):held(sh,make(page(pagepic('कार्तिक|मेहरा','14','मार्च','km'),.20)),'tareekh','R','cam',(.02,.10,.06),1.)
S(L(43,-.05),on('tareekh','ms',az=12,el=0,lens=38),[A('tareekh',(0,Y+1.5),0,pose=[(0,{'R':((-.02,-.17,1.14),(-.8,.2,-.7))}),(.8,{'R':((-.16,-.46,1.40),(-.7,.2,-.8))},1.)],tilt=8,**T_)],pre=pg_hand,zoom=(1.,1.10),pg=20)
TR=M('rip')-w_(43,'और',0,-.45)-.05
S(w_(43,'और',0,-.45),((.03,Y-.80,1.53),(0,Y,1.49),46),[],pre=lambda an,sh:ripping(sh,'कार्तिक|मेहरा','14','मार्च',(0,Y,1.50),(.08,-1,.03),.34,TR),zoom=(1.,1.08),fs=5,focus=(0,Y,1.5),mood=dict(key='#fff0dc',ke=16,re=24,re2=24,fe=5,dist=1.),fx=[dict(k='shake',a=lambda t,d:10*math.exp(-(t-TR)*3) if t>TR else 0)],kt=(1,8),pg=10)
S(M('kartik_gone',-.42),on('kartik','ms',az=0,el=0,lens=34),[A('kartik',(0,Y),0,emo='dread',mute=1,look='cam',pose={'R':((-.20,-.36,1.30),(-.8,.2,-.7)),'L':((.20,-.36,1.30),(.8,.2,-.7))})],al=lambda t,d:1 if t<.42 else 0,zoom=(1.,1.06),fx=[dict(k='pburst',t=.42,at=(.5,.62),n=90),dict(k='flash',a=lambda t,d:.75*math.exp(-(t-.42)*9) if t>=.42 else 0),dict(k='shake',a=lambda t,d:16*math.exp(-(t-.42)*5) if t>=.42 else 0)],pg=12)
def fallen(an,sh):e=make(vlog,False);e.scale=(1.6,)*3;e.location=(0,Y,.085);e.rotation_euler=(math.radians(4),math.radians(7),math.radians(24));r=np.random.default_rng(4);[setattr(o,'rotation_euler',(0,0,a)) for o,a in [(kit.card((r.uniform(-.6,.6),Y+r.uniform(-.3,.9),.006+.001*i),.12,.155,(r.normal()*.1,r.normal()*.1,1),kit.pic(pagepic('कार्तिक|मेहरा' if i==2 else '','%d'%(i*3+2),'मार्च','fl%d'%i),.8)),0) for i in range(14)] if 0]
S(M('kartik_gone',.62),((-.25,Y-1.05,.30),(.0,Y,.10),40),[],pre=fallen,zoom=(1.,1.14),fs=3.2,focus=(0,Y-.05,.1),mood=dict(key='#e0f0ff',ke=22,re=34,re2=34,fe=4,dist=1.),fx=[dict(k='pulse',c='#ff2a1a',at=(.56,.42),r=.07,a=lambda t,d:.9 if (t*1.1)%1<.5 else 0)],pg=6,pv=.4)
# nobody remembers
S(L(44,-.05),on('myra','ms',az=-20,lens=38,ox=.06),[A('myra',(-.2,Y),0,emo='soft',pose={'R':((-.10,-.36,1.18),(-.8,.3,-.7)),'L':((.10,-.36,1.16),(.8,.3,-.7))},look=[(0,(-4,28)),(1.,(30,0))])],pre=lambda an,sh:held(sh,make(vlog),'myra','R','cam',(.03,.03,-.06),1.25),zoom=(1.,1.08),fs=4,pg=6,pv=.3)
S(L(45,-.05),on('veer','mcu',az=14,lens=42,ox=-.06),[A('veer',(.6,Y),-16,emo='soft',look=[(0,(-34,6)),(1.2,(-10,0))],pose=[(0,'low'),(.3,{'R':((-.26,-.34,1.24),(-.8,.2,-.7),(0,0,-60))},.4)])],zoom=(1.,1.08),fs=4,pg=6,pv=.3)
S(L(46,-.05),on('pihu','cu',az=-10,el=3,lens=50),[A('pihu',(-.1,Y-.2),0,emo=[(0,'worried'),(1.2,'cry')],look=[(0,(-20,-16)),(1.4,(24,-16))])],pre=lambda an,sh:tear(sh,'pihu',.03,1.2,3.2),zoom=(1.,1.10),fs=3.2,pg=6,pv=.3)
def turned(an=None,sh=None):pass
S(w_(46,'आप'),((.2,Y-4.3,1.5),(-.1,Y,1.28),30),F5('calm',('pihu',),look='pihu')+[A('pihu',(-.30,Y-.9),-160,emo='cry',as_=1,look=(0,-14),pose='point')],zoom=(1.,1.08),pre=parked,mood=dict(dist=2.3),pg=8,pv=.3,spp=5,focus='veer')
S(L(47,-.1),on('veer','cu',az=-8,lens=52),[A('veer',(.6,Y),-10,emo='soft',look='cam',tilt=(0,10))],zoom=(1.,1.10),fs=3,pg=4,pv=.3)
S(L(48,-.05),((.1,Y-5.,1.5),(0,Y,1.25),30),F5('calm',look='cam',ms=.5),zoom=(1.,1.12),pre=parked,mood=dict(dist=2.4),pg=7,pv=.25,spp=5,focus='myra',fx=[dict(k='sat',a=(1.,.7))])
S(w_(48,'और'),((.7,Y-3.6,1.5),(.65,Y,1.35),34),[A(n,(x,Y+y),r,emo='calm',mute=1,still=1,plate=1,look='cam') for n,x,y,r in (('pihu',-.42,-.25,4),('myra',.25,.1,-4),('veer',1.55,0,-14))]+[A('kartik',(.92,Y+.15),-4,emo='cry',mute=1,look='cam',ms=.6)],al=lambda t,d:.42*math.sin(math.pi*min(1,t/d))*(.55+.45*((int(t*11)*37%11)/11)),zoom=(1.,1.20),focus='kartik',pg=6,pv=.25,fx=[dict(k='glitch',a=[(0,0),(1.2,.25)]),dict(k='sat',a=.7)],mood=dict(dist=2.))
# back in the studio
N=lambda **k:A('veer',(0,0),0,**{**dict(sit=.55,mute=1,look=(0,8)),**k})
SH(L(49,-.05),'studio',((-.75,1.55,1.60),(.05,-1.2,1.25),27),[N()],zoom=(1.,1.10),focus=(0,-.4,1.3))
def camdesk(an,sh):e=make(vlog,False);e.scale=(1.35,)*3;e.location=(-.62,-.66,.815);e.rotation_euler=(0,0,math.radians(150))
SH(w_(49,'तो'),'studio',((-.52,-.10,.98),(-.62,-.66,.82),46),[],hide=('chair',),pre=camdesk,zoom=(1.,1.16),fs=3.5,focus=(-.62,-.60,.84),mood=dict(key='#ffd0a0',ke=6,re=14,re2=10,fe=1.5,dist=.9),fx=[dict(k='dust',n=40)])
SH(w_(49,'अच्छा'),'studio',on('veer','cu',az=146,el=2,lens=55,ox=-.05),[N(look=[(0,(0,6)),(1.2,(-34,4),1.2)])],zoom=(1.,1.14),fs=3,ex2=lambda t,d:1-.6*sst(d-1.2,d,t))
# the clock tower
S(L(50,-.05),on('dcosta','mcu',az=-12,lens=42),[A('dcosta',(-.4,Y),6,emo='stern',look=[(0,'cam'),(1.3,(-12,-14))])],zoom=(1.,1.08),fs=3.5,pg=6,pv=.3)
S(w_(50,'घंटाघर'),((-1.,-11,1.6),(0,31,76),58),[],pg=5,pv=.3,mood=dict(off=1),zoom=(1.,1.35),opt=dict(jam=1,n13=1))
S(w_(50,'तेरह'),on(('dcosta','veer'),1.05,az=16,el=0,lens=40),[A('dcosta',(-.4,Y),4,emo='stern',look='veer',pose=[(0,'low'),(.5,{'R':((-.10,-.34,1.24),(-.8,.2,-.7))},.4)]),A('veer',(.52,Y+.12),-30,emo='worried',mute=1,look='dcosta')],zoom=(1.,1.10),fs=4,pg=6,pv=.3)
S(L(51,-.05),on('zara','cu',az=-16,lens=52,ox=.05),[A('zara',(-.6,Y),0,emo='stern',look=(-16,2),tilt=4)],zoom=(1.,1.08),fs=3,pg=4,pv=.3)
S(L(52,-.35),on('dcosta','cu',az=10,lens=56),[A('dcosta',(-.4,Y),0,emo=[(0,'calm'),(1.3,'plot')],look=[(0,(22,0)),(1.1,(-4,0),.6)],face=dict(shut=[(0,0),(1.6,.3)]))],zoom=(1.,1.16),fs=3,pg=4,pv=.3,end=E(52,.5))
