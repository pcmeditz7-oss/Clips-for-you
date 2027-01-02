# the city street in front of the hotel. road along +Y, the gate at y=0, hotel behind it. jam=1: the world has stopped
from kit import *
import props,city
WORLD=('#080c16',1.)
def facade(x,y0,y1,h,sg,k,lit,e):
    """row house with shops, facing sg (x direction)"""
    c=['#3a3430','#2c3238','#40342a','#34303a'][k%4];wl=wall_(c,'#0c0a08',dirt=.7);box((x+(-sg)*4,(y0+y1)/2,h/2),(8,y1-y0,h),wl);f=city.winpic('f%d'%(k%4),k+20,lit);tr=concrete('#5a5650',crack=.4);gl=pic(f,.15,e,coat=.5);L_=y1-y0
    nz_=int((h-4.2)/3.1);ny=int(L_/2.3);r=np.random.default_rng(k)
    for i in range(nz_):
        z=4.9+i*3.1;box((x+sg*.05,(y0+y1)/2,z-1.0),(.14,L_,.12),tr)
        for j in range(ny):
            y=y0+(j+.5)*L_/ny;on=r.random()<lit;q=['#ffd090','#ffc070','#bcd8ff'][r.integers(3)];box((x+sg*.03,y,z),(.10,1.25,1.65),tr,.01);card((x+sg*.085,y,z),1.05,1.45,(sg,0,0),glow(q,e*r.uniform(.4,1.3)) if on else paint('#0a1018',.06,1,0));box((x+sg*.09,y,z),(.02,.05,1.45),tr);box((x+sg*.09,y,z+.2),(.02,1.05,.05),tr)
            if r.random()<.2:box((x+sg*.35,y,z-.95),(.55,.7,.45),metal('#8a8e90',.5,.5),.02)
    box((x+sg*.10,(y0+y1)/2,h),(.35,L_,.5),tr,.02)
SIGNS=(('राज मेडिकल','#40ff90'),('गुप्ता स्वीट्स','#ffb030'),('चाय - नाश्ता','#ff5a3a'),('सूरज टेलर्स','#50b0ff'),('न्यू फ़ैशन','#ff50a0'),('बुक डिपो','#f0e0a0'))
def shop(x,y,sg,i,on=1):
    n,c=SIGNS[i%6];sh=metal('#5a5e64',.5,.5)
    def d(im,dr):W,H=im.size;dr.rectangle((0,0,W,H),fill=(14,12,16,255));dr.rectangle((8,8,W-8,H-8),outline=tuple(int(c[q:q+2],16) for q in (1,3,5))+(255,),width=8);dr.text((W/2,H/2+4),n,font=fnt('BalooCap.ttf',130),fill=tuple(int(c[q:q+2],16) for q in (1,3,5))+(255,),anchor='mm')
    box((x+sg*.16,y,3.25),(.22,3.5,.80),paint('#14141a',.5),.02);card((x+sg*.275,y,3.25),3.4,.72,(sg,0,0),pic(sheet('shop%d'%(i%6),1000,212,d),.4,2.6*on))
    if on:alight((x+sg*.6,y,3.0),(x+sg*1.4,y,0),c,70,2.4,.3)
    if i%3==1:
        box((x+sg*.03,y,1.4),(.06,3.1,2.6),paint('#201810',.5));card((x+sg*.07,y,1.45),2.9,2.1,(sg,0,0),glow('#ffca80',1.1*on))
        for k in range(3):box((x+sg*.14,y,.7+k*.6),(.12,2.9,.03),wood('#4a2a16'));[ball('j',(x+sg*.15,y-1.3+j*.3,.80+k*.6),.07,paint(['#c8641a','#e8c060','#a82a1a','#f0e8d0'][(j+k)%4],.3,.6),(1,1,1.1),12,C()) for j in range(9)]
    else:
        box((x+sg*.05,y,1.45),(.06,3.2,2.8),sh)
        for k in range(18):box((x+sg*.085,y,.15+k*.155),(.03,3.2,.05),sh,.01)
