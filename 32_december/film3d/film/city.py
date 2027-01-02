# night city, fireworks and the hotel tower, shared by several places
from kit import *
def winpic(k,seed,lit=.45,c=((255,214,140),(190,220,255),(255,170,90))):
    def d(im,dr):
        r=np.random.default_rng(seed);W,H=im.size;dr.rectangle((0,0,W,H),fill=(9,11,18,255))
        for y in range(0,H,40):
            for x in range(0,W,32):
                if r.random()<lit:q=c[r.integers(3)];b=r.uniform(.25,1);dr.rectangle((x+7,y+9,x+24,y+30),fill=tuple(int(v*b) for v in q)+(255,))
                else:dr.rectangle((x+7,y+9,x+24,y+30),fill=(16,20,30,255))
    return sheet('win_'+k,512,1024,d)
def tower_(x,y,w,dp,h,f,e=2.2,z0=-60):
    """city block: windows glow on all four sides"""
    m=pic(f,.5,e);rf=paint('#0c0e14',.8,0,0)
    for (cx,cy,ww,n) in ((x,y-dp/2,w,(0,-1,0)),(x,y+dp/2,w,(0,1,0)),(x-w/2,y,dp,(-1,0,0)),(x+w/2,y,dp,(1,0,0))):
        o=card((cx,cy,z0+h/2),ww,h,n,m);me=o.data;uv=me.uv_layers[0].data;k=(ww/16,h/32)
        for i,(a,b) in enumerate(((0,0),(k[0],0),k,(0,k[1]))):uv[i].uv=(a,b)
    box((x,y,z0+h+.2),(w,dp,.4),rf)
def skyline(n=46,r0=34,r1=120,seed=4,e=2.2,z0=-60,hmin=30,hmax=72,skip=None):
    r=np.random.default_rng(seed);fs=[winpic(str(i),i+3,.25+.12*i) for i in range(4)]
    for i in range(n):
        a=i/n*6.283+r.normal()*.03;R=r.uniform(r0,r1);x,y=math.sin(a)*R,-math.cos(a)*R
        if skip and skip(x,y):continue
        tower_(x,y,r.uniform(7,15),r.uniform(7,15),r.uniform(hmin,hmax)*(.75+.5*R/r1),fs[r.integers(4)],e,z0)
        if r.random()<.35:lampball=ball('red',(x,y,z0+hmax*1.3),.25,glow('#ff2010',20),(1,1,1),8,C())
def burst(c,R,cs,n=90,seed=1,e=9.,frozen=False,tail=.55,rad=None):
    """one firework: every spark a thin glowing line, in the frozen world with glass beads at the ends"""
    r=np.random.default_rng(seed);c=np.array(c,float);L=[[] for _ in cs];B=[[] for _ in cs]
    for i in range(n):
        v=r.normal(size=3);v/=np.linalg.norm(v);s=R*r.uniform(.82,1.04);j=i%len(cs);q=[]
        for u in np.linspace(tail,1,7):p=c+v*s*u;p[2]-=.10*R*u*u;q.append(p)
        L[j].append(np.array(q));B[j].append(q[-1])
    rad=rad or R*.0055
    for j,cc in enumerate(cs):
        m=glow(cc,e);strands('fw',L[j],rad,m,C(),.15)
        for p in B[j][::1 if frozen else 2]:ball('bead',tuple(p),rad*(2.6 if frozen else 1.7),m,(1,1,1),6,C())
    if frozen:ball('core',tuple(c),R*.05,glow('#fff4e0',e*1.6),(1,1,1),12,C())
def fireworks(at,frozen=False,e=9.,seed=1,k=1.):
    P=[('#ffb050','#ff5a30'),('#60b0ff','#d0e8ff'),('#ff4a90','#ffc0e0'),('#60ffb0','#f0ffd0'),('#ffe060','#ffffff'),('#b070ff','#ff90ff')]
    for i,(x,y,z,R) in enumerate(at):burst((x,y,z),R*k,P[(i+seed)%6],int(70+R*2),seed*7+i,e,frozen)
