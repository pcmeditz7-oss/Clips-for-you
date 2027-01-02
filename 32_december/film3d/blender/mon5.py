from mon4 import *
def dial(name='dial',n=1700,hole=True):
    """old clock face with 13 hours; colour+alpha"""
    r=np.random.default_rng(9);R=n/2;g=lambda k,b:Image.fromarray((r.random((k,k))*255).astype(np.uint8)).resize((n,n),3).filter(ImageFilter.GaussianBlur(b));im=Image.new('RGB',(n,n),(208,196,164));im=Image.composite(Image.new('RGB',(n,n),(140,104,60)),im,g(16,20).point(lambda z:int(max(0,z-95)*1.25)));im=Image.composite(Image.new('RGB',(n,n),(70,46,26)),im,g(70,5).point(lambda z:int(max(0,z-175)*1.6)))
    yy,xx=np.mgrid[0:n,0:n];d=np.hypot(xx-R,yy-R)/R;im=Image.composite(Image.new('RGB',(n,n),(40,24,12)),im,Image.fromarray((np.clip((d-.62)/.42,0,1)**1.8*230).astype(np.uint8)));q=ImageDraw.Draw(im);P=lambda a,k:(R+math.sin(a)*R*k,R-math.cos(a)*R*k)
    for k,w_ in ((.965,9),(.90,5)):q.ellipse([R-R*k,R-R*k,R+R*k,R+R*k],outline=(24,16,12),width=w_)
    for i in range(65):a=i/65*6.2832;q.line([P(a,.90),P(a,.955)],fill=(24,16,12),width=14 if i%5==0 else 5)
    for i in range(13):
        h=13 if i==0 else i;a=i/13*6.2832;f=ImageFont.truetype(F_B,250 if i==0 else 190);q.text(P(a,.735 if i else .70),str(h),font=f,fill=(150,10,14) if i==0 else (26,18,14),anchor='mm')
    for c in ((.30,-.18),(.05,.5)):  # cracks
        x0,y0=R+c[0]*R,R+c[1]*R
        for k in range(8):
            a=k/8*6.28+r.normal()*.3;x,y=x0,y0
            for j in range(int(r.integers(10,24))):a+=r.normal()*.22;x2,y2=x+math.cos(a)*24,y+math.sin(a)*24;q.line([x,y,x2,y2],fill=(26,16,12),width=max(1,int(7-j*.25)));x,y=x2,y2
    b=Image.new('L',(n,n),0);z=ImageDraw.Draw(b);H=dhole(r)
    for poly in H:z.polygon([(R+x*R,R-y*R) for x,y in poly],fill=255)
    edge=b.filter(ImageFilter.GaussianBlur(26));im=Image.composite(Image.new('RGB',(n,n),(66,6,10)),im,edge.point(lambda v:min(255,int(v*2.2))))
    dr=Image.new('L',(n,n),0);z=ImageDraw.Draw(dr)
    for x in np.linspace(-.42,.40,15):
        y=-.46-r.random()*.06;L=r.uniform(.1,.48);w_=int(r.uniform(9,24));X=R+x*R;z.line([X,R-y*R,X,R-(y-L)*R],fill=255,width=w_);z.ellipse([X-w_*.7,R-(y-L)*R-w_*.7,X+w_*.7,R-(y-L)*R+w_*.9],fill=255)
    im=Image.composite(Image.new('RGB',(n,n),(74,4,8)),im,dr)
    A=Image.fromarray(((d<.985)*255).astype(np.uint8));A=ImageChops.subtract(A,b) if hole else A;im.putalpha(A);f=TEXD+name+'.png';im.save(f);return f
def dhole(r=None):
    """torn holes: eye (left) and mouth"""
    r=np.random.default_rng(4);o=[]
    a=np.linspace(0,6.283,34,endpoint=False);o.append([(-.33+math.cos(t)*.27*(1+r.normal()*.07),.17+math.sin(t)*.215*(1+r.normal()*.09)) for t in a])
    X=np.linspace(-.50,.50,24);o.append([(x,-.20+.13*(x/.5)**2+r.normal()*.010) for x in X]+[(x,-.20+.13*(x/.5)**2-.33*max(0,1-(x/.52)**2)**.55+r.normal()*.012) for x in X[::-1]]);return o
