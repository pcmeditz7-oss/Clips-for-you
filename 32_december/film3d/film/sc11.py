# scene 11: the party is alive again, as if nothing had happened
from props import *
from film import *
import kit
ST=(-3.6,5.65,.6)
PT=dict(people=60,free=((0,-1.2,2.5),(-3.6,4.6,1.6)),seed=8,tm=(.0055,.066))
PS=dict(people=64,look=2,seed=6,free=((-3.6,4.2,1.2),(0,-2.4,1.5)),tm=(.0055,.066))
def R(t,cam,who=(),**k):k.setdefault('opt',PT);SH(t,'roof',cam,who,**k)
dance=lambda s,a=.03:(lambda t,d:a*abs(math.sin((t+s)*5.4)))
def dz(n,at,rot,s=0,**k):return A(n,at,rot,z=dance(s),mute=1,pose=k.pop('pose','cheer'),emo=k.pop('emo','grin'),add={'spine01':lambda t,d:(0,8*math.sin((t+s)*2.7),4*math.sin((t+s)*2.7))},**k)
CF=[dict(k='haze',c='#ffb070',a=.8)]
R(M('back_to_life',-.03),((1.6,-5.6,1.5),(3.4,7.5,5.2),19),[dz('g4',(1.1,-2.6),180,.1),dz('g6',(2.9,-2.2),190,.5),dz('g3',(2.0,-2.9),175,.8)],opt={**PT,'fw':4},zoom=(1.13,1.02),focus=(2,-2.4,1.5),spp=5,fx=[dict(k='flash',a=lambda t,d:1.1*math.exp(-t*1.4))]+CF)
R(L(120,-.05),((3.6,-7.4,3.2),(-1.6,4.5,1.2),20),[dz('g1',(1.3,-3.4),200,0),dz('g5',(.2,-3.0),150,.4),dz('g2',(-1.0,-3.6),170,.9)],zoom=(1.,1.10),pan=(.02,-.03,0,0),spp=5,focus=(.3,-2,1.4))
R(w_(120,'जैसे'),on(('g2','g5'),1.0,az=-4,el=-2,lens=30),[dz('g2',(-.75,-1.5),8,.2),dz('g5',(0,-1.3),0,.6),dz('g4',(.75,-1.5),-8,.9)],zoom=(1.,1.10),spp=5)
R(w_(120,'पर',0,-.3),rel('zara',(.52,.22,1.68),(-.10,-.52,1.36),38),[A('zara',(-.2,-1.7),0,emo='wonder',mute=1,pose='phone',look=(-14,26))],pre=lambda an,sh:held(sh,make(phone('s1',3.)),'zara','R','eyes',(0,.03,.05),1.3),zoom=(1.,1.16),focus=(-.33,-2.15,1.25),fs=6)
R(w_(120,'ख़ाली',0,-.65),((-3.1,1.6,1.7),(-3.6,6.2,1.55),30),[],opt=PS,zoom=(1.,1.18),mood=dict(off=1),fx=[dict(k='pulse',c='#ffd8f0',at=(.5,.45),r=.25,a=.35)])
LA=dict(face=dict(open=lambda t,d:.2+.35*abs(math.sin(t*6))))
R(w_(120,'किसी'),on(('g1','g3'),1.0,az=10,lens=36),[A('g1',(-.38,-1.6),40,emo='grin',mute=1,look='g3',pose='hold',**LA),A('g3',(.42,-1.6),-44,emo='grin',mute=1,look='g1',pose='hold',add={'head':lambda t,d:(4*math.sin(t*5),0,0)})],zoom=(1.,1.08),fs=4)
VX=dict(drop=('wband',))
R(L(121,-.05),on(('veer2','g7'),1.0,az=12,lens=36),[A('veer2',(-.42,-1.6),46,emo='worried',mute=1,look='g7',pose=[(0,'low'),(.3,{'R':((-.16,-.40,1.24),(-.8,.2,-.7),(0,0,-60))},.5)],**VX),A('g7',(.45,-1.6),-42,emo='calm',mute=1,look='veer2')],zoom=(1.,1.08),fs=4)
R(w_(121,'उसने'),on('g7','cu',az=14,lens=50),[A('g7',(.45,-1.6),-42,emo=[(0,'calm'),(.9,'worried')],mute=1,look=[(0,(-20,-8)),(.9,'veer2' if 0 else (4,0),.3)],tilt=(0,7),face=dict(open=lambda t,d:.25*abs(math.sin(t*6)) if .9<t<2.3 else 0))],zoom=(1.,1.12),fs=3)
R(L(122,-.05),on(('veer2','zara'),.85,az=-30,el=2,lens=40),[A('zara',(-.06,-1.60),96,emo='cry',mute=1,tilt=-8,look=(0,4),face=dict(blink=.9),pose={'R':((.06,-.38,1.34),(-.9,.1,-.4)),'L':((.02,-.40,1.24),(.9,.1,-.4))}),A('veer2',(.27,-1.60),-84,emo=[(0,'soft'),(1.8,'calm')],mute=1,ms=.35,look=[(0,(0,8)),(1.8,'cam',.6)],pose={'R':((.02,-.34,1.26),(-.9,.1,-.5))},**VX)],zoom=(1.,1.12),spp=5,focus='veer2',fs=5)
R(w_(122,'पीहू'),on('pihu','cu',az=-8,el=1,lens=50),[A('pihu',(.3,-2.0),0,emo=[(0,'worried'),(1.4,'dread')],mute=1,look=(0,-10))],zoom=(1.,1.16),fs=3)
R(w_(122,'वो'),on('veer2',.42,az=0,el=-2,lens=52,oz=.9),[A('veer2',(0,-1.5),0,emo='calm',mute=1,still=1,**VX)],zoom=(1.,1.30),fs=4,fx=[dict(k='sat',a=(1.,.35)),dict(k='red',a=(0,.35))],ex2=lambda t,d:1-.85*sst(d-.6,d,t),end=L(123,-1.9))