def sky(top='#05060f',low='#1a1430',stars=1,e=1.):
    """big dome"""
    def d(im,dr):
        r=np.random.default_rng(8);W,H=im.size;t=np.linspace(0,1,H)[:,None,None]**1.6;a=np.array([int(top[i:i+2],16) for i in (1,3,5)]);b=np.array([int(low[i:i+2],16) for i in (1,3,5)]);g=np.broadcast_to(a*(1-t)+b*t,(H,W,3)).copy()
        n=np.zeros((H,W))
        for k,q in ((5,.5),(11,.3),(27,.2)):n+=np.asarray(Image.fromarray((r.random((k,k*3))*255).astype(np.uint8)).resize((W,H),3),float)/255*q
        g+=(np.clip(n-.45,0,1)*2.2*t[...,0]*26)[...,None]*np.array([.9,.9,1.2])
        for _ in range(900*stars):x,y=r.integers(W),int(r.random()**1.5*H*.8);g[y,x]=r.uniform(70,230)
        im.paste(Image.fromarray(np.concatenate([g.clip(0,255),np.full((H,W,1),255)],2).astype(np.uint8),'RGBA'))
    f=sheet('sky'+top[1:]+low[1:],2048,1024,d);m=G('sky');t=m.n('TexImage',image=bpy.data.images.load(f,check_existing=True));m=m.done(m.n('Emission',{0:t.outputs[0],1:e}));n=48;V=[];F=[];U=[];I=[]
    for j in range(13):
        b=-.25+j/12*1.82
        for i in range(n+1):a=i/n*6.28319;V.append((math.sin(a)*math.cos(b)*190,-math.cos(a)*math.cos(b)*190,math.sin(b)*190));U.append((i/n*2,j/12))
    for j in range(12):
        for i in range(n):a=j*(n+1)+i;F.append((a+1,a,a+n+1,a+n+2));I.append([a+1,a,a+n+1,a+n+2])
    mesh('sky',V,F,U,I,m,C(),0)
def belltower(x,y,z0,rot=0,k=1.,lit=1,hands=(0,0),cold=0,n13=True):
    """old clock tower on the roof. the clock looks to -Y (turned by rot)"""
    import props
    def f():
        br=brick('#4a2a20','#38201a',sc=1.6);st=concrete('#6a6258',crack=.3);cp=metal('#2e6a58',.3,.6,'#123024');dk=paint('#050406',.9,0,0)
        box((0,0,2.0),(3.0,3.0,4.0),br);box((0,0,.25),(3.3,3.3,.5),st,.05);box((0,0,4.1),(3.4,3.4,.28),st,.06);box((0,0,6.0),(2.9,2.9,3.6),br);box((0,0,7.85),(3.5,3.5,.26),st,.06)
        for a in (-1,1):
            for b in (-1,1):box((a*1.45,b*1.45,6.0),(.34,.34,3.6),st,.04);box((a*1.25,b*1.25,9.0),(.42,.42,2.2),br)
        box((0,0,10.2),(3.3,3.3,.24),st,.05);turn([(2.15,0),(1.75,.5),(1.2,1.5),(.55,2.9),(.08,4.2),(0,4.3)],cp,(0,0,10.3),n=4);rod([(0,0,14.4),(0,0,15.6)],.04,cp);ball('b',(0,0,15.0),.13,cp,(1,1,1),16,C())
        turn([(0,.9),(.18,.9),(.30,.78),(.38,.35),(.52,.05),(.60,0),(.56,-.02),(.48,.04)],metal('#8a6a2a',.5,.35,'#1e2a1c'),(0,0,8.6),n=40);box((0,0,9.75),(2.8,.16,.16),wood('#3a2416'))
        for s in (-1,1):box((s*.95,-1.52,2.2),(.55,.06,1.7),dk);box((s*.95,-1.56,2.2),(.05,.05,1.7),st)
    o=col_(f);e=bpy.data.objects.new('bt',None);C().objects.link(e)
    o+=col_(lambda:[setattr(q,'location',(0,-1.50,6.0)) for q in [props.make(props.clock(1.22,.9*lit,n13,tint='#ffe0a8' if not cold else '#a8c8e0'),False)]])
    def hn():
        for L,w,t in ((.70,.10,hands[0]),(1.0,.07,hands[1])):
            q=props.make(lambda:props.hand(L,w,'h' if w>.08 else 'm'),False);q.location=(0,-1.62 if w>.08 else -1.65,6.0);q.rotation_euler=(0,t*6.28318,0)
    o+=col_(hn)
    for q in o:
        if q.parent is None:q.parent=e
    e.location=(x,y,z0);e.rotation_euler=(0,0,math.radians(rot));e.scale=(k,)*3;bpy.context.view_layer.update();return e
def col_(f):
    b=set(C().objects);f();return [o for o in C().objects if o not in b]
def festoon(a,b,n,sag=.5,cs=('#ffc870',),e=14,r=.028):
    a,b=np.array(a,float),np.array(b,float);P=[a+(b-a)*t-np.array([0,0,sag*4*t*(1-t)]) for t in np.linspace(0,1,40)];rod(P,.006,paint('#08080a',.8,0,0),40)
    for i in range(n):t=(i+.5)/n;p=a+(b-a)*t-np.array([0,0,sag*4*t*(1-t)+.05]);ball('fb',tuple(p),r,glow(cs[i%len(cs)],e),(1,1,1.25),12,C())
