from kit import *
def panelling(x0,x1,y,nx,w,wd2,z0=.0,z1=2.5,n=3,ax='x',flip=1):
    """wood wall with raised frames. ax: along x at depth y, or along y at x=y"""
    L=x1-x0;P=lambda u,v,z:(u,y+v*nx,z) if ax=='x' else (y+v*nx,u,z);S=lambda a,b,c:(a,b,c) if ax=='x' else (b,a,c);D=lambda a:wood('#33190e','#0c0402',axis='z')
    box(P((x0+x1)/2,.03,(z0+z1)/2),S(L,.06,z1-z0),w)
    for i in range(n):
        u=x0+L*(i+.5)/n;ww=L/n-.10
        for a,b in ((.16,.82),(1.02,2.14)):
            h=b-a;box(P(u,-.008,(a+b)/2),S(ww,.03,h),wd2,.012)
            for s_ in (-1,1):box(P(u+s_*ww/2,-.02,(a+b)/2),S(.022,.03,h+.02),w,.006);box(P(u,-.02,(a+b)/2+s_*h/2),S(ww,.03,.022),w,.006)
    box(P((x0+x1)/2,-.02,.07),S(L,.05,.14),w,.01);box(P((x0+x1)/2,-.02,.92),S(L,.05,.05),w,.012);box(P((x0+x1)/2,-.03,2.3),S(L,.07,.09),w,.02)
