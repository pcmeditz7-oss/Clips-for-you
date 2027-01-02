# scene 8: the morgue, five new drawers, the compounder
from props import *
from film import *
import kit
from pl_morgue import dpos
HZ=[dict(k='flick',a=.28,r=7),dict(k='haze',c='#a0d8cc',a=.7,sp=5)]
def G_(t,cam,who=(),**k):k['fx']=k.get('fx',[])+HZ;SH(t,'morgue',cam,who,**k)
def O_(t,cam,who=(),**k):k['opt']=dict(openv=1);G_(t,cam,who,**k)
TP={'R':((-.17,-.44,1.24),(-.6,.5,-.8))}
def tc(n='veer'):return lambda an,sh:held(sh,make(torch),n,'R','fwd',(.0,.02,.02,-.05),1.15)
G_(L(77,-1.7),((2.6,-5.2,1.5),(-.9,4,1.55),22),[],zoom=(1.,1.16),mood=dict(off=1),fx=[dict(k='fade',a=[(0,0),(.6,1)]),dict(k='dust',n=50,c='#c0e0ea')])
G_(w_(77,'वो'),((-.2,3.3,1.75),(-.1,-3.6,1.25),25),[A('dcosta',(-1.5,-3.0),170,emo='worried',mute=1,look=[(0,(20,0)),(1.,(-20,0),.6)]),A('zara',(-.65,-2.6),176,emo='fear',mute=1,look=[(0,(-30,0)),(1.1,(10,0),.5)],pose='shoulderL'),A('pihu',(-.10,-2.9),180,emo='fear',mute=1,look=(10,0)),A('veer',(.85,-2.4),184,emo='dread',mute=1,pose=TP,look=[(0,(24,0)),(1.,(-10,0),.5)])],pre=tc(),zoom=(1.,1.14),spp=5,focus='zara',mood=dict(dist=2.3))
G_(L(78,-.05),on('dcosta','cu',az=-14,lens=48,ox=.05),[A('dcosta',(-.6,-.9),170,emo='sad',look=[(0,(-16,10)),(1.5,(10,0),.6)])],zoom=(1.,1.10),fs=3)
G_(w_(78,'इस'),((-3.9,2.3,1.55),(4.2,3.7,1.7),24),[],zoom=(1.06,1.16),pan=(-.04,.05,0,0),mood=dict(off=1))
G_(w_(78,'एक'),((.2,1.9,.45),(.2,4.0,2.6),22),[],zoom=(1.2,1.25),pan=(0,0,.12,-.14),mood=dict(off=1),fx=[dict(k='dust',n=40,c='#c0e0ea')])
def dr3(x=(0,0,0),**k):return [A('zara',(.15,1.0),182,emo='worried',mute=1,look=(0,4),**k),A('pihu',(.62,1.25),184,emo='fear',mute=1,look=(0,0),**k),A('veer',(-.75,.9),172,emo='worried',mute=1,look=(0,2),pose=TP,**k)]
TR=dict(torch=((-.6,.6,1.3),(.9,3.9,1.35),300,40))
G_(L(79,-.05),((.1,-2.4,1.7),(.5,4,1.45),27),dr3(),pre=tc(),zoom=(1.12,1.),spp=5,focus='zara',mood={**TR,'dist':2.1})
def tg(t,c,ln=52,**k):
    x,y,z=dpos(c,1);G_(t,((x+.28,y-1.0,z+.20),(x,y,z+.11),ln),[],zoom=k.pop('zoom',(1.,1.10)),fs=5,focus=(x,y,z+.1),mood=dict(key='#eafff8',ke=9,re=10,re2=6,fe=2,dist=.9,torch=((x+.5,y-1.5,z+.5),(x,y,z+.1),40,36)),fx=[dict(k='flash',a=[(0,.35),(.15,0)],c='#d8fff4'),dict(k='torch',at=(.5,.46),r=.34,a=.75)],**k)