# ---- people in the background: posed once, then placed many times
def thin(o,keep=.28,every=2,fat=1.9):
    """hair of far people: fewer and thicker strands, needs much less memory"""
    d=o.data;n=len(d.points);P=np.zeros(n*3,np.float32);d.attributes['position'].data.foreach_get('vector',P);P=P.reshape(-1,3);R=np.zeros(n,np.float32);a=d.attributes.get('radius');a.data.foreach_get('value',R);nc=len(d.curves);of=np.zeros(nc+1,np.int32);d.curve_offset_data.foreach_get('value',of);ln=np.diff(of);r=np.random.default_rng(1);I=np.nonzero(r.random(nc)<keep)[0];S=[];Q=[]
    for i in I:
        k=np.arange(of[i],of[i+1],every)
        if k[-1]!=of[i+1]-1:k=np.append(k,of[i+1]-1)
        S.append(P[k]);Q.append(R[k]*fat)
    c=bpy.data.hair_curves.new('thin');c.add_curves([len(q) for q in S]);c.attributes['position'].data.foreach_set('vector',np.concatenate(S).ravel());b=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');b.data.foreach_set('value',np.concatenate(Q));[c.materials.append(m) for m in d.materials];return c
GUESTS=('g1','g2','g3','g4','g5','g6','g7')
def guest(rig,pose,emo,look=(0,0),seed=0,spread=0,kneel=0):
    """a frozen copy of one guest as a hidden collection"""
    import film
    from act import Actor
    k=('gst',rig,str(pose),emo,look,seed)
    if k in MC_:return MC_[k]
    a=MC_.get(('act',rig)) or Actor(rig,rig+'bg');MC_[('act',rig)]=a;sh=dict(cam=((0,-5,1.6),(0,0,1.5),35),d=2)
    film.ACT['_bg']=a;a.loc=(0,0,0);a.rot=0;st=film.state(dict(n='_bg',at=(0,0),rot=0,pose=pose,emo=emo,look=look,still=1,noblink=1,mute=1,lean=(seed%5-2)*2.,tilt=(seed%3-1)*6.),sh,0,2,0);film.ACT.pop('_bg');a.apply(st);c=bpy.data.collections.new('CG_'+rig);bpy.context.view_layer.update()
    for p in a.parts:
        o=p['o'];q=bpy.data.objects.new('cg',thin(o) if o.type=='CURVES' else o.data.copy());c.objects.link(q);q.matrix_world=o.matrix_world.copy()
        for m,s in zip(q.material_slots,o.material_slots):
            if s.link=='OBJECT':m.link='OBJECT';m.material=s.material
    a.show(False,False);MC_[k]=c;return c
MC_={}
def crowd(n=26,seed=3,area=(-8.5,8.5,-8,4.6),free=((0,-1.2,2.5),),gap=.85,face=None,poses=('cheer','wave','hold','chest','cheer'),emos=('grin','smile','grin'),skiprig=(),looks=((0,-8),),var=2,stand=()):
    """n guests in the area, nobody inside the free circles; face: point they look at or None"""
    for k in [k for k in MC_]:
        try:MC_[k].name if not k[0]=='act' else MC_[k].coll.name
        except ReferenceError:MC_.pop(k)
    r=np.random.default_rng(seed);P=list(stand);t=0;G_=[g for g in GUESTS if g not in skiprig]
    while len(P)<n and t<4000:
        t+=1;x,y=r.uniform(area[0],area[1]),r.uniform(area[2],area[3])
        if any((x-a)**2+(y-b)**2<c*c for a,b,c in free) or any((x-p[0])**2+(y-p[1])**2<gap*gap for p in P):continue
        P.append((x,y))
    for i,p in enumerate(P):
        gi=i%len(G_);g=G_[gi];v=(i//len(G_))%var;ps=poses[(gi+v*2)%len(poses)];co=guest(g,ps,emos[(gi+v)%len(emos)],looks[gi%len(looks)],gi+v)
        rot=p[2] if len(p)>2 else math.degrees(math.atan2(face[0]-p[0],-(face[1]-p[1])))+r.normal()*14 if face else r.uniform(0,360)
        e=bpy.data.objects.new(f'gst{i:02d}',None);e.instance_type='COLLECTION';e.instance_collection=co;e['guest']=1;C().objects.link(e);e.location=(p[0],p[1],0);e.rotation_euler=(0,0,math.radians(rot));s=r.uniform(.95,1.04);e.scale=(s,s,s)
    for k in [k for k in MC_ if k[0]=='act']:   # the originals are not needed any more
        a=MC_.pop(k)
        for p in a.parts:
            d=p['o'].data;bpy.data.objects.remove(p['o'],do_unlink=True)
            if d and d.users==0:(bpy.data.meshes if isinstance(d,bpy.types.Mesh) else bpy.data.hair_curves if d.__class__.__name__=='Curves' else bpy.data.curves).remove(d)
        bpy.data.collections.remove(a.coll);a.parts.clear();a.__dict__.clear()
    import gc;gc.collect()
