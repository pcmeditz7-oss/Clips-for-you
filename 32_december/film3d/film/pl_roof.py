# the hotel roof: party in the night, and the same party when the world has stopped (jam=1)
from kit import *
import props,city
from city import *
WORLD=('#0a0c18',1.)
def build(jam=0,people=0,gone=0,free=((0,-1.2,2.4),),look=0,seed=3,fw=2,tm=(.981,.77)):
    an={};r=np.random.default_rng(6);al=metal('#8a8e96',.05,.3);blk=paint('#0e0e12',.4,.3,.1);br=metal('#c09040',.1,.25)
    sky('#04060e' if jam else '#070616','#122436' if jam else '#2a1438',e=1.1 if jam else 1.)
    box((0,0,-.05),(22,18,.1),tiles('#2a2c32','#1e2026',.8,.012,.16,dirt=.5));skyline(40,36,110,4,1.5 if jam else 2.4,-62,30,68)
    # wall, rail
    st=concrete('#5a5650',crack=.25);gl=glassy('#a8c0d0',.02,.10)
    for (x,y,w,d) in ((0,8.9,22,.3),(0,-8.9,22,.3),(-10.9,0,.3,18),(10.9,0,.3,18)):
        box((x,y,.25),(w,d,.5),st,.02);n=int(max(w,d)/1.8)
        for i in range(n+1):
            t=(i/n-.5)*(max(w,d)-.3);p=(x+t,y) if w>d else (x,y+t);rod([(p[0],p[1],.5),(p[0],p[1],1.15)],.022,al)
        a=((x-w/2,y,1.15),(x+w/2,y,1.15)) if w>d else ((x,y-d/2,1.15),(x,y+d/2,1.15));rod(a,.028,br);card((x,y,.82),max(w,d)-.4,.58,(0,1,0) if w>d else (1,0,0),gl)
    # the old clock tower at the back right
    an['tower']=(5.2,7.4);e=belltower(5.2,7.6,0,-16,.92,1. if jam else .55,(0,0) if jam else tm,jam,bool(jam));an['clock']=(5.2+math.sin(math.radians(-16))*1.5*.92*1,7.6-math.cos(math.radians(-16))*1.5*.92,6*.92)
    # stage with lights and a banner (left at the back)
    sx,sy=-3.6,6.3;box((sx,sy,.3),(6.0,3.2,.6),blk,.02);box((sx,sy-1.62,.3),(6.0,.02,.5),glow('#ff2a90' if not jam else '#2a4a6a',1.6 if not jam else .3));box((sx,sy+1.5,2.3),(6.0,.08,3.3),cloth('bd','#1a0a24',rough=.8))
    def ban(im,d):
        W,H=im.size;d.rectangle((0,0,W,H),fill=(36,8,48,255));B=lambda s:fnt('BalooCap.ttf',s);d.text((W/2,110),'होटल मिलेनियम',font=B(120),fill=(255,214,130,255),anchor='mm');d.text((W/2,270),'नया साल मुबारक',font=B(150),fill=(255,250,240,255),anchor='mm');d.text((W/2,410),'31 दिसंबर',font=B(90),fill=(255,110,160,255),anchor='mm')
        for i in range(160):x,y=np.random.default_rng(i).integers(0,(W,H));d.ellipse((x-4,y-4,x+4,y+4),fill=[(255,200,80,255),(255,80,150,255),(90,200,255,255)][i%3])
    card((sx,sy+1.44,2.55),5.2,1.9,(0,-1,0),pic(sheet('banner',1400,500,ban),.5,.9 if not jam else .25))
    for x in (sx-3,sx+3):
        for dx,dy in ((-.14,-.14),(.14,-.14),(-.14,.14),(.14,.14)):rod([(x+dx,sy-1.3+dy,.0),(x+dx,sy-1.3+dy,4.3)],.02,al)
        for i in range(11):rod([(x-.14,sy-1.44,.2+i*.38),(x+.14,sy-1.44,.58+i*.38)],.010,al)
    for dz in (-.14,.14):
        for dy in (-.14,.14):rod([(sx-3.1,sy-1.3+dy,4.2+dz),(sx+3.1,sy-1.3+dy,4.2+dz)],.02,al)
    cs=['#ff3a90','#40a0ff','#ffb040','#9a50ff','#40ffb0']
    for i in range(6):
        x=sx-2.5+i;cyl((x,sy-1.3,3.92),.10,.24,blk,'z',20);ball('sl',(x,sy-1.3,3.79),.085,glow(cs[i%5] if not jam else '#7ab0d0',24 if not jam else 2.),(1,1,.5),16,C())
        if not jam and i%2==0:spot((x,sy-1.3,3.75),(sx+(i-2.5)*.9,sy-2.5,0),cs[i%5],900,34,.5,.06)
    for x in (sx-2.55,sx+2.55):
        for k in range(2):box((x,sy-.9,.6+.45+k*.9),(.62,.5,.88),blk,.02);cyl((x,sy-1.155,.6+.34+k*.9),.21,.012,paint('#1c1c22',.6),'y',32);cyl((x,sy-1.155,.6+.72+k*.9),.09,.012,paint('#2a2a32',.5),'y',24)
    rod([(sx,sy-.7,.6),(sx,sy-.7,2.0)],.012,al);cyl((sx,sy-.7,.61),.14,.02,blk,'z',28);an['stage']=(sx,sy-.45,.6)
    # drum kit and keyboard
    for x,y,rr,h,z in ((sx+1.2,sy+.55,.28,.42,.90),(sx+.85,sy+.15,.17,.22,1.25),(sx+1.6,sy+.2,.20,.26,1.2)):cyl((x,y,z),rr,h,paint('#8a1016',.15,.8,.05),'y' if rr>.25 else 'z',36);cyl((x,y-h/2-.005 if rr>.25 else y,z if rr>.25 else z+h/2+.004),rr*.96,.01,paint('#e0dcd0',.4),'y' if rr>.25 else 'z',36)
    for x,y in ((sx+.5,sy+.5),(sx+2.0,sy+.6)):turn([(0,.02),(.06,.012),(.22,0)],br,(x,y,1.62),(.2,0,0),40);rod([(x,y,.6),(x,y,1.62)],.008,al)
    # strings of lamps
    pol=[(-9.5,-7),(9.5,-7),(-9.5,1),(9.5,1),(-9.5,8),(2.2,8.2)]
    for x,y in pol:rod([(x,y,0),(x,y,4.4)],.035,blk)
    for a,b in ((0,3),(1,2),(2,5),(3,4),(0,1),(2,3)):festoon((*pol[a],4.35),(*pol[b],4.35),24,.9,('#ffc870','#ffc870','#ff7ab0','#7ac0ff') if not jam else ('#6a90a8',),15 if not jam else 1.6,.034)
    # bar tables with glasses, buffet
    wh=cloth('tc','#d8d4cc',rough=.9);gls=glassy('#e8f4ff',.02,.25);gold=paint('#d8a030',.05,1,0)
    for k,(x,y) in enumerate(((-6.8,-2.6),(6.9,-3.4),(7.6,2.4),(-8.0,3.2),(3.2,-6.4),(-3.6,-6.8))):
        turn([(0,1.08),(.38,1.08),(.39,1.06),(.37,.9),(.22,.5),(.34,.02)],wh,(x,y,0),n=40)
        for j in range(7):
            a=j/7*6.28+k;q=(x+math.cos(a)*.24,y+math.sin(a)*.24);turn([(0,0),(.028,.001),(.004,.006),(.004,.075),(.022,.10),(.026,.19),(.0235,.19),(.019,.105)],gls,(*q,1.085),n=20);cyl((*q,1.085+.135),.0205,.05,gold,'z',16)
        cyl((x,y,1.16),.055,.16,metal('#b8bcc4',0,.2),'z',28);cyl((x,y,1.30),.030,.18,paint('#0c2a14',.1,1,0),'z',20)
    # balloons
    for k,(x,y) in enumerate(((-9.9,-4),(9.9,-5),(9.9,-1),(-9.9,4.9),(-6.6,8.3),(-.2,8.3),(1.1,-8.2),(-7.5,-8.2))):
        for j in range(5):
            a=j*1.3+k;p=np.array([x+math.cos(a)*.26,y+math.sin(a)*.26,1.95+.34*(j%3)+r.uniform(0,.2)]);c=['#d01848','#e8b030','#2858c8','#e8e0e8','#8a28c0'][(j+k)%5];ball('bal',tuple(p),.19,paint(c,.12,1.,0),(1,1,1.18),24,C());rod([tuple(p-(0,0,.22)),(x,y,1.1)],.0022,wh,6)
    # lift house at the left front: the way down
    lx,ly=-10.2,-1.0;box((lx-.2,ly,1.6),(.9,3.6,3.2),brick('#3a2a24','#2a1e1a'));box((lx+.28,ly,1.15),(.06,1.7,2.3),metal('#6a6e70',.4,.35),.01);box((lx+.31,ly,1.15),(.02,.02,2.3),blk);an['lift']=(lx+.4,ly)
    text('LIFT',.28,glow('#ff3018',6),(lx+.27,ly,2.62),(1,0,0),ext=.01)
    # paper bits on the floor
    cf=[paint(c,.4,.3,0) for c in ('#e8b030','#d01848','#3068d8','#30b070','#e8e4e0')]
    V=[[] for _ in cf];F=[[] for _ in cf]
    def bit(j,p,s,rr):
        R_=np.array(Euler(rr).to_matrix());k=len(V[j]);V[j]+=[tuple(np.array(p)+R_@np.array(q)) for q in ((-s,-s*.45,0),(s,-s*.45,0),(s,s*.45,0),(-s,s*.45,0))];F[j].append((k,k+1,k+2,k+3))
    for i in range(1500):bit(i%5,(r.uniform(-9,9),r.uniform(-8,8),.004+.002*r.random()),.016,(r.normal()*.1,r.normal()*.1,r.uniform(0,6)))
    if jam:
        for i in range(2600):bit(i%5,(r.uniform(-8,8),r.uniform(-8,8),r.uniform(.2,5.2)),.018,tuple(r.uniform(0,6,3)))
    for j,m in enumerate(cf):mesh('conf',V[j],F[j],None,None,m,C(),0,False)
    if jam:
        fireworks([(-9,26,17,7),(7,30,23,9),(20,24,15,6),(-24,20,20,8),(-2,-30,18,8),(14,-28,24,9),(-20,-24,15,6),(28,2,18,8),(-30,-4,20,8)],True,3.2,1)
        alight((0,0,13),(0,0,0),'#7ac0e8',1500,10);alight((-4,18,9),(0,0,1),'#ff9a60',420,6);alight((6,-18,10),(0,0,1),'#a080ff',420,6)
    else:
        if not gone:fireworks([(-9,26,17,7),(7,30,23,9),(20,24,15,6),(-24,20,20,8),(-2,-30,18,8),(14,-28,24,9),(-20,-24,15,6)],False,5.,fw)
        alight((0,0,6.5),(0,0,0),'#ffb070',620,7);lamp((-6,-4,3.6),'#ff5a9a',260,.4);lamp((6.5,-4.5,3.6),'#5a8aff',260,.4);lamp((7,4,3.4),'#ffb050',200,.4)
    if people:
        if jam:city.crowd(people,seed,free=free,face=(0,-2.5) if look else None,poses=('cheer','wave','hold','cheer','chest'),emos=('grin','smile','grin'))
        else:city.crowd(people,seed,free=free,face=(-3.6,6) if look==2 else None)
    return an
MOOD=dict(key='#ffd8b0',ke=46,rim='#ff4a9a',re=44,rim2='#4a90ff',re2=40,fill='#8a70c0',fe=12,g='party',ks=.6)
JM=dict(key='#cfe6f2',ke=34,rim='#ff8a4a',re=26,rim2='#50b0ff',re2=46,fill='#5a90b0',fe=10,g='cold')
EX=.1
VIEWS=dict(a=((1.5,-7.5,2.1),(-1.0,5,1.9),24),b=((-1,-2.2,1.7),(4.6,7,3.8),28),c=((3,1.5,2.0),(-10,-1,1.4),26))