G_(w_(79,'पाँच'),((.55,1.9,1.55),(.45,4,1.36),30),[],zoom=(1.,1.14),mood=dict(off=1,torch=None),fx=[dict(k='torch',at=([(0,.3),(1.8,.68)],.5),r=.40,a=.8)])
for q,c in (('ज़ारा',2),('पीहू',3),('मायरा',4),('वीर',5)):tg(w_(79,q,0,-.05),c)
G_(w_(79,'और'),on(('zara','veer'),.95,az=-12,lens=38),[A('zara',(.55,2.1),150,emo='fear',mute=1,look=(0,0)),A('veer',(1.25,1.9),160,emo='worried',mute=1,look=[(0,'zara'),(.6,(-10,2),.3)])],zoom=(1.,1.08),focus='zara',fs=4)
tg(w_(79,'कार्तिक',0,-.08),6,56,zoom=(1.,1.2))
# his own drawer
def slide(c=5,y1=1.3,t0=.55,body=None):
    x,y,z=dpos(c,1)
    def pre(an,sh):
        import pl_morgue as PM
        def g():
            st=kit.metal('#a8b2b6',.1,.25,brush=1);PM.front(c,1,(c,1) in PM.NEW);kit.box((0,.75,-.20),(PM.DW-.16,1.5,.02),st);[kit.box((s*(PM.DW/2-.09),.75,-.13),(.02,1.5,.15),st) for s in (-1,1)]
            if c==5:gd=kit.metal('#a8803a',.3,.3);kit.box((0,.65,-.165),(.62,.92,.03),gd,.01);kit.card((0,.65,-.148),.54,.84,(0,0,1),kit.mirror(.01,.15),(0,1,0))
        e=make(g);moving(sh,e,lambda t,d:Matrix.Translation((x,y-y1*sst(t0,d-.3,t),z)),.8)
    return pre
x5,y5,z5=dpos(5,1)
G_(L(80,-.05),((x5+1.5,1.1,1.95),(x5-.25,3.3,1.25),28),[A('veer',(x5-.72,2.75),165,emo='worried',mute=1,look=(-14,22),pose=[(0,'low'),(.15,{'R':((.0,-.62,1.32),(-.6,.2,-1))},.4),(1.1,{'R':((-.05,-.36,1.26),(-.6,.3,-1))},1.2)])],pre=slide(),opt=dict(openv=1),hide=(),zoom=(1.,1.12),spp=5,focus=(x5,2.9,1.3)) if 0 else O_(L(80,-.05),((x5+1.7,.9,2.05),(x5-.25,3.0,1.2),28),[A('veer',(x5-.92,2.75),128,emo='worried',mute=1,look=(0,30),pose=[(0,{'R':((-.05,-.60,1.34),(-.6,.2,-1))}),(.9,{'R':((-.10,-.36,1.22),(-.6,.3,-1))},.8)])],zoom=(1.,1.12),spp=5,focus=(x5,2.9,1.3))
O_(w_(80,'अंदर'),on('veer','ms',az=-20,el=-8,lens=36,ox=-.06),[A('veer',(x5,2.02),180,emo=[(0,'worried'),(1.1,'dread')],mute=1,look=(0,30),lean=10)],zoom=(1.,1.10),focus='veer',fs=4,mood=dict(key='#d8fff0',ke=34,fe=12,ks=1.1,dist=1.3))
MI=(x5,y5-.85,z5-.148)
def mv(t,**k):O_(t,((x5,1.72,z5+.62),(x5,y5-.80,z5-.14),40) if 0 else on('veer2','cu',az=0,el=-2,lens=46),[A('veer2',(0,-1.2),0,mute=1,ms=.3,look='cam',**k.pop('a'))],**k)
def rim_(an,sh):   # gold frame and glass shine in front of the face: we look into the mirror
    gd=kit.metal('#a8803a',.3,.3,'#2a1a08',bump=.3);z=float(actor('veer2').eye[2])-.045;y=-1.75
    for s in (-1,1):kit.box((s*.176,y,z),(.055,.03,.40),gd,.012);kit.box((0,y+.002,z+s*.108),(.42,.03,.035),gd,.012)
    m=kit.paint('#a8c4cc',.3,.3,0)
    for P in ([(-.10,.10),(-.045,.045),(.03,.052),(.075,-.02),(.11,-.10)],[(-.045,.045),(-.085,-.02),(-.07,-.10)],[(.03,.052),(.05,.10)],[(-.045,.045),(-.15,.03)]):rod([(a,y,z+b) for a,b in P],.00035,m,0,False,1)