def car(c='#8a1014',rot=0,at=(0,0),lights=1,inner=0):
    """small old car; front is -Y. returns an empty"""
    def f():
        pt=paint(c,.18,1.,.35,.3);gl=glassy('#8aa0b0',.02,.35);bk=paint('#0a0a0c',.6);cr=metal('#a0a4a8',.15,.2)
        P=[(-2.05,.42),(-2.08,.68),(-1.95,.86),(-1.05,1.00),(-.42,1.50),(1.15,1.54),(1.72,1.08),(2.02,1.00),(2.06,.60),(2.0,.40)];n=len(P);hw=.84
        prof=[(0.,1.),(.72,1.),(.90,.985),(1.,.94)]
        V=[];F=[];cols=[-1,-.90,-.72,0,.72,.90,1]
        for a in cols:
            sq=1 if abs(a)<.8 else .985 if abs(a)<.95 else .90
            for y,z in P:V.append((a*hw*(1. if z<1.02 else .86),y*(1 if abs(a)<.95 else .985),.40+(z-.40)*sq))
        for i in range(len(cols)-1):
            for j in range(n-1):F.append((i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j))
        F+=[tuple(range(n)),tuple(reversed(range((len(cols)-1)*n,len(cols)*n)))]
        b=bmesh.new();vs=[b.verts.new(v) for v in V];[b.faces.new([vs[i] for i in q]) for q in F];bmesh.ops.recalc_face_normals(b,faces=b.faces);m=bpy.data.meshes.new('car');b.to_mesh(m);b.free();o=bpy.data.objects.new('car',m);C().objects.link(o);m.materials.append(pt);o.modifiers.new('b','BEVEL').width=.03;s_=o.modifiers.new('s','SUBSURF');s_.levels=s_.render_levels=2;[setattr(p,'use_smooth',True) for p in m.polygons]
        quad([(-.66,-1.02,1.03),(.66,-1.02,1.03),(.60,-.47,1.475),(-.60,-.47,1.475)],gl);quad([(.66,1.68,1.14),(-.66,1.68,1.14),(-.60,1.20,1.515),(.60,1.20,1.515)],gl)
        for s in (-1,1):
            quad([(s*.765,-.90,1.04),(s*.765,.30,1.04),(s*.735,.30,1.44),(s*.735,-.38,1.44)],paint('#080c10',.04,1,0));quad([(s*.765,.38,1.04),(s*.765,1.45,1.04),(s*.735,1.08,1.44),(s*.735,.38,1.44)],paint('#080c10',.04,1,0))
            for y in (-1.32,1.30):cyl((s*.80,y,.33),.33,.20,bk,'x',36,bev=.03);cyl((s*.905,y,.33),.19,.02,cr,'x',28);[box((s*.917,y+math.sin(q)*.1,.33+math.cos(q)*.1),(.01,.03,.03),bk) for q in np.linspace(0,6.28,6)[:-1]]
            ball('hl',(s*.60,-2.02,.72),.115,glow('#fff0c8',26*lights) if lights else glassy('#d0d8e0',.05,.5),(1,.45,1),20,C());box((s*.60,2.055,.80),(.26,.04,.12),glow('#ff1a10',6 if lights else .6),.01);box((s*.90,-.72,1.06),(.12,.07,.10),pt,.02)
        box((0,-2.10,.50),(1.62,.10,.12),cr,.03);box((0,2.08,.50),(1.62,.10,.12),cr,.03);box((0,-2.075,.70),(.72,.04,.14),bk,.01);box((0,0,.34),(1.5,3.8,.2),bk)
        text('DL 32 1344',.085,paint('#101010',.5),(0,-2.165,.50),(0,-1,0));box((0,-2.155,.50),(.52,.01,.12),paint('#e8e4d8',.5,0,.3))
    e=props.make(f,False);e.location=(*at,0);e.rotation_euler=(0,0,math.radians(rot))
    return e
