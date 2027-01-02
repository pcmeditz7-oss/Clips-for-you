# scene 2: the party on the roof, the count, the world stops
from props import *
from film import *
import kit
PT=dict(people=60,free=((0,-1.2,2.5),(-3.6,4.6,1.6)))
PS=dict(people=64,look=2,seed=5,free=((-3.6,4.2,1.2),(0,-2.4,1.5)))
JP=dict(jam=1,people=60,free=((0,-1.2,2.4),(-3.6,4.6,1.4)))
JL=dict(jam=1,people=60,look=1,seed=9,free=((0,-2.5,1.5),))
from pl_roof import JM
def R(t,cam,who=(),**k):k.setdefault('opt',PT);SH(t,'roof',cam,who,**k)
def J(t,cam,who=(),**k):k.setdefault('opt',JP);k['mood']={**JM,**k.get('mood',{})};k.setdefault('fx',[]);k['fx']=k['fx']+[dict(k='haze',c='#8fc8e0',a=.5,sp=3)];k.setdefault('hand',.0016);SH(t,'roof',cam,who,**k)
def mc(n='veer',sd='R'):return lambda an,sh:held(sh,make(mic),n,sd,'y',(0,0,.035),1.15)
def vl(n='kartik',mode='eyes',sd='R'):return lambda an,sh:held(sh,make(vlog),n,sd,mode,(.03,.05,.02),1.25)
B='low'
dance=lambda s,a=.03:(lambda t,d:a*abs(math.sin((t+s)*5.4)))
def dz(n,at,rot,s=0,**k):return A(n,at,rot,z=dance(s),mute=1,pose=k.pop('pose','cheer'),emo=k.pop('emo','grin'),add={'spine01':lambda t,d:(0,8*math.sin((t+s)*2.7),4*math.sin((t+s)*2.7))},**k)
ST=(-3.6,5.65,.6)
SH(M('title',22.15),'street',((-26,-46,70),(1,30,66),30),[],zoom=(1.0,1.24),pan=(-.03,.03,0,-.02),mood=dict(off=1),g='party',fx=[dict(k='fade',a=[(0,0),(.5,1)]),dict(k='haze',c='#a070ff',a=.6)])
R(w_(4,'छत',0,-.15),((3.6,-7.6,3.5),(-1.6,4.5,1.3),20),[dz('g1',(1.3,-3.4),200,0),dz('g5',(.2,-3.0),150,.4),dz('g4',(-1.0,-3.6),170,.9)],zoom=(1.,1.10),pan=(.02,-.03,0,0),spp=5,focus=(.3,-2,1.4))
R(w_(4,'और',0,-.15),((-.6,-2.4,1.5),(4.6,6.9,4.9),22),[],zoom=(1.02,1.30),pan=(0,.03,.06,-.07),mood=dict(off=1))
R(w_(4,'जिसकी'),((3.95,3.1,4.9),(4.84,6.28,5.52),36),[],zoom=(1.,1.16),mood=dict(key='#ffd0a0',ke=40,re=20,fe=6,dist=2.5),focus=(4.8,6.1,5.5),fx=[dict(k='dust',n=60,c='#ffe0b0')])
# RJ on the stage
R(L(5,-.1),on('veer','ms',az=-14,el=-4,lens=34,ox=.03),[A('veer',ST,0,emo='grin',pose=[(0,{**POSE['mic'],'L':POSE['cheer']['L']}),(1.9,{**POSE['mic'],'L':POSE['pointL']['L']})],look=[(0,(10,4)),(1.4,'cam'),(3.,(-20,6))],add={'spine01':lambda t,d:(0,6*math.sin(t*3),0)})],pre=mc(),opt=PS,zoom=(1.,1.10),spp=5)
R(w_(5,'सोना'),rel('veer',(.75,1.15,2.35),(-.15,-3.2,1.05),21),[A('veer',ST,0,emo='grin',pose=[(0,{**POSE['mic'],'L':POSE['reachL']['L']}),(1.5,{**POSE['mic'],'L':POSE['cheer']['L']})],look=(0,6)),dz('g6',(-2.6,2.6),170,.2),dz('g4',(-4.6,2.4),190,.7)],pre=mc(),opt=PS,zoom=(1.,1.08),spp=5,focus=(-3.6,3.5,1.6))
# Kartik
R(L(6,-.05),on(('kartik','veer'),1.0,az=-4,el=3,lens=30),[A('kartik',(-.33,-1.5),8,emo='grin',pose={'R':((-.30,-.52,1.58),(-.8,.2,-.8)),'L':((.34,-.05,1.42),(.8,.4,-.4))},look='cam',mute=1,tilt=6,lean=(0,4)),A('veer',(.30,-1.36),-4,emo=[(0,'smile'),(1.3,'grin')],look=[(0,'cam'),(1.8,'kartik')],mute=1,tilt=-5)],pre=vl('kartik','cam'),zoom=(1.,1.09),spp=5)
R(w_(6,'वो'),on('kartik','cu',az=4,lens=36,oz=-.02),[A('kartik',(-.2,-1.5),0,mute=1,noblink=1,look='cam',emo=[(0,'grin'),(.35,dict(up=.9,open=.6,blink=.6,squint=.6)),(.95,dict(open=.25,blink=1,squint=1,wide=.8),.08),(1.5,'grin')],lean=[(0,0),(.9,-10),(1.05,17),(1.6,2)],tilt=[(0,0),(.9,-6),(1.05,8),(1.6,0)])],zoom=(1.,1.05),fx=[dict(k='vf'),dict(k='shake',a=lambda t,d:14 if .95<t<1.25 else 0)],kt=(2,6))
R(L(7,-.05),on('kartik','mcu',az=-6,lens=30),[A('kartik',(-.2,-1.5),6,emo='grin',look='cam',pose=[(0,'low'),(1.3,{'L':((.16,-.30,1.50),(.8,.1,-.6))}),(3.4,{'L':((.24,-.40,1.34),(.8,.1,-.6))})],tilt=lambda t,d:5*math.sin(t*2.2)),dz('g2',(1.3,.9),160,.3),dz('g1',(-1.6,1.1),200,.8)],zoom=(1.,1.06),fx=[dict(k='vf'),dict(k='glitch',a=[(0,.8),(.35,0)])],focus='kartik',spp=5)
R(w_(7,'ये'),on(('kartik','veer'),1.15,az=32,el=2,lens=36),[A('kartik',(-.35,-1.7),12,emo='grin',pose='cam',look=(0,2)),A('veer',(.42,-1.35),-16,emo='smile',look=[(0,'kartik'),(1.5,(-30,4)),(2.2,'kartik')],mute=1,tilt=4)],pre=vl('kartik','fwd'),zoom=(1.,1.10))
# Myra sings, Zara comes from the hospital
sing=lambda t,d:.25+.45*abs(math.sin(t*2.6)*math.sin(t*1.1+1))
R(L(8,-.05),on('myra','mls',az=-16,el=-5,lens=36,ox=.04),[A('myra',(-3.7,5.6,.6),0,emo='soft',mute=1,pose={**POSE['mic'],'L':((.30,-.30,1.16),(.8,.2,-.5))},look=(6,-2),face=dict(open=sing,blink=lambda t,d:.9 if math.sin(t*1.5)>.2 else 0),add={'spine01':lambda t,d:(0,7*math.sin(t*1.7),3*math.sin(t*1.7))})],pre=mc('myra'),opt=PS,zoom=(1.,1.12),fx=[dict(k='haze',c='#ff70b0',a=1.)])
R(w_(8,'और'),on('zara','mls',az=-24,el=1,lens=42,ox=.08),[A('zara',lambda t,d:(-2.2+1.05*t,-1.9),90,walk=1,emo='worried',mute=1,look=[(0,(-40,0)),(1.3,(34,2)),(2.5,(0,0))]),dz('g5',(-1.0,-.6),200,.3),dz('g6',(1.6,-.4),150,.8)],zoom=(1.,1.04),spp=5,focus='zara')
R(w_(8,'अपनी',0,-.15),on(('zara','pihu'),.95,az=-62,el=4,lens=40,oz=.02),[A('zara',(-.42,-1.6),90,kneel=1,emo='smile',mute=1,look='pihu',pose=[(0,'low'),(.5,{'R':((-.14,-.50,1.02),(-.6,.3,-1)),'L':((.14,-.50,1.02),(.6,.3,-1))},.6)]),A('pihu',[(0,(.75,-1.6)),(.9,(.38,-1.6))],-90,emo='grin',mute=1,look='zara',walk=lambda t,d:1,pose=[(0,'low'),(.7,'reach2',.5)])],zoom=(1.,1.08),focus='pihu')
R(L(9,-.05),on('pihu','cu',az=-16,el=3,lens=55),[A('pihu',(.38,-1.6),-90,emo=[(0,'soft'),(1.6,'worried')],look='zara',pose=[(0,'low'),(1.,'mouth',.5)]),A('zara',(-.42,-1.6),90,kneel=1,mute=1,emo='soft')],hide=(),focus='pihu',zoom=(1.,1.10),fs=2.8,camt=.4)
R(w_(9,'दाँत',0,-.05),on('pihu','eye',az=34,el=0,lens=62,oz=.62),[A('pihu',(.38,-1.6),-90,emo='worried',look=(0,4),pose=[(0,'low'),(.15,{'R':((-.012,-.155,1.425),(-.9,-.2,-.7))},.4)],face=dict(open=.5,smile=.5))],zoom=(1.,1.10),fs=5)
R(L(10,-.05),on('zara','cu',az=18,el=1,lens=55,ox=-.05),[A('zara',(-.42,-1.6),90,kneel=1,emo='soft',look='pihu',tilt=4),A('pihu',(.38,-1.6),-90,mute=1,emo='worried')],focus='zara',zoom=(1.,1.10),fs=2.8)
R(w_(10,'बस'),on(('zara','pihu'),1.7,az=-90,el=-4,lens=30,oz=-.10),[A('zara',(-.42,-1.6),90,kneel=1,emo='soft',look=[(0,'pihu'),(1.2,(-70,-16),.6)],pose={'R':((-.10,-.52,1.06),(-.6,.3,-1))}),A('pihu',(.38,-1.6),-90,emo='smile',mute=1,look=[(0,'zara'),(1.,(70,-20),.5)])],zoom=(1.,1.06),spp=5)
# the owner
R(L(11,-.05),on('dcosta','mls',az=6,el=-2,lens=40),[A('dcosta',lambda t,d:(.1,-.2-.62*t),0,walk=.8,emo='plot',mute=1,look='cam',pose={'L':((.05,.20,1.0),(.8,.6,-.2))}),dz('g1',(1.5,-.2),160,.2),dz('g2',(-1.6,-.5),190,.7)],camt=1.,zoom=(1.,1.04),fx=[dict(k='haze',c='#c090ff',a=1.)],spp=5,focus='dcosta')
R(w_(11,'मिस्टर'),on('dcosta','cu',az=-22,el=-1,lens=52),[A('dcosta',(.1,-1.9),0,emo=[(0,'calm'),(.5,'smile')],mute=1,look=[(0,(30,3)),(.7,'cam',.6)],tilt=-3)],zoom=(1.,1.14),fs=3)
R(w_(11,'उन्होंने'),((-.30,-2.62,1.46),(.14,-1.75,1.25),44),[A('veer',(-.25,-1.55),60,emo='smile',mute=1,pose={'L':((.02,-.44,1.22),(.8,.2,-.6),(0,0,0))},look=(0,20)),A('dcosta',(.42,-1.98),-120,emo='smile',mute=1,pose={'R':((.02,-.36,1.30),(-.7,.3,-.8)),'L':((.16,-.36,1.28),(.7,.3,-.8))},look=(0,24))],camt=.5,zoom=(1.,1.16),focus=(-.1,-1.8,1.3),fs=6)
R(w_(11,'काला'),on(('pihu','kartik'),1.0,az=10,el=2,lens=40,oz=-.12),[A('pihu',(.25,-1.7),-4,emo=[(0,'wonder'),(1.,'worried')],mute=1,look=[(0,(0,32)),(.95,'cam')],pose={'L':((.02,-.26,1.24),(.8,.3,-.7)),'R':((-.08,-.28,1.16),(-.8,.3,-.7))}),A('kartik',(-.55,-1.1),6,emo='grin',mute=1,look='pihu',pose={'R':((-.26,-.34,1.52),(-.8,.2,-.7))})],zoom=(1.,1.10),focus='pihu',fs=4)
R(w_(11,'एक',1,-.15),on('dcosta','ms',az=16,el=0,lens=44),[A('dcosta',(0,-1.8),-6,emo=[(0,'soft'),(1.1,'smile')],mute=1,look=[(0,(-10,26)),(1.1,'cam')],pose=[(0,'low'),(.15,{'R':((-.10,-.34,1.34),(-.8,.2,-.7))},.6)])],zoom=(1.,1.12),fs=4)
R(L(12,-.05),on('dcosta','mcu',az=-10,lens=46,ox=.04),[A('dcosta',(0,-1.8),0,emo='smile',look='cam',pose=[(0,'low'),(.5,'chest',.6)])],zoom=(1.,1.10),fs=3)
R(w_(12,'इसे'),on('dcosta','xcu',az=6,el=-3,lens=70),[A('dcosta',(0,-1.8),0,emo=[(0,'soft'),(1.1,'plot')],look='cam')],zoom=(1.,1.14),fs=4,ex2=(1.,.75))
R(w_(12,'चाहे'),on('dcosta','mcu',az=-58,el=1,lens=44,ox=.16),[A('dcosta',(0,-1.9),20,emo='plot',look=[(0,(0,0)),(1.,(-34,2),.8)]),A('veer',(.85,-1.0),10,emo='worried',mute=1,look='dcosta'),A('pihu',(1.25,-1.5),10,emo='worried',mute=1,look='dcosta')],zoom=(1.,1.14),focus='dcosta',fs=3.2,fx=[dict(k='red',a=[(0,0),(2,.4)])])
# five four three two one
CF=[dict(k='haze',c='#ffb070',a=.8)]
R(E(12,.35),((-3.3,6.6,2.9),(-1.2,-3.5,.9),20),[dz('g1',(-2.4,2.9),170,0),dz('g2',(-3.5,3.1),180,.5),dz('g5',(-4.5,2.8),190,.9)],opt=PS,fx=[dict(k='num',n=5,x=.5)]+CF,zoom=(1.,1.10),focus=(-3.4,3.,1.5),spp=5)
R(w_(13,'चार',0,-.06),on('pihu','mcu',az=14,el=-2,lens=40,ox=-.2),[A('pihu',(.1,-1.6),0,emo='grin',mute=1,pose='cheer',z=dance(0,.05),look=(0,-10),face=dict(open=.7))],fx=[dict(k='num',n=4,x=.76)]+CF,zoom=(1.,1.10))
R(w_(13,'तीन',0,-.06),on(('kartik','veer'),.9,az=-6,lens=34,ox=.18),[A('kartik',(-.35,-1.6),6,emo='grin',mute=1,pose={'L':POSE['cheer']['L'],'R':((-.26,-.40,1.56),(-.8,.2,-.8))},z=dance(.2),look='cam',face=dict(open=.7)),A('veer',(.35,-1.4),-4,emo='grin',mute=1,pose='cheer',z=dance(.5),look=(0,-8),face=dict(open=.6))],fx=[dict(k='num',n=3,x=.2)]+CF,zoom=(1.,1.10))
R(w_(13,'दो',0,-.06),on('myra','mcu',az=10,el=-5,lens=38,ox=-.18),[A('myra',ST,0,emo='grin',mute=1,pose={**POSE['mic'],'L':POSE['cheer']['L']},z=dance(.1),look=(0,-4),face=dict(open=.6))],pre=mc('myra'),opt=PS,fx=[dict(k='num',n=2,x=.76)]+CF,zoom=(1.,1.10))
R(w_(13,'एक',0,-.06),((1.6,-5.6,1.5),(3.4,7.5,5.2),19),[dz('g4',(1.1,-2.6),180,.1),dz('g6',(2.9,-2.2),190,.5),dz('g3',(2.0,-2.9),175,.8)],opt={**PT,'fw':3},fx=[dict(k='num',n=1,x=.5),dict(k='shake',a=3),dict(k='flash',a=lambda t,d:.35*math.exp(-((t-.5)*6)**2))]+CF,zoom=(1.,1.10),focus=(2,-2.4,1.5),spp=5)
# ---- the world stops ----
J(M('freeze'),((1.6,-5.6,1.5),(3.4,7.5,5.2),19),[A('g4',(1.1,-2.6),180,pose='cheer',emo='grin',mute=1,still=1,plate=1),A('g6',(2.9,-2.2),190,pose='cheer',emo='grin',mute=1,still=1,plate=1),A('g3',(2.0,-2.9),175,pose='cheer',emo='grin',mute=1,still=1,plate=1)],zoom=(1.10,1.13),hand=0,focus=(2,-2.4,1.5),fx=[dict(k='flash',a=[(0,1.),(.45,0)]),dict(k='sat',a=[(0,1.),(1.4,.55)])])
J(L(14,-.12),on('veer','cu',az=-8,lens=44),[A('veer',(0,-1.6),0,emo='worried',mute=1,look=[(0,(0,0)),(.55,(48,0),.3),(1.25,(-46,-4),.35),(1.9,(6,-12),.3)],pose='mic')],pre=mc(),zoom=(1.,1.10),fs=3.2)
J(E(14,.05),on('veer','ls',az=10,el=10,lens=26,oz=-.1),[A('veer',(0,-1.6),0,emo='fear',mute=1,look=[(0,(-40,0)),(.8,(44,0),.5)])],zoom=(1.30,1.0))
def gst(n,at,rot,pose='cheer',emo='grin',**k):return A(n,at,rot,pose=pose,emo=emo,mute=1,still=1,plate=1,**k)
J(L(15,-.05),((-1.5,-3.6,1.62),(.0,-1.2,1.58),34),[gst('g3',(-.95,-1.7),-20),gst('g6',(-.12,-1.35),-12,'hold'),gst('g1',(.62,-1.75),-28),gst('g5',(1.25,-1.1),-30),gst('g2',(-1.55,-.7),-10)],zoom=(1.42,1.34),pan=(-.14,.14,0,0),focus='g6',fs=6)
J(w_(15,'हाथ') if 0 else w_(15,'जम'),on('g5','mcu',az=-20,el=-6,lens=34,oz=-.2),[gst('g5',(0,-1.5),0),gst('g3',(.9,-.8),10)],zoom=(1.,1.10),focus='g5')
J(w_(15,'मुस्कान'),on('g4','cu',az=8,lens=52),[gst('g4',(0,-1.5),0,look=(0,-4))],zoom=(1.,1.14),fs=3)
J(w_(15,'साँस'),on('g2','xcu',az=-14,el=-2,lens=70,oz=.32),[gst('g2',(0,-1.5),0)],zoom=(1.,1.16),fs=4)
J(w_(15,'आसमान',0,-.12),((-.5,-2.,1.5),(-5.5,26,16),24),[],zoom=(1.25,1.02),pan=(0,0,.06,-.06),mood=dict(off=1))
J(w_(15,'और'),on('pihu','mcu',az=-26,el=-4,lens=40,ox=.12,oz=-.1),[A('pihu',(0,-1.6),0,emo='wonder',mute=1,look=(-14,-16),pose=[(0,'low'),(.3,{'R':((-.14,-.52,1.52),(-.6,.2,-1))},.9)])],zoom=(1.,1.10),fs=4)
# the girl whose eyes follow
def eyesonly(a):
    def f(st,t,d,c):g=num(a,t,d);st['gaze']=(g[0],g[1])
    return f
