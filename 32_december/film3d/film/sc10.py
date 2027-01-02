# scene 10: the chase, the button eye, two Veers at the lift door
from props import *
from film import *
import kit,gir
from gir import one,pull,btn,G2
import pl_corr as PC
OP=dict(open_=1)
FS=lambda a=.35,r=8:[dict(k='flick',a=a,r=r),dict(k='haze',c='#ff6040',a=.9)]
def K(t,cam,who=(),**k):k['fx']=k.get('fx',[])+(FS() if not k.pop('calm',0) else [dict(k='haze',c='#ff6040',a=.6)]);k.setdefault('opt',OP);SH(t,'corr',cam,who,**k)
def LF(t,cam,who=(),**k):k['fx']=k.get('fx',[])+[dict(k='bulb')];k.setdefault('pre',one);SH(t,'lift',cam,who,**k)
def rn(n,x,y,v=3.3,ph=0,rot=180,**k):return A(n,lambda t,d:(x,y+v*t),rot,**{**dict(run=1,ph=ph,emo='fear',mute=1),**k})
def mon(n,x,y,v=2.2,**k):return A(n,lambda t,d:(x+.10*math.sin(t*5+y),y+v*t),180,**{**dict(walk=1,ph=.3*x,mute=1,noblink=1,pose='claw',face=dict(open=.9),look='cam',lean=10),**k})
BD={'neck01':(22,0,0),'head':(16,0,0),'spine05':(10,0,0)}
K(L(106,-2.1),((.25,4.2,1.25),(-.05,-4,1.35),24),[rn('zara',.35,-3.2,ph=.1,look=[(0,(0,0)),(.9,(-50,0),.3),(1.5,(0,0),.3)]),rn('pihu',-.15,-2.2,ph=.5),rn('veer',-.60,-3.6,ph=.8,look=[(0,(40,0)),(.7,(0,0),.3)])],zoom=(1.,1.06),fx=[dict(k='shake',a=7),dict(k='fade',a=[(0,0),(.25,1)])],spp=5,focus='pihu',mood=dict(dist=2.4))
K(L(106,-.05),((.0,5.2,1.35),(0,-3,1.35),24),[rn('pihu',.10,.2,ph=.3),rn('zara',.62,-.5,ph=.6),rn('veer',-.55,-.4,ph=.1),mon('battisi',.0,-6.4,add=BD),mon('tareekh',-.85,-5.4),mon('aatish',.85,-5.2)],zoom=(1.,1.08),fx=[dict(k='shake',a=7)],spp=5,focus='veer',mood=dict(dist=2.6))
Q=dict(mood=dict(dist=1.8,ke=34,re=50))
K(w_(106,'आग',0,-.08),on('aatish','cu',az=6,el=-4,lens=30),[mon('aatish',0,-1.,1.1,add={'head':lambda t,d:(0,0,8*math.sin(t*9))})],camt=.8,zoom=(1.,1.14),fx=[dict(k='embers',n=70,z=1.3),dict(k='shake',a=10)],**Q)
K(w_(106,'काग़ज़',0,-.08),on('tareekh','cu',az=-8,el=-2,lens=30),[mon('tareekh',0,-1.,1.1,add={'head':lambda t,d:(0,0,-8*math.sin(t*9))})],camt=.8,zoom=(1.,1.14),fx=[dict(k='pages',n=34,v=3.,b=.7),dict(k='shake',a=10)],**Q)
K(w_(106,'दाँत',0,-.08),on('battisi','xcu',az=4,el=-3,lens=34,oz=.4),[mon('battisi',0,-1.,.9,pose='low',add={'neck01':(8,0,0),'head':(6,0,0)},face=dict(open=1.1))],camt=.7,zoom=(1.,1.18),fx=[dict(k='shake',a=12),dict(k='red',a=.35)],**Q)
GQ=(.0,15.0)
def GQ_(**k):return A('girdhari',(-.0,14.9),0,**{**dict(ms=.3,noblink=1,mute=1,look=(0,0)),**k})
K(w_(106,'सामने'),((.15,2.6,1.55),(0,13.,1.35),27),[rn('pihu',.05,5.6,ph=.2),rn('zara',.55,5.2,ph=.5),rn('veer',-.5,5.3,ph=.9)],zoom=(1.,1.14),fx=[dict(k='shake',a=6)],spp=5,focus='pihu',mood=dict(dist=2.4))
K(w_(106,'और'),((.0,10.3,1.45),(0,15.,1.35),36),[GQ_()],zoom=(1.,1.30),spp=5,mood=dict(dist=1.9,key='#ffe0b8',rim='#ff3418'))
K(w_(106,'जैसे'),on('girdhari','cu',az=0,el=-2,lens=42),[GQ_(tilt=(0,11),look='cam')],zoom=(1.,1.16),fs=4,mood=dict(key='#ffe8d0'),calm=1,pre=one)
# which date?
GX=(.66,.62)
LF(L(107,-.05),on('girdhari','ms',az=-10,el=-3,lens=36),[A('girdhari',GX,-24,ms=.35,noblink=1,look='cam',face=dict(open=.3),pose=[(0,'low'),(.2,{'L':((.10,-.50,1.30),(.6,.2,-1),(0,0,60))},.6)],tilt=-5)],zoom=(1.,1.12),fx=[dict(k='voice',at=(.5,.3),c='#ff7a3a',a=.25)],fs=4.5)
LF(L(108,-.25),on('pihu','mcu',az=-14,el=-1,lens=40,ox=.05),[A('pihu',(-.35,-.10),130,emo=[(0,'fear'),(.5,'stern')],look='girdhari' if 0 else (4,-22),pose=[(0,'low'),(.35,'point',.3)])],zoom=(1.,1.12),fx=[dict(k='shake',a=2.5)],fs=3.5)
LF(w_(108,'इनकी'),on('girdhari','eye',az=8,lens=90,at='button'),[A('girdhari',GX,-24,ms=.35,noblink=1,mute=1,look='cam')],zoom=(1.,1.45),fs=8,fx=[dict(k='glow',at=(.5,.5),r=.17,c='#ffb040',a=(.1,.6))])
LF(w_(108,'एक',2),on(('zara','pihu'),1.0,az=-10,lens=34),[A('zara',(-.62,.10),126,emo='fear',mute=1,look=[(0,'pihu'),(.7,(0,-6),.3)]),A('pihu',(-.35,-.28),130,emo='stern',look=(4,-22),pose='point'),A('veer',(-.95,-.45),118,emo='stern',mute=1,look=[(0,'pihu'),(.9,(0,0),.25)])],zoom=(1.,1.10),spp=5,focus='pihu',fs=5)
# the button is torn out
LF(L(109,-.05),on(('veer','girdhari'),1.05,az=-78,el=0,lens=32),[A('veer',(-.10,.28),118,emo='angry',mute=1,look='girdhari',lean=6,pose=[(0,'low'),(.15,{'R':((-.02,-.62,1.58),(-.7,.2,-.9))},.35)]),A('girdhari',GX,-62,ms=.35,noblink=1,mute=1,look='veer')],zoom=(1.,1.14),fx=[dict(k='shake',a=4)],fs=5,focus='veer',spp=5)
PT=M('button_pulled')-w_(109,'पूरी',0,-.7)
EY=dict(at=GX,rot=-24)
LF(w_(109,'पूरी',0,-.7),dict(n=G2,sz='xcu',az=12,el=0,lens=58,ox=-.18,oz=0.,roll=0,clip=.02,at=None),[A(G2,GX,-24,ms=.3,noblink=1,mute=1,look='cam',tilt=lambda t,d:2.5*math.sin(t*17)*(t>.6),face=dict(open=[(0,.2),(PT,1.)]))],pre=pull((.018,-.006,.085),.5,PT+.05),zoom=(1.,1.14),fx=[dict(k='shake',a=lambda t,d:2+6*sst(.5,PT,t)),dict(k='red',a=(0,.4))],fs=7,kt=(1,6))
LF(M('button_pulled',-.06),dict(n=G2,sz='cu',az=6,el=-3,lens=34,ox=0,oz=0,roll=0,clip=.02,at=None),[A(G2,GX,-24,ms=1.,noblink=1,mute=1,look=(0,-8),tilt=lambda t,d:9*math.sin(t*27),lean=[(0,0),(.2,-10)],face=dict(open=1.2))],pre=pull((.02,-.006,.10),0,.05,fly=(.9,.5,.9)),zoom=lambda t,d:1+.18*sst(0,.12,t),fx=[dict(k='flash',a=[(0,.8),(.2,0)]),dict(k='shake',a=20),dict(k='red',a=.4)],kt=(1,4))
LF(w_(109,'में',0,-.35),((.55,.30,1.84),(.93,1.25,1.94),46),[],zoom=(1.05,1.25),fx=[dict(k='glow',at=(.5,.5),r=.45,c='#ff3a14',a=1.,fl=.5),dict(k='shake',a=14),dict(k='red',a=.3)],pre=None)
def throw(an,sh):
    e=btn();moving(sh,e,lambda t,d:Matrix.Translation((-.10-.55*(t/d),.55-1.15*(t/d),1.55+.42*math.sin(3.14*min(1,t/d))-.10*t/d))@Matrix.Rotation(t*13,4,(.3,1,.2))@Matrix.Scale(1.5,4),1.)