rod=kit.rod
MM=dict(key='#dff4ff',ke=14,rim='#8affd8',re=30,rim2='#ff5a3a',re2=16,fe=3)
mv(w_(80,'एक'),a=dict(emo='calm'),pre=rim_,zoom=(1.,1.08),mood=MM,fs=4,occ=0)
mv(w_(80,'और'),a=dict(emo=[(0,'soft'),(.35,'plot',.7)],tilt=(0,5)),pre=rim_,zoom=(1.,1.14),mood=MM,fx=[dict(k='red',a=(0,.25))],fs=4)
O_(w_(80,'मैं',1,-.12),on('veer','xcu',az=-10,el=-6,lens=60,oz=.1),[A('veer',(x5,2.02),180,emo='dread',mute=1,look=(0,24),lean=10)],zoom=(1.,1.14),fs=4,mood=dict(key='#d8fff0',ke=22,fe=10,ks=1.1,dist=1.1))
# who is Kartik?
G_(L(81,-.15),on(('veer','pihu'),1.15,az=-10,el=2,lens=34,oz=-.04),[A('veer',(.5,-.3),-8,emo='worried',look=[(0,(-30,10)),(1.1,(22,4),.4)],pose=[(0,'low'),(.2,'chest',.4)]),A('pihu',(.0,-.55),10,emo='cry',mute=1,look=(24,-18))],zoom=(1.,1.08),focus='veer',fs=4.5)
G_(w_(81,'सब'),on('pihu','ms',az=-14,el=3,lens=38,oz=-.06),[A('pihu',(0,-.4),0,emo='cry',mute=1,look=[(0,(0,24)),(1.,(26,-20),.5)],pose={'R':((-.08,-.38,1.26),(-.8,.3,-.7)),'L':((.08,-.38,1.24),(.8,.3,-.7))})],pre=lambda an,sh:held(sh,make(vlog),'pihu','R','cam',(.05,.03,-.02),1.25),zoom=(1.,1.10),fs=4)
# old films of the camera
def V_(t,cam,who,**k):k['fx']=k.get('fx',[])+[dict(k='vf'),dict(k='glitch',a=lambda t,d:.7 if t<.25 else .10)];SH(t,'roof',cam,who,**{**dict(opt=dict(people=54,free=((0,-1.2,2.5),))),**k})
V_(L(82,-.55),on(('kartik','veer'),.92,az=0,el=2,lens=30),[A('kartik',(-.24,-1.5),6,emo='grin',look='cam',tilt=lambda t,d:5+4*math.sin(t*2.4),pose=[(0,'low'),(.4,{'R':((-.30,-.30,1.50),(-.8,.2,-.7))})]),A('veer',(.28,-1.42),-6,emo='grin',mute=1,look=[(0,'cam'),(1.8,'kartik'),(2.9,'cam')],tilt=-5,pose={'R':((-.34,-.14,1.50),(-.6,.4,-.4))},face=dict(open=lambda t,d:.25+.25*abs(math.sin(t*5))))],zoom=(1.,1.07),spp=5)
BL=lambda a=.3:[dict(k='glow',at=(.5,.98),r=.5,c='#8ad0ff',a=a,fl=.4)]
G_(L(83,-.1),on('veer','cu',az=-8,el=-3,lens=48),[A('veer',(.5,-.3),0,emo='worried',mute=1,look=[(0,(-4,30)),(1.3,(-4,18),.4)])],zoom=(1.,1.10),fx=BL(),mood=dict(key='#9ad8ff',ke=30),fs=3)
V_(w_(83,'और'),on(('kartik','veer'),.62,az=6,el=1,lens=34),[A('kartik',(-.20,-1.5),8,emo='grin',mute=1,look='veer',tilt=7),A('veer',(.24,-1.42),-8,emo='grin',mute=1,look='cam',tilt=-6,face=dict(open=.45))],zoom=(1.,1.10),spp=5)
G_(w_(83,'जिसे'),on('veer','xcu',az=8,el=-2,lens=62),[A('veer',(.5,-.3),0,emo=[(0,'worried'),(1.8,'dread')],mute=1,look=(0,22))],zoom=(1.,1.16),fx=BL(.25),mood=dict(key='#9ad8ff',ke=26),fs=4)
def D_(t,cam,who,**k):k['fx']=k.get('fx',[])+[dict(k='vf'),dict(k='sat',a=.35),dict(k='glitch',a=lambda t,d:.8 if t<.3 else .18)];SH(t,'street',cam,who,**{**dict(opt=dict(jam=1),g='cold'),**k})
D_(L(84,-.4),((-1.9,-7.2,1.35),(.3,-3.2,1.45),30),[A('dcosta',(.3,-3.2),60,emo='cry',look=(0,-16),pose=[(0,'low'),(.6,'chest2',.5)],lean=8)],zoom=(1.,1.10),mood=dict(dist=1.8))
D_(w_(84,'अब'),on('dcosta','cu',az=-46,el=-3,lens=44),[A('dcosta',(.3,-3.2),60,emo='cry',look=(0,-20))],zoom=(1.1,1.34),pre=lambda an,sh:tear(sh,'dcosta',-.03,.2,1.6),fx=[dict(k='shake',a=3)])
G_(L(85,-.05),on('veer','mcu',az=10,lens=36),[A('veer',(.5,-.3),[(0,-30),(.35,40),(1.,40)],emo='fear',mute=1,look=[(0,(30,0)),(.3,(0,0),.3),(1.1,(-30,0),.25)])],camt=.6,zoom=(1.,1.08),fx=[dict(k='shake',a=4)],fs=3.5)
G_(w_(85,'डिकॉस्टा'),((1.7,-.6,1.6),(-3.3,-3.3,1.1),26),[],zoom=(1.,1.16),mood=dict(off=1))
G_(L(86,-.05),on('zara','cu',az=-10,lens=42),[A('zara',(-.3,-.4),[(0,-24),(.6,26),(1.1,26)],emo='dread',look=[(0,(-30,6)),(.55,(30,8),.3)],pose='low')],camt=.5,zoom=(1.,1.08),fx=[dict(k='shake',a=5)],fs=3)
G_(L(87,-.05),((1.8,2.7,1.9),(-.7,-3.2,1.15),24),[A('zara',(-.8,-1.3),[(0,120),(1.,40)],emo='fear',mute=1,look=(0,10),pose='low'),A('veer',(.5,-1.9),30,emo='dread',mute=1,look=[(0,(-30,0)),(.8,(-50,0),.4)])],zoom=(1.,1.10),spp=5,focus='zara',mood=dict(dist=2.2))
BG=lambda t:(0,-.02*((t*2.4)%1<.12),0)
G_(w_(87,'और'),((-2.9,-.7,1.6),(-5.3,1.55,1.45),28),[A('veer',lambda t,d:(-4.62-.05*((t*2.4)%1<.14),1.5),-90,emo='fear',mute=1,look=(0,0),pose={'R':((-.16,-.50,1.52),(-.7,.2,-.8),(-40,0,0)),'L':((.16,-.50,1.48),(.7,.2,-.8),(-40,0,0))},lean=8)],zoom=(1.,1.10),fx=[dict(k='shake',a=lambda t,d:9 if (t*2.4)%1<.14 else 0)],kt=(2,5))
# he gets up
CX=(-.0,1.9)
G_(M('drawer_opens',-.35),((.35,-1.75,1.62),(.12,3.9,1.12),27),[A('zara',(-.80,.9),172,emo='fear',mute=1,lean=(0,-5),look=(0,10)),A('veer',(1.05,.75),176,emo='fear',mute=1,lean=(0,-5),look=(0,10))],pre=slide(4,1.35,.35),zoom=(1.,1.16),spp=5,focus=(.0,3.4,1.2),fx=[dict(k='shake',a=lambda t,d:5*math.exp(-(t-.35)*2) if t>.35 else 0),dict(k='flick',a=.5,r=10)],mood=dict(dist=2.2))
CP=lambda at=CX,rot=0,**k:A('compounder',at,rot,**{**dict(noblink=1,ms=.5),**k})
G_(M('drawer_opens',1.86),on('compounder','cu',az=6,el=-4,lens=30),[CP(mute=1,look='cam',tilt=lambda t,d:4*math.sin(t*22)*math.exp(-t*3),lean=[(0,0),(.16,12)])],zoom=lambda t,d:1+.34*sst(0,.15,t)+.04*t,fx=[dict(k='flash',a=[(0,.7),(.2,0)]),dict(k='shake',a=lambda t,d:20*math.exp(-t*4)),dict(k='red',a=lambda t,d:.5*math.exp(-t))],kt=(2,5))
G_(L(88,-.05),on('compounder','ms',az=-12,el=-5,lens=34),[CP(look=[(0,(-16,4)),(1.5,'cam',.6)],tilt=lambda t,d:6*math.sin(t*1.3))],zoom=(1.,1.12),fs=4)
def sawp(an,sh):e=make(saw,False);e.scale=(1.5,)*3;e.location=(2.9,-1.55,.99);e.rotation_euler=(0,0,.25)
G_(w_(88,'पहले',0,-.12),on('compounder',.55,az=18,el=6,lens=46,at='wrist.R'),[CP(mute=0,look=(-10,26),pose={'R':((-.22,-.50,1.20),(-.9,.1,-.3))},add={'lowerarm01.R':lambda t,d:(0,0,7*math.sin(t*13))})],pre=lambda an,sh:None,zoom=(1.,1.14),fx=[dict(k='spark',at=(.5,.56),s=3),dict(k='spark',at=(.56,.5),s=11),dict(k='shake',a=2)],fs=5)
G_(w_(88,'जगह',0,-.12),((.35,-2.9,1.5),(0,2.2,1.55),30),[CP(at=lambda t,d:(0,2.2-.7*t),walk=.6,look='cam',pose={'R':((-.24,-.44,1.16),(-.9,.1,-.3))},tilt=6),A('zara',(-.75,-1.1),172,emo='fear',mute=1,lean=-4),A('veer',(1.05,-1.3),178,emo='fear',mute=1,lean=-4)],zoom=(1.,1.16),spp=5,focus='compounder',mood=dict(dist=2.2))
# the doctor speaks
ZA=(-.3,-1.4)
G_(L(89,-.05),on('zara','cu',az=12,lens=48),[A('zara',ZA,180,emo=[(0,'fear'),(.7,'stern')],look=(0,-4))],zoom=(1.,1.12),fs=3)
G_(w_(89,'एक'),on('zara','ms',az=24,el=-1,lens=38,ox=-.14),[A('zara',ZA,180,emo='stern',look=(0,-6),pose=[(0,'low'),(.2,'point',.4),(2.2,'low',.6)]),CP(at=(-.1,.35),rot=0,mute=1,look='zara',pose={'R':((-.24,-.40,1.14),(-.9,.1,-.3))})],zoom=(1.,1.10),focus='zara',fs=4)
G_(L(90,-.05),on('compounder','cu',az=-10,el=-2,lens=46),[CP(at=(-.1,.6),look=(-4,8),tilt=[(0,0),(1.4,13)],lean=[(0,6),(1.5,-2)])],zoom=(1.,1.12),fs=3.5)
def board(tm):return lambda an,sh:held(sh,make(clip_(tm)),'zara','L','eyes',(.0,.05,.05),1.1)
G_(L(91,-.05),on('zara','ms',az=-16,el=1,lens=38,ox=.06),[A('zara',ZA,180,emo='stern',look=[(0,(0,-4)),(1.3,(6,26),.3)],pose={'L':((.06,-.36,1.20),(.8,.3,-.7)),'R':((-.05,-.34,1.26),(-.8,.3,-.7))})],pre=board(False),zoom=(1.,1.08),fs=4)
def cb(an,sh):e=make(clip_(True),False);e.scale=(1.6,)*3;put(e,frame((0,-1.4,1.3),(.10,-1,.55))@Matrix.Scale(1.6,4))
G_(w_(91,'मौत'),((.12,-2.15,1.72),(0,-1.4,1.28),42),[],pre=cb,zoom=(1.,1.16),fs=6,focus=(0,-1.4,1.3),mood=dict(key='#f4fff8',ke=12,re=14,re2=10,fe=4,dist=1.))
def drop(an,sh):
    e=make(saw)
    def f(t,d):
        u=min(1,t/.45);b=abs(math.sin((t-.45)*9))*.16*math.exp(-(t-.45)*4) if t>.45 else 0;return Matrix.Translation((.05+.15*min(1,t),-.2,1.0-(1.0-.05)*u*u+b))@Matrix.Rotation(-1.4*(1-u)+.15*math.sin(t*20)*math.exp(-t*3),4,'Y')@Matrix.Rotation(math.radians(80)*u,4,'X')@Matrix.Scale(1.4,4)
    moving(sh,e,f,1.)
