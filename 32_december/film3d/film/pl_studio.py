# radio studio at night. RJ sits at (0,0) and looks to -Y at his desk
from kit import *
import props,city
WORLD=('#06050c',1.)
def foam(x0,x1,z0,z1,y,ax='x',sg=1,c1='#1c1626',c2='#2a1a34',s=.30):
    m=[cloth('foam'+c,c,rough=.95,worn=.2) for c in (c1,c2)];V=[];F=[[],[]];n=5
    for a in range(int(round((x1-x0)/s))):
        for b in range(int(round((z1-z0)/s))):
            for i in range(n):
                u0,u1=i/n,(i+1)/n;q=lambda u,v,d:((x0+(a+u)*s,y+sg*d,z0+(b+v)*s) if ax=='x' else (y+sg*d,x0+(a+u)*s,z0+(b+v)*s));k=len(V);vert=(a+b)%2
                f=(lambda u,v,d:q(u,v,d)) if vert else (lambda u,v,d:q(v,u,d));um=(u0+u1)/2;V+=[f(u0,.02,0),f(um,.02,.06),f(u1,.02,0),f(u0,.98,0),f(um,.98,.06),f(u1,.98,0)];F[vert]+=[(k,k+1,k+4,k+3),(k+1,k+2,k+5,k+4)]
    for j in (0,1):
        if F[j]:mesh('foam',V,F[j],None,None,m[j],C(),0,False)
