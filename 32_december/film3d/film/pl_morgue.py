# the morgue: a wall of steel drawers, five of them new. drawer wall is at y=+4, camera mostly looks to +Y
from kit import *
import props,city
WORLD=('#04080a',1.)
NEW={(2,1):'ज़ारा',(3,1):'पीहू',(4,1):'मायरा',(5,1):'वीर',(6,1):'कार्तिक'}
DW,DH=.92,.72;X0=-3.68
def dpos(c,r):return (X0+c*DW,3.9,.62+r*DH)
def tag(n,new):
    def d(im,dr):W,H=im.size;dr.rectangle((0,0,W,H),fill=(236,230,212,255) if new else (150,136,108,255));dr.rectangle((6,6,W-6,H-6),outline=(120,20,20,255) if new else (70,50,40,255),width=5);dr.text((W/2,H/2+4),n,font=fnt('BalooCap.ttf',92 if len(n)<7 else 74),fill=(140,10,16,255) if new else (50,40,36,255),anchor='mm');(None if new else im.paste(old(im,len(n),.9),(0,0)))
    return sheet('tag_'+''.join('%x'%ord(c) for c in n),360,150,d)
def front(c,r,new,loc=None):
    """one drawer door with handle and name tag; origin in its middle"""
    st=metal('#b8c2c6',.05,.22,brush=1) if new else metal('#7c8888',.55,.35,'#4a2010',brush=1);hd=metal('#d0d4d8',0,.15) if new else metal('#8a8e90',.4,.3);n=NEW.get((c,r)) if new else ['1999','1974','2003','1962','2011','1988','1950','1995'][(c*3+r*5)%8]
    box((0,-.02,0),(DW-.05,.05,DH-.05),st,.012);rod([(.12,-.045,-.16),(.12,-.10,-.16),(-.12,-.10,-.16),(-.12,-.045,-.16)],.013,hd,24);box((0,-.05,.13),(.36,.012,.17),hd,.006);card((0,-.058,.13),.32,.135,(0,-1,0),pic(tag(n,new),.6))
    for s in (-1,1):box((s*(DW/2-.06),-.05,-.0),(.045,.03,.16),hd,.008)