J(L(16,-.05),((.10,-3.9,1.50),(.02,-1.6,1.36),36),[A('g1',(.35,-1.6),0,pose='cheer',emo='grin',mute=1,still=1,fn=eyesonly([(0,(-24,0)),(2.6,(24,0))])),A('veer',lambda t,d:(-1.25+.42*t,-1.95),90,walk=.5,emo='worried',mute=1,look='g1')],camt=.5,zoom=(1.,1.08),focus='g1')
J(w_(16,'पर'),on('g1','xcu',az=0,lens=72),[A('g1',(.35,-1.6),0,pose='cheer',emo='smile',mute=1,still=1,fn=eyesonly([(0,(-25,0)),(.8,(-25,0)),(2.6,(24,1)),(3.6,(24,1)),(4.2,(0,0))]))],zoom=(1.,1.16),fs=5,kt=(2,8))
J(w_(16,'वो',1),on('g4','ms',az=0,el=0,lens=34),[A('g3',(-.72,-1.45),14,pose='cheer',emo='grin',mute=1,still=1,fn=eyesonly([(0,(20,0)),(.4,(20,0)),(.6,(-12,2))])),A('g6',(.74,-1.4),-14,pose='chest',emo='grin',mute=1,still=1,fn=eyesonly([(0,(-20,0)),(.8,(-20,0)),(1.,(12,2))])),A('g4',(0,-1.75),0,pose='cheer',emo='grin',mute=1,still=1,fn=eyesonly([(0,(22,-6)),(1.2,(22,-6)),(1.4,(0,1))]))],zoom=(1.,1.14),focus='g4')
J(w_(16,'वो',2),((0,-6.4,2.0),(0,1.5,1.2),24),[],opt=JL,zoom=(1.,1.30),mood=dict(off=1),fx=[dict(k='red',a=[(0,0),(2.4,.45)])],gnear=1.6)
# six who can still move
J(L(17,-.05),((.2,-6.2,1.75),(0,-1.5,1.25),30),[A('dcosta',(-1.75,-1.5),20,emo='worried',mute=1,look=(10,0)),A('zara',(-1.0,-1.7),14,emo='fear',mute=1,look='pihu',pose='shoulderL'),A('pihu',(-.45,-1.95),6,emo='fear',mute=1,look=(-20,-8)),A('myra',(.25,-1.65),-4,emo='fear',mute=1,look=[(0,(-30,0)),(1.4,(36,0))],pose='chest'),A('kartik',(.95,-1.75),-12,emo='worried',mute=1,look=(24,-4)),A('veer',(1.75,-1.5),-20,emo='worried',mute=1,look=[(0,(30,0)),(1.5,(-30,0))])],zoom=(1.,1.10),spp=5,focus='myra')
J(w_(17,'मैंने'),on('veer','cu',az=-34,el=14,lens=50,at='wrist.L',oz=-.05),[A('veer',(0,-1.6),0,emo='worried',mute=1,look=(6,34),pose={'L':((.02,-.34,1.24),(.8,.3,-.7)),'R':lambda *_:0} if 0 else dict(L=((.03,-.34,1.24),(.8,.3,-.7)),R=((-.04,-.36,1.30),(-.8,.3,-.7))),add={'lowerarm01.R':lambda t,d:(4*math.sin(t*9),0,0)})],zoom=(1.,1.12),focus='veer',fs=5)
J(w_(17,'वो',1),on('veer','eye',az=-12,el=24,lens=70,at='wrist.L'),[A('veer',(0,-1.6),0,emo='fear',mute=1,look=(6,34),pose=dict(L=((.03,-.34,1.24),(.8,.3,-.7))))],zoom=(1.,1.20),fx=[dict(k='red',a=[(0,0),(1.5,.45)]),dict(k='shake',a=2)],fs=8)
J(L(18,-.05),on('kartik','ms',az=-20,lens=40,ox=.10),[A('kartik',(-.2,-1.7),0,emo='fear',pose='phone',look=[(0,(-16,26)),(1.3,'veer'),(2.3,(-16,26))]),A('veer',(.72,-1.35),-26,emo='worried',mute=1,look='kartik')],pre=lambda an,sh:held(sh,make(phone('s32',3.)),'kartik','R','eyes',(0,.03,.05),1.15),zoom=(1.,1.10),focus='kartik',fs=4)
J(w_(18,'तारीख़'),rel('kartik',(.56,.24,1.76),(-.12,-.52,1.42),38),[A('kartik',(-.2,-1.7),0,emo='fear',pose='phone',look=(-16,26))],pre=lambda an,sh:held(sh,make(phone('s32',3.4)),'kartik','R','eyes',(0,.03,.05),1.3),zoom=(1.,1.24),fx=[dict(k='glitch',a=[(0,.7),(.5,.2)]),dict(k='red',a=[(0,.1),(1.5,.4)])],focus=(-.35,-2.2,1.4),fs=6)
J(L(19,-.05),on('veer','cu',az=12,lens=54,ox=-.05),[A('veer',(.5,-1.4),-10,emo=[(0,'worried'),(1.2,'dread')],look=[(0,(-30,0)),(1.1,(20,-8),.6),(2.1,(-4,-14),.6)])],zoom=(1.,1.12),fs=3)
CK=(4.82,6.27,5.52)
def face13(an,sh):
    import city
    o=make(clock(1.22*.92*.995,1.0,True,k='face13',tint='#ffe0a8'),False);o.location=(4.815,6.24,5.52);o.rotation_euler=(0,0,math.radians(-16));hands(sh,1.15,(4.80,6.20,5.52),lambda t,d:.0+max(0,t-.25)*.004,lambda t,d:math.floor(max(0,t-.25)*3)*.012+.012*min(1,(max(0,t-.25)*3%1)*6),-16)
