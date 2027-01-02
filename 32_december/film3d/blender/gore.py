# horror tools: painted wounds, cut-open mouths with real teeth, hollow eyes, claws
from chars import *
from PIL import Image,ImageDraw,ImageFilter,ImageFont,ImageChops
TEXD=ROOT+'/b3/tex/'
F_B=ROOT+'/ep3/fonts/BalooCap.ttf'
BL=(78,4,8);BK=(6,3,4);DK=(28,10,16)
class Paint:
    """front view picture: colour+alpha, red=cut, green=wet, blue=height"""
    def __init__(s,box=(-1.3,1.3,4.6,8.8),k=620,seed=1):
        s.b=box;s.k=k;s.w,s.h=int((box[1]-box[0])*k),int((box[3]-box[2])*k);s.c=Image.new('RGBA',(s.w,s.h),(40,10,10,0));s.m=[Image.new('L',(s.w,s.h),0) for _ in range(3)];s.r=np.random.default_rng(seed)
    def q(s,x,y):return ((x-s.b[0])*s.k,(s.b[3]-y)*s.k)
    def lay(s,draw,color,a=1.,blur=0,cut=0,wet=0,hi=0,rough=0):
        M=Image.new('L',(s.w,s.h),0);draw(ImageDraw.Draw(M))
        if rough:  # uneven edge
            n=Image.fromarray((s.r.random((s.h//14,s.w//14))*255).astype(np.uint8)).resize((s.w,s.h),3);M=M.filter(ImageFilter.GaussianBlur(rough));M=Image.fromarray(np.clip((np.asarray(M,float)+(np.asarray(n,float)-128)*.9-110)*6,0,255).astype(np.uint8))
        if blur:M=M.filter(ImageFilter.GaussianBlur(blur*s.k))
        if color is not None:
            A=np.asarray(M,float)/255*a;C=np.asarray(s.c,float)/255;ao=A+C[...,3]*(1-A);rgb=(np.array(color)/255*A[...,None]+C[...,:3]*(C[...,3]*(1-A))[...,None])/np.maximum(ao,1e-4)[...,None];s.c=Image.fromarray((np.concatenate([np.clip(rgb,0,1),ao[...,None]],2)*255).astype(np.uint8),'RGBA')
        for i,v in enumerate((cut,wet,hi)):
            if v:s.m[i]=ImageChops.lighter(s.m[i],M.point(lambda z:int(z*v)))
        return s
    def poly(s,P,color,**k):return s.lay(lambda d:d.polygon([s.q(*p) for p in P],fill=255),color,**k)
    def el(s,x,y,rx,ry,color,**k):return s.lay(lambda d:d.ellipse([*s.q(x-rx,y+ry),*s.q(x+rx,y-ry)],fill=255),color,**k)
    def line(s,P,w,color,**k):
        def f(d):
            for i in range(len(P)-1):
                t=i/max(1,len(P)-2);ww=(w if np.isscalar(w) else w[0]+(w[1]-w[0])*t)*s.k;a,b=s.q(*P[i]),s.q(*P[i+1]);d.line([a,b],fill=255,width=max(1,int(ww)));d.ellipse([b[0]-ww/2,b[1]-ww/2,b[0]+ww/2,b[1]+ww/2],fill=255)
        return s.lay(f,color,**k)
    def many(s,L,color,**k):  # list of (points,w0,w1)
        def f(d):
            for P,w0,w1 in L:
                for i in range(len(P)-1):
                    t=i/max(1,len(P)-2);ww=(w0+(w1-w0)*t)*s.k;a,b=s.q(*P[i]),s.q(*P[i+1]);d.line([a,b],fill=255,width=max(1,int(ww)));d.ellipse([b[0]-ww/2,b[1]-ww/2,b[0]+ww/2,b[1]+ww/2],fill=255)
        return s.lay(f,color,**k)
    def drips(s,P,l=(.2,.7),w=(.012,.03),color=BL,a=.96,wet=1,stop=None,**k):
        L=[]
        for x,y in P:
            n=14;ln=s.r.uniform(*l);ww=s.r.uniform(*w);q=[(x,y)];
            for i in range(n):x+=s.r.normal()*.006;y-=ln/n;q.append((x,y))
            L.append((q,ww,ww*.55));L.append(([q[-1],(q[-1][0],q[-1][1]-ww*.5)],ww*1.1,ww*1.1))
        return s.many(L,color,a=a,wet=wet,hi=.35,blur=.002,**k)
    def veins(s,P,l=.5,w=.014,color=(52,40,86),a=.75,ang=None,n=3,hi=.5,**k):
        L=[]
        def go(x,y,t,ln,ww,d):
            q=[(x,y)];
            for i in range(int(ln/.03)):t+=s.r.normal()*.32;x+=math.cos(t)*.03;y+=math.sin(t)*.03;q.append((x,y));
            L.append((q,ww,ww*.35))
            if d>0:
                for _ in range(2):i=s.r.integers(len(q)//3,len(q));go(*q[i],t+s.r.choice([-1,1])*s.r.uniform(.5,1.1),ln*.6,ww*.6,d-1)
        for x,y in P:go(x,y,s.r.uniform(0,6.28) if ang is None else ang+s.r.normal()*.5,l,w,n-1)
        return s.many(L,color,a=a,hi=hi,blur=.003,**k)
    def spots(s,x0,x1,y0,y1,n,r,color,**k):
        def f(d):
            for _ in range(n):
                x,y=s.q(s.r.uniform(x0,x1),s.r.uniform(y0,y1));q=s.k*r*s.r.random()**3+1;d.ellipse([x-q,y-q,x+q,y+q],fill=255)
        return s.lay(f,color,**k)
    def text(s,x,y,t,size,color,ang=0,**k):
        f=ImageFont.truetype(F_B,int(size*s.k));return s.lay(lambda d:d.text(s.q(x,y),t,font=f,fill=255,anchor='mm'),color,**k)
    def save(s,name):
        s.c.save(TEXD+name+'_c.png');Image.merge('RGB',s.m).save(TEXD+name+'_m.png');return TEXD+name
def smoothstep(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def jawdrop(D,w=1.,x0=6.70,zz=(.45,1.05),wide=0):
    """pull the lower jaw down. D in head units"""
    def f(s,P):
        U=s.inv(P);k=smoothstep(x0-U[:,1],0,.22)*smoothstep(U[:,2],*zz)*(SKIN_V|True)*smoothstep(U[:,1],5.75,6.1);V=U.copy();V[:,1]-=D*k;V[:,0]*=1+(w-1)*k;V[:,2]-=D*.16*k
        k2=smoothstep(U[:,1],6.1,6.6)*smoothstep(7.25-U[:,1],0,.5)*smoothstep(U[:,2],.5,1.0);V[:,0]*=1-wide*k2*min(D,1)
        P=P.copy();h=(HEADW+NECKW>.4);P[h]=(np.concatenate([V,np.ones((len(V),1))],1)@s.HA)[h];return P
    return f
class Front:
    """smooth front of the face without lips; rays from the front"""
    def __init__(s,S,box=(.62,6.25,7.02),it=60):
        k=SKIN_V&(HEADW+NECKW>.3);f=BQ[k[BQ].all(1)];U=S.U.copy();inn=(np.abs(U[:,0])<.36)&(U[:,1]>box[1])&(U[:,1]<box[2])&(U[:,2]<1.15);ok=~inn;f=f[ok[f].all(1)]
        keep=1-np.clip(1.25-np.hypot(U[:,0]/box[0],(U[:,1]-(box[1]+box[2])/2)/((box[2]-box[1])/2)),0,.25)*4;s.V=relax(U,f,it,keep);s.F=f;s.b=BVHTree.FromPolygons(s.V.tolist(),f.tolist());s.S=S
    def at(s,x,y,d=0):
        q=s.b.ray_cast(Vector((x,y,6)),Vector((0,0,-1)))
        if q[0] is None:q=s.b.find_nearest(Vector((x,y,1.2)))
        n=np.array(q[1]);n=n if n[2]>0 else -n;return np.array(q[0])-n*d,n
def eyeU(s):  # real eye centres in standard-head units: x, y
    q,w=fit(pack('eyes'),s.P);return [s.inv((q[q[:,0]*sg>0].max(0)+q[q[:,0]*sg>0].min(0))[None]/2)[0] for sg in (-1,1)]
def eyefront(fr,sg,out=.03):
    L=[fr.at(sg*.307+dx,7.29+dy)[0] for dx,dy in ((-.19,0),(.19,0),(0,.17),(0,-.17))];return np.array([sg*.307,7.29,np.mean([p[2] for p in L])+out])
def toothmat(c='#d8c8a0',root='#7a5a30',bl=.0):
    s=N('tooth');t=s.n('Attribute',attribute_name='tt').outputs['Fac'];p=s.n('TexCoord').outputs['Object'];k=s.mix(s.ramp(t,(.35,0.),(1.,1.)),col(c),col(root));k=s.mix(s.ramp(s.noise(60,5,.6,p),(.45,0.),(.75,.55)),k,col(root))
    if bl:k=s.mix(s.ramp(s.math('ADD',s.noise(40,4,.6,p),s.math('MULTIPLY',t,.35)),(.85-bl*.5,0.),(.95-bl*.5,.9)),k,col('#4a0408'))
    b=s.bsdf(Base_Color=k,Roughness=.25,Normal=s.bump(s.noise(300,4,.6,p),.12,.001));b.inputs['Coat Weight'].default_value=.7;b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Scale'].default_value=.002;return s.done(b)
def toothshape(w,h,d,sharp=0,n=12,m=9):
    """tip at z=0, root at z=h"""
    V=[];T=[]
    for j in range(m):
        t=j/(m-1);e=(1-(1-min(1,t*3.2))**2.6)**.5 if not sharp else t**(.75)
        sx=(.84+.16*min(1,t*2))*(1-.28*max(0,t-.55)/.45) if not sharp else 1;sy=(.35+.65*min(1,t*1.5)) if not sharp else 1
        e=max(e,.28 if not sharp else .04)
        for i in range(n):a=i/n*6.2832;c,q=math.cos(a),math.sin(a);V.append((math.copysign(abs(c)**.62,c)*w/2*sx*e,math.copysign(abs(q)**.75,q)*d/2*sy*(e**.5),t*h));T.append(t)
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)];F.append(tuple(range(n))[::-1]);return np.array(V),F,T
def put(items,name,mat,coll):
    """items: (V,F,T,matrix 3x3 cols x,y,z, origin) in world"""
    A=[];B=[];C=[];n=0
    for V,F,T,R,o in items:A.append(V@R.T+o);B+=[[i+n for i in f] for f in F];C+=T;n+=len(V)
    ob=mesh(name,np.concatenate(A),B,mat=mat,coll=coll);a=ob.data.attributes.new('tt','FLOAT','POINT');a.data.foreach_set('value',np.array(C,np.float32));return ob
def maw(s,w,top,bot,teeth=(14,12),tl=(.16,.15),tw=.9,depth=.42,mat=None,sharp=0,lip='#5a1a1c',gum='#6a1418',lipr=.022,inset=.05,jag=.15,front=None,tongue=True,skip=(),cav='#1a0205',lean=.0):
    """huge mouth between two curves, given in standard head units"""
    fr=front or Front(s);mat=mat or toothmat();u=s.hq([[0,0,0],[1,0,0]]);k=np.linalg.norm(u[1]-u[0]);X=np.linspace(-w,w,61)
    def curve(f,ins=0,dy=0):
        return np.array([fr.at(x,f(x)+dy,ins)[0] for x in X])
    lm=N('lip');tc=lm.n('TexCoord').outputs['Object'];b=lm.bsdf(Base_Color=lm.mix(lm.ramp(lm.noise(70,6,.6,tc),(.35,0.),(.7,1.)),col(lip),col('#2a0608')),Roughness=.3,Normal=lm.bump(lm.noise(160,6,.7,tc),.7,.002));b.inputs['Coat Weight'].default_value=.6;lm=lm.done(b)
    gm=plain('gum',gum,.2,0,.5,90,coat=1)
    tp,bt=curve(top,.012),curve(bot,.012);loop=np.concatenate([tp,bt[::-1][1:-1]]);tube('lip',s.hq(loop),lipr*k,lm,s.coll,n=0,cyc=True,res=4)
    # throat
    ny=17;V=[];F=[]
    for j in range(ny):
        t=j/(ny-1)
        for i,x in enumerate(X):
            y=top(x)*(1-t)+bot(x)*t;p,n=fr.at(x,y);e=min(1,(math.sin(math.pi*t)*max(0,1-(x/w)**2))**.35);c=np.array([p[0]*.35,p[1],.25]);d=c-p;V.append(p+d/np.linalg.norm(d)*(.02+depth*e))
    m=len(X);F=[(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i) for j in range(ny-1) for i in range(m-1)];mesh('throat',s.hq(V),F,mat=plain('throat',cav,.35,0,.6,60,coat=.5),coll=s.coll)
    H=s.hq([[0,0,0],[1,0,0],[0,1,0],[0,0,1]]);AX=(H[1:]-H[0]);AX=AX/np.linalg.norm(AX,axis=1,keepdims=True)  # head axes in world
    for up,f,nt,l in ((1,top,teeth[0],tl[0]),(-1,bot,teeth[1],tl[1])):
        if not nt:continue
        P=curve(f,inset,-up*.0);g=curve(f,inset+.02,up*.03);tube('gum',s.hq(g[3:-3]),.055*k,gm,s.coll,n=0,res=5)
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);tot=L[-1];I=[]
        for i in range(nt):
            if (up,i) in skip:continue
            a=(i+.5)/nt*tot*.94+tot*.03;x=np.interp(a,L,X);p,n=fr.at(x,f(x),inset);x2=np.interp(a+.02,L,X);p2,_=fr.at(x2,f(x2),inset);tx=p2-p;tx/=np.linalg.norm(tx);c=1-abs(x/w);size=.62+.38*min(1,c*1.8);ht=l*size*(1+RNG.normal()*jag);wd=tot*.94/nt*tw*(1+RNG.normal()*.05)
            y=n-tx*(n@tx);y/=np.linalg.norm(y);z=np.cross(tx,y);z=z if z[1]*up>0 else -z;rt=RNG.normal()*jag*.6;z2=z*math.cos(rt)+tx*math.sin(rt);z2=z2+y*lean*up;z2/=np.linalg.norm(z2);tx2=np.cross(y,z2);R=np.stack([tx2,y,z2],1);R=AX.T@R
            V,Fc,T=toothshape(wd*k,(ht+.06)*k,min(wd,.14)*.8*k,sharp);I.append((V,Fc,T,R,s.hq(p-z2*ht)[0]))
        put(I,'teeth',mat,s.coll)
    if tongue:
        y=bot(0);p,_=fr.at(0,y);c=s.hq([0,y+.07,p[2]-.34])[0];o=ball('tongue',c,k,plain('tong','#5a1216',.2,0,.7,120,coat=1),(w*.42,.30,.07),32,s.coll)
    return fr
def capsule(P,top,bot,w,n=40):  # outline for the paint cut
    X=np.linspace(-w,w,n);return [(x,top(x)) for x in X]+[(x,bot(x)) for x in X[::-1]]
def sockets(s,r=.2,deep=.2,mat=None,glow=None,es=6,gr=.03,dz=0,fr=None,k=1.15):
    """hollow eyes: black pits, with a small light if wanted. returns centres"""
    fr=fr or Front(s);m=mat or plain('pit','#0a0203',.5,0,.8,70,coat=.25);p0=s.hq([[0,0,0],[1,0,0]]);q=np.linalg.norm(p0[1]-p0[0]);out=[]
    for eu in eyeU(s):
        x,y=eu[:2];V=[];F=[];nr=9;na=28
        for j in range(nr):
            t=j/(nr-1);rr=r*k*(1-t*.98)
            for i in range(na):
                a=i/na*6.2832;p,n=fr.at(x+math.cos(a)*rr,y+math.sin(a)*rr*.86);V.append(p+np.array([0,0,-.015-deep*(1-(1-t)**2.2)]))
        F=[(j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i) for j in range(nr-1) for i in range(na)];mesh('pit',s.hq(V),F,mat=m,coll=s.coll)
        c=np.array([x,y,np.mean([fr.at(x+a*r,y+b*r)[0][2] for a,b in ((1,0),(-1,0),(0,1),(0,-1))])-deep*.45+dz]);out.append(c)
        if glow:ball('glow',s.hq(c)[0],gr*q,plain('gl',glow,.3,0,0,emit=glow,es=es),coll=s.coll,seg=20)
    s.ec=[(s.hq([.307*sg,7.29,1.3])[0],.012) for sg in (1,-1)];return out
def claws(s,L=.03,r=.0042,c='#1a1210',mat=None,hands='LR',bendy=.35):
    m=mat or plain('claw',c,.25,0,.3,90,coat=.6)
    for sd in hands:
        for f in range(1,6):
            bs=[b for b in BASE['bones'] if b['name'].startswith(f'finger{f}-') and b['name'].endswith('.'+sd)];b=sorted(bs,key=lambda b:b['name'])[-1];E=s.E[BN.index(b['name'])]
            def w(j):q=(E@np.append(joint(s.R0,j),1))[:3];q[1]-=s.foot;return B3(q)
            a,t=w(b['head']),w(b['tail']);d=(t-a)/np.linalg.norm(t-a);dn=np.array([0,0,-1.]);tube('claw',[t-d*.008,t+d*L*.45,t+d*L*.8+dn*L*bendy*.5,t+d*L*.95+dn*L*bendy],[r,r*.85,r*.5,r*.05],m,s.coll,16,res=5)
def handf(s,sd='R'):
    """grip point and axes of a hand in world"""
    def w(n):
        b=next(x for x in BASE['bones'] if x['name']==n);E=s.E[BN.index(n)];q=(E@np.append(joint(s.R0,b['head']),1))[:3];t=(E@np.append(joint(s.R0,b['tail']),1))[:3];q[1]-=s.foot;t[1]-=s.foot;return B3(q),B3(t)
    wr,_=w(f'wrist.{sd}');i0,i1=w(f'finger2-1.{sd}');l0,l1=w(f'finger5-1.{sd}');return wr,(i0+l0)/2,i0,l0,(i1+l1)/2
DEAD=dict(sat=.32,tone='#b8c0bc',blotch=.75,spots=.5,bump=.35,rough=.45,sss=.1)
