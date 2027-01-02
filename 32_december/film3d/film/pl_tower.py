# inside the clock tower: the big glass dial from behind (at y=+5), wheels, a throne. camera mostly looks to +Y
from kit import *
import props,city
WORLD=('#05060c',1.)
def gear(R,T,h,mat,spokes=6,hub=.16):
    """a toothed wheel lying in the XZ plane, axis Y"""
    n=T*4;V=[];F=[]
    for s,y in ((0,-h/2),(1,h/2)):
        for i in range(n):a=i/n*6.28318;q=R if (i%4) in (1,2) else R*.90;V.append((math.sin(a)*q,y,math.cos(a)*q))
        for i in range(n):a=i/n*6.28318;V.append((math.sin(a)*R*.74,y,math.cos(a)*R*.74))
    o=lambda s,r,i:s*2*n+r*n+i%n
    for i in range(n):F+=[(o(0,0,i),o(0,0,i+1),o(0,1,i+1),o(0,1,i)),(o(1,0,i+1),o(1,0,i),o(1,1,i),o(1,1,i+1)),(o(0,0,i+1),o(0,0,i),o(1,0,i),o(1,0,i+1)),(o(0,1,i),o(0,1,i+1),o(1,1,i+1),o(1,1,i))]
    mesh('gear',V,F,None,None,mat,C(),0,False);cyl((0,0,0),R*hub*1.3,h*1.6,mat,'y',28,bev=.01)
    for i in range(spokes):a=i/spokes*6.283;box((math.sin(a)*R*.44,0,math.cos(a)*R*.44),(R*.10,h*.6,R*.66),mat,.01,(0,math.degrees(a),0))
