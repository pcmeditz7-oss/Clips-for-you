# hairlines, tubes, buttons, skirts (with cloth simulation), lettering, mouth surgery
from hum2 import *
RX,RY,RZ=REST[:,0],REST[:,1],REST[:,2]
HEADW=bw(r'^(head|jaw|eye|levator|oculi|orbic|oris|risor|special|temporalis|tongue)')
NECKW=bw('neck')
SKIN_V=np.zeros(NV,bool);SKIN_V[:NB]=True
HC=np.array([0,7.45,.55])   # middle of the head (body-file units)
def scalp(front=7.98,temple=7.72,side=7.05,ear=6.95,nape=6.3,edge=.12,top=None):
    """density 0..1 per vert; hairline heights by direction"""
    a=np.abs(np.degrees(np.arctan2(RX-HC[0],RZ-HC[2])));h=np.interp(a,[0,25,48,66,84,112,150,180],[front,front-.02,temple,side+.25,side,ear,nape,nape]);m=np.clip((RY-h)/edge+.5,0,1)*(SKIN_V)*(HEADW+NECKW>.5)
    # leave the ears out
    er=(np.abs(RX)>.74)&(RY<7.62)&(RY>6.8)&(RZ<.75)&(RZ>-.1);m=m*(~er)
    if top is not None:m*=np.clip((top-RY)/edge+.5,0,1)
    return m
def hug(w,p,hh,pull=0,rad=None):
    """keep hair lying on the skull: no outward drift, gentle pull in when it floats"""
    r=p-hh;h=np.array([r[0],r[1],0.]);n=h/max(np.linalg.norm(h),1e-6);o=w@n
    w=w-n*max(o,0)*(1-np.clip(r[2]/.09,0,1)**3)
    if rad and np.linalg.norm(h)>rad:w=w-n*pull
    return w
def drape(hh,part=0.,back=.25,inw=.0,spread=1.,rad=(.086,.104,.112)):
    """loose hair: slides over the skull away from the parting, then hangs straight"""
    a=np.array(rad)
    def f(p,t,i):
        r=p-hh;n=r/a**2;n/=max(np.linalg.norm(n),1e-9);sd=1 if r[0]>part else -1;k=max(n[2],0);g=np.array([sd*spread*k*1.3,back*k,-1.]);w=g-n*(g@n) if n[2]>-.1 else np.array([0,0,-1.]);w/=max(np.linalg.norm(w),1e-9)
        if r[2]<-.02 and inw:w=w-np.array([r[0],r[1],0])/max(np.linalg.norm(r[:2]),1e-6)*inw
        return w
    return f
def pth(p,n=40):
    return samp3(np.asarray(p,float),n)
def samp3(p,n):
    k=len(p);o=[]
    for t in np.linspace(0,k-1-1e-9,n):
        i=int(t);f=t-i;g=lambda j:p[min(max(j,0),k-1)];a,b,c,d=g(i-1),g(i),g(i+1),g(i+2);o.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
def tube(name,p,r,mat,coll,n=40,cyc=False,res=6,prof=None):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=1 if not np.isscalar(r) else r;c.bevel_resolution=res;q=samp3(np.asarray(p,float),n) if n else np.asarray(p,float);s=c.splines.new('POLY');s.points.add(len(q)-1);s.points.foreach_set('co',np.concatenate([q,np.ones((len(q),1))],1).astype(np.float32).ravel());s.use_cyclic_u=cyc;s.use_smooth=True
    if not np.isscalar(r):s.points.foreach_set('radius',np.interp(np.linspace(0,1,len(q)),np.linspace(0,1,len(r)),r).astype(np.float32))
    c.use_fill_caps=True;o=bpy.data.objects.new(name,c);coll.objects.link(o)
    if mat:c.materials.append(mat)
    return o
