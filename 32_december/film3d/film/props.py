# things people hold and close-up objects. front = -Y, up = Z, size in metres
from kit import *
import film
from act import sst,nz
DN=['सोम','मंगल']
def grp(objs,live=True,loc=(0,0,0)):
    e=bpy.data.objects.new('grp',None);C().objects.link(e);e.location=loc
    for o in objs:
        o.parent=e
        if live:o['live']=1
    return e
def col_(f):
    """collect everything a builder makes"""
    b=set(C().objects);f();return [o for o in C().objects if o not in b]
def make(f,live=True,loc=(0,0,0)):return grp(col_(f),live,loc)
def put(e,M):e.matrix_world=Matrix(M.tolist()) if isinstance(M,np.ndarray) else M
def frame(p,front,up=(0,0,1)):
    """matrix: object's -Y looks along front"""
    f=Vector(front).normalized();y=-f;z=Vector(up);x=y.cross(z).normalized();z=x.cross(y).normalized();m=Matrix((x,y,z)).transposed().to_4x4();m.translation=Vector(p);return m
def held(sh,e,n,sd='R',mode='y',off=(0,0,0),sc=1.):
    """keep an object in a hand. mode y: along the fist (mic), eyes: front to the holder's face, fwd: front where the holder looks, cam: front to the lens"""
    from film import actor
    def f(t,d):
        c=actor(n);g=c.grip(sd);x,y,z,o=g[:3,0],g[:3,1],g[:3,2],g[:3,3];p=-z if sd=='R' else z;q=o+p*(.022+off[0])+x*(.030+off[1])+y*off[2]
        if mode=='y':M=Matrix((Vector(np.cross(y,p)),Vector(-p),Vector(y))).transposed().to_4x4();M.translation=Vector(q)
        elif mode=='eyes':M=frame(q,c.eyes()-q)
        elif mode=='cam':M=frame(q,np.array(sh['cam'][0])-q)
        else:r=math.radians(c.rot);M=frame(q,(math.sin(r),-math.cos(r),off[3] if len(off)>3 else 0))
        e.matrix_world=M@Matrix.Scale(sc,4)
    sh.setdefault('props',[]).append(dict(fn=f))
    return e
def moving(sh,e,f,w=1.):
    """f(t,d) gives a 4x4 matrix"""
    sh.setdefault('props',[]).append(dict(fn=lambda t,d:setattr(e,'matrix_world',f(t,d))))
    o=sh.get('pv');g=lambda t,d:tuple(v*w for r in f(t,d) for v in r)
    sh['pv']=(lambda t,d:o(t,d)+g(t,d)) if o else g
# ---- phone
SCR={}
def scr(k,big,small='',c=(255,255,255),bg=((10,14,40),(40,16,60)),time='12:00',note=None):
    def d(im,dr):
        W,H=im.size;a=np.linspace(0,1,H)[:,None,None];g=np.array(bg[0])*(1-a)+np.array(bg[1])*a;im.paste(Image.fromarray(np.concatenate([np.broadcast_to(g,(H,W,3)),np.full((H,W,1),255)],2).astype(np.uint8),'RGBA'))
        dr=ImageDraw.Draw(im);B=lambda s:fnt('BalooCap.ttf',s);dr.text((W/2,150),time,font=B(120),fill=c,anchor='mm')
        for i,l in enumerate(big.split('|')):dr.text((W/2,330+i*150),l,font=B(150 if len(l)<7 else 118),fill=c,anchor='mm')
        dr.text((W/2,660),small,font=B(44),fill=tuple(int(x*.8) for x in c),anchor='mm')
        if note:dr.rounded_rectangle((40,740,W-40,900),30,fill=(255,255,255,34));dr.text((W/2,820),note,font=B(42),fill=c,anchor='mm')
        dr.text((40,34),'RJ VEER FM',font=B(26),fill=(200,200,210),anchor='lm');dr.rectangle((W-90,24,W-40,46),outline=(210,210,220),width=3);dr.rectangle((W-86,28,W-60,42),fill=c)
    return sheet('scr_'+k,500,1000,d)
