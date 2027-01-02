# scene 12: the studio again. Who is telling this story?
from props import *
from film import *
import kit
HB=('wband',)
V=lambda n='veer2',rot=0,**k:A(n,(0,0),rot,**{**dict(sit=.55,ms=.5,emo='calm',look=(0,2),drop=HB),**k})
RX=dict(rim='#ff3418',re=36)
def U(t,cam,who=(),**k):k['fx']=k.get('fx',[])+[dict(k='dust',n=40)];SH(t,'studio',cam,who,**k)
U(L(123,-1.9),((-.55,1.78,1.70),(.02,-1.3,1.24),25),[V('veer',mute=1)],zoom=(1.,1.12),fx=[dict(k='fade',a=[(0,0),(.6,1)])],focus=(0,0,1.3),spp=5)
U(w_(123,'अब'),on('veer','ms',az=158,el=6,lens=38,ox=.05),[V('veer',mute=1,look=(0,6))],zoom=(1.,1.10),fs=3.5)
U(w_(123,'तो',1),on('veer','cu',az=140,el=2,lens=52),[V('veer',mute=1,look=(0,4),tilt=(0,-5))],zoom=(1.,1.14),fs=3)
GR=dict(k='sat',a=.35);GL=dict(k='glitch',a=lambda t,d:.7 if t<.2 else .08)
SH(L(124,-.05),'street',on('tareekh','cu',az=6,el=-2,lens=44),[A('tareekh',(0,-9.5),0,ms=.4,mute=1,noblink=1,look='cam',tilt=(5,-5))],opt=dict(jam=1),zoom=(1.,1.12),fx=[dict(k='pages',n=18,v=1.3)],fs=3.5)
SH(w_(124,'इंसान'),'street',((.0,-10.25,1.50),(.0,-9.5,1.46),48),[],opt=dict(jam=1),pre=lambda an,sh:fading(sh,'कार्तिक|मेहरा',at=(0,-9.5,1.50),front=(.12,-1,.05),w=.34,t0=.35,t1=2.3),mid=.3,zoom=(1.,1.16),fs=4,focus=(0,-9.5,1.5),mood=dict(key='#fff0dc',ke=14,re=20,re2=24,fe=4,dist=1.),fx=[dict(k='pages',n=10,v=.8)])
SH(w_(124,'ज़ारा',0,-.08),'roof',on('zara','mcu',az=-10,lens=40),[A('zara',(0,-1.6),0,emo='calm',mute=1,ms=.3,look='cam')],opt=dict(people=60,free=((0,-1.2,2.5),(-3.6,4.6,1.6)),seed=8),zoom=(1.,1.08),fx=[GR,GL],fs=3.5)
from pl_ball import BM
SH(w_(124,'मायरा',0,-.08),'ball',on('myra','mcu',az=10,lens=40),[A('myra',(.52,2.15),-6,emo='calm',mute=1,still=1,noblink=1,look='cam')],opt=dict(broken=1),mood=BM,zoom=(1.,1.08),fx=[GR,GL],fs=3.5)
SH(w_(124,'असली'),'corr',on('veer1','mcu',az=-8,lens=38),[A('veer1',lambda t,d:(-.05,11.2+.05*((t*2.6)%1<.16)),180,emo='cry',mute=1,look=(0,0),pose={'R':((-.15,-.46,1.56),(-.7,.2,-.8),(-50,0,0)),'L':((.15,-.46,1.52),(.7,.2,-.8),(-50,0,0))})],zoom=(1.,1.08),fx=[GR,GL,dict(k='flick',a=.3,r=7)],fs=4)
# he turns round
U(E(124,.12),on('veer2','cu',az=-170 if 0 else 188,el=0,lens=40),[V(rot=[(0,0),(.15,0),(.85,186)],mute=1,look=(0,0),emo='calm',ms=.3)],hide=('chair',),camt=0.,zoom=(1.,1.06),fs=3.5,kt=(1,4),mood=dict(key='#ffd8c0',ke=26,**RX)) if 0 else U(E(124,.12),on('veer2','cu',az=8,el=0,lens=42),[V(rot=[(0,-150),(.15,-150),(.85,0)],mute=1,look=(0,0),emo='calm',ms=.3)],hide=('chair',),camt=1.,zoom=(1.,1.06),fs=3.5,kt=(1,4),mood=RX)
NQ=lambda t,cam,who=None,**k:U(t,cam,who or [],hide=('chair',),mood={**RX,**k.pop('mood',{})},**k)
NQ(L(125,-.05),on('veer2','cu',az=4,lens=46),[V(emo='plot',look='cam',ms=.35)],zoom=(1.,1.10),fs=3.5)
NQ(w_(125,'क्योंकि'),on('veer2','xcu',az=-6,lens=58),[V(emo='plot',look='cam',ms=.3,noblink=1,tilt=(0,5))],zoom=(1.,1.14),fx=[dict(k='red',a=(0,.25))],fs=4)
NQ(w_(125,'मैं',2),on('veer2','ms',az=18,el=3,lens=36),[V(emo='calm',look='cam',pose=[(0,'low'),(.2,{'R':((-.05,-.20,.70),(-.8,.2,-.7))},.6)])],zoom=(1.,1.10),fs=4)
SH(w_(125,'होटल'),'ball',((0,-.6,1.62),(0,6,1.72),26),[A('veer2:m%d'%i,(x,5.35),0,emo='plot',mute=1,still=1,plate=1,drop=HB) for i,x in enumerate((-3.2,0,3.2))],opt=dict(broken=1,wed=0),mood={**BM,'dist':2.2,'ke':110,'re':90},zoom=(1.22,1.0),fx=[dict(k='red',a=(0,.35)),dict(k='haze',c='#8090d0',a=.8)],focus=(0,5.3,1.7))
NQ(L(126,-.05),on('veer2','cu',az=-12,lens=48),[V(emo='soft',look='cam',ms=.45)],zoom=(1.,1.08),fs=3.5)
pd=lambda t:(t*2.2)%1<.16
SH(w_(126,'अब'),'corr',((.1,15.3,1.5),(0,13.,1.35),27),[],opt=dict(open_=1),pre=lambda an,sh:__import__('sc10shut').shut(an,sh),mood=dict(off=1),zoom=(1.,1.24),fx=[dict(k='shake',a=lambda t,d:11 if pd(t) else 0),dict(k='dust',n=70,c='#e0d0b0'),dict(k='bulb')])
U(w_(126,'कभी'),((-.62,-.55,1.22),(-.95,-1.35,1.10),40),[],zoom=(1.,1.20),fs=4,focus=(-.95,-1.3,1.1),mood=dict(off=1),fx=[dict(k='pulse',c='#3affa0',at=(.5,.5),r=.3,a=.3)])
NQ(w_(126,'उसकी'),on('veer2','ms',az=-20,el=2,lens=36),[V(emo='plot',look='cam',pose=[(0,'low'),(.1,{'R':((-.33,-.26,.84),(-.9,.3,-.5))},.5)],tilt=6)],zoom=(1.,1.08),fs=4)
NQ(w_(126,'सुनो'),on('veer2','xcu',az=5,lens=60),[V(emo='calm',look='cam',noblink=1,ms=.2)],zoom=(1.,1.12),fs=4.5)
# the voice in the radio
NO=[dict(k='sat',a=.15),dict(k='glitch',a=.75),dict(k='static',a=.55)]
def RD(t,cam,who,**k):SH(t,'black',cam,who,opt=dict(floor=0,e=0),g='cold',mood=dict(key='#c8e0ff',ke=20,rim='#8ab0ff',re=36,rim2='#8ab0ff',re2=30,fe=3),fx=k.pop('fx',[])+NO,al=lambda t,d:(.45+.5*(hash((int(t*13)*7919)%101)%100)/100),**k)
RD(M('radio_voice'),on('veer1','cu',az=-10,lens=44),[A('veer1',(0,0),0,emo='fear',look=[(0,(-20,0)),(1.6,'cam')])],zoom=(1.,1.08),fs=4)
RD(w_(127,'मैं',1),on('veer1','xcu',az=8,lens=56),[A('veer1',(0,0),0,emo='cry',look='cam')],zoom=(1.,1.10),fs=4,fx=[dict(k='shake',a=3)])
RD(w_(127,'जो'),on('veer1','ms',az=0,lens=34),[A('veer1',lambda t,d:(0,-.05*((t*2.4)%1<.16)),0,emo='scream',amp=1.1,look='cam',pose={'R':((-.15,-.46,1.56),(-.7,.2,-.8),(-50,0,0)),'L':((.15,-.46,1.52),(.7,.2,-.8),(-50,0,0))})],zoom=(1.,1.12),fx=[dict(k='shake',a=4)],fs=5)
# click
def knob(an,sh):
    bk=kit.metal('#3a3c40',.35,.35);br=kit.metal('#c8ccd0',.1,.2);e=make(lambda:(kit.turn([(0,.052),(.040,.052),(.046,.046),(.050,.0),(0,0)],bk,(0,0,0),n=64),kit.turn([(0,.054),(.036,.054),(.036,.0525)],br,(0,0,0),n=64),kit.box((0,.030,.0555),(.006,.026,.003),kit.glow('#ff3a1a',6),.001)))
    moving(sh,e,lambda t,d:Matrix.Translation((0,-1.0,1.05))@Matrix.Rotation(math.radians(62),4,'X')@Matrix.Rotation(-2.4*sst(.1,.42,t)+1.1,4,'Z')@Matrix.Scale(1.6,4),.3)
    def g():
        kit.box((0,0,-.02),(.9,.6,.04),kit.metal('#22242a',.5,.45,brush=1),.01)
        for i in range(25):a=math.radians(-135+i*11.25);kit.box((math.sin(a)*.098,math.cos(a)*.098,.001),(.003,.012,.002),kit.paint('#e8e8ec',.5,0,0),.0005,(0,0,-math.degrees(a)))
        for s in (-1,1):kit.turn([(0,.02),(.024,.02),(.028,0)],kit.metal('#8a8e94',.2,.3),(s*.27,.02,0),n=32);kit.ball('led',(s*.27,.12,.004),.007,kit.glow('#3aff8a' if s<0 else '#ff3a1a',10),(1,1,.6),12,kit.C())
    p=make(g,False);p.matrix_world=Matrix.Translation((0,-1.0,1.05))@Matrix.Rotation(math.radians(62),4,'X')
