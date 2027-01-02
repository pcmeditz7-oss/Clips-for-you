# scene 9: the clock tower. Ghadimunha, the deal, Ginni
from props import *
from film import *
import kit
def T_(t,cam,who=(),w=1.,**k):
    """w: how fast the wheels turn"""
    p=k.pop('pre',None);p=p if isinstance(p,list) else [p] if p else []
    def gears(an,sh):
        # the wheels are part of the still picture when they are far; near ones really turn
        if not k.get('turn'):return
        for q in k['turn']:
            e=an.get(f'gear{q}')
            if e is None:continue
            for c in e.children:c['live']=1
    k['fx']=k.get('fx',[])+[dict(k='dust',n=70,c='#ffd890'),dict(k='haze',c='#ffc070',a=.5,sp=4)];k['pre']=p or None;SH(t,'tower',cam,who,**k)
def wheels(ids=(0,2),w=.5):
    """real turning wheels in this shot"""
    def pre(an,sh):
        import pl_tower as PT
        for q in ids:
            p,R,T,h=PT.GE[q];e=make(lambda q=q:PT.gear(R,T,h,kit.metal('#a87a30',.35,.3,'#3a1a0a',bump=.2) if q%3 else kit.metal('#3a3a3e',.6,.4),5+q%3));e['p']=p;PT.turning(sh,e,w*(1 if q%2 else -1)*1.5/R,q*.3)
    return pre