def screens():
    return dict(s31=scr('s31','31|दिसंबर','गुरुवार',time='11:59'),s1=scr('s1','1|जनवरी','नया साल मुबारक',(255,226,150),((70,24,10),(150,60,20)),note='Happy New Year!'),s32=scr('s32','32|दिसंबर','ये तारीख़ होती नहीं',(255,70,50),((16,0,2),(70,4,6)),note='भागना मत'),off=scr('off','','',(40,40,46),((4,4,6),(8,8,12)),time=''))
def phone(k='s31',e=3.,w=.074,h=.152):
    def f():
        box((0,.0045,0),(w,.009,h),paint('#08080a',.15,.6,0),.004,seg=3);s=screens()[k] if k in('s31','s1','s32','off') else k;card((0,-.0007,0),w*.93,h*.95,(0,-1,0),pic(s,.1,e,coat=.6));cyl((w*.28,.0098,h*.40),.0055,.002,paint('#101014',.1,1,0),'y',20);cyl((w*.06,.0098,h*.40),.0035,.002,glow('#ffffff',0.2),'y',16)
    return f
def mic():
    turn([(0,-.10),(.011,-.10),(.0125,-.09),(.013,.03),(.016,.045),(.019,.05)],paint('#0c0c0e',.3,.4,.05),(0,0,0),n=32);cyl((0,0,.052),.0215,.010,metal('#c8a040',0,.25),'z',32);m=metal('#8a8e94',0,.35,brush=0);ball('grille',(0,0,.078),.0245,m,(1,1,1.08),32,C())
    for i in range(10):a=i/10*3.1416;rod([(math.cos(a)*.0252*math.cos(t),math.sin(a)*.0252*math.cos(t),.078+.027*math.sin(t)) for t in np.linspace(-.9,4.04,16)],.0007,m)
def vlog():
    """Kartik's camera"""
    b=paint('#0c0c0f',.45,.2,.15);box((0,.02,0),(.115,.055,.075),b,.008,seg=3);box((0,.02,.046),(.045,.04,.024),b,.006);cyl((.0,-.030,-.002),.031,.055,b,'y',40,bev=.002);cyl((0,-.064,-.002),.033,.014,metal('#33353a',0,.3),'y',40);cyl((0,-.072,-.002),.026,.003,paint('#0a1020',.03,1,0,.4),'y',40);box((-.045,.02,.040),(.022,.022,.006),metal('#a0a4a8',0,.3),.002);cyl((.045,.012,.042),.009,.009,metal('#33353a',0,.3),'z',20);ball('rec',(.043,-.009,.026),.0035,glow('#ff1a10',14),(1,.6,1),12,C());text('VLOG',.012,paint('#d8d8d8',.5,0,0),(-.030,-.0085,.026),(0,-1,0));card((0,.049,0),.085,.055,(0,1,0),paint('#05060a',.08,1,0))
    st=paint('#1a1a1e',.8,0,.2);rod([(-.058,.02,.025),(-.11,.05,-.03),(-.10,.09,-.065),(.0,.13,-.070),(.10,.09,-.066),(.11,.05,-.03),(.058,.02,.025)],.0035,st,60)
def torch():
    m=metal('#2a2c30',.1,.35);turn([(0,.16),(.013,.16),(.014,.15),(.014,.02),(.021,.0),(.022,-.02),(.020,-.022)],m,(0,0,0),(-1.5708,0,0),36);o=cyl((0,-.018,0),.0185,.004,glow('#f4fbff',30),'y',32);return o
# ---- calendar pages
def pagepic(name='सुनीता|राव',day='14',mon='मार्च',k='p',torn=0):
    def d(im,dr):
        W,H=im.size;dr.rectangle((0,0,W,H),fill=(228,217,190,255));dr.rectangle((0,0,W,150),fill=(138,18,16,255));dr.text((W/2,78),mon,font=fnt('BalooCap.ttf',92),fill=(244,232,206,255),anchor='mm');dr.text((W/2,300),day,font=fnt('BalooCap.ttf',230),fill=(40,24,20,255),anchor='mm')
        for i in range(3):dr.line((60,440+i*0+i*130,W-60,440+i*130),fill=(150,120,90,255),width=3)
        for i,l in enumerate(name.split('|') if name else []):dr.text((W/2,505+i*130),l,font=fnt('BalooCap.ttf',112),fill=(24,14,22,255),anchor='mm')
        for x in range(40,W,70):dr.ellipse((x-9,14,x+9,32),fill=(30,20,16,255))
        im.paste(old(im,len(name)+3,.55),(0,0))
    return sheet('page_'+k,620,800,d)