LF(w_(109,'मैंने',1),((-.95,-.95,1.55),(-.15,.5,1.72),30),[A('veer',(.05,.52),118 if 0 else -28,emo='scream',mute=1,look='cam',pose=[(0,{'R':((-.20,-.10,1.75),(-.9,.3,-.2))}),(.05,'reach',.3)]),],pre=[one,throw],zoom=(1.,1.10),fx=[dict(k='shake',a=3)],focus='veer',fs=6,kt=(1,5))
K(w_(109,'और',1),((.25,14.3,1.45),(-.05,8.5,1.1),25),[A('veer1' if 0 else 'veer',lambda t,d:(.10,11.9-1.15*t-.25*t*t),178,emo='scream',mute=1,look=(0,-6),lean=-14,pose=[(0,'reach2'),(1.5,'reach')]),A('girdhari',lambda t,d:(.02,11.35-1.15*t-.25*t*t),176,mute=1,noblink=1,look=(0,0),pose={'R':((-.10,-.42,1.42),(-.8,.2,-.6)),'L':((.14,-.42,1.36),(.8,.2,-.6))},face=dict(open=1.))],zoom=(1.,1.06),fx=[dict(k='shake',a=7),dict(k='mul',a=lambda t,d:1-.9*sst(d*.45,d,t))],spp=5,focus='veer',mood=dict(dist=2.2))
LF(E(109,.1),on(('zara','pihu'),1.0,az=-8,lens=29),[A('zara',(-.35,.62),10,emo='cry',mute=1,look=(0,4),pose='hold'),A('pihu',(.10,.42),0,emo='cry',mute=1,look=(0,0))],zoom=(1.,1.08),focus='zara',fs=4,pre=lambda an,sh:tear(sh,'zara',.03,.1,1.4))
def lit1(an,sh):
    one();c=actor('girdhari');me=gir.gold(c)['o'].data
    def g():o=bpy.data.objects.new('btn',me);kit.C().objects.link(o);q=bpy.data.objects.new('one',gir.num1());kit.C().objects.link(q);q.location=(0,0,.0068);q.scale=(1.75,1.75,1);kit.rod([(math.sin(a)*.0215,math.cos(a)*.0215,0) for a in np.linspace(0,6.283,24,endpoint=False)],.0022,kit.glow('#a8ffb8',14),0,True)
    e=make(g,False);e.matrix_world=Matrix(((0,0,-1,1.195),(-1,0,0,.418),(0,1,0,1.520),(0,0,0,1)))@Matrix.Scale(1.35,4);kit.lamp((1.12,.418,1.53),'#a8ffb8',2.2,.02)
