# scene 7: the ballroom of mirrors, Rosy the bride, Myra's song
from props import *
from film import *
import kit
W0=dict(opt=dict(broken=0));B0=dict(opt=dict(broken=1))
from pl_ball import BM
def B(t,cam,who=(),**k):k.setdefault('opt',dict(broken=0));k['fx']=k.get('fx',[])+[dict(k='flick',a=.16,r=4),dict(k='dust',n=50,c='#ffe8d0')];SH(t,'ball',cam,who,**k)
def X(t,cam,who=(),**k):k.setdefault('opt',dict(broken=1));k['mood']={**BM,**k.get('mood',{})};k['fx']=k.get('fx',[])+[dict(k='dust',n=60,c='#c8d0ff'),dict(k='haze',c='#8090d0',a=.7,sp=5)];SH(t,'ball',cam,who,**k)
GP=dict(dcosta=(-1.9,.2,178),zara=(-1.05,-.1,182),pihu=(-.60,.25,178),myra=(.75,.0,182),veer=(1.6,-.2,176))
def grp5(emo='worried',skip=(),look=(0,0),**k):return [A(n,(x,y),r,emo=emo,mute=1,look=look,**k) for n,(x,y,r) in GP.items() if n not in skip]
RO=(0,3.3)
def rosy(at=RO,rot=170,**k):return A('rosy',at,rot,**{**dict(mute=1,noblink=1,ms=.35,face=dict(open=0)),**k})
B(L(69,-1.6),((-.4,-7.6,1.75),(.1,6,1.75),22),grp5(),zoom=(1.,1.16),spp=5,focus=(0,0,1.6),mood=dict(dist=2.4),fx=[dict(k='fade',a=[(0,0),(.5,1)])])
B(w_(69,'हर',1),((-3.3,-1.0,1.65),(7.2,-1.6,1.9),22),[A('zara',(-.2,-.6),-70,emo='worried',mute=1,look=(20,0)),A('pihu',(-.75,-1.0),-76,emo='fear',mute=1,look=(-14,-6))],zoom=(1.,1.14),pan=(-.03,.04,0,0),focus='zara',spp=5)
B(w_(69,'बस'),on('veer','mcu',az=-26,lens=42,ox=.14),[A('veer',(1.3,2.5),176,emo='worried',mute=1,look=[(0,(0,0)),(.7,(-34,2),.4)])],zoom=(1.,1.10),fs=3.5)
SP=w_(69,'रुका')-w_(69,'मैं',0,-.12)
def late(t,d):return 90 if 0 else 0
B(w_(69,'मैं',0,-.12),((-1.2,.6,1.62),(1.35,6.0,1.58),30),[A('veer',lambda t,d:(-.2+1.15*min(t,SP),3.6),90,walk=lambda t,d:1 if t<SP else .001,emo='worried',mute=1,look=[(0,(0,0)),(SP+.15,(62,0),.35)])],camt=.6,zoom=(1.,1.10),spp=5)
B(w_(69,'और'),on('veer','cu',az=168,el=1,lens=42,ox=.0),[A('veer',(0,4.55) if 0 else (3.2,5.05),0,emo=[(0,'calm'),(1.0,'soft'),(1.9,'plot')],as_=1,mute=1,still=0,ms=.3,look=[(0,(-30,0)),(1.1,'cam' if 0 else (0,0),.25)]) ] if 0 else [A('veer',(3.2,4.3),180,emo='dread',mute=1,look=(0,0))],zoom=(1.,1.14),fs=5)
# Rosy
B(L(70,-.05),on('dcosta','cu',az=14,lens=48),[A('dcosta',(-1.9,.2),178,emo=[(0,'worried'),(.6,'dread')],look=(-20,0),amp=.7)],zoom=(1.,1.10),fs=3)
B(w_(70,'इसी'),((.9,-3.8,1.5),(-.1,4,1.6),30),[rosy()],zoom=(1.,1.22),spp=5,mood=dict(dist=2.2))
B(w_(70,'बारात',0,-.12),on('rosy','ms',az=148,el=3,lens=40),[rosy(add={'spine01':lambda t,d:(0,0,1.5*math.sin(t*1.3))})],zoom=(1.,1.10),fs=3.5)
B(E(70,.12),on('rosy','mcu',az=0,el=-1,lens=40),[rosy(at=(0,2.2),rot=[(0,172),(.25,168),(1.25,0)],look=[(0,(0,0)),(.9,'cam',.5)],tilt=[(0,0),(1.1,16)])],camt=1.,zoom=(1.,1.12),fs=3.5,fx=[dict(k='flick',a=.5,r=8)],kt=(2,6))
B(M('rosy_scream',-.04),on('rosy','cu',az=0,el=-5,lens=26,oz=.25),[rosy(at=(0,2.2),rot=0,look='cam',face=dict(open=[(0,.2),(.16,1.5)]),emo='scream',tilt=lambda t,d:5*math.sin(t*41),lean=[(0,0),(.2,10)],pose='claw',ms=1.5)],camt=.8,zoom=lambda t,d:.80+.34*sst(0,.16,t)+.10*t if 0 else 1+.26*sst(0,.16,t)+.09*t,fx=[dict(k='flash',a=[(0,.9),(.22,0)]),dict(k='shake',a=24),dict(k='red',a=.25)],kt=(2,5))
B(M('rosy_scream',1.05),((-3.2,-2.6,1.6),(.3,2.4,1.5),26),[rosy(at=(0,2.2),rot=8,look=(0,-10),face=dict(open=1.5),emo='scream',pose='claw'),]+[A(n,(x,y),150+10*x,emo='closed',mute=1,lean=14,tilt=8,pose={'R':((-.10,-.10,1.52),(-1,-.1,-.2)),'L':((.10,-.10,1.52),(1,-.1,-.2))}) for n,x,y in (('zara',-.9,-.3),('pihu',-.45,-.1),('veer',1.3,-.3))],zoom=(1.,1.10),fx=[dict(k='shake',a=18),dict(k='flash',a=lambda t,d:.12*(math.sin(t*30)>.6))],spp=5,focus=(.0,1.0,1.5),gl=1)
def shards(n=150,T=.02):
    """all the glass flies into the hall"""
    def pre(an,sh):
        r=np.random.default_rng(6);M_=kit.mirror(.02,.25)
        for i in range(n):
            w=r.integers(3);p=np.array([r.uniform(-7,7),5.8,r.uniform(.6,4.2)]) if w<2 else np.array([math.copysign(7.9,r.normal()),r.uniform(-4,5),r.uniform(.6,4.2)]);v=np.array([r.normal()*1.6,-r.uniform(2.5,9.5),r.uniform(-.5,3.)]) if w<2 else np.array([-math.copysign(r.uniform(2.5,8),p[0]),r.normal()*1.5,r.uniform(-.5,3)])
            s=r.uniform(.05,.30);a=r.uniform(0,6.28);q=[(math.cos(a+b)*s*c,0,math.sin(a+b)*s*c) for b,c in ((0,1),(2.1,.7),(3.9,.9))];o=kit.mesh('fly',q,[(0,1,2)],None,None,M_,kit.C(),0,False);o['live']=1;ax=Vector(r.normal(size=3)).normalized();w_0=r.uniform(3,13)
            sh.setdefault('props',[]).append(dict(fn=lambda t,d,o=o,p=p,v=v,ax=ax,w_0=w_0:setattr(o,'matrix_world',Matrix.Translation(tuple(np.maximum(p+v*t*.75+np.array([0,0,-2.6])*t*t,(-99,-99,.03))))@Matrix.Rotation(w_0*t,4,ax))))
        sh['pv']=lambda t,d:(t*.5,)
    return pre