GA=(0,2.9)
def GM(at=GA,rot=0,**k):return A('ghadi',at,rot,**{**dict(z=.42,sit=.66,noblink=1,ms=.35,pose={'R':((-.36,-.34,.83),(-.9,.3,-.3)),'L':((.36,-.34,.83),(.9,.3,-.3))}),**k})
def GS(at=(0,1.6),rot=0,**k):return A('ghadi',at,rot,**{**dict(noblink=1,ms=.5),**k})
HG=('gear0','gear2')
T_(L(94,-1.9),((.5,-4.9,1.35),(0,4,2.9),21),[GM(mute=1)],pre=[wheels((0,2),.45)],hide=HG,zoom=(1.,1.14),spp=5,mood=dict(dist=2.6),fx=[dict(k='fade',a=[(0,0),(.6,1)])])
T_(w_(94,'काला'),on('ghadi','ls',az=-26,el=-8,lens=36,oz=.06),[GM(mute=1)],zoom=(1.,1.08),pan=(0,0,.06,-.03),mood=dict(dist=1.9))
T_(w_(94,'लंबी'),on('ghadi','mcu',az=22,el=-10,lens=44,oz=-.28),[GM(mute=1,tilt=(0,4))],zoom=(1.,1.08),fs=4)
T_(w_(94,'और'),on('ghadi','cu',az=-8,el=-2,lens=42),[GM(mute=1,look='cam',tilt=(4,-3))],zoom=(1.,1.14),fs=4)
T_(w_(94,'जिसके'),on('ghadi','xcu',az=6,el=0,lens=60,ox=-.16,oz=-.1),[GM(mute=1,look='cam')],zoom=(1.,1.22),fx=[dict(k='shake',a=1.5)],fs=5)
T_(w_(94,'बत्तीस'),((-.9,-1.9,.75),(0,3.0,2.0),26),[GM(at=[(0,(0,2.9)),(.2,(0,2.9)),(1.5,(0,2.2))],mute=1,sit=0,z=[(0,.3),(1.4,.42)],pose='low',bend=[(0,38),(1.4,0)],look='cam')],pre=[wheels((0,2),.7)],hide=HG,zoom=(1.,1.14),spp=5,mood=dict(dist=2.2),kt=(2,7))
# 26 years ago
DC=(-.55,-1.5);PI=(-.10,-1.75)
T_(L(95,-.05),on('ghadi','ms',az=-10,el=-8,lens=36),[GS(pose=[(0,'low'),(1.2,'point',.6)],look=(0,8),tilt=lambda t,d:5*math.sin(t*1.1))],zoom=(1.,1.10),fs=4)
T_(w_(95,'अकेला',0,-.12),on('dcosta','cu',az=10,el=1,lens=50),[A('dcosta',DC,180,emo='dread',mute=1,look=(0,-16))],zoom=(1.,1.16),fs=3)
T_(L(96,-.05),on(('dcosta','pihu'),1.2,az=-14,lens=36,oz=.05),[A('dcosta',DC,176,emo='cry',look=[(0,(0,-14)),(1.1,(8,10),.6)],pose={'L':((.20,-.30,1.00),(.8,.3,-.6)),'R':[] if 0 else ((-.05,-.22,1.26),(-.8,.2,-.7))}),A('pihu',(-.14,-1.62),182,emo='fear',mute=1,look=(-20,-14))],zoom=(1.,1.08),focus='dcosta',fs=4)
PA=dict(opt=dict(people=40,free=((0,-1.2,2.5),)),g='dial')
def P_(t,cam,who,**k):k['fx']=k.get('fx',[])+[dict(k='sat',a=.35),dict(k='haze',c='#ffc080',a=1.3)];SH(t,'roof',cam,who,**{**PA,**k})
P_(w_(96,'गिन्नी'),on(('dcosta','ginni'),1.3,az=-76,el=2,lens=34),[A('dcosta',(-.35,-1.6),90,kneel=1,emo='smile',mute=1,look='ginni',pose=[(0,'reach2'),(1.1,'low',.5)]),A('ginni',lambda t,d:(.50+.55*max(0,t-1.0),-1.6),lambda t,d:-90+180*sst(.8,1.3,t),emo='smile',mute=1,look=(0,-6),walk=lambda t,d:1. if t>1 else .001)],zoom=(1.,1.10),spp=5,focus='dcosta',fx=[dict(k='flash',a=[(0,.8),(.4,0)],c='#ffe0b0')])
P_(w_(96,'पापा'),on('dcosta','mcu',az=14,lens=44),[A('dcosta',(0,-1.6),0,emo='smile',mute=1,pose={'R':((-.055,-.165,1.60),(-.9,0,-.5)),'L':((.055,-.165,1.60),(.9,0,-.5))},tilt=lambda t,d:4*math.sin(t*3),look=(0,8))],zoom=(1.,1.10),fs=3)
P_(w_(96,'और'),((-.4,-5.2,1.25),(.0,-.9,1.3),28),[A('dcosta',lambda t,d:(.0+.10*t,-.2-1.7*t),0,run=1,emo='fear',mute=1,look=[(0,(30,0)),(.8,(0,0),.3)])],zoom=(1.,1.10),fx=[dict(k='embers',n=70,z=1.3),dict(k='red',a=.3),dict(k='shake',a=5)],spp=5)
T_(w_(96,'डर'),on('dcosta','cu',az=-10,el=0,lens=52),[A('dcosta',DC,180,emo='cry',look=[(0,(0,18)),(1.2,'cam',.7)])],pre=[lambda an,sh:(tear(sh,'dcosta',.032,.4,2.4),tear(sh,'dcosta',-.03,1.0,3.))],zoom=(1.,1.12),fs=3)
# the deal
T_(L(97,-.05),on('ghadi','cu',az=-14,el=-4,lens=40),[GS(look='cam',tilt=[(0,-4),(2,8)])],zoom=(1.,1.12),fs=4)
T_(w_(97,'एक'),((-1.9,-3.4,1.45),(.15,1.2,1.75),27),[GS(pose='claw',look='dcosta'),A('dcosta',DC,178,emo='dread',mute=1,look=(0,-14),pose={'L':((.20,-.30,1.00),(.8,.3,-.6))}),A('pihu',(-.14,-1.62),182,emo='cry',mute=1,look=(0,-22))],pre=[wheels((2,),.5)],hide=('gear2',),zoom=(1.,1.12),spp=5,focus='ghadi',mood=dict(dist=2.2))
N_=lambda n,x=.76:dict(k='num',n=n,x=x)
SH(w_(97,'एक',1),'street',on('kartik','ms',az=8,lens=36),[A('kartik',(0,-9.5),0,emo='cry',mute=1,look='cam',pose={'L':((.16,-.50,1.40),(.6,.2,-1))})],opt=dict(jam=1),al=lambda t,d:(1-.95*sst(.35,d*.9,t))*(.8+.2*math.sin(t*31)),fx=[dict(k='pages',n=24),N_(1),dict(k='sat',a=.45)],zoom=(1.,1.08))
SH(w_(97,'एक',2),'ball',((1.5,-1.9,1.5),(.25,2.1,1.42),34),[A('rosy',(-.10,2.2),10,mute=1,still=1,noblink=1,look='cam',face=dict(open=0)),A('myra',(.52,2.15),-6,emo='calm',mute=1,look=(0,0),ms=.25,pose={'R':((-.34,-.06,.92),(-.6,.5,-.6))},face=dict(open=lambda t,d:.2+.25*abs(math.sin(t*3))))],opt=dict(broken=1),mood=dict(key='#dfe8ff',ke=26,rim='#6a80ff',re=40,rim2='#ff6a5a',re2=18,fill='#5060a0',fe=6,dist=1.9),fx=[N_(2),dict(k='sat',a=.6)],zoom=(1.,1.08),spp=5,focus='myra')
T_(w_(97,'एक',3),on('pihu','mcu',az=-16,el=2,lens=42,ox=.10),[A('pihu',(-.14,-1.62),182,emo='cry',mute=1,look=[(0,(-22,-22)),(.8,(0,-14),.3)]),A('dcosta',DC,176,emo='sad',mute=1,look='pihu')],fx=[N_(3)],zoom=(1.,1.08),focus='pihu',fs=3.5)
T_(w_(97,'और'),on(('zara','veer'),1.1,az=10,lens=36,ox=-.08),[A('zara',(-.35,-4.0),178,emo='fear',mute=1,look=(0,-8),pose=[(0,'low'),(.4,'reach',.5)]),A('veer',(.42,-4.15),184,emo='fear',mute=1,look=(0,-10),pose='stop')],fx=[N_(5,.5)],zoom=(1.,1.08),focus='zara',fs=4)
T_(w_(97,'पूरे',0,-.12),on('ghadi','xcu',az=-4,el=-6,lens=46),[GS(look='cam',tilt=-4)],zoom=(1.,1.24),fx=[dict(k='red',a=(0,.45)),dict(k='shake',a=2.5)],fs=5)
T_(L(98,-.05),on('zara','cu',az=-10,lens=40),[A('zara',(-.35,-3.8),180,emo='angry',look=(0,-10),lean=[(0,0),(.3,9)],pose='low')],zoom=(1.,1.12),fx=[dict(k='shake',a=4)],fs=3.2)
T_(L(99,-.05),on('ghadi','ms',az=14,el=-8,lens=38),[GS(pose=[(0,'low'),(.7,{'L':((.34,-.48,1.40),(.8,.1,-.5),(0,0,60))},.8)],tilt=(0,9),look=(-4,8))],zoom=(1.,1.08),fs=4)
GN=lambda at,rot,**k:A('ginni',at,rot,**{**dict(noblink=1,ms=.35),**k})
T_(w_(99,'ले'),((-.7,-2.9,1.35),(1.5,2.3,1.2),30),[GN(lambda t,d:(2.7-.62*t,2.5-.75*t),-34,mute=1,walk=.6,look='dcosta'),A('dcosta',(-.45,-1.35),176,emo='dread',mute=1,look='ginni')],pre=[wheels((2,),.5)],hide=('gear2',),zoom=(1.,1.14),spp=5,focus='ginni',mood=dict(dist=1.9,rim='#8ab0ff'))
# papa found you
GI,DK=(.28,-1.35),(-.40,-1.45)
T_(L(100,-.8),on('dcosta','cu',az=-12,lens=52),[A('dcosta',DC,160,emo=[(0,'dread'),(.9,'cry')],look=(-10,16))],pre=[lambda an,sh:tear(sh,'dcosta',.032,.7,2.6)],zoom=(1.,1.10),fs=3)
dk=lambda **k:A('dcosta',DK,96,**{**dict(kneel=1,emo='cry',look='ginni'),**k})
gn=lambda **k:GN(GI,-98,**{**dict(look='dcosta'),**k})
T_(w_(100,'पापा'),((-.15,-4.0,1.0),(-.05,-1.4,.98),32),[dk(pose=[(0,'low'),(.3,'reach2',.9)]),gn(mute=1)],zoom=(1.,1.14),spp=5,focus='ginni',mood=dict(dist=1.8))
T_(L(101,-.15),on('ginni','cu',az=12,el=2,lens=48),[gn(emo='smile',tilt=(0,10))],zoom=(1.,1.10),fs=3.5,mood=dict(rim='#8ab0ff'))
T_(w_(101,'आप'),on(('ginni','dcosta'),1.0,az=52,el=4,lens=40,oz=.02),[gn(emo='soft',pose=[(0,'low'),(.15,{'R':((-.06,-.58,1.62),(-.6,.2,-1))},.6)],tilt=8),dk(mute=1)],zoom=(1.,1.10),focus='ginni',fs=5)
T_(L(102,-.05),on('ginni','cu',az=-10,el=0,lens=50),[gn(emo='calm',tilt=(9,-5))],zoom=(1.,1.14),fs=3.5,mood=dict(rim='#8ab0ff',ke=22))
T_(w_(102,'जो'),on('dcosta','cu',az=-12,el=2,lens=50),[dk(mute=1,emo=[(0,'worried'),(1.5,'dread')])],zoom=(1.,1.14),fs=3)
T_(w_(102,'अब'),on('ginni','ms',az=-16,el=-5,lens=36),[gn(emo='plot',pose=[(0,'low'),(.1,{'R':((-.20,-.46,1.10),(-.8,.2,-.7))},.5)],tilt=6)],zoom=(1.,1.10),fs=4,mood=dict(rim='#8ab0ff'))
T_(w_(102,'मैं',0) if 0 else w_(102,'मैं',1),on('ginni','xcu',az=4,el=-3,lens=56),[gn(emo='plot',tilt=(-5,6),look='cam')],zoom=(1.,1.18),fx=[dict(k='red',a=(0,.3))],fs=5,mood=dict(rim='#8ab0ff',ke=18))
def dial_(an,sh):hands(sh,2.45 if 0 else 1.0,(0,0,0),0,0) if 0 else None
T_(w_(102,'छब्बीस'),((.6,.3,2.3),(0,5.3,3.45),26),[],pre=[wheels((0,1,2,3),1.2)],hide=('gear0','gear1','gear2','gear3'),zoom=(1.,1.22),mood=dict(off=1),kt=(1,3))
T_(L(103,-.05),on('dcosta','cu',az=10,el=2,lens=52),[dk(emo='soft',look='ginni')],pre=[lambda an,sh:tear(sh,'dcosta',-.03,.9,2.6)],zoom=(1.,1.12),fs=3)
T_(w_(103,'इस'),((1.9,-3.9,1.25),(-.1,-1.2,1.15),30),[A('dcosta',DK,96,kneel=1,emo='soft',look='ginni',pose=[(0,'low'),(.4,{'R':((-.02,-.52,1.02),(-.6,.3,-1)),'L':((.10,-.52,1.02),(.6,.3,-1))},.9)]),gn(mute=1,emo='soft',pose='low'),GS(at=(-.1,2.6),mute=1,look='dcosta')],zoom=(1.,1.08),spp=5,focus='dcosta',mood=dict(dist=2.))
# the secret of the button
T_(L(104,-.05),on(('pihu','ginni'),.9,az=-16,el=2,lens=40),[A('pihu',(.95,-2.2),176,emo='worried',mute=1,look=[(0,(0,0)),(.8,(30,2),.5)]),GN((.56,-2.32),232 if 0 else 250,emo='soft',look='pihu',pose={'R':((-.02,-.26,1.46),(-.8,0,-.7))},tilt=6)],zoom=(1.,1.10),focus='ginni',fs=4)
SH(w_(104,'लिफ़्ट'),'lift',on('girdhari','eye',az=6,lens=90,at='button'),[A('girdhari',(.86,.70),-16,ms=.35,noblink=1,mute=1,look='cam')],pre='ONE',zoom=(1.,1.4),fs=8,fx=[dict(k='bulb'),dict(k='glow',at=(.5,.5),r=.16,c='#ffb040',a=[(0,0),(.8,.6)])])
T_(w_(104,'उसी'),on('pihu','cu',az=10,el=1,lens=50),[A('pihu',(.95,-2.2),176,emo=[(0,'worried'),(.9,'stern')],mute=1,look=[(0,(30,0)),(.8,(-6,0),.3)])],zoom=(1.,1.10),fs=3)
# the deal is broken
FAST=('gear0','gear1','gear2','gear3','gear5')
T_(L(105,-.05),((-.6,-2.9,1.0),(0,2.,2.0),25),[GS(at=(0,1.9),pose=[(0,'low'),(.3,{'R':((-.44,-.20,1.60),(-.9,.1,-.3)),'L':((.44,-.20,1.60),(.9,.1,-.3))},.35)],look='cam',lean=[(0,0),(.5,8)])],pre=[wheels((0,2),3.2)],hide=HG,zoom=(1.,1.12),fx=[dict(k='shake',a=7),dict(k='red',a=.25)],spp=5,mood=dict(dist=2.3),kt=(1,4))
T_(w_(105,'अब'),on('ghadi','cu',az=-10,el=-6,lens=38),[GS(look='cam',tilt=lambda t,d:5*math.sin(t*5),lean=6)],zoom=(1.,1.12),fx=[dict(k='shake',a=4),dict(k='red',a=(.1,.35))],fs=4)
def big13(h,m,wm=0):
    def pre(an,sh):e=make(clock(1.,1.2,True,1),False);e.location=(0,-4.0,3.0);hands(sh,1.,(0,-4.0,3.0),h,m)
    return pre