def lathe(name,prof,mat,coll,c=(0,0,0),rot=None,n=48,sub=0,ell=(1,1)):
    """prof = list of (radius,height)"""
    V=[];F=[];m=len(prof)
    for i in range(n):
        a=i/n*2*math.pi
        for r,h in prof:V.append((math.cos(a)*r*ell[0],math.sin(a)*r*ell[1],h))
    for i in range(n):
        for j in range(m-1):a=i*m+j;b=((i+1)%n)*m+j;F.append((a,b,b+1,a+1))
    o=mesh(name,V,F,None,None,mat,coll,sub);o.location=c
    if rot:o.rotation_euler=rot
    return o
def orient(o,p,nrm,up=(0,0,1)):
    """put local +Z along nrm"""
    z=Vector(nrm).normalized();x=Vector(up).cross(z);x=x.normalized() if x.length>1e-5 else Vector((1,0,0));y=z.cross(x);o.matrix_world=Matrix(((x.x,y.x,z.x,p[0]),(x.y,y.y,z.y,p[1]),(x.z,y.z,z.z,p[2]),(0,0,0,1)));return o
FNT={}
def letters(s,size,mat,coll,p,nrm,font=ROOT+'/ep3/fonts/BalooCap.ttf',ext=.001,up=(0,0,1)):
    if font not in FNT:FNT[font]=bpy.data.fonts.load(font)
    c=bpy.data.curves.new('txt','FONT');c.body=s;c.font=FNT[font];c.size=size;c.extrude=ext;c.align_x='CENTER';c.align_y='CENTER';o=bpy.data.objects.new('txt',c);coll.objects.link(o);c.materials.append(mat);orient(o,p,nrm,up);return o