def poster(k,f,p,w,h,n,e=0.):card(p,w,h,n,pic(f,.5,e,coat=.2));
def build(face=0):
    an={};wd=wood('#3a2a22','#120a08',axis='x',sc=.8);dk=paint('#0b0b0e',.5,.1);blk=paint('#121216',.35,.3,.1);al=metal('#8a8e96',0,.35);r=np.random.default_rng(2)
    box((0,0,-.03),(5.2,5.6,.06),carpet('#1c1422','#2c1a30',7,.5));box((0,0,2.78),(5.2,5.6,.06),paint('#14121a',.9,0,.2));wl=wall_('#2a2232','#0e0a12',dirt=.4)
    box((0,-2.15,1.4),(5.2,.1,2.8),wl);box((0,2.35,1.4),(5.2,.1,2.8),wl);box((-2.55,0,1.4),(.1,5.6,2.8),wl);box((2.55,0,1.4),(.1,5.6,2.8),wl)
    foam(-2.4,-1.2,.9,2.4,-2.09);foam(1.2,2.4,.9,2.4,-2.09);foam(-2.4,2.4,.9,2.4,2.29,sg=-1);foam(-2.0,2.2,.9,2.4,2.49,'y',-1);foam(-2.0,2.2,.9,2.4,-2.49,'y',1)
    # window to the city, blinds
    box((0,-2.11,1.62),(2.3,.06,1.5),al,.01);card((0,-2.060,1.62),2.14,1.34,(0,1,0),glassy('#c8d4e8',.03,.06))
    def cit(im,d):
        W,H=im.size;rr=np.random.default_rng(5)
        for y in range(H):t=y/H;d.line((0,y,W,y),fill=(int(10+34*t),int(10+16*t),int(28+34*t),255))
        for lay in range(3):
            x=-20
            while x<W:
                w=int(rr.integers(50,130));h=int(H*(.30+.12*lay+rr.random()*.25)*(1.1-.25*lay));c=(12-3*lay,13-3*lay,22-5*lay,255);d.rectangle((x,H-h,x+w,H),fill=c)
                for yy in range(H-h+8,H,15):
                    for xx in range(x+6,x+w-8,13):
                        if rr.random()<.30:q=[(255,206,130),(180,210,255),(255,160,90)][rr.integers(3)];b=rr.uniform(.35,1);d.rectangle((xx,yy,xx+5,yy+7),fill=tuple(int(v*b) for v in q)+(255,))
                x+=w+int(rr.integers(-8,26))
        for _ in range(3):
            cx,cy=rr.integers(150,W-150),rr.integers(60,200);q=[(255,150,80),(120,170,255),(255,100,170)][_]
            for i in range(60):a=rr.random()*6.28;R=rr.uniform(40,85);d.line((cx+math.cos(a)*R*.5,cy+math.sin(a)*R*.5,cx+math.cos(a)*R,cy+math.sin(a)*R+8),fill=q+(190,),width=2)
    card((0,-2.072,1.62),2.14,1.34,(0,1,0),pic(sheet('cityw',1400,876,cit),.9,2.2))
    for i in range(7):box((0,-2.03,2.27-i*.032),(2.2,.035,.004),al,rot=(28,0,0))
    # ON AIR
    box((0,-2.03,2.50),(.74,.09,.25),blk,.02)
    def oa(im,d):W,H=im.size;d.rectangle((0,0,W,H),fill=(150,8,6,255));d.text((W/2,H/2+6),'ON AIR',font=fnt('BalooCap.ttf',170),fill=(255,236,220,255),anchor='mm')
    o=card((0,-1.984,2.50),.68,.20,(0,1,0),pic(sheet('onair',680,200,oa),.4,7.));o.name='onair';l=lamp((0,-1.80,2.42),'#ff2a14',40,.10);l.name='onairL'
    # desk with mixer
    box((0,-.86,.74),(2.5,.80,.045),wd,.012);box((0,-1.24,.40),(2.5,.04,.66),blk,.01)
    for x in (-1.2,1.2):box((x,-.86,.37),(.05,.74,.72),blk,.01)
    for x in (-1.05,1.05):box((x,-.95,.92),(.30,.30,.32),blk,.01) if 0 else None
    def mix():
        b=box((0,0,.03),(.92,.44,.06),blk,.01,rot=(0,0,0));f=metal('#3a3c44',0,.45);box((0,0,.062),(.89,.41,.004),f);cs=['#c81a1a','#e8e0d0','#1a6ac8','#e0a020']
        for i in range(16):
            x=-.41+i*.046;box((x,-.0-.07+.0,.0655),(.006,.15,.003),paint('#050506',.6,0,0));z=r.uniform(-.06,.05);box((x,-.07+z,.073),(.018,.030,.014),paint(cs[1] if i%5 else cs[0],.4,.2,0),.004)
            for k in range(3):cyl((x,.06+k*.036,.071),.009,.014,paint(cs[(k+i)%4] if k==1 else '#1a1a20',.4,.2,0),'z',14,bev=.002)
            box((x,.168,.066),(.022,.012,.004),glow(['#ff3a20','#40e070','#ffb030'][r.integers(3)],3. if r.random()<.6 else .2))
        for i in range(24):
            for j in range(2):box((.335+j*.03,-.19+i*.0155,.066),(.022,.009,.004),glow('#40f080' if i<15 else '#ffb020' if i<20 else '#ff3018',4. if i<(17 if j else 13) else .15))
    o=props.make(mix,False);o.location=(0,-.82,.765);o.rotation_euler=(math.radians(7),0,3.14159);an['mixer']=(0,-.82,.83)
    # screens
    def wav(im,d):
        W,H=im.size;d.rectangle((0,0,W,H),fill=(8,12,18,255));rr=np.random.default_rng(1)
        for j,(c,y) in enumerate((((70,220,160),H*.30),((220,70,70),H*.66))):
            for x in range(20,W-20,4):h=H*.14*abs(math.sin(x*.013+j)*math.sin(x*.041))*rr.uniform(.4,1)+2;d.line((x,y-h,x,y+h),fill=c+(255,),width=2)
        d.rectangle((0,0,W,34),fill=(26,30,42,255));d.text((20,17),'बाक़ी है अभी रात   LIVE',font=fnt('BalooCap.ttf',24),fill=(230,230,240,255),anchor='lm');d.line((W*.62,40,W*.62,H),fill=(255,255,255,255),width=2)
    for x,a in ((-.72,-22),(.72,22)):
        o=props.make(lambda:(box((0,0,.20),(.56,.03,.34),blk,.008),card((0,.0155,.20),.53,.31,(0,1,0),pic(sheet('wave',960,560,wav),.3,2.4)),box((0,-.03,.05),(.05,.04,.14),al),box((0,-.03,-.0),(.24,.16,.012),al,.004)),False);o.location=(x,-1.10,.78);o.rotation_euler=(0,0,math.radians(-a*-1));
        lamp((x*.8,-.86,1.02),'#6ae0c0',5,.1)
    # big mic on its arm
    def bm():
        g=metal('#4a4c52',.1,.35);cyl((0,0,0),.032,.13,g,'z',40,bev=.008);m=metal('#9a9ea4',0,.3)
        for i in range(18):a=i/18*6.283;rod([(math.sin(a)*.0335,math.cos(a)*.0335,.0),(math.sin(a)*.0335,math.cos(a)*.0335,.062),(math.sin(a)*.012,math.cos(a)*.012,.080)],.0011,m,12)
        for z in (.01,.035,.058):rod([(math.sin(a)*.0338,math.cos(a)*.0338,z) for a in np.linspace(0,6.283,30,endpoint=False)],.0011,m,0,True)
        rod([(math.sin(a)*.055,math.cos(a)*.055,-.01) for a in np.linspace(0,6.283,30,endpoint=False)],.004,blk,0,True)
        for a in np.linspace(0,6.283,8,endpoint=False):rod([(math.sin(a)*.055,math.cos(a)*.055,-.01),(math.sin(a+.4)*.033,math.cos(a+.4)*.033,.02-.05*(int(a*2)%2))],.0014,paint('#c02020',.5,0,0),4)
    o=props.make(bm,False);o.location=(.03,-.37,1.17);o.rotation_euler=(.35,0,0);o.name='bigmic';an['mic']=(.03,-.37,1.2)
    for a,b in (((.03,-.40,1.12),(.34,-.98,1.42)),((.34,-.98,1.42),(1.02,-1.10,.80))):rod([a,b],.010,al);rod([tuple(np.array(a)+(0,0,.03)),tuple(np.array(b)+(0,0,.03))],.004,al)
    cyl((1.02,-1.10,.79),.03,.07,al)
    # mug, papers, lamp, calendar, clock
    turn([(.0,.0),(.036,0),(.040,.01),(.040,.09),(.036,.092),(.035,.012),(0,.010)],paint('#8a1216',.2,.8,.1),(-.34,-.62,.765),n=36);rod([(-.30,-.62,.84),(-.268,-.62,.83),(-.268,-.62,.79),(-.302,-.62,.782)],.006,paint('#8a1216',.2,.8,.1),20);cyl((-.34,-.62,.838),.034,.002,paint('#160a04',.05,1,0),'z',30)
    for i in range(5):card((.42+r.normal()*.03,-.60+r.normal()*.02,.766+i*.0008),.21,.29,(0,0,1),paint('#cfc8b8',.8,0,.2),(r.normal()*.2,1,0))
    rod([(1.10,-.62,.77),(1.10,-.62,1.05),(.92,-.62,1.18)],.009,metal('#a8803a',.2,.3),12);turn([(.02,.05),(.035,.04),(.085,-.03),(.082,-.03),(.03,.035)],paint('#1a3a2a',.3,.6,.1),(.88,-.62,1.17),(0,.35,0),36);ball('bu',(.87,-.62,1.155),.024,glow('#ffcf8a',26),(1,1,1),16,C());lamp((.86,-.62,1.10),'#ffbe78',34,.05)
    import props as P
    o=P.make(P.page(P.pagepic('','31','दिसंबर','d31'),.26,.01),False);o.location=(-1.02,-2.085+.07,1.36);o.rotation_euler=(0,0,3.14159)
    o=P.make(P.clock(.15,.25,False,0,'#30323a',(226,226,222)),False);o.location=(1.0,-2.02,2.44);o.rotation_euler=(0,0,3.14159)
    for L,w,t in ((.08,.008,11.75/12),(.12,.005,45/60)):q=P.make(lambda:P.hand(L,w),False);q.location=(1.0,-2.00,2.44);q.rotation_euler=(0,t*6.283,3.14159)
    # racks with lamps at both sides; shelf and poster behind him
    for sx in (-1,1):
        box((sx*2.18,-1.35,.95),(.62,.60,1.9),blk,.01)
        for i in range(9):
            z=.18+i*.195;box((sx*2.18,-1.04,z),(.54,.02,.165),metal('#26282e',.1,.4),.004)
            for k in range(7):box((sx*2.18-.22+k*.055,-1.027,z+r.uniform(-.03,.03)),(.014,.005,.008),glow(['#40f080','#ff3a20','#ffb030','#50a0ff'][r.integers(4)],6. if r.random()<.55 else .1))
    def ps(im,d):
        W,H=im.size;a=np.linspace(0,1,H)[:,None,None];g=np.array((120,10,20))*(1-a)+np.array((18,6,26))*a;im.paste(Image.fromarray(np.concatenate([np.broadcast_to(g,(H,W,3)),np.full((H,W,1),255)],2).astype(np.uint8),'RGBA'));d=ImageDraw.Draw(im);B=lambda s:fnt('BalooCap.ttf',s)
        d.ellipse((W*.24,120,W*.76,120+W*.52),fill=(250,220,160,255));d.text((W/2,120+W*.26),'RJ',font=B(190),fill=(90,8,18,255),anchor='mm')
        for i,(t,s) in enumerate((('बाक़ी है',110),('अभी रात',130),('RJ वीर के साथ',62),('रोज़ रात 11 बजे   93.2 FM',44))):d.text((W/2,H*.60+[0,130,260,340][i]),t,font=B(s),fill=(250,232,200,255),anchor='mm')
    ps_=sheet('poster',700,1060,ps);o=card((-1.28,2.215,1.60),.74,1.12,(0,-1,0),pic(ps_,.35,.10,coat=.5));box((-1.28,2.235,1.60),(.80,.03,1.18),blk,.008)
    box((1.35,2.10,1.55),(1.5,.28,.04),wd,.006);box((1.35,2.10,1.05),(1.5,.28,.04),wd,.006)
    for z in (1.07,1.57):
        x=.70
        while x<2.0:w=r.uniform(.006,.03);h=r.uniform(.2,.32);box((x+w/2,2.08,z+h/2),(w,.22,h),paint(['#6a1a1a','#1a3a5a','#b09a6a','#2a2a30','#1a4a3a','#8a5a1a'][r.integers(6)],.5,.1,.3));x+=w+.002+(r.random()<.04)*.15
    box((.0,2.29,1.02),(.86,.05,2.04),wood('#3a2418','#140805'),.01);ball('knob',(.34,2.22,1.0),.03,al,(1,1,1),16,C())
    for i in range(4):q=[(-1.2+i*.3,-1.2,.72)];q+=[(-1.3+i*.35+r.normal()*.2,-1.0+r.normal()*.1,.02),(-.2+r.normal()*.8,.9+r.normal()*.3,.012),(1.9,1.6+r.normal()*.3,.012)];rod(q,.006,dk,60)
    # chair
    def ch():
        le=cloth('chl','#1a1214',rough=.4,sheen=0,coat=.2,worn=.4);o=box((0,.0,.50),(.50,.48,.09),le,.04,seg=4);o=box((0,.27,.86),(.46,.08,.60),le,.04,seg=4,rot=(-8,0,0));cyl((0,0,.28),.03,.36,al)
        for a in range(5):q=a/5*6.283;rod([(0,0,.12),(math.sin(q)*.28,math.cos(q)*.28,.07)],.018,al);ball('wh',(math.sin(q)*.28,math.cos(q)*.28,.035),.033,blk,(1,1,1),12,C())
        for s in (-1,1):rod([(s*.25,.1,.48),(s*.30,.05,.70),(s*.30,-.18,.72)],.016,blk,20)
    o=P.make(ch,False);o.name='chair'
    for q in o.children:q.name='chair'
    lamp((-1.6,1.4,2.3),'#8a6af0',60,.3);alight((0,-1.95,1.7),(0,0,1.0),'#6a88d8',48,1.8,1.0)
    an.update(seat=.55);return an
MOOD=dict(key='#ffd0a0',ke=12,rim='#ff3018',re=22,rim2='#5a78ff',re2=18,fill='#6a5aa8',fe=4,g='studio',ks=.4)
EX=.35
VIEWS=dict(a=((.35,1.75,1.55),(0,-1.2,1.15),30),b=((-.55,-1.55,1.35),(.1,1.0,1.15),28),c=((.9,.5,1.5),(-.3,-1.,.95),34))