X(M('mirrors_break',-.02),((.3,-5.2,1.35),(0,3,1.9),22),[A(n,(x,y-1.2),r,emo='closed',mute=1,lean=22,pose={'R':((-.10,-.14,1.50),(-1,-.1,-.2)),'L':((.10,-.14,1.50),(1,-.1,-.2))},plate=1,still=1) for n,(x,y,r) in GP.items()],pre=shards(),zoom=(1.06,1.),fx=[dict(k='flash',a=lambda t,d:.9*math.exp(-t*6)),dict(k='shake',a=lambda t,d:24*math.exp(-t*2.2))],spp=4,kt=(2,3),focus=(0,0,1.5))
# the dark behind the mirrors
X(L(71,-.05),((-.5,-6.6,1.7),(.1,6,1.8),24),[A(n,(x,y),r,emo='worried',mute=1) for n,(x,y,r) in GP.items()],zoom=(1.,1.14),spp=5,mood=dict(dist=2.4),focus=(0,0,1.5))
X(w_(71,'पर'),((-1.2,2.6,1.6),(-3.2,6.1,2.1),26),[],zoom=(1.,1.28),mood=dict(off=1),ex2=lambda t,d:2.1)
def eyes_(n=9,seed=3,c='#ff3a1a',at=(3.2,7.2,1.7)):
    def pre(an,sh):
        r=np.random.default_rng(seed);m=kit.glow(c,9)
        for i in range(n):
            x,y,z=at[0]+r.uniform(-1.0,1.0),at[1]-r.uniform(.8,1.1)*1.05+0,at[2]+r.uniform(-.9,1.2)
            for s in (-1,1):kit.ball('ey',(x+s*.032,y,z),.0085,m,(1,1,1),10,kit.C())
    return pre