def build():
    an={};w=wood('#443024','#120602',worn=.6);w2=wood('#4e382a','#160803',sc=.7,worn=.55);br=metal('#b08238',.45,.28,'#1e140a',bump=.2);st=metal('#6a6e70',.5,.35);dk=paint('#0c0a0a',.5,.1)
    box((0,0,-.03),(3,2.8,.06),carpet('#4a0a10','#8a6a2a',5.5,.75));box((0,0,2.53),(3,2.8,.06),w)
    panelling(-1.4,1.4,1.3,1,w,w2,n=3);panelling(-1.3,1.3,1.4,1,w,w2,n=3,ax='y');panelling(-1.3,1.3,-1.4,-1,w,w2,n=3,ax='y')
    # cracked mirror in the middle of the back wall
    box((0,1.275,1.58),(.86,.02,1.10),mirror(.03,.75),name='mir');
    for a,b in (((-.45,1.02),(.45,1.02)),((-.45,2.14),(.45,2.14)),((-.45,1.02),(-.45,2.14)),((.45,1.02),(.45,2.14))):rod([(a[0],1.26,a[1]),(b[0],1.26,b[1])],.016,br)
    cr=paint('#050505',.3,0,0)
    r=np.random.default_rng(4);c0=np.array([.12,1.72])
    for i in range(13):
        t=i/13*6.283+r.normal()*.15;q=[c0];
        for k in range(5):t+=r.normal()*.18;n_=q[-1]+np.array([math.cos(t),math.sin(t)])*r.uniform(.05,.13);q.append(np.array([np.clip(n_[0],-.42,.42),np.clip(n_[1],1.05,2.1)]))
        rod([(a,1.262,b) for a,b in q],.0016,cr)
    # hand rails
    for y,ax in ((1.18,'b'),):rod([(-1.3,y,.95),(-.52,y,.95)],.018,br);rod([(.52,y,.95),(1.3,y,.95)],.018,br)
    for x in (-1.28,1.28):rod([(x,-1.2,.95),(x,1.15,.95)],.018,br);[rod([(x,y,.95),(math.copysign(1.38,x),y,.95)],.010,br) for y in (-1.1,0,1.0)]
    # doors: two steel leaves with small windows, folding gate in front
    for s_ in (-1,1):
        box((s_*.49,-1.33,1.08),(.955,.05,2.16),st,.01,name='doorL' if s_<0 else 'doorR')
        for z in (.35,.85):box((s_*.52,-1.30,z),(.66,.02,.36),metal('#565a5c',.55,.4),.012)
        box((s_*.52,-1.30,1.62),(.34,.03,.62),br,.01);box((s_*.52,-1.285,1.62),(.27,.012,.55),paint('#04070a',.06,1.,.3),.004)
        box((s_*1.21,-1.33,1.25),(.5,.08,2.5),w,.01)
    box((0,-1.33,2.34),(2.9,.08,.40),w,.01)
    for i in range(9):
        x=-.92+i*.23
        for d in (-1,1):rod([(x-.115*d if 0 else x,-1.235,.10),(x+.23*d,-1.235,1.05),(x,-1.235,1.97)],.007,br)
    for z in (.1,1.05,1.97):rod([(-.98,-1.235,z),(.98,-1.235,z)],.010,br)
    # floor dial over the door: half round
    DZ=2.13;turn([(0,0),(.30,0),(.315,.012),(.33,.018),(.345,.0)],br,(0,-1.28,DZ),(-1.5708,0,0),n=64,name='dialrim');cyl((0,-1.276,DZ),.30,.012,paint('#b8a680',.45,.3,.8),'y',64,name='dialface')
    for i,t in enumerate(['1','5','9','13','32']):a=math.radians(168-i*39);text(t,.066,dk if t!='32' else paint('#8a0a0a',.4,0,0),(-math.cos(a)*.222,-1.266,DZ+math.sin(a)*.222),(0,1,0))
    for i in range(25):a=math.radians(174-i*7);q=lambda r:(-math.cos(a)*r,-1.2675,DZ+math.sin(a)*r);rod([q(.272),q(.290 if i%5 else .262)],.0022,dk)
    nd=rod([(0,-1.262,DZ),(0,-1.262,DZ+.22)],.006,dk);nd.name='needle';cyl((0,-1.26,DZ),.022,.02,br,'y');box((0,-1.262,DZ-.085),(2.0,.05,.13),w,.008)
    # button plate: holes, torn wires, one button left
    px=1.33;pc=(px,.45,1.38);box(pc,(.03,.34,.86),br,.008,name='panel');hole=paint('#020202',.9,0,0);cols=['#8a1a14','#1a4a8a','#b0a030','#2a6a30','#c8c0b0']
    for i in range(6):
        for j in range(3):
            y=.45+(j-1)*.095;z=1.72-i*.105
            if (i,j)==(5,1):continue
            cyl((px-.016,y,z),.027,.006,hole,'x',24);turn([(.026,0),(.031,.004),(.034,0)],metal('#7a5a28',.6,.4),(px-.016,y,z),(0,-1.5708,0),24)
            for k in range(r.integers(1,4)):
                e=np.array([px-.05-r.random()*.07,y+r.normal()*.03,z-.03-r.random()*.07]);rod([(px-.01,y+r.normal()*.008,z),(px-.045,y+r.normal()*.015,z+.01),e],.0022,paint(cols[r.integers(5)],.4,.2,.1),12);rod([e,e+np.array([-.008,r.normal()*.004,-.010])],.0012,metal('#c07040',0,.3),0)
            if r.random()<.5:
                for k in range(4):t=r.uniform(0,6.28);rod([(px-.017,y+math.cos(t)*.034,z+math.sin(t)*.034),(px-.017,y+math.cos(t)*.055,z+math.sin(t)*.055)],.0012,dk)
    cyl((px-.018,.45,1.195),.034,.014,br,'x',32,bev=.003);cyl((px-.028,.45,1.195),.027,.014,glow('#ff2a10',3.2),'x',32,bev=.004,name='b32');text('32',.030,paint('#200202',.4,0,0),(px-.0362,.45,1.195),(-1,0,0))
    for y,z in ((.30,1.78),(.60,1.78),(.30,.98),(.60,.98)):turn([(0,.006),(.006,.005),(.009,0)],br,(px-.015,y,z),(0,-1.5708,0),16)
    # speaker
    sp=(.93,1.262,1.95);turn([(0,0),(.115,0),(.125,.012),(.145,.016),(.155,0)],br,sp,(1.5708,0,0),n=56);cyl((sp[0],1.258,sp[2]),.112,.004,paint('#030303',.9,0,0),'y',40)
    for i in range(-4,5):
        h=math.sqrt(.112**2-(i*.025)**2);rod([(sp[0]+i*.025,1.246,sp[2]-h),(sp[0]+i*.025,1.246,sp[2]+h)],.0038,br);rod([(sp[0]-h,1.243,sp[2]+i*.025),(sp[0]+h,1.243,sp[2]+i*.025)],.0038,br)
    text('LIFT  No. 32',.042,br,(.93,1.262,1.74),(0,-1,0),ext=.002)
    # ceiling: brass grid and caged bulb
    for i in range(7):rod([(-1.35+i*.45,-1.3,2.49),(-1.35+i*.45,1.3,2.49)],.012,br);rod([(-1.4,-1.2+i*.4,2.49),(1.4,-1.2+i*.4,2.49)],.012,br)
    turn([(0,0),(.075,0),(.085,-.02),(.05,-.035),(.03,-.07)],br,(0,0,2.48),n=32);ball('bulb',(0,0,2.33),.045,glow('#ffd28a',14),(1,1,1.25),24,C())
    for i in range(6):a=i/6*6.283;rod([(math.cos(a)*.05,math.sin(a)*.05,2.45),(math.cos(a)*.085,math.sin(a)*.085,2.34),(0,0,2.22)],.0035,br,16)
    # scratches, tally marks and 13 cut into the wood; old notices
    cut=paint('#c09060',.8,0,.2)
    for k in range(9):x=-1.16+k*.035;rod([(x,1.262,1.30+r.normal()*.01),(x+r.normal()*.008,1.262,1.44+r.normal()*.01)],.0022,cut)
    for k in range(7):y=-.75+k*.04;rod([(-1.364,y,1.52+r.normal()*.01),(-1.364,y+r.normal()*.01,1.66)],.0022,cut)
    def notice(im,d):
        W_,H_=im.size;d.rectangle([0,0,W_,H_],fill=(206,186,140,255));d.rectangle([14,14,W_-14,H_-14],outline=(70,20,10,255),width=6);f=fnt('BalooCap.ttf',74);d.text((W_/2,90),'सावधान',font=f,fill=(130,14,10,255),anchor='mm');f=fnt('BalooCap.ttf',40)
        for i,t in enumerate(['13 बजने से पहले','बाहर निकल जाएँ','','होटल मिलेनियम','सन 1999']):d.text((W_/2,190+i*62),t,font=f,fill=(40,20,12,255),anchor='mm')
        im.paste(old(im,3,.75),(0,0))
    o=card((-1.352,.62,1.60),.26,.34,(1,0,0),pic(sheet('notice',420,540,notice),.8));o.rotation_euler.rotate_axis('Z',math.radians(4))
    def cal(im,d):
        W_,H_=im.size;d.rectangle([0,0,W_,H_],fill=(222,210,180,255));d.rectangle([0,0,W_,110],fill=(140,16,14,255));d.text((W_/2,56),'DECEMBER',font=fnt('BalooCap.ttf',66),fill=(240,226,200,255),anchor='mm');d.text((W_/2,320),'32',font=fnt('BalooCap.ttf',300),fill=(30,16,14,255),anchor='mm');im.paste(old(im,7,.7),(0,0))
    card((-.92,1.262,1.60),.24,.30,(0,-1,0),pic(sheet('cal32',420,520,cal),.8))
    # papers and dust on the floor
    for i in range(7):o=card((r.uniform(-1.2,1.2),r.uniform(-1.1,1.1),.006),.11,.14,(r.normal()*.06,r.normal()*.06,1),pic(sheet('cal32',420,520,cal),.8));o.rotation_euler.rotate_axis('Z',r.uniform(0,6))
    lamp((0,0,2.20),'#ffe6cc',190,.06);lamp((px-.16,.45,1.195),'#ff2408',3.5,.03)
    l=alight((0,-1.15,2.42),(0,.6,1.2),'#7ab8b0',46,1.4,.25);l.visible_glossy=False
    an.update(panel=(px,.45,1.38),b32=(px-.03,.45,1.195),speaker=sp,dial=(0,-1.27,2.24),girdhari=(.86,.62));return an
MOOD=dict(key='#fff0e2',ke=34,rim='#ff3418',re=30,rim2='#3ab0a0',re2=34,fill='#8cc0c0',fe=16,g='steel',pg=False)
EX=.15