J(M('clock_starts',-.25),((3.9,3.3,5.0),(4.82,6.27,5.55),38),[],pre=face13,mood=dict(key='#ffb080',ke=60,re=30,fe=6,dist=2.5),focus=(4.8,6.1,5.5),zoom=(1.,1.18),fx=[dict(k='shake',a=lambda t,d:14*math.exp(-(t-.25)*2.4) if t>.25 else 0),dict(k='red',a=[(0,0),(1.,.3)]),dict(k='pulse',c='#ff3018',at=(.5,.22),r=.14,a=.5)],kt=(1,6))
# the burnt man comes down the sparks
J(L(20,-.05),on('pihu','mcu',az=-22,el=-6,lens=42,ox=.10),[A('pihu',(0,-1.6),0,emo='wonder',look=[(0,(-10,-20)),(2.4,(-14,-26))],pose=[(0,'low'),(.9,{'R':((-.22,-.50,1.62),(-.6,.2,-1))},.6)]),A('zara',(.55,-1.2),0,emo='fear',mute=1,look=[(0,'pihu'),(1.6,(-20,-22))])],zoom=(1.,1.10),focus='pihu',fs=4)
def sparks(p0,dv,n=12,r=.5):
    """steps of hanging sparks"""
    def pre(an,sh):
        q=np.random.default_rng(5)
        for i in range(n):
            c=np.array(p0)+np.array(dv)*i;L1=[];L2=[]
            for k in range(22):v=q.normal(size=3)*np.array([1,1,.35]);v/=np.linalg.norm(v);a=c+v*r*.25;b=c+v*r*q.uniform(.6,1.);(L1 if k%2 else L2).append(np.array([a,(a+b)/2+(0,0,.01),b-(0,0,.05)]))
            for Ls,cc in ((L1,'#ff9a3a'),(L2,'#ffe0a0')):kit.strands('spk',Ls,.006,kit.glow(cc,10),kit.C(),.2)
            if i%3==0:kit.lamp(tuple(c+(0,0,.2)),'#ff8a3a',60,.1)
    return pre