SH(M('knob',-.42),'black',((.10,-1.75,1.28),(0,-1.0,1.06),50),[],opt=dict(floor=0,e=0),pre=knob,zoom=(1.,1.08),fs=6,focus=(0,-1.02,1.06),g='studio',mood=dict(key='#ffe0c8',ke=26,rim='#ff3418',re=34,rim2='#4a6aff',re2=30,fe=6,dist=.9),kt=(1,3))
NQ(L(128,-.05),on('veer2','cu',az=-6,lens=48),[V(emo='smile',look='cam',ms=.45)],zoom=(1.,1.08),fs=3.5)
U(w_(128,'चलो'),((.9,-.2,1.95),(-.55,-2.05,2.35),40),[],zoom=(1.,1.24),mood=dict(off=1))
U(w_(128,'अपना',0,-.4),((.30,-.18,1.22),(.17,-.66,.80),42),[],pre=lambda an,sh:(lambda e:(setattr(e,'location',(.17,-.62,.80)),setattr(e,'rotation_euler',(math.radians(-62),0,math.radians(-6)))))(make(phone('s31',3.),False)),zoom=(1.,1.18),fs=5,focus=(.17,-.62,.80),mood=dict(key='#ffd0b0',ke=6,re=12,re2=8,fe=1.5,dist=.9))
NQ(w_(128,'और'),on('veer2','ms',az=14,el=1,lens=36,ox=-.14),[V(emo='calm',look=[(0,'cam'),(.8,(-26,0),.5),(2.,'cam',.5)])],zoom=(1.,1.10),fs=4)
NQ(w_(128,'तो'),on('veer2','xcu',az=-5,lens=58),[V(emo=[(0,'calm'),(.9,'plot')],look='cam',noblink=1,ms=.25,tilt=(0,-6))],zoom=(1.,1.14),fx=[dict(k='red',a=(0,.3))],fs=4.5)
DK=lambda a,b:[dict(k='mul',a=(a,b))]
NQ(L(129,-.3),on('veer2','cu',az=0,lens=48),[V(emo='plot',look='cam',noblink=1,ms=.2)],zoom=(1.,1.06),fx=DK(.9,.75)+[dict(k='red',a=.2)],fs=4)
NQ(w_(129,'चार',0,-.08),on('veer2','cu',az=0,lens=56,oz=-.02),[V(emo=dict(smile=.9,down=.4,squint=.3),look='cam',noblink=1,ms=.2)],zoom=(1.04,1.1),fx=DK(.75,.62)+[dict(k='red',a=.3),dict(k='glitch',a=.15)],fs=4)
NQ(w_(129,'तीन',0,-.08),on('veer2','xcu',az=0,lens=58),[V(emo=dict(smile=1.,down=.7,big=.6,open=.15),look='cam',noblink=1,ms=.2)],zoom=(1.,1.08),fx=DK(.62,.5)+[dict(k='red',a=.4),dict(k='glitch',a=.25),dict(k='shake',a=2)],fs=4.5)
NQ(w_(129,'दो',0,-.08),on('naqli','xcu',az=0,lens=52),[V('naqli',mute=1,noblink=1,look='cam',ms=.2,face=dict(open=.1))],zoom=(1.,1.10),fx=DK(.55,.45)+[dict(k='red',a=.5),dict(k='glitch',a=.4),dict(k='shake',a=5)],fs=5)
SH(M('black',-.02),'black',((0,-3,1.5),(0,0,1.5),35),[],opt=dict(floor=0,e=0),mood=dict(off=1),nocap=0,fx=[dict(k='mul',a=0)],zoom=(1.,1.))
def ph32(an,sh):e=make(phone('s32',5.),False);put(e,frame((0,-1.0,1.5),(.06,-1,.02))@Matrix.Scale(1.7,4))
SH(M('phone_lights',-.03),'black',((.05,-1.72,1.52),(0,-1.0,1.5),50),[],opt=dict(floor=0,e=0),pre=ph32,zoom=(1.,1.10),fs=8,focus=(0,-1.,1.5),mood=dict(key='#ff8070',ke=3,re=10,re2=8,fe=.6,dist=.9),fx=[dict(k='flash',a=[(0,.5),(.12,0)],c='#ff6a50'),dict(k='glitch',a=.2),dict(k='red',a=.15)])
SH(L(130,-.05),'black',on('veer2','cu',az=0,el=-6,lens=48),[A('veer2',(0,0),0,emo='plot',look='cam',noblink=1,ms=.25,drop=HB)],opt=dict(floor=0,e=0),mood=dict(key='#ff4a30',ke=12,rim='#ff3418',re=26,rim2='#ff3418',re2=20,fill='#ff3a20',fe=6),zoom=(1.,1.16),fx=[dict(k='flick',a=.3,r=8)],fs=4)
SH(M('final_scare',-.03),'black',on('naqli','cu',az=0,el=-3,lens=24,oz=.05),[A('naqli',lambda t,d:(0,-.10*sst(0,.14,t)),0,mute=1,noblink=1,look='cam',face=dict(open=[(0,.3),(.1,1.5)]),emo='scream',tilt=lambda t,d:6*math.sin(t*33),pose=[(0,'claw')],lean=[(0,0),(.14,12)],ms=1.4)],camt=.9,opt=dict(floor=0,e=0),mood=dict(key='#ffe0d8',ke=40,rim='#ff2010',re=70,rim2='#ff2010',re2=50,fill='#ff5a40',fe=10),zoom=lambda t,d:1+.34*sst(0,.12,t)+.10*t,fx=[dict(k='flash',a=[(0,1.),(.16,0)]),dict(k='shake',a=lambda t,d:36*math.exp(-t*1.4)),dict(k='red',a=lambda t,d:.5*math.exp(-t*.8)),dict(k='glitch',a=lambda t,d:.5 if t>.9 else 0)],kt=(1,4))
def big13(an,sh):e=make(clock(1.,.8,True,1),False);e.location=(0,-4.0,3.0);hands(sh,1.,(0,-4.0,3.0),lambda t,d:1.,lambda t,d:1.)
SH(M('final_scare',1.72),'black',((0,-8.4,3.0),(0,-4.05,3.0),44),[],opt=dict(floor=0,e=0),pre=big13,focus=(0,-4.05,3.),mood=dict(key='#ffb080',ke=14,re=30,re2=24,fe=3,dist=2.4),zoom=(1.,1.10),nocap=0,fx=[dict(k='mul',a=.34),dict(k='title',t=.4),dict(k='dust',n=60,c='#ffd890'),dict(k='glitch',a=lambda t,d:.6 if t<.3 else 0)],ex2=lambda t,d:1-sst(d-1.3,d-.1,t),end=DUR)