def turning(sh,e,w,ph=0):props.moving(sh,e,lambda t,d:Matrix.Translation(e['p'])@Matrix.Rotation(ph+w*t,4,'Y'),.8)
GE=[((-2.9,3.9,1.5),1.5,26,.16),((-1.55,4.15,3.35),.85,16,.14),((3.0,3.9,1.2),1.25,22,.18),((2.0,4.1,3.1),.95,18,.14),((-3.6,3.6,4.3),1.15,20,.16),((3.9,3.5,4.0),1.45,26,.16),((.0,4.35,5.6),.8,16,.12)]
def build(stop=0,dark=0,hh=.93,mm=.42):
    an={};r=np.random.default_rng(21);br=metal('#a87a30',.35,.3,'#3a1a0a',bump=.2);ir=metal('#3a3a3e',.6,.4);st=brick('#4a342a','#38261e',sc=1.3);wd=wood('#3a2012','#140805',axis='x',plank=.3,worn=.8);H_=7.5
    box((0,0,-.05),(11,11,.1),wd);box((0,5.6,H_/2),(11,.3,H_),st);[box((s*5.5,0,H_/2),(.3,11,H_),st) for s in (-1,1)];box((0,-5.6,H_/2),(11,.3,H_),st)
    for y in (-3.2,0,3.0):box((0,y,H_-.6),(11,.35,.4),wd,.02)
    for s in (-1,1):
        for y in (-3.2,3.0):box((s*4.9,y,H_/2),(.35,.35,H_),wd,.02);rod([(s*4.9,y,5.4),(s*3.4,y,H_-.7)],.11,wd)
    # dial seen from behind: numbers are mirrored, light comes through
    f=props.facepic(True,(255,226,170),(20,10,8),'dialback',0);m=pic(f,.5,1.5 if not dark else .25,True);o=card((0,5.38,3.5),4.9,4.9,(0,-1,0),m);uv=o.data.uv_layers[0].data;q=[tuple(u.uv) for u in uv];[setattr(u,'uv',(1-a,b)) for u,(a,b) in zip(uv,q)]
    rod([(math.sin(a)*2.5,5.36,3.5+math.cos(a)*2.5) for a in np.linspace(0,6.283,72,endpoint=False)],.09,br,0,True)
    for i in range(6):a=i/6*6.283;rod([(math.sin(a)*.35,5.33,3.5+math.cos(a)*.35),(math.sin(a)*2.45,5.33,3.5+math.cos(a)*2.45)],.022,ir)
    cyl((0,5.2,3.5),.16,.7,br,'y');an['dial']=(0,5.3,3.5)
    for L_,w,t in ((1.35,.11,hh),(2.05,.07,mm)):e=props.make(lambda:props.hand(L_,w,'h' if L_<1.5 else 'm'),False);e.location=(0,5.26 if L_<1.5 else 5.24,3.5);e.rotation_euler=(0,-t*6.28318,0)
    if not dark:alight((0,5.15,3.5),(0,0,1.0),'#ffc880',520,4.2);alight((0,5.0,3.5),(0,0,3.),'#ffb060',120,3.)
    for k,(p,R,T,h) in enumerate(GE):
        e=props.make(lambda:gear(R,T,h,br if k%3 else ir,5+k%3),False);e.location=p;e['p']=p;e.rotation_euler=(0,k*.3,0);an[f'gear{k}']=e;e.name=f'gear{k}'
        for c in e.children:c.name=f'gear{k}'
        rod([(p[0],p[1],p[2]),(p[0],5.5,p[2])],.06,ir)
    # bell, ropes, pendulum
    turn([(0,1.55),(.3,1.55),(.45,1.35),(.58,.6),(.82,.08),(.95,0),(.90,-.03),(.76,.06)],metal('#8a6a2a',.5,.35,'#1e2a1c'),(0,-.6,5.1),n=48);rod([(.0,-.6,5.1),(.0,-.6,4.6)],.05,ir);ball('cl',(0,-.6,4.55),.13,ir,(1,1,1),16,C());rod([(.12,-.5,5.2),(.10,-.5,3.),(.14,-.52,1.2)],.018,cloth('rope','#8a7450'),40)
    # throne of clock parts on a step
    box((0,3.0,.11),(3.2,2.2,.22),st,.03);box((0,3.0,.32),(2.4,1.7,.20),st,.03);le=cloth('thr','#2a0a10',rough=.45,sheen=.4,worn=.5);wb=wood('#1c0e0a','#060202',rough=.3)
    def thr():
        box((0,0,.50),(.86,.78,.14),le,.05,seg=4);box((0,.40,1.25),(.80,.12,1.5),le,.05,seg=4);[box((s*.47,.38,1.2),(.12,.16,2.3),wb,.02) for s in (-1,1)];[box((s*.47,-.0,.84),(.13,.80,.09),wb,.02) for s in (-1,1)];[box((s*.47,-.36,.42),(.12,.12,.84),wb,.02) for s in (-1,1)];box((0,.38,2.1),(1.05,.16,.16),wb,.02)
        for i in range(9):a=(i/8-.5)*2.5;rod([(math.sin(a)*.3,.38,2.15+math.cos(a)*.3),(math.sin(a)*(.66+.10*(i%2)),.38,2.15+math.cos(a)*(.66+.10*(i%2)))],.014,br)
        [ball('kn',(s*.47,-.38,.92),.075,br,(1,1,1),18,C()) for s in (-1,1)]
    e=props.make(thr,False);e.location=(0,3.1,.42);an['throne']=(0,3.0,.42);e.name='throne'
    for c in e.children:c.name='throne'
    # many old clocks on the side walls, all show another time
    for k in range(18):
        s=-1 if k%2 else 1;y=-4.4+(k//2%5)*1.55;z=1.5+(k//2//5)*1.5+.25*(k%3);R=r.uniform(.22,.42);cl=props.make(props.clock(R,.25 if not dark else .06,bool(k%3),k%4==1,k=f'wall{k%3>0}{k%4==1}'),False);cl.location=(s*5.3,y,z);cl.rotation_euler=(0,0,math.radians(-s*90)*-1)
        for L_,w in ((R*.5,.05*R),(R*.78,.035*R)):h=props.make(lambda:props.hand(L_,w),False);h.location=(s*5.3-s*.03,y,z);h.rotation_euler=Euler((0,r.uniform(0,6),math.radians(s*90)))
    # candles, books, calendar pages
    for k,(x,y) in enumerate(((-1.5,2.1),(1.5,2.1),(-1.9,3.2),(1.9,3.2),(-4.4,-1.),(4.4,-2.),(-3.9,1.4),(3.8,1.2))):
        for j in range(4):
            px,py,h=x+r.normal()*.14,y+r.normal()*.14,r.uniform(.07,.28);z=.22 if k<4 else 0;cyl((px,py,z+h/2),.03,h,paint('#d8c8a0',.5,.1,.3),'z',14,bev=.006);ball('fl',(px,py,z+h+.035),.013,glow('#ffb050',30),(1,1,2.3),10,C())
        lamp((x,y-.1,.62),'#ff9a40',26 if not dark else 40,.1)
    for i in range(70):o=card((r.uniform(-4.8,4.8),r.uniform(-4.8,4.6),.004+.0007*i),.12,.16,(r.normal()*.08,r.normal()*.08,1),paint('#c0b08a',.8,0,.5));o.rotation_euler.rotate_axis('Z',r.uniform(0,6))
    o=alight((0,-4.6,5.2),(0,2,1),'#6a80c8',260,3);o.visible_glossy=False
    return an
MOOD=dict(key='#ffe0b0',ke=34,rim='#ffae50',re=46,rim2='#5a80ff',re2=34,fill='#7a6a90',fe=7,g='dial')
EX=.1
VIEWS=dict(a=((1.1,-4.4,1.9),(-.1,5,2.6),22),b=((-3.4,2.2,2.4),(3.4,-4.5,1.2),22))