AT=dict(ms=.6,mute=1,noblink=1)
J(w_(20,'पटाखे'),((-.5,-2.0,1.5),(-4.2,17,8.6),40),[A('aatish',lambda t,d:(-4.6+.35*t,15,7.9-.30*t),150,walk=.7,**AT)],pre=sparks((-5.2,15,8.3),(.45,0,-.32),12,.45),zoom=(1.,1.20),mood=dict(key='#ff9a50',ke=900,rim='#ff5a20',re=900,re2=300,dist=5,fe=60),fx=[dict(k='embers',n=18,z=.6)])
S0,DV=np.array((-3.4,3.4,3.9)),np.array((.36,-.44,-.28))
def down(k0=0,v=.95):
    def f(t,d):q=k0+t*v;n=math.floor(q);u=sst(.25,.85,q-n);p=S0+DV*(n+u);return (float(p[0]),float(p[1]),float(p[2]+.10*math.sin(u*3.1416)))
    return f
J(L(21,-.05),((1.4,-3.3,1.2),(-1.9,1.9,2.9),26),[A('aatish',down(1),39,walk=.95,look='cam',emo='calm',**AT)],camt=.5,pre=sparks(tuple(S0+(0,0,-.05)),tuple(DV),13,.42),zoom=(1.,1.12),mood=dict(key='#ffb070',rim='#ff5a20',re=70,dist=2.5),fx=[dict(k='embers',n=40),dict(k='haze',c='#ff8040',a=.9)],focus='aatish')
J(w_(21,'वो'),((-.55,-1.6,1.9),(-1.55,1.15,2.65),34),[A('aatish',down(3.2),39,walk=.95,look=(0,20),**AT)],pre=sparks(tuple(S0+(0,0,-.05)),tuple(DV),13,.42),zoom=(1.,1.10),mood=dict(key='#ffb070',rim='#ff5a20',re=60,dist=2.),fx=[dict(k='embers',n=50)],focus=(-1.5,1.2,2.9))
J(w_(21,'जैसे'),on('aatish','ms',az=-10,el=-5,lens=38),[A('aatish',down(7.6,.8),20,walk=.8,look='cam',emo='calm',**AT)],camt=.6,pre=sparks(tuple(S0+(0,0,-.05)),tuple(DV),13,.42),zoom=(1.,1.12),mood=dict(key='#ffc090',rim='#ff5a20',re=60,fe=14),fx=[dict(k='embers',n=60),dict(k='haze',c='#ff7030',a=1.)])
FX=[dict(k='embers',n=60),dict(k='haze',c='#ff7030',a=.9),dict(k='pulse',c='#ff6a20',at=(.5,.85),r=.4,a=.25)]
AM=dict(key='#ffc8a0',rim='#ff5a20',re=60,rim2='#50b0ff',re2=40,fe=12)
J(L(22,-.05),on('aatish','cu',az=10,lens=48),[A('aatish',(0,-1.0),0,ms=.6,noblink=1,look='cam',emo='soft',pose=[(0,'low'),(.5,'reach',.8)],tilt=(-5,7))],zoom=(1.,1.12),mood=AM,fx=FX,fs=4)
J(w_(22,'पानी'),on('aatish','xcu',az=-8,lens=66,oz=.25),[A('aatish',(0,-1.0),0,ms=.6,noblink=1,look='cam',emo='grin',tilt=(7,12))],zoom=(1.,1.16),mood=AM,fx=FX+[dict(k='red',a=.25)],fs=5)
J(L(23,-.05),on('g6','ms',az=-10,el=0,lens=36,ox=-.10),[A('g6',(-.25,-1.6),0,pose=dict(R=POSE['cheer']['R']),emo='grin',mute=1,still=1),A('aatish',(.52,-1.28),-34,ms=.6,mute=1,noblink=1,look='g6',emo='smile',pose=[(0,'low'),(.7,{'R':((-.13,-.62,1.44),(-.7,.2,-.9))},1.1)],lean=(0,6))],zoom=(1.,1.10),mood=AM,fx=FX,focus='g6')
J(w_(23,'मेहमान'),on('g6','ms',az=-4,el=0,lens=40),[A('g6',(-.25,-1.6),0,pose=dict(R=POSE['cheer']['R']),emo='grin',mute=1,still=1)],ash=(.7,3.6),zoom=(1.,1.06),mood=AM,fx=[dict(k='ash',n=90,a=1),dict(k='embers',n=30),dict(k='sat',a=(1.,.6))],kt=(1,10))
J(w_(23,'राख',0,.25),((1.0,-5.6,1.7),(-.1,-1.4,1.3),28),[A('dcosta',(-1.6,-1.9),60,emo='dread',mute=1,look='aatish'),A('zara',(-1.0,-1.6),60,emo='dread',mute=1,look='aatish',pose='mouth'),A('pihu',(-.7,-2.0),60,emo='dread',mute=1,look='aatish'),A('kartik',(-1.35,-1.2),60,emo='dread',mute=1,look='aatish'),A('myra',(-1.9,-1.35),60,emo='dread',mute=1,look='aatish'),A('aatish',(1.15,-1.0),-50,ms=.6,mute=1,noblink=1,look='pihu',emo='grin',pose='reach')],zoom=(1.,1.12),mood={**AM,'dist':2.4},fx=[dict(k='ash',n=110),dict(k='embers',n=40)],spp=5,focus=(-.2,-1.5,1.6))
J(M('freeze',72.12),on('dcosta','cu',az=-10,lens=40),[A('dcosta',(0,-1.7),0,emo='fear',look=[(0,(30,0)),(.7,'cam',.25),(1.3,(-40,0),.3)],pose=[(0,'low'),(1.1,'pointL',.3)],lean=(0,8))],zoom=(1.,1.12),fx=[dict(k='shake',a=5),dict(k='embers',n=40)],fs=3.5)
def runner(n,x,y,v,ph,**k):return A(n,lambda t,d:(x-v*t,y),-90,run=1,ph=ph,emo='fear',mute=1,**k)
J(w_(24,'सब',0,-.05),((-7.6,-3.2,1.3),(-2.,-1.0,1.25),24),[runner('dcosta',-2.4,-.9,3.,0),runner('kartik',-.6,-1.5,3.2,.3),runner('zara',-1.2,-.5,3.,.6),runner('pihu',-1.5,-1.6,3.1,.2),runner('myra',-.3,-.6,3.1,.8),runner('veer',.6,-1.2,3.2,.5)],opt={**JP,'free':((0,-1.2,2.4),(-4,-1.2,2.),(-7.5,-2.5,1.8))},zoom=(1.,1.12),fx=[dict(k='shake',a=8),dict(k='embers',n=60)],spp=5,focus=(-2.5,-1,1.4),ex2=lambda t,d:1-sst(d-.25,d,t),end=M('freeze',77.35))
if __name__=='__main__':pass