def gate(y=0,z=0):
    st=concrete('#6a6056',crack=.4);ir=metal('#1a1c20',.5,.4);gd=metal('#b08a3a',.25,.3)
    for s in (-1,1):box((s*3.6,y,2.3),(1.0,1.0,4.6),st,.04);box((s*3.6,y,4.7),(1.3,1.3,.25),st,.04);ball('bl',(s*3.6,y,5.15),.33,glow('#ffe2b0',5.),(1,1,1),24,C());lamp((s*3.6,y-.6,5.1),'#ffd8a0',150,.3);box((s*7.3,y,1.1),(6.4,.5,2.2),st,.03);[rod([(s*(4.4+i*.35),y,2.2),(s*(4.4+i*.35),y,3.3)],.018,ir) for i in range(17)];rod([(s*4.2,y,3.1),(s*10.4,y,3.1)],.022,ir)
    rod([(math.cos(a)*3.5,y,4.55+math.sin(a)*1.5) for a in np.linspace(0,3.1416,40)],.05,ir);rod([(math.cos(a)*3.2,y,4.45+math.sin(a)*.95) for a in np.linspace(0,3.1416,40)],.03,ir)
    def d(im,dr):W,H=im.size;dr.text((W/2,H/2),'होटल मिलेनियम',font=fnt('BalooCap.ttf',200),fill=(255,206,120,255),anchor='mm')
    card((0,y-.06,5.35),4.6,.92,(0,-1,0),pic(sheet('gateN',1200,240,d),.4,7.,True))
    for s in (-1,1):   # iron wings stand open
        a=math.radians(62)*s;c_,s_=math.cos(a),abs(math.sin(a));h=(s*3.05,y)
        for i in range(12):u=(i+.5)/12*2.8;x=h[0]-s*u*c_;yy=h[1]+u*s_;rod([(x,yy,.1),(x,yy,2.9+.5*math.sin(i/11*1.57))],.018,ir);ball('sp',(x,yy,2.95+.5*math.sin(i/11*1.57)),.035,gd,(1,1,1.9),10,C())
        for z in (.3,1.5,2.7):rod([(h[0],h[1],z),(h[0]-s*2.8*c_,h[1]+2.8*s_,z)],.026,ir)
def hotel(y=26,e=2.4,lit=.62,hands=(0,0),n13=False,cold=0,entr=1):
    """tall tower with the old clock on top"""
    st=concrete('#6a5a50',crack=.3);f=city.winpic('hotel',77,lit,((255,206,130),(255,180,100),(255,226,170)));city.tower_(0,y+9,20,18,64,f,e,0)
    for i in range(6):box((-10+i*4,y-.25,32),(.5,.5,64),st)
    for z in (6.2,24,44,63.6):box((0,y-.3,z),(21,.9,.6),st,.05)
    box((0,y-1.,3.1),(12,2.4,6.2),wall_('#4a2a24','#120806',dirt=.3));box((0,y-3.4,4.9),(9,4.6,.35),paint('#1a1014',.3,.6),.04)
    def d(im,dr):W,H=im.size;dr.text((W/2,H/2),'होटल मिलेनियम',font=fnt('BalooCap.ttf',200),fill=(255,90,60,255),anchor='mm')
    card((0,y-5.75,5.75),7.6,1.52,(0,-1,0),pic(sheet('hotN',1200,240,d),.4,9.,True));lamp((0,y-7,5.6),'#ff5a3a',400,.4);rod([(-4.3,y-5.7,5.0),(4.3,y-5.7,5.0)],.04,metal('#2a2a2e'))
    if entr:
        card((0,y-2.24,2.0),4.6,3.9,(0,-1,0),glow('#ffca88',2.2));[box((x,y-2.28,2.),(.10,.08,4.),metal('#b08a3a',.2,.3)) for x in (-2.3,-1.15,0,1.15,2.3)];alight((0,y-3.,3.9),(0,y-9,0),'#ffc890',900,4.)
        for s in (-1,1):turn([(0,0),(.35,0),(.42,.5),(.38,.55),(0,.5)],st,(s*3.2,y-5,0),n=24);ball('bush',(s*3.2,y-5,1.05),.62,paint('#122a14',.9,0,.3),(1,1,1),16,C())
    city.belltower(0,y+6,64,0,2.1,1.4 if not cold else .8,hands,cold,n13)
def lampost(x,y,on=1,c='#ffca80',e=260):
    m=metal('#1e2226',.4,.4);rod([(x,y,0),(x,y,5.2),(x-math.copysign(.5,x),y,5.7),(x-math.copysign(1.2,x),y,5.7)],.05,m,24);cyl((x,y,.3),.11,.6,m);box((x-math.copysign(1.25,x),y,5.66),(.55,.22,.09),m,.02);box((x-math.copysign(1.25,x),y,5.61),(.45,.16,.02),glow(c,16*on))
    if on:lamp((x-math.copysign(1.25,x),y,5.35),c,e,.15)