def clock(s,c,nr,up,R,mats,small=False,tex=None):
    """round brass clock; c centre, nr facing, returns function dial xy,depth -> world"""
    br,bk=mats;z=np.array(nr,float);z/=np.linalg.norm(z);y=np.array(up,float);y-=z*(y@z);y/=np.linalg.norm(y);x=np.cross(y,z);W3=lambda u,v,d=0:c+(x*u+y*v)*R+z*d*R
    o=lathe('case',[(0,-.52*R),(.55*R,-.50*R),(.90*R,-.36*R),(1.06*R,-.10*R),(1.12*R,.0),(1.12*R,.07*R),(1.07*R,.13*R),(1.01*R,.13*R),(.985*R,.06*R),(.985*R,-.03*R)],br,s.coll,n=72,sub=1);orient(o,c,z,y);o=lathe('rim',[(1.07*R,.10*R),(1.10*R,.15*R),(1.06*R,.19*R),(1.01*R,.16*R)],bk,s.coll,n=72,sub=1);orient(o,c,z,y)
    n=64;V=[W3(0,0,0)]+[W3(math.cos(a)*.99,math.sin(a)*.99,0) for a in np.linspace(0,6.2832,n,endpoint=False)];F=[(0,i+1,(i+1)%n+1) for i in range(n)];uv=[(.5,.5)]+[(.5+math.cos(a)*.495,.5+math.sin(a)*.495) for a in np.linspace(0,6.2832,n,endpoint=False)];m=N('dialm');t=m.n('TexImage',image=bpy.data.images.load(tex));b=m.bsdf(Base_Color=t.outputs[0],Roughness=.5,Normal=m.bump(m.noise(50,5,.6),.25,.002));m.set(b,'Alpha',t.outputs[1]);mesh('dial',V,F,uv,F,m.done(b),s.coll)
    return W3,x,y,z
def hand(s,W3,a,L,w,mat,d,kind=0):
    """clock hand"""
    dr=(math.sin(a),math.cos(a));sd=(dr[1],-dr[0]);pr=[(-.18,.3),(-.14,1.0),(-.06,.55),(.0,.8),(.06,.5),(.30*L,.55),(.42*L,1.9),(.52*L,2.1),(.60*L,.7),(.80*L,.5),(.86*L,1.1),(L,.03)] if not kind else [(-.25,.9),(-.2,.5),(0,.35),(L*.9,.2),(L,.05)]
    V=[]
    for dz in (0,.018):
        for t,k in pr:
            for g in (-1,1):V.append(W3(dr[0]*t+sd[0]*g*k*w,dr[1]*t+sd[1]*g*k*w,d+dz))
    n=len(pr);F=[]
    for i in range(n-1):
        a_,b_=2*i,2*i+2;F+=[(a_,a_+1,b_+1,b_),(2*n+a_,2*n+b_,2*n+b_+1,2*n+a_+1),(a_,b_,2*n+b_,2*n+a_),(a_+1,2*n+a_+1,2*n+b_+1,b_+1)]
    mesh('hand',V,F,mat=mat,coll=s.coll,smooth=False)
def lapels(s,S,zt,zb,x0,x1,w,mat,off=.006,notch=True):
    """satin collar on both sides of the opening"""
    for sg in (-1,1):
        V=[];nz,nx=30,6
        for j in range(nz):
            t=j/(nz-1);z=zt+(zb-zt)*t;xi=x0+(x1-x0)*t**.8;ww=w*(math.sin(math.pi*min(1,.25+t*.75))**.7)*(1.25 if notch and t<.28 else 1.)+.002
            for i in range(nx):
                u=i/(nx-1);x=xi+u*ww;h,n=S.front(sg*x,z);h=h if h is not None else np.array([sg*x,V[-1][1] if V else -.1,z]);V.append([sg*x,h[1]-off-.006*math.sin(u*3.14),z+(.018*u if notch and t<.28 else 0)])
        o=mesh('lapel',V,[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(nz-1) for i in range(nx-1)],mat=mat,coll=s.coll,sub=1);rest_ob(o);m=o.modifiers.new('sol','SOLIDIFY');m.thickness=.003