def rest_ob(ob,dz=0.):  # object without a rest shape: use its own shape for patterns
    if ob.type=='MESH' and 'rest' not in ob.data.attributes:
        q=np.zeros(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',q);restattr(ob,q.reshape(-1,3)+np.array([0,0,dz]))
    return ob
class Surf:
    """ray tests against the dressed body"""
    def __init__(s,obs):
        V=[];F=[];n=0;dg=bpy.context.evaluated_depsgraph_get()
        for o in obs:
            e=o.evaluated_get(dg);m=e.to_mesh();M=o.matrix_world;V+=[M@v.co for v in m.vertices];F+=[[i+n for i in p.vertices] for p in m.polygons];n=len(V);e.to_mesh_clear()
        s.t=BVHTree.FromPolygons(V,F)
    def hit(s,o,d,far=5):
        q=s.t.ray_cast(Vector(o),Vector(d).normalized(),far);return (np.array(q[0]),np.array(q[1])) if q[0] else (None,None)
    def front(s,x,z,y=-2):return s.hit((x,y,z),(0,1,0))
    def near(s,p):q=s.t.find_nearest(Vector(p));return np.array(q[0]),np.array(q[1])
def radial(s,obs,z1,z0,na=72,nz=30,gap=.01,flare=0.,folds=0,fold=0,cy=None,open_=None,fn=None,sm=3):
    """cloth tube round the body from z1 down to z0. open_ = half angle left open in front. Returns grid na x nz"""
    S=Surf(obs);c=s.jt('spine03');cy=c[1] if cy is None else cy;G=np.zeros((nz,na));A=np.linspace(0,2*math.pi,na,endpoint=False) if open_ is None else np.linspace(open_,2*math.pi-open_,na)
    Z=np.linspace(z1,z0,nz);run=np.zeros(na)
    for j,z in enumerate(Z):
        for i,a in enumerate(A):
            d=np.array([math.sin(a),-math.cos(a),0]);q,_=S.hit(np.array([0,cy,z])+d*1.2,-d,1.2);r=np.dot(q-np.array([0,cy,z]),d) if q is not None else 0
            if abs(r)>.34+.1*(1-j/nz)*0:r=0
            G[j,i]=r+gap
        run=np.maximum(run*(1+flare/nz),G[j]);k=run.copy()
        for _ in range(sm):k=(np.roll(k,1)+2*k+np.roll(k,-1))/4 if open_ is None else np.concatenate([[k[0]],(k[:-2]+2*k[1:-1]+k[2:])/4,[k[-1]]])
        run=np.maximum(k,G[j]) if j else k;G[j]=run
    V=[];
    for j,z in enumerate(Z):
        t=j/(nz-1)
        for i,a in enumerate(A):
            r=G[j,i]+fold*t*math.sin(a*folds+math.sin(a*3)*1.3);
            if fn:r=fn(r,a,t)
            V.append((math.sin(a)*r,cy-math.cos(a)*r,z))
    F=[];w=na if open_ is None else na-1
    for j in range(nz-1):
        for i in range(w):b=(i+1)%na;F.append((j*na+i,j*na+b,(j+1)*na+b,(j+1)*na+i))
    return np.array(V),F
def simulate(ob,col,pin,frames=45,mass=.3,stiff=15,bend_=.5,press=0,gap=.006,selfc=False,sh=0,wind=None,air=1.):
    """real cloth: falls, folds and rests on the body, then stays as a mesh. pin = weight per vert"""
    sc=bpy.context.scene;g=ob.vertex_groups.new(name='pin')
    for i,w in enumerate(pin):
        if w>0:g.add([i],float(w),'REPLACE')
    tmp=[]
    for o in col:
        m=o.modifiers.new('col','COLLISION');o.collision.thickness_outer=gap;o.collision.cloth_friction=8;tmp.append((o,m))
    # cloth must run before thickness and smoothing
    m=ob.modifiers.new('cloth','CLOTH');
    while ob.modifiers[0]!=m:
        i=list(ob.modifiers).index(m);ob.modifiers.move(i,i-1)
    s=m.settings;s.quality=6;s.mass=mass;s.tension_stiffness=s.compression_stiffness=s.shear_stiffness=stiff;s.bending_stiffness=bend_;s.air_damping=air;s.vertex_group_mass='pin';s.shrink_min=sh
    c=m.collision_settings;c.collision_quality=3;c.distance_min=gap*.7;c.use_self_collision=selfc;c.self_distance_min=.004
    m.point_cache.frame_start=1;m.point_cache.frame_end=frames+1;sc.frame_start=1;sc.frame_end=frames+1;sc.use_gravity=True;sc.gravity=(0,0,-9.81)
    for f in range(1,frames+1):sc.frame_set(f);bpy.context.view_layer.update()
    keep=[(q.name,q.show_viewport) for q in ob.modifiers if q!=m]
    for q in ob.modifiers:
        if q!=m:q.show_viewport=False
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();V=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',V);e.to_mesh_clear()
    ob.modifiers.remove(m)
    for n,v in keep:ob.modifiers[n].show_viewport=v
    ob.data.vertices.foreach_set('co',V);ob.data.update()
    for o,m in tmp:o.modifiers.remove(m)
    sc.frame_set(1);return ob
def rbf(P,src,dst,fix,r=1.,mask=None,smooth=1e-6):
    """smooth warp of P so that src points go to dst and fix points stay"""
    X=np.concatenate([src,fix]);Y=np.concatenate([dst-src,np.zeros_like(fix)]);k=lambda a,b:np.sqrt(((a[:,None]-b[None])**2).sum(2)+1e-6)
    K=-k(X,X);n=len(X);A=np.zeros((n+4,n+4));A[:n,:n]=K+np.eye(n)*smooth;A[:n,n]=1;A[:n,n+1:]=X;A[n,:n]=1;A[n+1:,:n]=X.T;B=np.zeros((n+4,3));B[:n]=Y;w=np.linalg.solve(A,B);D=np.zeros_like(P)
    idx=np.arange(len(P)) if mask is None else np.nonzero(mask>0)[0]
    d=-k(P[idx],X)@w[:n]+w[n]+P[idx]@w[n+1:];D[idx]=d*(1 if mask is None else mask[idx][:,None]);return P+D