def build(jam=0,cars=1,hot=1,n13=0,tea=0):
    r=np.random.default_rng(7);an={};city.sky('#04060e' if jam else '#070616','#16283a' if jam else '#2a1438')
    box((0,-38,-.05),(9.,140,.1),concrete('#1c1e22',wet=.75,crack=.5,rough=.4))
    for i in range(24):box((0,-100+i*5.,.003),(.14,2.2,.006),paint('#b8b4a0',.7,0,.5))
    pv=tiles('#4a4844','#3e3c3a',.5,.015,.5,dirt=.7)
    for s in (-1,1):box((s*6.9,-38,.07),(4.8,140,.14),pv);box((s*4.55,-38,.08),(.16,140,.18),concrete('#7a766e'),.02)
    y=-5.
    for k in range(6):
        for s in (-1,1):
            L_=r.uniform(8,12)
            facade(s*9.3,y-11.5,y,r.uniform(11,21),-s,k*2+(s>0),.28 if jam else .45,1.6 if jam else 2.4)
            for j in range(2):
                if y-3-j*5.6>-60:shop(s*9.3,y-3-j*5.6,-s,k*3+j+(s>0)*2,(1 if (k+j)%3 else 0) if jam else 1)
        y-=11.9
    for i in range(7):
        for s in (-1,1):lampost(s*4.9,-4-i*12.-(s>0)*6,(i+(s>0))%3!=2 if jam else 1,'#bfe4ff' if jam else '#ffca80',300)
    gate(0);
    if hot:hotel(26,1.5 if jam else 2.4,.45 if jam else .62,(0,0),bool(n13),jam)
    box((0,14,-.04),(30,28,.1),tiles('#4a423c','#3a342e',.6,.012,.3,dirt=.5))
    city.skyline(26,90,160,9,1.6,0,18,46,skip=lambda x,y:y<20 and abs(x)<60)
    if cars:
        for (c,x,yy,a) in (('#2a4a7a',-3.5,-16,0),('#c8c4b8',-3.55,-22.5,0),('#3a3a3e',3.5,-29,180),('#8a6a1a',3.55,-41,180),('#5a1a2a',-3.5,-47,0)):car(c,a,(x,yy),0)
        for s,yy in ((-1,-9),(1,-20),(1,-35)):
            for z in (2.0,):rod([(s*5.3,yy,0),(s*5.3,yy,2.0)],.03,metal('#4a4a4e'));box((s*5.3,yy,2.1),(.06,.7,.5),paint('#123a7a',.4,.3),.01)
        for s in (-1,1):
            for j in range(5):
                P=[np.array([s*9.1,-8-j*11.,8.2]),np.array([-s*9.1,-13-j*11.,7.2])];city.festoon(P[0],P[1],16,.8,('#ffc870','#ff6a9a','#6ac0ff') if not jam else ('#7a98b0',),9 if not jam else 1.2,.045)
    if jam:
        city.fireworks([(-22,62,52,13),(20,70,62,14),(4,90,84,13),(-40,40,40,10),(38,44,44,10),(-14,-80,36,9),(16,-95,42,10)],True,3.,1);alight((0,-12,22),(0,-14,0),'#7ac0e8',5200,12);alight((0,-45,22),(0,-45,0),'#7ac0e8',4200,12)
    else:
        city.fireworks([(-22,62,52,13),(20,70,62,14),(4,90,84,13),(-40,40,40,10),(38,44,44,10)],False,5.,2);alight((0,-14,20),(0,-14,0),'#ff9a70',2600,12)
    return an
MOOD=dict(key='#d6eafa',ke=40,rim='#ff9a50',re=32,rim2='#50b0ff',re2=50,fill='#5a90b0',fe=10,g='cold',ks=.6)
EX=.2
VIEWS=dict(a=((1.2,-22,1.7),(-.2,0,4.2),22),b=((0,-9,1.5),(0,26,26),15),c=((2.5,-9,1.6),(-6,-22,1.6),24))