LF(M('button_1_lit',-.12),((.84,.33,1.55),(1.33,.46,1.49),44),[],pre=lit1,zoom=(1.,1.20),fs=6,focus=(1.2,.45,1.51),fx=[dict(k='flash',a=[(0,0),(.1,.35),(.5,0)],c='#a8ffb8'),dict(k='pulse',c='#a8ffb8',at=(.5,.42),r=.2,a=.5)])
# ---- two Veers
IN=[A('zara',(-.62,14.25),0,emo='fear',mute=1,plate=1,front=1,still=1,look=(6,0)),A('pihu',(.66,14.35),0,emo='fear',mute=1,plate=1,front=1,still=1,look=(-6,0))]
VM=dict(dist=1.9,key='#ffe0c0',ke=36)
K(L(110,-.3),((.06,15.45,1.55),(0,9,1.30),25),[A('veer1',lambda t,d:(-.10,8.0+1.35*min(t,2.2)),180,run=lambda t,d:1 if t<2.1 else .001,emo='fear',look=(0,0),pose=[(0,{}) if 0 else (0,'low'),(.4,'reach',.5)])]+IN,zoom=(1.,1.14),fx=[dict(k='shake',a=3)],spp=5,focus='veer1',mood=VM,camt=.8)
VV=lambda **k:A('veer1',(-.36,11.7),172,**{**dict(mute=1,emo='fear'),**k})
V2=lambda **k:A('veer2',(.40,11.7),188,**{**dict(mute=1,emo='fear'),**k})
K(L(111,-.06),((.05,15.45,1.55),(.02,11.,1.42),29),[VV(emo='dread',look='veer2'),V2(at=None) if 0 else A('veer2',lambda t,d:(.40+.55*(1-sst(0,.35,t)),11.7),188,emo='fear',look=[(0,(0,0)),(1.6,'veer1',.3),(2.2,(0,0),.3)],pose=[(0,'low'),(.3,'reachL' if 0 else 'point',.4)])]+IN,zoom=(1.,1.12),fx=[dict(k='shake',a=2.5)],spp=5,focus='veer2',mood=VM)
K(L(112,-.05),on('veer1','cu',az=-14,lens=44),[VV(mute=0,emo='angry',look=[(0,'veer2'),(.9,(-6,0),.3)])],zoom=(1.,1.10),fx=[dict(k='shake',a=3.5)],fs=3.5)
K(L(113,-.05),on(('veer1','veer2'),.50,az=8,el=0,lens=40),[A('veer1',(-.27,11.7),174,mute=1,emo='fear',look=(-4,0)),A('veer2',(.27,11.7),186,mute=1,emo='fear',look=(4,0))],zoom=(1.,1.14),fs=5,focus='veer1')
def big13(h,m):
    def pre(an,sh):e=make(clock(1.,1.2,True,1),False);e.location=(0,-4.0,3.0);hands(sh,1.,(0,-4.0,3.0),h,m)
    return pre