def chain(s,P,mat,r=.0042,n=None):
    q=samp3(np.array(P,float),200);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]);n=n or int(L[-1]/(r*2.3))
    for i in range(n):
        a=(i+.5)/n*L[-1];p=np.array([np.interp(a,L,q[:,k]) for k in range(3)]);p2=np.array([np.interp(a+.002,L,q[:,k]) for k in range(3)]);d=p2-p;d/=max(np.linalg.norm(d),1e-9);u=np.cross(d,[0,1,0]);u/=max(np.linalg.norm(u),1e-9);v=np.cross(d,u);e=u if i%2 else v;tube('lk',[p+d*math.cos(b)*r*1.45+e*math.sin(b)*r*.85 for b in np.linspace(0,6.283,12,endpoint=False)],r*.24,mat,s.coll,0,True,res=2)
def tophat(s,c,up,r,mat,band,h=.19,fwd=(0,1,0)):
    o=lathe('hat',[(r*1.62,.010),(r*1.60,.014),(r*1.30,.004),(r*1.06,.004),(r*1.01,.012),(r*.97,h*.4),(r*1.04,h*.85),(r*1.08,h*.98),(r*1.05,h),(0,h*.985)],mat,s.coll,n=72,ell=(1,1.06),sub=1);rest_ob(o);orient(o,c,up,fwd);b=lathe('band',[(r*1.03,.014),(r*1.045,.018),(r*1.005,.056),(r*.985,.058)],band,s.coll,n=72,ell=(1,1.06));rest_ob(b);orient(b,c,up,fwd);return o