def page(f,w=.14,curl=.012,e=0.):
    """a slightly curled paper"""
    def g():
        n=14;V=[];F=[];U=[];I=[]
        for j in range(n+1):
            for i in range(n+1):u,v=i/n,j/n;V.append(((u-.5)*w,-curl*math.sin(u*3+v*2)-curl*.8*(v-.5)**2*4,(v-.5)*w*1.29));U.append((u,v))
        for j in range(n):
            for i in range(n):a=j*(n+1)+i;F.append((a,a+1,a+n+2,a+n+1));I.append([a,a+1,a+n+2,a+n+1])
        mesh('page',V,F,U,I,pic(f,.85,e),C(),0)
    return g
def tooth():
    iv=paint('#e8dcc0',.2,.6,.15);o=turn([(0,.0062),(.0022,.0060),(.0040,.0045),(.0044,.0015),(.0038,-.0015),(.0036,-.0030)],iv,(0,0,0),n=28,sub=1);rd=paint('#7a0a0c',.1,1,.3)
    for a in (0,2.1,4.2):turn([(.0019,0),(.0015,-.004),(.0007,-.0075),(0,-.0082)],rd if a else iv,(math.cos(a)*.0017,math.sin(a)*.0017,-.0024),(math.sin(a)*-.12,math.cos(a)*.12,0),14)
