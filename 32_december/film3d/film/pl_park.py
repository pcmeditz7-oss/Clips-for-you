# basement parking, the hotel lift at the back, our red car. car nose looks to -Y
from kit import *
import props,city,pl_street as ST
WORLD=('#04070a',1.)
def build(veh=1,lift=1,lights=1):
    r=np.random.default_rng(9);ct=concrete('#4e524e',wet=.2,crack=.5);fl=concrete('#34383a',wet=.8,crack=.5,rough=.35);yl=paint('#b8921e',.6,.1,.6);bk=paint('#141414',.7,0,.3);H_=3.3
    box((0,-6,-.05),(26,40,.1),fl);box((0,-6,H_+.1),(26,40,.2),ct)
    for y in range(-24,15,4):box((0,y,H_-.18),(26,.5,.42),ct,.02)
    for s in (-1,1):box((s*13,-6,H_/2),(.2,40,H_),wall_('#4a524e','#14100c',dirt=.8))
    box((0,14,H_/2),(26,.2,H_),wall_('#4a524e','#14100c',dirt=.8));box((0,-26,H_/2),(26,.2,H_),wall_('#3a423e','#14100c',dirt=.8))
    for x in (-6.,6.):
        for y in range(-22,14,6):
            box((x,y,H_/2),(.7,.7,H_),ct,.03)
            for k in range(5):box((x,y,.14+k*.22),(.715,.715,.11),yl if k%2 else bk,.0)
            text('B%d'%(abs(y)//6+1),.34,paint('#d8d4c8',.7,0,.4),(x,y-.36,1.85),(0,-1,0))
    for s in (-1,1):
        for i in range(12):box((s*9.3,-23+i*3.,.004),(5.2,.12,.008),yl)
    cs=['#1c2a3a','#8a8a88','#2a2a2c','#4a1a20','#c0b8a8','#26402e']
    for i,(x,y,a) in enumerate(((-9.3,-15.6,90),(-9.4,-6.5,90),(9.4,-12.4,-90),(9.3,-.5,-90),(-9.3,5.5,90),(9.3,8.6,-90))):ST.car(cs[i],a,(x,y),0)
    for x in (-2.9,2.9):
        for y in range(-23,13,4):
            on=lights and r.random()<.72;box((x,y,H_-.34),(.16,1.5,.07),paint('#c8c8c0',.5));cyl((x,y,H_-.385),.02,1.4,glow('#d8fff0',14 if on else .15),'y',12)
            if on:alight((x,y,H_-.42),(x,y,0),'#c8f4e4',60,.2,1.4)
    for x in (-1.2,1.2,4.4):rod([(x,-25,H_-.5),(x,13,H_-.5)],.07,metal('#6a2a22' if x<0 else '#5a5e62',.5,.5))
    # lift lobby
    box((0,13.6,1.5),(4.2,.7,3.0),tiles('#5a6a66','#4a5854',.3,.02,.2,face='xz',dirt=.7));box((0,13.2,1.18),(1.9,.1,2.36),metal('#7a8084',.4,.35),.01)
    if lift:
        for s in (-1,1):box((s*.45,13.14,1.14),(.88,.04,2.24),metal('#8a8e92',.45,.3,brush=1),.005)
        box((0,13.11,1.14),(.012,.01,2.24),bk);text('32',.20,glow('#ff2410',9),(0,13.13,2.62),(0,-1,0));lamp((0,12.6,2.5),'#ff3018',60,.1)
    else:box((0,13.16,1.14),(2.1,.12,2.4),brick('#5a3a2c','#442820'))
    text('P - 2',.5,paint('#d8d4c8',.7,0,.4),(-3.2,13.89,2.2),(0,-1,0));text('EXIT',.26,glow('#40ffa0',5),(3.2,13.88,2.5),(0,-1,0));alight((0,11,3.1),(0,11.5,0),'#c8f4e4',90,1.4)
    if veh:ST.car('#a0121a',0,(0,-6.),1);spot((-.6,-8.4,.72),(-.9,-20,.2),'#ffe8b8',900,50,.6);spot((.6,-8.4,.72),(.9,-20,.2),'#ffe8b8',900,50,.6)
    return {}
MOOD=dict(key='#e4fff4',ke=30,rim='#ffb060',re=30,rim2='#50c0ff',re2=26,fill='#6a9a90',fe=8,g='steel')
EX=.2
VIEWS=dict(a=((3.0,-13,1.5),(-.3,-3,.9),26),b=((-1.6,2,1.8),(.6,13,1.2),26))