def dial(t,h,m,**k):k.setdefault('mood',dict(key='#ffd8a0',ke=40,re=40,re2=30,fe=6,dist=2.4));SH(t,'black',((.25,-7.6,2.75),(0,-4.05,3.02),44),[],opt=dict(floor=0,e=0),pre=big13(h,m),focus=(0,-4.05,3.),**k)
dial(w_(105,'पाँच'),lambda t,d:.9,lambda t,d:.60+.035*t,zoom=(1.,1.16),fx=[dict(k='pulse',c='#ff2010',at=(.5,.18),r=.14,a=.6),dict(k='shake',a=3),dict(k='dust',n=50,c='#ffd890')],kt=(2,8))
T_(w_(105,'भागो'),((.4,-5.1,1.25),(0,1.5,1.7),24),[A('veer',lambda t,d:(-.95,-1.3-2.2*t),0,run=1,emo='fear',mute=1),A('zara',lambda t,d:(.85,-1.0-2.2*t),0,run=1,ph=.5,emo='fear',mute=1),A('pihu',lambda t,d:(.15,-1.7-2.2*t),0,run=1,ph=.2,emo='fear',mute=1),GS(at=(0,1.9),pose='claw',look='cam')],zoom=(1.,1.06),spp=5,focus='pihu',fx=[dict(k='shake',a=7)],mood=dict(dist=2.3))
T_(w_(105,'मुझे'),on('ghadi','xcu',az=5,el=-5,lens=44),[GS(look='cam',tilt=(-6,6))],zoom=(1.,1.22),fx=[dict(k='shake',a=3),dict(k='red',a=(.15,.5))],fs=5,ex2=lambda t,d:1-.8*sst(d-.5,d,t),end=L(106,-2.1))
for s_ in SHOTS:
    if s_.get('pre')=='ONE':
        def one_(an,sh):import gir;gir.one(an,sh)
        s_['pre']=one_