@char
def ghadi():
    s=base(dict(name='ghadi',sex='male',age=60,tall=.9,weight=-.5,shape={'torso/torso-scale-horiz':-.2,'torso/torso-vshape':.3}),'calm',{**pose_LR({'upperarm01*':(8,0,-34),'lowerarm01*':(-44,0,-10),**{f'finger{i}-{j}*':(0,0,-(3+9*j)) for i in range(2,6) for j in (1,2,3)}}),'neck01':(4,0,0),'head':(3,0,7)});s.mood='dead'
    bl=cloth('coat','#0a0a10',rough=.6,sheen=.05,worn=.55,wr=.35);sa=cloth('satin','#0c0c12',rough=.38,sheen=0,worn=.4,coat=.12);rd=cloth('vest','#4a060c',b='#b08a3a',pat='dots',sc=46,rough=.5,sheen=.05,worn=.6,wr=.2);wh=cloth('shirt','#b8ae9c',worn=.8,wr=.2,stain=('#4a0408',.37,7.))
    st0=s.shell(torso(s,1.0,.55,'none')|(SKIN_V&(RY>4.9)&(RY<6.0)&(HEADW<.4)&(np.abs(RX)<1.2)),.006,wh,'shirt',10);v=s.shell(torso(s,-.1,.70,'none',1.15,.60)&(np.abs(RX)<np.clip(1.25+(4.6-RY)*.5,1.1,2.2)),.013,rd,'vest',18);cw=.50+np.clip((3.6-RY)*.22,0,.9);c=s.shell(torso(s,1.0,.70,True,0,0,cw),.026,bl,'coat',22,.004);s.wear('male_casualsuit05',cloth('tr','#0a0a0e',rough=.65,worn=.5,wr=.25),comps=[1]);s.wear('shoes04',plain('shoe','#060607',.12,0,.05,coat=1))
    st=legs_body(s);skirt_(s,[st,v],s.jt('spine04')[2]+.03,s.jt('lowerleg01.L')[2]-.16,bl,'tails',sim=False,gap=.030,flare=.35,folds=7,fold=.012,na=96,nz=36,open_=1.15,solid=.004);drop(st)
    S=Surf([c,v,st0]);nk=s.jt('neck01');zt=nk[2]-.035;lapels(s,S,zt,zt-.30,.066,.050,.062,sa);gd=plain('gold','#b08436',.22,1,.15,60,grime=.45);buttons(s,S,[(0,zt-.15-.05*i) for i in range(5)],gd,.0085)
    for sg in (-1,1):  # tall wing collar
        pass
    for j in range(2):tube('col',[nk+np.array([math.sin(a)*.068,-.010-math.cos(a)*.074,-.006+.016*j-.010*math.cos(a)]) for a in np.linspace(.12,6.16,34)],.0105,wh,s.coll,0,res=4)
    h,n=S.front(0,nk[2]-.05);h=h if h is not None else nk+np.array([0,-.08,-.05]);cr=plain('crav','#4a060c',.35,0,.4,60,coat=.2)
    for sg in (-1,1):o=ball('cv',h+np.array([sg*.026,-.014,.012]),.027,cr,(1,.45,.62),28,s.coll);o.rotation_euler=(0,sg*.35,0)
    ball('cv',h+np.array([0,-.020,.012]),.011,cr,(1,.8,1.1),20,s.coll);ball('gem',h+np.array([0,-.030,.012]),.0065,plain('gem','#c00a14',.05,0,0,coat=1,emit='#ff1008',es=.8),coll=s.coll,seg=16)
    s.body(skin('hsk',dict(skin=SK['old'],**{**DEAD,'tone':'#9aa4a8','sat':.18,'bump':.5})),1,cut=(HEADW>.35)&(RY>6.15))
    # the clock instead of a head
    br=plain('brass','#9a7230',.26,1,.35,30,grime=.55);bk=plain('dark','#1c1612',.35,1,.4,50);U0=s.hp(0,7.28,.75);up=s.hp(0,8.28,.75)-U0;up/=np.linalg.norm(up);f=s.hp(0,7.28,1.75)-U0;f/=np.linalg.norm(f);R=.128;cc=U0+up*.012+f*.045;W3,x,y,z=clock(s,cc,f,up,R,(br,bk),tex=dial())
    meat=N('meat');tc=meat.n('TexCoord').outputs['Object'];b=meat.bsdf(Base_Color=meat.mix(meat.ramp(meat.noise(38,7,.65,tc,.6),(.3,0.),(.7,1.)),col('#2a0306'),col('#7a1a18')),Roughness=.18,Normal=meat.bump(meat.noise(70,8,.7,tc,.8),1,.006));b.inputs['Coat Weight'].default_value=1;meat=meat.done(b)
    V=[];nn=40
    for j in range(nn):
        for i in range(nn):u,w_=i/(nn-1)*2-1,j/(nn-1)*2-1;k=max(1,math.hypot(u,w_));V.append(W3(u/k*.96,w_/k*.96,-.10+.04*mnoise.noise(Vector((u*5,w_*5,1)))-.22*math.exp(-((u/.42)**2+((w_+.30)/.12)**2))))
    mesh('meat',V,[(j*nn+i,j*nn+i+1,(j+1)*nn+i+1,(j+1)*nn+i) for j in range(nn-1) for i in range(nn-1)],mat=meat,coll=s.coll,sub=1)
    e=ball('eye',W3(-.33,.17,-.115),.155*R,eyemat('ge','#7a0c08',1.,sclera='#d8c8b4'),coll=s.coll,seg=48);M=Matrix((x,-z,y)).transposed();e.rotation_euler=(M@Euler((0,0,math.radians(0))).to_matrix()).to_euler()
    for sgn,op in ((1,.085),(-1,-.095)):  # lids
        tube('lid',[W3(-.33+u*.20,.17+op*(1-u*u)**.7*1.0,.005-.05*u*u) for u in np.linspace(-1,1,20)],np.array([.5,1,1.1,1,.5])*.034*R,meat,s.coll,40)
    tm=toothmat('#cbb684','#4a2a10',.35);I=[]
    for sgn,n,l in ((1,13,.15),(-1,12,.14)):
        for i in range(n):
            u=((i+.5)/n*2-1)*.45;y0=-.20+.13*(u/.5)**2;yy=y0-.005 if sgn>0 else y0-.33*max(0,1-(u/.52)**2)**.55+.005;yy+=sgn*.03;c_=1-abs(u/.5);ht=l*(.65+.35*c_)*(1+RNG.normal()*.1)*R;wd=.9/n*R*.95;a=RNG.normal()*.10;zz=(y*math.cos(a)+x*math.sin(a))*sgn;yv=z;xv=np.cross(yv,zz);V,Fc,T=toothshape(wd,ht*1.25,wd*.8);I.append((V,Fc,T,np.stack([xv,yv,zz],1),W3(u,yy,-.045)-zz*ht))
        tube('gum',[W3(u,(-.20+.13*(u/.5)**2+.015) if sgn>0 else (-.20+.13*(u/.5)**2-.33*max(0,1-(u/.52)**2)**.55-.015),-.065) for u in np.linspace(-.47,.47,30)],.045*R,meat,s.coll,0)
    put(I,'teeth',tm,s.coll);hb=plain('hands','#0a0809',.25,1,.1,40);hand(s,W3,0.0,.60,.030,hb,.045);hand(s,W3,.06,.40,.040,hb,.030);hand(s,W3,2.25,.78,.010,plain('sec','#9a0a10',.3),.065,1);ball('cap',W3(0,0,.07),.045*R,br,coll=s.coll,seg=24)
    # bells of the case, neck wires
    for i in range(7):a=i/7*6.283;p0=W3(math.sin(a)*.25,-.85,-.2+.1*math.cos(a));p1=nk+np.array([math.sin(a)*.04,-.005-.04*math.cos(a),.02]);tube('wire',[p0,(p0+p1)/2+np.array([math.sin(a)*.02,-.015*math.cos(a),0]),p1],.006,br if i%2 else meat,s.coll,16,res=3)
    felt=cloth('felt','#0b0b10',rough=.55,sheen=.12,worn=.5,wr=.15);hu=up*.99+x*.12;hu/=np.linalg.norm(hu);hc_=cc+up*R*.86-f*.035+x*.006;tophat(s,hc_,hu,.090,felt,plain('hb','#6a0810',.35,0,.3,60,coat=.2),.20,tuple(-f));pg=pagemat();pages(s,[(hc_+hu*.070+f*.100+x*.040,f+x*.35,hu,.046,31,8,.10)],pg,pin=True)
    # watches on chains
    wd2=dial('dial_s',500,False)
    for i,(x0,z0,x1,z1,dp) in enumerate(((-.085,zt-.20,.0,zt-.205,.07),(.085,zt-.215,.0,zt-.255,.06),(-.075,zt-.30,.08,zt-.31,.09))):
        L=[]
        for u in np.linspace(0,1,14):
            X,Z=x0+(x1-x0)*u,z0+(z1-z0)*u-dp*4*u*(1-u);h,n=S.front(X,Z);L.append((h if h is not None else np.array([X,-.15,Z]))+np.array([0,-.008,0]))
        chain(s,L,gd,.0042);k=L[7];q=k+np.array([0,-.006,-.036]);W4,*_=clock(s,q,(RNG.normal()*.15,-1,.10),(RNG.normal()*.2,0,1),.023,(br,bk),tex=wd2);hand(s,W4,0,.6,.05,hb,.04);hand(s,W4,.3,.4,.06,hb,.03);tube('ring',[k+np.array([math.sin(a)*.0055,-.002,-.006+math.cos(a)*.0065]) for a in np.linspace(0,6.283,14,endpoint=False)],.0013,gd,s.coll,0,True)
    claws(s,.050,.0052,'#15100e',bendy=.5);s.ec=[(W3(.3,.17,0),.01),(W3(-.3,.17,0),.01)];s.H=s.ec[0][0][2]+.36;s.fz=s.ec[0][0][2]+.035;s.fd=1.4;return s

import chars;chars.lapels=lapels