def dial(t,h,m,**k):k.setdefault('mood',dict(key='#ffd8a0',ke=40,re=40,re2=30,fe=6,dist=2.4));SH(t,'black',((.25,-7.6,2.75),(0,-4.05,3.02),44),[],opt=dict(floor=0,e=0),pre=big13(h,m),focus=(0,-4.05,3.),**k)
dial(w_(113,'और'),lambda t,d:.985,lambda t,d:.962+.004*math.floor(t*2)/2,zoom=(1.,1.20),fx=[dict(k='pulse',c='#ff2010',at=(.5,.18),r=.14,a=.9),dict(k='shake',a=lambda t,d:7*math.exp(-(t%.5)*9)),dict(k='red',a=(.05,.4)),dict(k='dust',n=50,c='#ffd890')],kt=(2,6))
ZI=(-.25,14.2)
K(L(114,-.05),on('zara','cu',az=10,lens=44),[A('zara',ZI,0,emo='stern',look=[(0,(-12,0)),(1.1,(12,0),.2)])],zoom=(1.,1.12),fs=3.5,calm=1,mood=dict(key='#ffe8d0'))
K(L(115,-.05),on('veer1','cu',az=10,lens=46),[VV(mute=0,emo=[(0,'worried'),(1.4,'fear')],look=[(0,(-24,8)),(1.1,(0,0),.3)])],zoom=(1.,1.10),fs=3.2)
K(w_(115,'मैंने'),on('veer1','ms',az=-12,lens=36),[VV(mute=0,emo='fear',look=(0,0),pose=[(0,'low'),(.1,{'R':((-.22,-.42,1.30),(-.8,.2,-.7),(0,0,-70)),'L':((.22,-.42,1.30),(.8,.2,-.7),(0,0,70))},.35)])],zoom=(1.,1.08),fx=[dict(k='shake',a=2.5)],fs=4)
K(L(116,-.1),on('veer2','cu',az=-6,lens=50),[V2(mute=0,emo='calm',look=(0,0),ms=.25)],zoom=(1.,1.14),fs=3.2,calm=1)
K(w_(116,'वो'),on('zara','cu',az=-10,lens=52),[A('zara',ZI,0,emo=[(0,'worried'),(1.,'cry')],mute=1,look=(12,0))],pre=lambda an,sh:tear(sh,'zara',.03,1.0,2.4),zoom=(1.,1.10),fs=3,calm=1,mood=dict(key='#ffe8d0'))
K(L(117,-.05),((.05,15.45,1.55),(.02,11.6,1.38),30),[VV(emo='cry',look='veer2' if 0 else (0,0),pose=[(0,'low'),(.3,'reachL',.5)]),A('veer2',lambda t,d:(.36,11.75+.55*sst(.9,d,t)),186,emo='calm',mute=1,look=(0,0),pose=[(0,'low'),(.5,'reach',.5)]),A('zara',(-.74,14.15),0,emo='worried',mute=1,look=[(0,(-10,0)),(.5,(10,0),.3)],pose=[(0,'low'),(.35,'reachL',.5)]),A('pihu',(.70,14.4),0,emo='fear',mute=1,plate=1,front=1,still=1)],zoom=(1.,1.10),spp=5,focus='veer2',mood=VM)
K(w_(117,'और'),on(('veer2','zara'),.95,az=62,el=1,lens=32),[A('veer2',lambda t,d:(.20,13.0+.75*sst(0,.9,t)),182,emo='calm',mute=1,look='zara',pose='reach',lean=(8,0)),A('zara',(-.20,14.55),12,emo='cry',mute=1,look='veer2',pose='reachL')],camt=.8,zoom=(1.,1.08),fx=[dict(k='shake',a=4)],focus='veer2',spp=5,calm=1)
K(w_(117,'जिसे',0,-.15),on('veer2','xcu',az=6,lens=58),[A('veer2',(.20,14.2),182,mute=1,ms=.25,noblink=1,look='cam',emo=[(0,'calm'),(.8,'plot',.6)])],zoom=(1.,1.16),fx=[dict(k='red',a=(0,.35))],fs=4.5,calm=1)
def leaves(t0=0.,t1=.42,a=.77):
    def pre(an,sh):
        for s in (-1,1):e=make(lambda s=s:PC.leaf(s));moving(sh,e,lambda t,d,s=s:Matrix.Translation((s*a*(1-sst(t0,t1,t)),13.03,0)),.5)
    return pre