G_(M('saw_drops',-.45),((-.3,-1.5,.55),(.15,-.2,.10),38),[],pre=drop,zoom=(1.,1.05),fs=5,focus=(.15,-.2,.1),kt=(1,5),mood=dict(key='#eafff8',ke=20,re=30,re2=20,fe=4,dist=1.1),fx=[dict(k='shake',a=lambda t,d:13*math.exp(-(t-.45)*5) if t>.45 else 0)])
G_(L(92,-.2),on('compounder','cu',az=8,el=0,lens=48),[CP(at=(-.1,.6),look=[(0,(-6,22)),(1.2,'cam',1.)],tilt=(8,-5),ms=.9)],zoom=(1.,1.12),fs=3,fx=[dict(k='sat',a=(1.,.8))])
G_(w_(92,'किसी'),on(('compounder','zara'),1.3,az=-80,el=0,lens=36),[CP(at=(.35,.1),rot=-90,look='zara',pose='chest',bend=(0,12)),A('zara',(-.55,.0),90,emo='sad',mute=1,look='compounder')],zoom=(1.,1.10),spp=5,focus='compounder',fs=5)
def own(t0,t1):return slide(4,1.35,t0) if 0 else None
def dr_(y0,y1,t0,t1):
    x,y,z=dpos(4,1)
    def pre(an,sh):
        import pl_morgue as PM
        st=lambda:kit.metal('#a8b2b6',.1,.25,brush=1)
        def g():PM.front(4,1,True);kit.box((0,.75,-.20),(PM.DW-.16,1.5,.02),st());[kit.box((s*(PM.DW/2-.09),.75,-.13),(.02,1.5,.15),st()) for s in (-1,1)]
        e=make(g);moving(sh,e,lambda t,d:Matrix.Translation((x,y-(y0+(y1-y0)*sst(t0,d+t1,t)),z)),.8)
    return pre
G_(L(93,-.2),((1.9,-1.2,1.75),(.0,3.0,1.25),27),[CP(at=lambda t,d:(-.55+.25*min(1,t),1.0+.55*t),rot=180,mute=1,walk=.6,look=(0,14))],pre=dr_(1.35,1.35,0,0),zoom=(1.,1.10),spp=5,mood=dict(dist=2.1))
G_(w_(93,'और'),((.5,-2.2,1.65),(.05,3.9,1.35),30),[A('zara',(-.75,.2),176,emo='sad',mute=1),A('veer',(1.05,.0),182,emo='worried',mute=1)],pre=dr_(1.35,0,.3,-.9),zoom=(1.,1.16),spp=5,focus=(0,3.5,1.35),mood=dict(dist=2.1),fx=[dict(k='shake',a=lambda t,d:9*math.exp(-(t-d+.9)*5) if t>d-.9 else 0)],ex2=lambda t,d:1-.85*sst(d-.6,d,t),end=L(94,-1.9))
