# ballroom with mirrors on every wall. mirrors are at y=+6 (back wall) and at x=+-8. broken=1: glass is gone, black behind
from kit import *
import props,city
WORLD=('#04040a',1.)
def panel(x,y,w,h,n,kind,r,gd):
    """one tall mirror with golden frame. kind: 0 whole, 1 cracked, 2 broken (dark hole with teeth of glass)"""
    a=(n[1],-n[0]);b=lambda u,z,su,sz,m,d=.05,bev=.012:box((x+a[0]*u+n[0]*d/2,y+a[1]*u+n[1]*d/2,z),(abs(a[0])*su+abs(n[0])*d,abs(a[1])*su+abs(n[1])*d,sz),m,bev)
    for s in (-1,1):b(s*(w/2+.06),h/2+.35,.14,h+.3,gd,.10,.03)
    b(0,h+.45,w+.34,.18,gd,.14,.04);b(0,.30,w+.34,.20,gd,.14,.04)
    ball('orn',(x+n[0]*.06,y+n[1]*.06,h+.62),.15,gd,(1.5 if abs(a[0]) else .4,.4 if abs(a[0]) else 1.5,1),16,C())
    c=(x+n[0]*.02,y+n[1]*.02,h/2+.38);M_=mirror(.015,.25)
    if kind<2:
        card(c,w,h,(*n,0),M_)
        if kind==1:
            m=paint('#e8f4ff',.2,.5,0);o=np.array([r.uniform(-.2,.2)*w,r.uniform(-.1,.2)*h])
            for q in range(13):
                an=q/13*6.28+r.normal()*.15;p=o.copy();P=[]
                for z in range(7):P.append(p.copy());p=p+np.array([math.cos(an),math.sin(an)])*r.uniform(.12,.4);an+=r.normal()*.22;p=np.clip(p,(-w/2,-h/2),(w/2,h/2))
                rod([(c[0]+a[0]*k[0]+n[0]*.006,c[1]+a[1]*k[0]+n[1]*.006,c[2]+k[1]) for k in P],.0025,m,0,False,1)
    else:
        card((c[0],c[1],c[2]),w,h,(*n,0),paint('#010102',1.,0,0));V=[];F=[]
        for i in range(46):   # teeth of glass stay in the frame
            e=r.integers(4);t=r.uniform(-.5,.5);L_=r.uniform(.12,.75);wd=r.uniform(.05,.20);p=[(t*w,-h/2),(t*w,h/2),(-w/2,t*h),(w/2,t*h)][e];d=[(0,1),(0,-1),(1,0),(-1,0)][e];d=(d[0]+r.normal()*.25,d[1]+r.normal()*.25);q=(-d[1],d[0]);k=len(V);tl=r.normal()*.02
            for u,v,o in ((-wd,0,.012),(wd,0,.012),(r.normal()*.03,L_,.012+tl)):g=(p[0]+q[0]*u+d[0]*v,p[1]+q[1]*u+d[1]*v);V.append((c[0]+a[0]*g[0]+n[0]*o,c[1]+a[1]*g[0]+n[1]*o,c[2]+g[1]))
            F.append((k,k+1,k+2))
        mesh('shard',V,F,None,None,M_,C(),0,False)
def chandelier(x,y,z,e=420,c='#ffd8a0',on=1,rot=0):
    gd=metal('#c09a48',.15,.2,'#3a2410');cry=glassy('#f4f8ff',.01,.5);rod([(x,y,z),(x,y,z+1.6)],.02,gd);turn([(0,-.5),(.10,-.42),(.05,-.2),(.16,0),(.06,.25),(.03,.5)],gd,(x,y,z),n=28);r=np.random.default_rng(3)
    for R,zz,n in ((1.1,-.05,12),(.65,.35,8)):
        rod([(x+math.cos(a)*R*.98,y+math.sin(a)*R*.98,z+zz-.12) for a in np.linspace(0,6.283,40,endpoint=False)],.014,gd,0,True)
        for i in range(n):
            a=i/n*6.283+rot;d=np.array([math.cos(a),math.sin(a),0]);o=np.array([x,y,z+zz]);rod([tuple(o+d*.05),tuple(o+d*R*.5-(0,0,.16)),tuple(o+d*R-(0,0,.05)),tuple(o+d*R+(0,0,.06))],.013,gd,20);cyl(tuple(o+d*R+(0,0,.13)),.014,.12,paint('#e8e0d0',.5),'z',12)
            if on:ball('fl',tuple(o+d*R+(0,0,.225)),.022,glow(c,26),(1,1,1.7),10,C())
            for k in range(5):p=o+d*R*(.35+.16*k)-(0,0,.17-.03*k);ball('cr',tuple(p-(0,0,.07)),.018,cry,(1,1,1.9),8,C())
    if on:lamp((x,y,z+.25),c,e,.5)
