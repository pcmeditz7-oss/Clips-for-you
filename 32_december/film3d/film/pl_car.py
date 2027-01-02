# inside our car. driver Kartik sits on the right (-X side of picture is his left). nose looks to -Y; what runs past outside depends on "out"
from kit import *
import props,city
WORLD=('#060a12',1.)
def build(out='park',stop=0):
    bk=paint('#101014',.7,0,.2);gr=cloth('dash','#1c1c22',rough=.8,sheen=0,worn=.3);sk=cloth('seat','#3a2a24',rough=.7,worn=.4,wr=.2);cr=metal('#a0a4a8',.1,.2);rd=paint('#8a1014',.2,1,.2)
    # seats, two in front, a bench behind
    for x in (-.40,.40):
        box((x,.05,.50),(.52,.52,.16),sk,.05,seg=4);box((x,.36,.90),(.50,.15,.72),sk,.06,rot=(-12,0,0),seg=4);box((x,.44,1.36),(.27,.10,.19),sk,.045,seg=4,rot=(-10,0,0));[rod([(x+s*.07,.41,1.2),(x+s*.07,.43,1.32)],.008,cr) for s in (-1,1)]
    box((0,1.05,.48),(1.4,.55,.18),sk,.05,seg=4);box((0,1.36,.92),(1.4,.16,.75),sk,.06,rot=(-14,0,0),seg=4)
    # dashboard, wheel in front of the driver (x=-.40), mirror, dials
    box((0,-.62,.86),(1.62,.42,.30),gr,.07,seg=4);box((-.40,-.47,1.0),(.46,.16,.13),gr,.05,seg=4)
    def dl(im,d):
        W,H=im.size;d.rectangle((0,0,W,H),fill=(8,8,10,255))
        for cx,mx in ((150,160),(450,8)):
            d.ellipse((cx-125,25,cx+125,275),outline=(200,210,220,255),width=5)
            for i in range(9):a=math.radians(220-i*32.5);d.line((cx+math.cos(a)*98,150-math.sin(a)*98,cx+math.cos(a)*118,150-math.sin(a)*118),fill=(230,235,240,255),width=6)
            a=math.radians(220-7*32.5);d.line((cx,150,cx+math.cos(a)*96,150-math.sin(a)*96),fill=(255,60,30,255),width=8);d.ellipse((cx-12,138,cx+12,162),fill=(255,60,30,255))
    card((-.40,-.385,1.0),.34,.10,(0,1,0),pic(sheet('dials',600,300,dl),.3,2.6));box((.02,-.405,.90),(.24,.02,.10),paint('#06080c',.1,1,0));text('12:13',.05,glow('#40ffb0',5),(.02,-.392,.90),(0,1,0))
    w=[];c=np.array([-.40,-.30,.985]);ax=Vector((0,.90,.44)).normalized();u=Vector((1,0,0));v=ax.cross(u)
    for a in np.linspace(0,6.283,40,endpoint=False):w.append(tuple(c+np.array(u)*math.cos(a)*.185+np.array(v)*math.sin(a)*.185))
    rod(w,.016,bk,0,True);cyl(tuple(c-np.array(ax)*.02),.055,.03,bk,'y');[rod([tuple(c-np.array(ax)*.015),tuple(c+np.array(u)*math.cos(a)*.18+np.array(v)*math.sin(a)*.18)],.014,bk) for a in (0,3.14,-1.57)]
    box((0,-.42,1.615),(.24,.03,.075),bk,.02);card((0,-.402,1.615),.21,.055,(0,1,0),mirror(.02,.1));rod([(0,-.42,1.65),(0,-.50,1.74)],.01,bk)
    rod([(0,-.41,1.58),(.0,-.41,1.47)],.002,bk);ball('dice',(0,-.41,1.45),.026,paint('#c81818',.4,.4,0),(1,1,1),16,C());text('32',.03,paint('#ffffff',.5,0,0),(0,-.382,1.45),(0,1,0))
    # frame of the car
    P=lambda s:[(s*.80,-1.1,1.02),(s*.70,-.42,1.66),(s*.68,.55,1.72),(s*.70,1.30,1.60),(s*.80,1.9,1.05)]
    for s in (-1,1):
        rod(P(s),.045,bk,40);rod([(s*.76,.58,1.0),(s*.69,.55,1.70)],.045,bk);box((s*.84,.3,.72),(.08,2.9,.62),gr,.03);box((s*.845,.3,1.03),(.10,2.9,.04),rd,.015);box((s*.79,.05,.80),(.03,.5,.05),cr,.012)
    for y,z in ((-.42,1.66),(1.30,1.60),(-1.1,1.02)):rod([(-.72,y,z),(.72,y,z)],.045,bk)
    box((0,.45,1.765),(1.44,1.85,.05),cloth('roofin','#3a3836',rough=.95,sheen=0),.02);box((0,.4,.28),(1.7,3.2,.08),gr);box((0,-1.55,.92),(1.5,.95,.06),rd,.03)
    lamp((-.40,-.30,1.08),'#70d8ff',2.6,.08);lamp((.05,-.34,1.05),'#40ffb0',1.4,.06);lamp((0,.5,1.68),'#ffd8a0',2.2,.1)
    if out=='park':
        ct=concrete('#4e524e',crack=.5);H_=3.3;box((0,0,-.05),(26,80,.1),concrete('#34383a',wet=.8,rough=.35));box((0,0,H_+.1),(26,80,.2),ct)
        for s in (-1,1):
            box((s*9,0,1.6),(.2,80,3.4),wall_('#4a524e','#14100c'))
            for y in range(-36,38,6):box((s*4.5,y,1.65),(.7,.7,3.3),ct,.03);box((s*4.5,y,.6),(.72,.72,.5),paint('#b8921e',.6))
            for y in range(-38,38,4):cyl((s*2.2,y,H_-.3),.03,1.5,glow('#d8fff0',14),'y',12);alight((s*2.2,y,H_-.35),(s*2.2,y,0),'#c8f4e4',70,.2,1.4)
    if out=='street':
        import pl_street as ST
        for s in (-1,1):
            y=30.
            for k in range(6):ST.facade(s*9.3,y-11.5,y,16,-s,k*2+(s>0),.35,1.6);ST.shop(s*9.3,y-4,-s,k*2+(s>0));y-=11.9
        box((0,0,-.05),(40,120,.1),concrete('#1c1e22',wet=.75,rough=.4));city.sky('#04060e','#16283a');[ST.lampost(s*4.9,-30+i*12+(s>0)*6,1,'#bfe4ff',300) for i in range(6) for s in (-1,1)];alight((0,-8,12),(0,0,0),'#7ac0e8',1600,8)
    return {}
MOOD=dict(key='#dff4ff',ke=9,rim='#ffb060',re=12,rim2='#50b0ff',re2=12,fill='#5a90a0',fe=2.5,g='steel',dist=1.0,ks=.4)
EX=.35
VIEWS=dict(a=((.1,-1.5,1.45),(0,.6,1.05),22),b=((.15,.9,1.35),(-.2,-1.2,1.05),22))