def saw():
    st=metal('#a8acb0',.45,.25,brush=1);w=wood('#4a2a16','#120602',axis='x');V=[(0,0,-.035),(.36,0,-.022),(.36,0,.03),(0,0,.045)];P=[(0,.0,.045),(.36,.0,.030)]+[(.36-.36*i/60,0,-.022-.013*(i/60)-(.009 if i%2 else 0)) for i in range(61)]
    b=bmesh.new();vs=[b.verts.new(p) for p in P];f=b.faces.new(vs);r=bmesh.ops.extrude_face_region(b,geom=[f]);bmesh.ops.translate(b,vec=(0,.002,0),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(b,faces=b.faces);m=bpy.data.meshes.new('blade');b.to_mesh(m);b.free();o=bpy.data.objects.new('blade',m);C().objects.link(o);m.materials.append(st)
    box((.18,.001,.042),(.37,.008,.012),metal('#6a6e72',.5,.35),.002);box((-.05,.001,.0),(.11,.024,.05),w,.01);box((-.05,.001,.042),(.10,.022,.022),w,.008);box((-.05,.001,-.045),(.10,.022,.022),w,.008);box((-.105,.001,0),(.02,.024,.10),w,.008)
    for x in (.05,.17,.29):ball('bl',(x,-.001,-.02),.012,paint('#5a0608',.15,.8,.4),(1.2,.15,1),14,C())
def clip_(time=True):
    def d(im,dr):
        W,H=im.size;dr.rectangle((0,0,W,H),fill=(224,222,210,255));B=lambda s:fnt('BalooCap.ttf',s);dr.text((W/2,70),'मृत्यु प्रमाण पत्र',font=B(64),fill=(40,30,30,255),anchor='mm');dr.line((50,120,W-50,120),fill=(80,60,60,255),width=4)
        for i,(a,b) in enumerate((('नाम','कम्पाउंडर'),('साल','1999'),('मौत का समय',''))):dr.text((50,200+i*110),a+' :',font=B(46),fill=(60,50,50,255),anchor='lm');dr.text((330,200+i*110),b,font=B(50),fill=(30,30,90,255),anchor='lm')
        if time:dr.text((W/2,590),'12:44',font=B(210),fill=(140,16,26,255),anchor='mm')
        im.paste(old(im,9,.4),(0,0))
    def f():
        box((0,.006,0),(.24,.008,.33),wood('#4a2a16','#120602'),.004);card((0,.0015,-.008),.22,.29,(0,-1,0),pic(sheet('clip'+str(int(time)),640,840,d),.8));box((0,.0,.148),(.09,.012,.03),metal('#a8acb0',.1,.3),.003)
    return f
# ---- the clock with 13 numbers
def facepic(n13=True,c=(222,206,166),ink=(26,16,14),k='face13',crack=0,red13=True):
    def d(im,dr):
        W=im.size[0];R=W/2;dr.ellipse((4,4,W-4,W-4),fill=(*c,255));dr.ellipse((60,60,W-60,W-60),outline=(*ink,255),width=7);dr.ellipse((118,118,W-118,W-118),outline=(*ink,255),width=3);N=13 if n13 else 12
        for i in range(N*5):a=i/(N*5)*6.28318;r0=R-62;r1=R-(116 if i%5==0 else 92);dr.line((R+math.sin(a)*r0,R-math.cos(a)*r0,R+math.sin(a)*r1,R-math.cos(a)*r1),fill=(*ink,255),width=12 if i%5==0 else 4)
        for i in range(1,N+1):a=i/N*6.28318;dr.text((R+math.sin(a)*(R-205),R-math.cos(a)*(R-205)),str(i),font=fnt('BalooCap.ttf',150 if i!=13 else 190),fill=((150,14,10) if i==13 and red13 else ink)+(255,),anchor='mm')
        dr.text((R,R+250),'होटल मिलेनियम',font=fnt('BalooCap.ttf',64),fill=(*ink,255),anchor='mm');im2=old(im,5,.7);a=np.asarray(im2).copy();a[...,3]=np.asarray(im)[...,3];im.paste(Image.fromarray(a,'RGBA'),(0,0))
        if crack:
            r=np.random.default_rng(3);dr=ImageDraw.Draw(im)
            for q in range(11):
                a=q/11*6.28+r.normal()*.2;p=np.array([R*1.15,R*.8])
                for z in range(9):a+=r.normal()*.25;n=p+np.array([math.cos(a),math.sin(a)])*r.uniform(40,120);dr.line((*p,*n),fill=(20,14,12,255),width=5);p=n
    return sheet(k,1400,1400,d)
def hand(L,w,kind='m',mt=None):
    """clock hand pointing up (+Z) from the origin, lies on y=0"""
    m=mt or paint('#0c0808',.35,.3,.1);P=[(-w*.5,-L*.16),(w*.5,-L*.16),(w*.35,0),(w*.55,L*.45),(w*1.3,L*.62) if kind=='h' else (w*.6,L*.6),(0,L),(-w*1.3,L*.62) if kind=='h' else (-w*.6,L*.6),(-w*.55,L*.45),(-w*.35,0)]
    b=bmesh.new();f=b.faces.new([b.verts.new((x,0,z)) for x,z in P]);r=bmesh.ops.extrude_face_region(b,geom=[f]);bmesh.ops.translate(b,vec=(0,w*.25,0),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(b,faces=b.faces);me_=bpy.data.meshes.new('hand');b.to_mesh(me_);b.free();o=bpy.data.objects.new('hand',me_);C().objects.link(o);me_.materials.append(m);cyl((0,w*.1,0),w*.9,w*.5,m,'y',28);return o
def clock(R=.5,e=0.,n13=True,crack=0,rim='#a07830',c=(222,206,166),k=None,tint='#ffffff'):
    def f():
        card((0,0,0),2*R,2*R,(0,-1,0),pic(facepic(n13,c,k=k or ('face13' if n13 else 'face12')+('c' if crack else ''),crack=crack),.5,e,True,tint));br=metal(rim,.45,.3,'#1e140a',bump=.2);turn([(R*.985,0),(R*1.0,R*.05),(R*1.05,R*.085),(R*1.11,R*.06),(R*1.15,-.02*R),(R*1.13,-.12*R)],br,(0,0,0),(1.5708,0,0),96)
        for i in range(12):a=i/12*6.283;ball('riv',(math.sin(a)*R*1.07,-R*.082,math.cos(a)*R*1.07),R*.018,br,(1,1,1),12,C())
    return f
def hands(sh,R,at,h,m,rot=0,y=-.03):
    """two moving hands on a clock at place `at`; h,m: turns 0..1 as functions of (t,d)"""
    from act import sst
    H=make(lambda:hand(R*.56,R*.05,'h'));M=make(lambda:hand(R*.80,R*.034,'m'));b=Matrix.Translation(Vector(at))@Matrix.Rotation(math.radians(rot),4,'Z')
    moving(sh,H,lambda t,d:b@Matrix.Translation((0,y*R*2,0))@Matrix.Rotation(film.num(h,t,d)*6.28318,4,'Y'),R*.5);moving(sh,M,lambda t,d:b@Matrix.Translation((0,y*R*2-.02*R,0))@Matrix.Rotation(film.num(m,t,d)*6.28318,4,'Y'),R*.8);return H,M

def fading(sh,name,day='14',mon='मार्च',at=(0,0,1),front=(0,-1,0),w=.30,t0=.7,t1=3.,up=(0,0,1),swing=.03):
    """a calendar page whose name rubs itself out"""
    a,b=pagepic(name,day,mon,'n'+str(len(name))),pagepic('',day,mon,'blank');m=G('fading');ta=m.n('TexImage',image=bpy.data.images.load(a,check_existing=True));tb=m.n('TexImage',image=bpy.data.images.load(b,check_existing=True));v=m.n('Value');uv=m.n('TexCoord').outputs['UV'];n=m.noise(9,3,.7,uv);sx=m.n('SeparateXYZ',{0:uv}).outputs[0];g=m.math('ADD',m.math('MULTIPLY',n,.35),m.math('MULTIPLY',m.math('SUBTRACT',1,sx),.65));k=m.ramp(m.math('ADD',m.math('SUBTRACT',v.outputs[0],g),.5),(.47,0),(.53,1));mt=m.done(m.bsdf(Base_Color=m.mix(k,ta.outputs[0],tb.outputs[0]),Roughness=.85))
    def g_():page(a,w)();C().objects[-1].data.materials.clear();C().objects[-1].data.materials.append(mt)
    e=make(g_);M0=frame(at,front,up);val=v.outputs[0]
    def f(t,d):val.default_value=-.1+1.15*max(0,min(1,(t-t0)/(t1-t0)));return M0@Matrix.Rotation(swing*math.sin(t*1.5),4,'Y')
    moving(sh,e,f,.5);o=sh['pv'];sh['pv']=lambda t,d:o(t,d)+(max(0,min(1,(t-t0)/(t1-t0)))*.35,);return e
def ripping(sh,name,day,mon,at,front,w,tr):
    """the page is torn in two at the time tr"""
    f=pagepic(name,day,mon,'n'+str(len(name)));r=np.random.default_rng(4);ed=np.cumsum(r.normal(size=25)*.018)*.5+np.array([.02*(-1)**i for i in range(25)]);H=w*1.29;M0=frame(at,front);mt=pic(f,.85)
    for s in (-1,1):
        def g():
            V=[];F=[];U=[];I=[];nu=8
            for j in range(25):
                v=j/24;x0=ed[j]
                for i in range(nu+1):u=i/nu;x=x0+(s*.5-x0)*u;V.append((x*w,-.01*math.sin(x*6)*s*u,(v-.5)*H));U.append((x+.5,v))
            for j in range(24):
                for i in range(nu):a=j*(nu+1)+i;q=(a,a+1,a+nu+2,a+nu+1);F.append(q if s>0 else q[::-1]);I.append(list(F[-1]))
            mesh('half',V,F,U,I,mt,C(),0);rod([((ed[j])*w,-.0015,(j/24-.5)*H) for j in range(25)],.0011,paint('#fff8e8',.9,0,0),0,False,1)
        e=make(g)
        def h(t,d,s=s):u=sst(tr,tr+.8,t);return M0@Matrix.Translation((s*u*w*.35,-.02*u*s,-u*u*w*.18))@Matrix.Rotation(s*u*.30,4,'Y')@Matrix.Rotation(.02*math.sin(t*2)*(1-u),4,'Y')
        moving(sh,e,h,1.)