def shut(an,sh):[e.__setattr__('location',(0,13.03,0)) for e in (make(lambda:PC.leaf(-1),False),make(lambda:PC.leaf(1),False))]
K(M('doors_shut',-.42),((.05,15.4,1.5),(0,11.6,1.35),30),[A('veer1',lambda t,d:(-.05,11.42+1.9*min(t,.4)),180,emo='scream',mute=1,run=lambda t,d:1 if t<.4 else .001,pose='reach2',look=(0,0))],pre=leaves(),zoom=(1.,1.06),fx=[dict(k='shake',a=lambda t,d:16*math.exp(-(t-.42)*4) if t>.42 else 3)],spp=5,mood=VM,kt=(1,4))
pd=lambda t,f=2.6:(t*f)%1<.16
PO=lambda a=.0:{'R':((-.15,-.46,1.56),(-.7,.2,-.8),(-50,0,0)),'L':((.15,-.46,1.52),(.7,.2,-.8),(-50,0,0))}
K(L(118,.35),on('veer1','cu',az=-8,lens=42),[A('veer1',lambda t,d:(-.05,11.2+.06*pd(t)),180,emo='fear',look=(0,0),pose=PO())],opt={},zoom=(1.,1.08),fx=[dict(k='shake',a=lambda t,d:10 if pd(t) else 1)],fs=4,kt=(1,6),mood=dict(ke=34))
K(w_(118,'मैं'),((.3,15.2,1.5),(0,13.,1.35),27),[],pre=shut,zoom=(1.,1.14),calm=1,mood=dict(off=1),fx=[dict(k='shake',a=lambda t,d:12 if pd(t) else 0),dict(k='dust',n=70,c='#e0d0b0'),dict(k='bulb')])
K(w_(118,'रात'),((.1,12.5,1.60),(-.05,7,1.5),30),[A('veer1',[(0,(-.42,11.3)),(.1,(-.42,11.3))],[(0,172),(.5,172),(1.1,20)],emo='cry',look=[(0,(0,0)),(1.,(0,0))],pose='low'),mon('battisi',.10,6.2,.55,add=BD,walk=.6),mon('aatish',.82,7.4,.55,walk=.6),mon('tareekh',-.80,4.4,.55,walk=.6)],opt={},zoom=(1.06,1.),fx=[dict(k='embers',n=30),dict(k='shake',a=2)],spp=5,focus='veer1',mood=dict(dist=2.,re=50))
K(E(118,.1),on('veer1','xcu',az=-6,lens=56),[A('veer1',(0,11.3),10,emo='dread',mute=1,noblink=1,look=(0,0))],opt={},zoom=(1.,1.2),fx=[dict(k='embers',n=40,z=1.3)],fs=4,ex2=lambda t,d:1-sst(.1,d-.05,t))
dial(M('thirteen',-.05),lambda t,d:1.,lambda t,d:1.,zoom=(1.,1.32),fx=[dict(k='pulse',c='#ff2010',at=(.5,.18),r=.20,a=1.),dict(k='shake',a=lambda t,d:18*math.exp(-(t%1.25)*3)),dict(k='red',a=.25),dict(k='flash',a=lambda t,d:sst(.8,d-.1,t)**1.5,c='#fffcf0')],kt=(2,12),end=M('back_to_life',-.03))
