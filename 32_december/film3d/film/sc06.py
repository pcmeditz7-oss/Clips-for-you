# scene 6: the red corridor and Battisi, who wants a tooth
from props import *
from film import *
import kit
FL_=dict(k='flick',a=.35,r=6);HZ=dict(k='haze',c='#ff6040',a=.9)
def K(t,cam,who=(),**k):k['fx']=k.get('fx',[])+([FL_] if not k.pop('nofl',0) else [])+[HZ];SH(t,'corr',cam,who,**k)
# the group stands at y=-5 and looks to +Y (rot 180); Battisi comes from the lift side
P5=dict(dcosta=(-1.05,-5.0,180),zara=(-.45,-4.75,182),pihu=(-.12,-5.25,180),myra=(.48,-4.8,178),veer=(1.0,-5.1,176))
def five(emo='fear',skip=(),d=None,**k):return [A(n,(x,y),r,**{**dict(mute=1,emo=emo),**k,**((d or {}).get(n,{}))}) for n,(x,y,r) in P5.items() if n not in skip]
BEND={'neck01':(26,0,0),'head':(22,0,0),'spine05':(8,0,0)}
def BT(at=(.1,-3.2),rot=0,**k):return A('battisi',at,rot,**{**dict(mute=1,noblink=1,ms=.5,add=BEND,pose='low'),**k})
LONG={'R':((-.24,-.36,.80),(-.9,.1,-.3)),'L':((.24,-.36,.80),(.9,.1,-.3))}
K(E(59,.55),((.1,-10.5,1.6),(0,6,1.45),24),[],zoom=(1.,1.28),fx=[dict(k='fade',a=[(0,0),(.5,1)])],mood=dict(off=1))
K(L(60,-.05),on('dcosta','cu',az=12,lens=48),[A('dcosta',(-.3,-5.0),180,emo='fear',look=[(0,'cam'),(1.5,(34,0),.4),(2.6,'cam',.4)],pose=[(0,{'R':((-.03,-.17,1.40),(-.9,-.1,-.7))}),(1.9,'low',.5)],amp=.55)],zoom=(1.,1.10),fs=3.2)
K(w_(60,'वो'),((.35,-8.6,1.85),(0,0,1.35),26),five(),zoom=(1.,1.16),spp=5,focus=(0,-5,1.6),mood=dict(dist=2.2))
K(E(60,.05),((-.1,-4.6,1.55),(0,6,1.6),30),[BT((.1,7.5),0,face=dict(open=.5))],zoom=(1.,1.7),nofl=1,fx=[dict(k='mul',a=lambda t,d:.12 if (t*3.1)%1<.35 else .85-.16*int(t*3.1)),dict(k='shake',a=lambda t,d:6 if (t*3.1)%1<.12 else 0)],mood=dict(ke=6,re=90,re2=20,fe=1,dist=2.6))
WK=dict(walk=.55,pose=LONG)
K(L(61,-.05),((-.25,-5.6,1.15),(.05,2,1.75),26),[BT(lambda t,d:(.1,3.2-.62*t),0,**WK,face=dict(open=.3))],camt=.5,zoom=(1.,1.16),mood=dict(re=70,ke=20,dist=2.4),spp=5)
K(w_(61,'इतना'),on('battisi',1.5,az=-10,el=-16,lens=26,oz=.05),[BT((.1,-2.6),0,pose=LONG,add={**BEND,'neck01':(30,0,lambda t:0) if 0 else (30,0,0)},tilt=(-4,8))],zoom=(1.45,1.35),pan=(0,0,.16,-.15),mood=dict(re=60,dist=2.))
K(w_(61,'चेहरे'),on('battisi','cu',az=8,el=-4,lens=46,oz=.12),[BT((.1,-2.6),0,tilt=(-6,7),face=dict(open=.25,smile=.6))],zoom=(1.,1.14),fs=4)
K(w_(61,'बस'),on('battisi','xcu',az=-8,el=-5,lens=62,oz=.55),[BT((.1,-2.6),0,tilt=(4,-4),face=dict(open=[(0,.15),(2.5,1.)],smile=.8))],zoom=(1.,1.20),fs=5)
K(w_(61,'और'),on('battisi','cu',az=4,el=0,lens=60,oz=.62),[BT((.1,-2.6),0,face=dict(open=.3))],zoom=(1.,1.14),fs=5)
# so near that I feel his breath
LEAN={'spine05':(24,0,0),'spine03':(20,0,0),'spine01':(16,0,0),'neck01':(10,0,0),'head':(-14,0,0)}
K(L(62,-.05),on('zara','ms',az=-34,el=2,lens=34,ox=-.16),[A('zara',(-.45,-4.75),182,emo='fear',mute=1,look=(0,-4),face=dict(shut=[(0,0),(1.3,1)],blink=[(0,0),(1.3,1)]),pose='shoulderL'),A('pihu',(-.15,-5.15),182,emo='fear',mute=1,look=(0,-8)),BT(lambda t,d:(-.30,-3.05-.12*t),[(0,-6),(2.6,6)],add=LEAN,pose=LONG,face=dict(open=.3))],zoom=(1.,1.10),focus='zara',fs=5)
K(w_(62,'इतना'),on('veer','cu',az=-72,el=0,lens=50,ox=.17),[A('veer',(1.0,-5.1),176,emo='fear',mute=1,look=(0,-2),face=dict(blink=[(0,0),(.5,1)],shut=.5)),BT((1.02,-3.52),0,add={'spine05':(26,0,0),'spine03':(22,0,0),'spine01':(20,0,0),'neck01':(8,0,0),'head':(-30,0,0)},face=dict(open=lambda t,d:.35+.15*math.sin(t*2.4)))],zoom=(1.,1.10),fx=[dict(k='haze',c='#d0c0c0',a=1.8,sp=40)],focus='veer',fs=5)
K(w_(62,'मायरा'),on('myra','xcu',az=-10,el=-1,lens=64,oz=.1),[A('myra',(.48,-4.8),178,emo='cry',mute=1,noblink=1,look=(4,-6))],pre=lambda an,sh:tear(sh,'myra',.031,.4,2.4,.085),zoom=(1.,1.10),fs=5)
K(w_(62,'टप',0,-.5),((.30,-5.85,.42),(.38,-4.95,.02),44),[],zoom=(1.,1.1),nofl=1,fx=[dict(k='drip',at=(.5,.55),h=.5)],fs=4,mood=dict(key='#ffb0a0',ke=30,re=60,fe=2,dist=1.2),focus=(.38,-4.95,.05))
# one is missing
K(L(63,-.25),on('battisi','cu',az=0,el=-4,lens=34,oz=.06),[BT((.3,-3.2),0,add={'neck01':(14,0,0),'head':(6,0,0),'spine05':[(0,(0,0,0)),(.18,(18,0,0))]},pose='claw',as_=1,face=dict(open=[(0,1.1),(.6,.5)]),**{}) | dict(mute=0)],zoom=lambda t,d:.72+.34*sst(0,.18,t) if 0 else 1+.22*sst(0,.18,t)+.03*t,fx=[dict(k='flash',a=[(0,.6),(.25,0)],c='#ff6050'),dict(k='shake',a=lambda t,d:22*math.exp(-t*3)),dict(k='red',a=lambda t,d:.5*math.exp(-t*.8))])
K(w_(63,'एक'),on('battisi','mcu',az=-14,el=-6,lens=36,oz=.1),[BT((.3,-3.0),0,tilt=lambda t,d:7*math.sin(t*1.3),pose={'R':((-.16,-.50,1.20),(-.9,.1,-.3))}) | dict(mute=0)],zoom=(1.,1.10),fs=5)
K(w_(63,'अब'),on('battisi','xcu',az=10,el=-6,lens=62,oz=.55),[BT((.3,-3.0),0,face=dict(smile=.9)) | dict(mute=0)],zoom=(1.,1.14),fs=5)
K(w_(63,'एक',1),on('myra','cu',az=-26,el=0,lens=46,ox=-.10),[A('myra',(.48,-4.8),178,emo='dread',mute=1,look=(10,-8),tilt=-4),BT((.55,-3.35),0,add=LEAN,pose={'R':((.03,-.60,1.05),(-.9,.1,-.3)),'L':((.30,-.3,.9),(.9,.1,-.3))}) | dict(mute=0)],zoom=(1.,1.10),focus='myra',fs=5)
K(L(64,-.05),((-1.15,-7.5,1.55),(.25,-3.4,1.5),24),five('dread',d=dict(pihu=dict(emo='worried',look=[(0,(0,-20)),(1.2,(0,6),.5)])),still=1)+[BT((.35,-2.9),-8,pose={'R':((-.1,-.52,.95),(-.9,.1,-.3))},face=dict(open=.3))],zoom=(1.,1.16),spp=5,focus='pihu',mood=dict(dist=2.2))
def pull(an,sh):
    o=make(tooth);u0=M('tooth')-sh['t'];
    def f(t,d):
        c=actor('pihu');e=c.eyes();u=sst(u0,u0+.25,t);w=c.world();m=Matrix.Translation(Vector(e)+Vector((-.004+u*.16,.055+.05*u,-.073-u*.05)) if 0 else Vector(e)+Vector(tuple(w[:3,:3]@np.array([-.004-u*.14,-.052-.05*u,-.075-u*.04]))));return m@Matrix.Rotation(math.pi,4,'Z')@Matrix.Scale(1.0,4)
    moving(sh,o,f,1.)