X(w_(71,'और'),((1.9,2.0,1.55),(3.2,6.1,1.85),30),[],pre=eyes_(),zoom=(1.,1.20),mood=dict(off=1),ex2=lambda t,d:1.8,fx=[dict(k='mul',a=[(0,.5),(1.2,1.)])])
V2=dict(mute=1,still=1)
X(w_(71,'मेरे',0,-.15),on('veer2','cu',az=0,el=-2,lens=46),[A('veer2',(3.2,5.35),0,emo=[(0,'calm'),(.7,'plot')],look='cam',**V2)],zoom=(1.,1.16),mood=dict(key='#8090ff',ke=5,rim='#ff3418',re=46,rim2='#ff3418',re2=30,fe=.8),fs=4)
X(E(71,.08),on('veer','cu',az=12,lens=52),[A('veer',(3.0,2.6),178,emo='dread',mute=1,look=(0,0))],zoom=(1.,1.08),fs=3)
X(M('fake_flash',-.02),on('naqli','xcu',az=4,el=-4,lens=30,oz=.15),[A('naqli',(3.2,4.9),0,mute=1,noblink=1,look='cam',tilt=-10,face=dict(open=.9),lean=6)],zoom=(1.,1.2),fx=[dict(k='glitch',a=.6),dict(k='shake',a=16),dict(k='red',a=.55),dict(k='flash',a=[(0,.7),(.12,0)])],kt=(2,5))
X(M('fake_flash',.52),on(('veer','zara'),1.0,az=-14,lens=38),[A('veer',(2.7,2.4),176,emo='dread',mute=1,lean=[(0,0),(.3,-9)],look=(0,0),pose=[(0,'low'),(.1,'stop',.3)]),A('zara',(2.0,2.0),166,emo='fear',mute=1,look='veer')],zoom=(1.,1.08),fx=[dict(k='shake',a=5)],fs=4)
# Myra understands
MY=(.9,.4)
X(L(72,-.05),on('myra','cu',az=-14,lens=50,ox=.05),[A('myra',MY,172,emo=[(0,'worried'),(1.6,'cry')],look=[(0,'cam'),(1.0,(18,0),.6)])],pre=lambda an,sh:tear(sh,'myra',.031,1.8,4.0),zoom=(1.,1.10),fs=3)
X(w_(72,'वो'),((1.1,-.6,1.55),(0,3.3,1.25),32),[rosy(rot=22,look=(0,20),face=dict(open=.35),add={'spine01':lambda t,d:(0,4*math.sin(t*1.2),3*math.sin(t*1.2))})],zoom=(1.,1.14),spp=5,mood=dict(dist=2.))
X(L(73,-.05),on(('zara','pihu'),.95,az=20,lens=36),[A('zara',(-.35,-.6),170,emo='fear',look=(-34,0),pose='reachL'),A('pihu',(.18,-.9),176,emo='fear',mute=1,look=(-20,-10))],zoom=(1.,1.08),focus='zara',fx=[dict(k='shake',a=2)],fs=4)
X(L(74,-.05),on('myra','cu',az=10,lens=48),[A('myra',MY,0,emo='stern',look=(14,0),tilt=3)],zoom=(1.,1.10),fs=3)
X(w_(74,'जाओ',0,-.12),((-1.8,4.2,1.9),(1.2,-2.4,1.1),24),[A('myra',(.0,1.6),40,emo='fear',pose=[(0,'low'),(.15,'point',.25)],look=(0,0)),rosy(at=lambda t,d:(-1.1+.12*t,2.5),rot=150,face=dict(open=.6),pose='claw'),A('zara',lambda t,d:(1.9+.5*t,-1.9-.9*t),28,run=1,emo='fear',mute=1),A('pihu',lambda t,d:(1.4+.5*t,-1.5-.9*t),28,run=1,ph=.4,emo='fear',mute=1,look=(0,0)),A('veer',lambda t,d:(2.6+.5*t,-2.4-.9*t),28,run=1,ph=.7,emo='fear',mute=1)],zoom=(1.,1.08),spp=5,focus='myra',mood=dict(dist=2.),fx=[dict(k='shake',a=2)])
# the song
SG=dict(dist=1.7,key='#ffe8d0',ke=26,rim='#b0a0ff',re=40)
X(L(75,-.35),on('myra','ms',az=-16,el=-2,lens=38,ox=.06),[A('myra',(.5,1.0),172,emo='soft',pose='chest',look=(8,-2),face=dict(blink=[(0,0),(.8,0),(1.2,1),(2.6,1),(3.,0)]),add={'spine01':lambda t,d:(0,4*math.sin(t*1.1),3*math.sin(t*1.1))})],mood=SG,zoom=(1.,1.14),fx=[dict(k='fade',a=[(0,0),(.4,1)])],fs=3.5)
X(w_(75,'चाँद'),on('rosy','cu',az=8,el=-1,lens=46),[rosy(at=(0,2.6),rot=10,look=(0,4),face=dict(open=[(0,.7),(1.,.5),(2.8,0)]),add={'spine01':lambda t,d:(0,3*math.sin(t*.9),3*math.sin(t*.9))},tilt=lambda t,d:5*math.sin(t*.9))],mood=SG,zoom=(1.,1.10),fs=3.5)
X(w_(75,'तू'),((2.9,-.7,1.5),(.15,1.75,1.28),34),[rosy(at=(-.05,2.0),rot=-36 if 0 else 20,look='myra',pose=[(0,'low'),(.9,'reach',1.2)],add={'spine01':lambda t,d:(0,2*math.sin(t),2*math.sin(t))}),A('myra',(.45,.95),205,emo='soft',look='rosy',pose=[(0,'chest'),(1.1,'reach',1.2)],add={'spine01':lambda t,d:(0,-2*math.sin(t),2*math.sin(t))})],mood={**SG,'dist':1.8},zoom=(1.,1.14),focus='myra',spp=5,fs=5)
X(w_(75,'दर्द'),on(('veer','zara'),1.0,az=10,lens=38),[A('veer',(2.5,-4.8),170,emo='cry',mute=1,look=(10,0)),A('zara',(1.8,-4.6),166,emo='cry',mute=1,look=(10,0)),A('pihu',(2.15,-4.2),168,emo='cry',mute=1,look=(10,4))],zoom=(1.,1.08),focus='zara',fs=4,spp=5,pre=lambda an,sh:tear(sh,'zara',.03,.5,2.5))
X(E(75,.1),on('myra','cu',az=-6,lens=55),[A('myra',(.5,1.0),186,emo='cry',mute=1,look='cam')],pre=lambda an,sh:tear(sh,'myra',-.031,.05,1.1),mood=SG,zoom=(1.,1.06),fs=3)
X(L(76,-.05),on('rosy','mcu',az=-12,lens=44),[rosy(at=(0,2.2),rot=6,look='cam' if 0 else (4,2),tilt=(6,-4),emo='soft')],mood=SG,zoom=(1.,1.12),fs=3.5)
X(w_(76,'उसने'),((-.75,.75,1.30),(.26,1.50,1.10),46),[rosy(at=(-.15,1.9),rot=36,look='myra',pose={'R':((.06,-.50,1.10),(-.6,.3,-1))}),A('myra',(.55,1.12),212,emo='soft',mute=1,look='rosy',pose={'R':((-.02,-.42,1.12),(-.6,.3,-1))})],mood=SG,zoom=(1.,1.16),focus=(.2,1.5,1.1),fs=5)
X(w_(76,'और',0,-.15),((.8,-3.6,1.6),(.2,2.1,1.5),30),[rosy(at=(-.10,2.2),rot=10,look='cam',ms=0,still=1,pose='low'),A('myra',(.52,2.15),-6,emo=[(0,'cry'),(1.5,'calm')],mute=1,look='cam',ms=.25,pose={'R':((-.34,-.06,.92),(-.6,.5,-.6))})],mood={**SG,'dist':2.},zoom=(1.18,1.),spp=5,focus='myra',ex2=lambda t,d:1-.9*sst(d-1.,d,t),end=L(77,-1.7))