def build(broken=0,deep=0,wed=1):
    r=np.random.default_rng(12);an={};gd=metal('#b08a3c',.25,.25,'#2a1a0c',bump=.3);H_=5.6
    fl=tiles('#cfc8bc','#16141a',.9,.006,.07,dirt=.45);box((0,-2,-.05),(16.4,16.4,.1),fl);box((0,-2,H_+.1),(16.4,16.4,.2),wall_('#3a3446','#100c14',dirt=.6))
    wl=wall_('#6a4a7a','#1c1026',dirt=.45,sc=.8);box((0,6.2,H_/2),(16.4,.2,H_),wl);box((-8.2,-2,H_/2),(.2,16.4,H_),wl);box((8.2,-2,H_/2),(.2,16.4,H_),wl);box((0,-10.2,H_/2),(16.4,.2,H_),wl)
    for s in (-1,1):box((s*8.05,-2,H_-.25),(.35,16.4,.5),gd,.05)
    box((0,6.05,H_-.25),(16.4,.35,.5),gd,.05)
    k=lambda i:2 if broken else 0
    for i,x in enumerate((-6.4,-3.2,0,3.2,6.4)):panel(x,6.08,2.5,3.9,(0,-1),k(i),r,gd);cyl((x+1.6,5.9,H_/2),.15,H_,gd,'z',28)
    for s in (-1,1):
        for i,y in enumerate((3.6,.4,-2.8,-6.)):panel(s*8.08,y,2.4,3.9,(-s,0),k(i),r,gd)
    for i,x in enumerate((-6.2,-2.9,2.9,6.2)):panel(x,-10.08,2.5,3.9,(0,1),k(i),r,gd)
    dw=wood('#2a120a','#0c0402');box((0,-10.06,1.3),(2.2,.12,2.6),dw,.02);box((0,-9.99,1.3),(.02,.02,2.5),gd)
    chandelier(0,-1.2,4.0,900 if not broken else 90,'#ffd8a0',not broken);chandelier(-5,-6,4.2,420,'#ffd8a0' if not broken else '#8aa0ff',not broken,.3);chandelier(5,-6,4.2,420,'#ffd8a0' if not broken else '#8aa0ff',not broken,.5)
    if wed:   # everything was ready for the wedding
        rd=cloth('sofa','#6a0c18',rough=.5,sheen=.6,worn=.6,wr=.3);wh=cloth('tbl','#b8b0a0',rough=.9,worn=.7);dr=paint('#3a1418',.9,0,.5);dr2=paint('#4a3018',.9,0,.5)
        box((0,4.9,.2),(4.4,1.9,.4),cloth('dais','#3a0810',rough=.8));
        for s in (-1,1):box((s*.75,5.1,.85),(1.1,.75,.25),rd,.08,seg=4);box((s*.75,5.5,1.30),(1.1,.16,.95),rd,.07,seg=4);box((s*.75,5.58,1.32),(1.24,.10,1.15),gd,.05,seg=3)
        for s in (-1,1):
            turn([(0,0),(.20,0),(.10,.15),(.07,.7),(.16,1.05),(.14,1.07),(0,1.0)],gd,(s*2.5,4.5,0),n=28)
            for j in range(26):a=r.uniform(0,6.28);q=r.uniform(0,.30);z=1.12+r.uniform(0,.34)*(1-q*2);ball('ro',(s*2.5+math.cos(a)*q,4.5+math.sin(a)*q,z),.055,dr if j%3 else dr2,(1,1,.8),8,C())
        for k,(x,y) in enumerate(((-5.2,-.6),(5.2,-.6),(-5.0,-4.2),(5.0,-4.2))):
            turn([(0,.76),(.72,.76),(.74,.74),(.76,.4),(.80,.04)],wh,(x,y,0),n=48)
            for j in range(5):
                a=j/5*6.28+k;q=(x+math.cos(a)*1.15,y+math.sin(a)*1.15);b=math.degrees(a)-90
                def ch():
                    for u in (-.19,.19):
                        for v in (-.19,.19):rod([(u,v,0),(u,v,.46 if v<0 else 1.02)],.014,gd)
                    box((0,0,.47),(.42,.42,.05),rd,.02);rod([(-.19,.19,1.02),(0,.19,1.10),(.19,.19,1.02)],.014,gd,16);rod([(-.19,.19,.74),(.19,.19,.74)],.010,gd)
                e=props.make(ch,False);e.location=(*q,0);e.rotation_euler=(0,0,math.radians(b+180+r.normal()*9))
            cyl((x,y,.80),.05,.10,gd);[cyl((x+math.cos(a)*.13,y+math.sin(a)*.13,.88),.014,.20,paint('#d8d0c0',.6),'z',12) for a in (0,2.1,4.2)]
            for j in range(40):ball('pt',(x+r.normal()*.35,y+r.normal()*.35,.772),.02,dr,(1,1,.2),6,C())
        for s in (-1,1):   # garlands
            for i in range(4):
                a=(s*8.0,5.2-i*3.2,4.9);b=(s*8.0,2.0-i*3.2,4.9)
                for t in np.linspace(0,1,22):ball('gl',(a[0]-s*.1,a[1]+(b[1]-a[1])*t,4.9-.7*4*t*(1-t)),.06,dr2 if int(t*21)%2 else dr,(1,1,1),8,C())
        for t in np.linspace(0,1,60):ball('gl',(-6.5+13*t,5.75,4.95-.55*abs(math.sin(t*3.1416*4))),.065,dr2 if int(t*59)%2 else dr,(1,1,1),8,C())
    if broken:
        V=[];F=[];M_=mirror(.02,.3)
        for i in range(420):
            x,y=r.uniform(-7.8,7.8),r.uniform(-9.5,5.8)
            if r.random()<.6:
                if r.random()<.5:y=5.9-abs(r.normal())*1.1
                else:x=math.copysign(7.9-abs(r.normal())*1.1,x)
            s=r.uniform(.03,.17);a=r.uniform(0,6.28);k=len(V);q=r.normal(size=3)*.05;V+=[(x+math.cos(a+b)*s*c,y+math.sin(a+b)*s*c,.012+abs(q[j])) for j,(b,c) in enumerate(((0,1),(2.2,.8),(4.1,.9)))];F.append((k,k+1,k+2))
        mesh('bits',V,F,None,None,M_,C(),0,False);[setattr(o,'visible_glossy',False) for o in (alight((0,-2,5.3),(0,-2,0),'#7a98e8',900,6),alight((-7,-9,4),(0,2,1),'#9ab0ff',420,2.5))]
    else:[setattr(o,'visible_glossy',False) for o in (alight((0,-2,5.3),(0,-2,0),'#d8b8ff',620,7),alight((0,4.0,4.6),(0,5.2,1),'#ff9ac0',260,1.4),alight((-3,-9,3.),(0,6,2.),'#ffc8a0',420,3))]
    return an
MOOD=dict(key='#ffe2c0',ke=34,rim='#b080ff',re=36,rim2='#ff8a5a',re2=24,fill='#7a70b0',fe=8,g='party',ks=.6)
BM=dict(key='#dfe8ff',ke=30,rim='#6a80ff',re=40,rim2='#ff6a5a',re2=18,fill='#5060a0',fe=7,g='cold')
EX=.25
VIEWS=dict(a=((1.6,-6.5,1.7),(-.6,5,1.9),22),b=((-3,2.5,1.8),(6,-6,1.9),22))