def build(openv=0,mirror_=0,table=1,light=1):
    r=np.random.default_rng(15);an={};tl=tiles('#8aa49c','#7c968e',.2,.02,.15,face='xz',dirt=.8);ty=tiles('#8aa49c','#7c968e',.2,.02,.15,face='yz',dirt=.8);H_=3.5
    box((0,-1,-.05),(11,10.4,.1),tiles('#4a5a58','#3c4a48',.4,.012,.12,dirt=.8));box((0,-1,H_+.1),(11,10.4,.2),wall_('#4a5854','#12100c',dirt=.9,peel='#1c2422'));box((0,4.9,H_/2),(11,.2,H_),tl);box((0,-6.2,H_/2),(11,.2,H_),tl)
    for s in (-1,1):box((s*5.5,-1,H_/2),(.2,10.4,H_),ty)
    fr=metal('#566260',.5,.4,'#3a1a0e');box((0,4.35,1.75),(9*DW+.1,.9,3.0),paint('#050606',.9,0,0))
    for c in range(10):box((X0-DW/2+c*DW,3.91,1.70),(.05,.06,2.98),fr)
    for q in range(5):box((0,3.91,.62-DH/2+q*DH),(9*DW+.05,.06,.05),fr)
    opn={3:0,}
    for c in range(9):
        for q in range(4):
            if openv and (c,q)==(5,1):continue
            e=props.make(lambda:front(c,q,(c,q) in NEW),False);e.location=dpos(c,q)
            if (c,q) in ((1,3),(8,0)):e.location=(e.location[0]-DW*.42,e.location[1]-.35,e.location[2]);e.rotation_euler=(0,0,math.radians(-70))
    if openv:   # Veer's drawer is out, a mirror lies in it
        x,y,z=dpos(5,1);st=metal('#a8b2b6',.1,.25,brush=1);e=props.make(lambda:front(5,1,True),False);e.location=(x,y-1.5,z);box((x,y-.75,z-.20),(DW-.16,1.5,.02),st);[box((x+s*(DW/2-.09),y-.75,z-.13),(.02,1.5,.15),st) for s in (-1,1)];gd=metal('#a8803a',.3,.3)
        box((x,y-.85,z-.165),(.62,.92,.03),gd,.01);card((x,y-.85,z-.148),.54,.84,(0,0,1),mirror(.01,.15),(0,1,0));an['mir']=(x,y-.85,z-.148)
    # dissecting table, lamp, sink, tools, trolley
    if table:
        st=metal('#aab4b8',.15,.2,brush=1);tx,ty_=-2.4,-.9
        box((tx,ty_,.92),(.86,2.1,.05),st,.015);[box((tx+s*.42,ty_,.965),(.03,2.1,.06),st,.008) for s in (-1,1)];[rod([(tx+a*.32,ty_+b*.85,0),(tx+a*.32,ty_+b*.85,.9)],.03,st) for a in (-1,1) for b in (-1,1)]
        sh=cloth('sheet','#b0b4ac',rough=.95,worn=.8);V=[];F=[];n=26
        for j in range(n+1):
            for i in range(n+1):
                u,v=(i/n-.5)*2,(j/n-.5)*2;b=.26*math.exp(-(u/.42)**4)*(1 if abs(v)<.8 else .55)*(1.1 if v>.62 else .85+.1*math.cos(v*5));V.append((tx+u*.52,ty_+v*1.0,.96+b+(-.35*max(0,abs(u)-.82)/.18 if abs(u)>.82 else 0)+.012*math.sin(u*9+v*7)))
        for j in range(n):
            for i in range(n):a=j*(n+1)+i;F.append((a,a+1,a+n+2,a+n+1))
        mesh('body',V,F,None,None,sh,C(),1)
        rod([(tx,ty_,H_),(tx,ty_,2.6)],.02,st);turn([(0,.16),(.06,.16),(.10,.10),(.36,0),(.38,-.02),(.34,0)],paint('#2a4a40',.3,.6,.4),(tx,ty_,2.45),n=40);cyl((tx,ty_,2.45),.30,.02,glow('#eafff4',9));spot((tx,ty_,2.42),(tx,ty_,0),'#e8fff4',520,78,.5,.15)
        x,y=2.9,-1.6;[box((x,y,z),(1.1,.55,.03),st,.01) for z in (.35,.88)];[rod([(x+a*.5,y+b*.22,.05),(x+a*.5,y+b*.22,1.0)],.014,st) for a in (-1,1) for b in (-1,1)]
        for i in range(9):k=metal('#c8d0d4',.25,.15);rod([(x-.45+i*.11,y-.18,.90),(x-.45+i*.11+r.normal()*.02,y+.10+r.uniform(0,.1),.90)],.005+.003*(i%3),k);box((x-.45+i*.11,y+.16,.90),(.02+.02*(i%2),.07,.004),k)
        for i in range(5):turn([(0,0),(.07,0),(.07,.16),(.05,.19),(.05,.22),(0,.22)],glassy('#b8d8c8',.03,.3),(x-.4+i*.2,y,.37),n=20);cyl((x-.4+i*.2,y,.37+.07),.06,.12,paint(['#7a1410','#5a6a1a','#8a5a10'][i%3],.1,1,.2))
    for s,y in ((1,.9),(1,2.3)):box((s*5.36,y,1.6),(.08,1.1,1.5),metal('#6a7674',.5,.4),.01);box((s*5.31,y,1.6),(.02,.95,1.3),glassy('#88a89c',.1,.3))
    box((-5.3,1.5,1.25),(.14,1.5,2.5),metal('#58645f',.6,.4),.01);box((-5.22,1.5,1.7),(.02,.5,.4),paint('#0a1210',.05,1,0))   # door on the left
    def nb(im,d):W,H=im.size;d.rectangle((0,0,W,H),fill=(214,206,180,255));d.text((W/2,90),'मुर्दाघर',font=fnt('BalooCap.ttf',110),fill=(130,16,14,255),anchor='mm');d.text((W/2,215),'साल के बचे हुए लोग',font=fnt('BalooCap.ttf',58),fill=(40,26,24,255),anchor='mm');im.paste(old(im,4,.9),(0,0))
    card((-3.4,-6.08,1.9),1.3,.55,(0,1,0),pic(sheet('murda',700,300,nb),.8));card((4.3,4.79,2.2),.9,.38,(0,-1,0),pic(sheet('murda',700,300,nb),.8))
    for i,(x,y) in enumerate(((-2.4,2.3),(1.9,2.3),(0,-3.4),(3.6,-3.4))):
        on=light and i!=3;box((x,y,H_-.10),(1.5,.20,.09),paint('#c0c8c4',.5,0,.5));cyl((x,y,H_-.17),.022,1.35,glow('#d8fff0',13 if on else .2),'x',12)
        if on:alight((x,y,H_-.2),(x,y,0),'#c8f8e8',130,1.4,.2)
    wt=paint('#06100e',.04,1,0);[ball('pud',(x,y,.004),s,wt,(1,.7,.006),30,C()) for x,y,s in ((1.1,1.4,.5),(-.6,-1.6,.7),(3.2,.6,.4))];box((.4,-.3,.004),(.5,.5,.012),metal('#3a4240',.6,.4),.004)
    for i in range(5):rod([(-4.9,y_,z_) for y_,z_ in ((-5.5+i*.12,0),(-5.5+i*.12,H_))],.035,metal(['#5a3a2a','#4a5a58'][i%2],.7,.5))
    return an
MOOD=dict(key='#e4fff4',ke=32,rim='#8affd8',re=28,rim2='#ffb070',re2=18,fill='#6a9a90',fe=8,g='morgue')
EX=.15
VIEWS=dict(a=((1.5,-4.6,1.8),(-.3,4,1.5),24),b=((3.6,3.2,1.9),(-4,-3,1.1),24))