K(w_(64,'उसने'),on('pihu','xcu',az=8,el=3,lens=50,oz=.30),[A('pihu',(-.12,-5.25),180,emo='cry',mute=1,noblink=1,look=(0,0),pose=[(0,{'R':((-.018,-.150,1.415),(-.9,-.2,-.7))}),(M('tooth')-w_(64,'उसने')+.02,{'R':((-.22,-.26,1.30),(-.9,-.2,-.7))},.22)],add={'head':lambda t,d:(0,0,2.2*math.sin(t*11))},face=dict(open=.75,squint=.7))],zoom=(1.,1.16),fx=[dict(k='shake',a=lambda t,d:2+3*t/d),dict(k='red',a=(0,.35))],fs=6)
def palm(sh,n='pihu',sd='R',off=(0,0,0)):
    def f(t,d):g=actor(n).grip(sd);p=g[:3,3]-g[:3,0]*.022+(-g[:3,2] if sd=='R' else g[:3,2])*.016+np.array([0,0,.010]);return Matrix.Translation(p)@Matrix.Rotation(.9,4,'X')@Matrix.Rotation(.5,4,'Z')@Matrix.Scale(1.5,4)
    e=make(tooth);moving(sh,e,f,1.);return e
OP={'R':((-.06,-.40,1.20),(-.6,.3,-1),(0,-90,-80))}
K(M('tooth',.35),on('pihu',.17,az=10,el=44,lens=60,at='wrist.R',oz=-.05,ox=-.10),[A('pihu',(-.12,-5.25),180,emo='cry',mute=1,pose=OP,look=(0,24))],pre=lambda an,sh:palm(sh),zoom=(1.,1.12),fx=[dict(k='flash',a=[(0,.5),(.25,0)]),dict(k='shake',a=lambda t,d:6*math.exp(-t*4))],fs=6)
K(L(65,-.05),on('pihu','ms',az=-22,el=5,lens=38,ox=-.10),[A('pihu',(-.12,-5.25),180,emo='fear',pose=[(0,OP),(.4,{'R':((-.08,-.52,1.30),(-.6,.3,-1),(0,-90,-80))},.7)],look=(6,-26)),A('zara',(-.60,-5.45),176,emo='dread',mute=1,look='pihu')],pre=lambda an,sh:palm(sh),zoom=(1.,1.08),focus='pihu',fs=4)
K(w_(65,'ये',1),on(('battisi','pihu'),1.25,az=-62,el=2,lens=36),[A('pihu',(-.12,-5.25),180,emo='worried',look=(0,-28),pose={'R':((-.08,-.50,1.32),(-.6,.3,-1),(0,-90,-80))}),BT((.0,-3.42),0,add=LEAN,pose=[(0,{'R':((-.10,-.30,.9),(-.9,.1,-.3))}),(.5,{'R':((-.02,-.64,.98),(-.9,.1,-.3))},.9)])],zoom=(1.,1.10),focus='pihu',fs=6,spp=5)
K(L(66,-.05),on('battisi','mcu',az=8,el=-6,lens=36,oz=.08),[BT((.0,-3.1),0,tilt=lambda t,d:9*math.sin(t*1.9),pose={'R':((-.26,-.44,1.02),(-.9,.1,-.3)),'L':((.26,-.44,1.02),(.9,.1,-.3))},face=dict(smile=1)) | dict(mute=0)],zoom=(1.,1.12),fs=5)
K(w_(66,'शुक्रिया'),((1.25,-6.35,1.45),(-.05,-3.9,1.6),27),[BT((.05,-3.3),4,add=LEAN,pose='low',look='pihu',face=dict(smile=1)) | dict(mute=0),A('pihu',(-.12,-5.0),180,emo='worried',mute=1,look=(0,-26)),A('zara',(-.75,-5.0),170,emo='fear',mute=1,look='battisi',pose='reachL')],zoom=(1.,1.14),spp=5,focus='pihu',mood=dict(dist=2.))
K(w_(66,'उस'),on('battisi','cu',az=-12,el=-5,lens=48,oz=.2),[BT((.05,-3.2),0,add={**BEND,'neck01':(30,10,0)},tilt=(8,-4),face=dict(smile=.4)) | dict(mute=0)],zoom=(1.,1.16),fs=5)
K(w_(66,'उसके'),on('dcosta','cu',az=-10,lens=54),[A('dcosta',(-1.05,-5.0),180,emo=[(0,'worried'),(1.3,'plot')],mute=1,look=[(0,'cam'),(1.2,(-36,0),.25),(2.4,(30,0),.3)])],pre=lambda an,sh:(tear(sh,'dcosta',.050,.2,3.,.05),),zoom=(1.,1.14),fs=3.5)
# a girl nobody else can see
K(L(67,-.4),on(('pihu','zara'),.95,az=-14,el=2,lens=38,ox=-.06),[A('pihu',(-.12,-5.15),180,emo='wonder',look=[(0,(8,0)),(1.6,(-30,-12))],pose=[(0,'low'),(.4,'point',.5)]),A('zara',(-.60,-5.25),176,emo='worried',mute=1,look='pihu')],zoom=(1.,1.08),focus='pihu',fs=4)
GI=dict(mute=1,noblink=1,ms=.3)
K(w_(67,'लड़की'),((.0,-4.6,1.35),(.25,4.5,1.0),42),[A('ginni',(.30,4.6),0,emo='calm',look='cam',**GI)],zoom=(1.,1.6),mood=dict(key='#a0c0ff',ke=30,rim='#8ab0ff',re=70,rim2='#8ab0ff',re2=50,dist=1.8),fx=[dict(k='pulse',c='#8ab0ff',at=(.5,.5),r=.10,a=.3),dict(k='flick',a=.7,r=7)])
K(w_(67,'मैं'),on('ginni','mcu',az=-8,el=2,lens=46),[A('ginni',(.30,4.6),0,emo='soft',look='cam',pose=[(0,'low'),(.4,{'R':((-.03,-.17,1.20),(-.9,-.1,-.7))},.6)],tilt=(0,9),**GI)],zoom=(1.,1.14),mood=dict(key='#b0c8ff',ke=26,rim='#8ab0ff',re=50),fx=[dict(k='flick',a=.6,r=7),dict(k='sat',a=.75)],fs=3.5)
K(L(68,-.05),((.2,-7.9,1.7),(.1,4,1.25),26),five('worried',('dcosta',)),zoom=(1.,1.18),focus=(0,-5,1.5),mood=dict(dist=2.2))
K(w_(68,'पर'),on('dcosta','cu',az=6,lens=52),[A('dcosta',(-1.05,-5.0),180,emo=[(0,'worried'),(.5,'dread')],mute=1,noblink=1,look=(-6,0))],zoom=(1.,1.22),fx=[dict(k='sat',a=(1.,.25))],fs=3.2,ex2=lambda t,d:1-.9*sst(d-.5,d,t),end=L(69,-1.6))
