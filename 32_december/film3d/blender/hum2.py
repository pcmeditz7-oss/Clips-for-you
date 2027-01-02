# eyes, teeth, strand hair, whole person, studio light
from hum import *
from mathutils.bvhtree import BVHTree
from mathutils import noise as mnoise
RNG=np.random.default_rng(7);IR=.56
def eyemat(name,iris='#5a3418',blood=.25,glow=None,sclera='#e9e2da'):
    """ball looks along -Y in its own space"""
    s=N(name);tc=s.n('TexCoord').outputs['Object'];x,y,z=s.n('SeparateXYZ',{0:tc}).outputs
    r=s.math('MULTIPLY',s.math('SQRT',s.math('ADD',s.math('MULTIPLY',x,x),s.math('MULTIPLY',z,z))),.47/IR);f=s.math('LESS_THAN',y,0)
    an=s.math('ARCTAN2',x,z);fib=s.noise(1,5,.7,s.n('CombineXYZ',{0:s.math('MULTIPLY',an,7),1:s.math('MULTIPLY',r,3),2:0}).outputs[0])
    ic=s.mix(s.ramp(fib,(.3,0.),(.7,1.)),s.mix(.55,col(iris),col('#0c0503')),s.mix(.16,col(iris),col('#e8b070')))
    ic=s.mix(s.ramp(s.math('MULTIPLY',r,1/.47),(.3,1.),(.52,0.)),ic,s.mix(.5,col(iris),col('#1a0a04')))
    vn=s.ramp(s.noise(3.2,8,.75,tc,1.5),(.49,0.),(.5,1.),(.51,0.));sc=s.mix(s.math('MULTIPLY',vn,blood*2.2),col(sclera),col('#a01818'))
    sc=s.mix(s.ramp(r,(.45,0.),(.95,min(1,blood*1.6))),sc,col('#b86a5c'))
    c=s.mix(s.ramp(r,(.445,1.),(.475,0.)),sc,ic);c=s.mix(s.ramp(r,(.40,0.),(.452,.85),(.49,0.)),c,col('#0a0604'))
    c=s.mix(s.ramp(r,(.165,1.),(.185,0.)),c,col('#010101'));c=s.mix(f,col(sclera),c)
    b=s.bsdf(Base_Color=c,Roughness=.28);b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.02;b.inputs['Subsurface Weight'].default_value=.08;b.inputs['Subsurface Scale'].default_value=.002
    if glow:
        b.inputs['Emission Color'].default_value=col(glow[0]);s.set(b,'Emission Strength',s.math('MULTIPLY',s.ramp(r,(.1,1.),(.5,0.)),glow[1]))
    return s.done(b)
def ball(name,c,r,mat,sc=(1,1,1),seg=32,coll=None):
    m=bpy.data.meshes.new(name);b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=seg//2,radius=1);b.to_mesh(m);b.free();m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));o=bpy.data.objects.new(name,m);(coll or bpy.context.scene.collection).objects.link(o);o.location=c;o.scale=[r*q for q in sc];
    if mat:m.materials.append(mat)
    return o
def hairmat(name,c,rough=.28,rand=.25,grey=0,wet=0,tip=None):
    s=N(name);h=s.n('BsdfHairPrincipled');h.parametrization='COLOR' if hasattr(h,'parametrization') else None
    hi=s.n('HairInfo');cc=s.mix(s.ramp(hi.outputs['Random'],(0,0.),(1,rand)),col(c),s.mix(.5,col(c),col('#6a5040')))
    if grey:cc=s.mix(s.math('LESS_THAN',hi.outputs['Random'],grey),cc,col('#cfcac4'))
    if tip:cc=s.mix(s.ramp(hi.outputs['Intercept'],(.5,0.),(1,1.)),cc,col(tip))
    s.set(h,'Color',cc);h.inputs['Roughness'].default_value=rough;h.inputs['Radial Roughness'].default_value=.4;h.inputs['Random Roughness'].default_value=.2
    if 'Coat' in h.inputs:h.inputs['Coat'].default_value=wet
    return s.done(h)
def strands(name,S,rad,mat,coll=None,taper=.75):
    """S = list of (n,3) arrays"""
    c=bpy.data.hair_curves.new(name);c.add_curves([len(q) for q in S]);P=np.concatenate(S).astype(np.float32);c.attributes['position'].data.foreach_set('vector',P.ravel())
    a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');R=np.concatenate([rad*(1-taper*np.linspace(0,1,len(q))**2)*(.75+.5*RNG.random()) for q in S]).astype(np.float32);a.data.foreach_set('value',R)
    o=bpy.data.objects.new(name,c);(coll or bpy.context.scene.collection).objects.link(o);c.materials.append(mat);return o
class Scalp:
    """roots on a region of the head + push-out from the skull"""
    def __init__(s,V,F):
        s.V=V;s.F=np.asarray(F);s.T=np.concatenate([s.F[:,[0,1,2]],s.F[:,[0,2,3]]]);s.bvh=BVHTree.FromPolygons(V.tolist(),s.F.tolist())
    def roots(s,mask,n):
        """mask: weight per vert 0..1 (density)"""
        T=s.T;m=mask[T].mean(1);A=np.linalg.norm(np.cross(s.V[T[:,1]]-s.V[T[:,0]],s.V[T[:,2]]-s.V[T[:,0]]),axis=1)*m;k=RNG.choice(len(T),n,p=A/A.sum());u=RNG.random((n,2));f=u.sum(1)>1;u[f]=1-u[f]
        a,b,c=(s.V[T[k,i]] for i in range(3));P=a+(b-a)*u[:,:1]+(c-a)*u[:,1:];nn=np.cross(b-a,c-a);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12);return P,nn
    def out(s,p,d):
        q=s.bvh.find_nearest(Vector(p))
        if q[0] is None:return p
        v=Vector(p)-q[0];k=v.dot(q[1]);
        return p if k>d else np.array(q[0]+q[1]*d)
def grow(sc,P,nn,flow,L,n=10,lift=.004,stiff=.55,clump=0,jit=.0,gap=.003,seg=None):
    """march strands. flow(p,t,i) gives the wanted direction; stiff = how long the root direction stays"""
    out=[]
    L=np.broadcast_to(L,(len(P),))
    for i in range(len(P)):
        p=P[i].copy();d=nn[i].copy();q=[p.copy()];h=L[i]/(n-1)
        for k in range(1,n):
            t=k/(n-1);w=flow(p,t,i);w=w/max(np.linalg.norm(w),1e-9);a=min(1,(1-stiff)*1.4+t*.9) if k>1 else .35*(1-stiff)+.15
            d=d*(1-a)+w*a+(RNG.normal(size=3)*jit if jit else 0);d/=max(np.linalg.norm(d),1e-9);p=p+d*h;p=sc.out(p,gap+lift*min(1,t*3)*(.4+.6*((i*.618)%1)));q.append(p.copy())
        out.append(np.array(q))
    if clump:
        n0=max(1,len(out)//(clump if clump>1 else 40));R=np.stack([q[0] for q in out]);c=R[RNG.choice(len(R),n0,replace=False)];lead=[int(np.argmin(((R-z)**2).sum(1))) for z in c];own=np.argmin(((R[:,None]-R[lead][None])**2).sum(2),1)
        for i,q in enumerate(out):
            l=out[lead[own[i]]];t=np.linspace(0,1,len(q))[:,None]**1.3;out[i]=q*(1-t*.72)+(l+ (q[0]-l[0])*.25)*t*.72
    return out
def curl(S,r,turns,up=.15):
    """wind strands into curls"""
    o=[]
    for q in S:
        m=24;t=np.linspace(0,1,m);idx=t*(len(q)-1);a=np.floor(idx).astype(int).clip(0,len(q)-2);f=(idx-a)[:,None];p=q[a]*(1-f)+q[a+1]*f;d=p[-1]-p[0];d/=max(np.linalg.norm(d),1e-9);u=np.cross(d,[.3,.2,.9]);u/=np.linalg.norm(u);v=np.cross(d,u);ph=RNG.random()*6.28;k=r*(t**.5)[:,None]*(.7+.6*RNG.random());an=(t*turns*6.283+ph)[:,None];o.append(p+u*np.cos(an)*k+v*np.sin(an)*k)
    return o
# ---- clothes from the body itself: shell of chosen faces pushed out, smoothed
def adj(F,n):
    E=set()
    for f in F:
        for i in range(len(f)):a,b=f[i],f[(i+1)%len(f)];E.add((min(a,b),max(a,b)))
    return np.array(sorted(E))
def relax(V,F,it=10,keep=None,k=.5,rim=False):
    V=V.copy();E=adj(F,len(V));cnt=np.zeros(len(V));np.add.at(cnt,E[:,0],1);np.add.at(cnt,E[:,1],1);fx=np.ones(len(V)) if keep is None else 1-keep
    if rim:  # open edges slide only along themselves, so necklines do not shrink away
        e=np.concatenate([np.sort(np.stack([np.asarray(F)[:,i],np.asarray(F)[:,(i+1)%4]],1),1) for i in range(4)]);u,n=np.unique(e,axis=0,return_counts=True);RE=u[n==1];rb=np.zeros(len(V),bool);rb[RE.ravel()]=True;rc=np.zeros(len(V));np.add.at(rc,RE[:,0],1);np.add.at(rc,RE[:,1],1);fx=fx*(~rb)
    for z_ in range(it):
        if rim and z_<12:
            S=np.zeros_like(V);np.add.at(S,RE[:,0],V[RE[:,1]]);np.add.at(S,RE[:,1],V[RE[:,0]]);S/=np.maximum(rc,1)[:,None];V+=(S-V)*(.5*rb)[:,None]
        S=np.zeros_like(V);np.add.at(S,E[:,0],V[E[:,1]]);np.add.at(S,E[:,1],V[E[:,0]]);S/=np.maximum(cnt,1)[:,None];V+=(S-V)*(k*fx*(cnt>0))[:,None]
    return V
def normals(V,F):
    F=np.asarray(F);n=np.zeros_like(V);a=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]])
    for i in range(4):np.add.at(n,F[:,i],a)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def compo(p):  # connected pieces, 0 = biggest
    if 'cc' in p:return p['cc']
    F,_=polys(p);n=len(p['refs'])//3;r=list(range(n))
    def f(x):
        while r[x]!=x:r[x]=r[r[x]];x=r[x]
        return x
    for q in F:
        for k in q[1:]:r[f(k)]=f(q[0])
    l=np.array([f(i) for i in range(n)]);u,c=np.unique(l,return_counts=True);o={a:i for i,a in enumerate(u[np.argsort(-c)])};p['cc']=np.array([o[x] for x in l]);return p['cc']
_k=np.nonzero((bw(r'^(head|jaw|levator|oculi|temporalis)')>.5)&(np.arange(NV)<NB))[0]
def headfit(R):return np.linalg.lstsq(np.concatenate([REST[_k],np.ones((len(_k),1))],1),R[_k],rcond=None)[0]
class Person:
    def inv(s,P):return (np.asarray(P,float)-s.HA[3])@np.linalg.inv(s.HA[:3])   # to standard-head coordinates
    def hq(s,U):  # many points, standard head -> world
        U=np.atleast_2d(np.asarray(U,float));p=np.concatenate([U,np.ones((len(U),1))],1)@s.HA;p=(np.concatenate([p,np.ones((len(p),1))],1)@s.E[BN.index('head')].T)[:,:3];p[:,1]-=s.foot;return B3(p)
    def __init__(s,o,pose=None,expr='calm',coll=None):
        s.o=o;s.name=o['name'];s.coll=bpy.data.collections.new(s.name);(coll or bpy.context.scene.collection).children.link(s.coll);s.R0=o['pre'](shape(o)) if o.get('pre') else shape(o);s.HA=headfit(s.R0);s.pose={**STAND,**(o.get('pose') or {}),**(pose or {})};s.P=face(s.R0,expr);s.P=o['post'](s,s.P) if o.get('post') else s.P;s.U=s.inv(s.P);s.E=mats(s.R0,s.pose);s.Q=bend(s.E,W,s.P);s.foot=s.Q[:NB,1].min();s.Q[:,1]-=s.foot;s.B=B3(s.Q);s.rest=B3(REST);s.hide=np.zeros(NV,bool)
        s.bn=normals(s.B,BQ)
    def hp(s,x,y,z):  # point given in body-file units, carried by the head
        p=(s.E[BN.index('head')]@np.append(np.array([x,y,z,1.])@s.HA,1))[:3];p[1]-=s.foot;return B3(p)
    def jt(s,n):  # posed joint in Blender axes
        b=next(x for x in BASE['bones'] if x['name']==n);h=np.append(joint(s.R0,b['head']),1);p=(s.E[BN.index(n)]@h)[:3];p[1]-=s.foot;return B3(p)
    def add(s,p,mat,Pq=None,sub=0,puff=0,name=None,keep=None,comps=None):
        p=pack(p) if isinstance(p,str) else p;q,w=fit(p,s.P if Pq is None else Pq);r=B3(q);q=bend(s.E,w,q);q[:,1]-=s.foot;q=B3(q);F,U=polys(p)
        if comps is not None:
            c=compo(p);k=[i for i,f in enumerate(F) if c[f[0]] in comps];F=[F[i] for i in k];U=[U[i] for i in k]
        if keep is not None:
            k=[i for i,f in enumerate(F) if keep(r[f].mean(0))];F=[F[i] for i in k];U=[U[i] for i in k]
        if puff:
            o=mesh('t',q,F);n=np.array([v.normal for v in o.data.vertices]);bpy.data.objects.remove(o);q=q+n*puff
        ob=mesh(name or p.get('map') or 'part',q,F,p['uvs'].reshape(-1,2),U,mat,s.coll,sub);restattr(ob,r);ob['w']=1;clean(ob);return ob
    def wear(s,pid,mat,sub=1,puff=0,low=None,keep=None,solid=.0025,comps=None):
        p=pack(pid);s.hide[p['deleteVerts'].astype(int)]=True;ob=s.add(p,mat,s.R0,sub,puff,pid,keep,comps)
        if solid:
            m=ob.modifiers.new('sol','SOLIDIFY');m.thickness=solid;m.offset=1
        return ob
    def shell(s,sel,puff,mat,name='shell',relaxn=8,solid=.003,sub=1,disp=None,F=None,hide=True):
        """garment cut from the skin: sel = bool per vert"""
        F=BQ if F is None else F;k=sel[F].all(1);f=F[k]
        e=sel.copy()
        for _ in range(3):
            q=~e[BQ].all(1);b=np.zeros(NV,bool);b[BQ[q].ravel()]=True;e&=~b
        if hide:s.hide|=e
        B=relax(s.B,f,relaxn,rim=True);n=normals(B,f);d=puff if np.isscalar(puff) else puff[:,None];V=B+n*d
        ob=mesh(name,V,f,None,None,mat,s.coll,0);restattr(ob,s.rest);restattr(ob,s.U,'pos');clean(ob)
        if solid:m=ob.modifiers.new('sol','SOLIDIFY');m.thickness=solid;m.offset=1
        if sub:m=ob.modifiers.new('sub','SUBSURF');m.levels=m.render_levels=sub
        return ob
    def body(s,mat,sub=1,cut=None):
        h=s.hide.copy()
        if cut is not None:h|=cut
        k=~h[BQ].all(1);ob=mesh('body',s.B,BQ[k],UVS,BUV[k],mat,s.coll,sub);restattr(ob,s.rest);restattr(ob,s.U,'pos');clean(ob);s.bod=ob;return ob
    def eyes(s,mat,g=(0,0),k=1.0):
        p=pack('eyes');q,w=fit(p,s.P);o=[]
        for i,sg in enumerate((1,-1)):
            v=q[q[:,0]*sg>0];c=(v.max(0)+v.min(0))/2;r=(v.max(0)-v.min(0))[1]/2;wb=w[q[:,0]*sg>0].mean(0,keepdims=True);c2=bend(s.E,wb,c[None])[0];c2[1]-=s.foot
            m=mat[i] if isinstance(mat,(list,tuple)) else mat
            if m is None:o.append((B3(c2),r*.1));continue
            b=ball('eye',B3(c2),r*.1*k,m,coll=s.coll,seg=48);hd=s.E[BN.index('head')][:3,:3];M=Matrix(((1,0,0),(0,0,-1),(0,1,0)));R=M@Matrix(hd.tolist())@M.transposed();b.rotation_euler=(R@Euler((math.radians(g[1]),0,math.radians(g[0]))).to_matrix()).to_euler()
            # cornea bulge
            for vv in b.data.vertices:
                rr=math.hypot(vv.co.x,vv.co.z)
                if vv.co.y<0 and rr<.5:vv.co.y-=.07*(1-(rr/.5)**2)**1
            o.append((B3(c2),r*.1))
        s.ec=o;return o
    def mouth(s):
        s.add('teeth',N2teeth(),sub=1,name='teeth');s.add('tongue',plain('tongue','#8a3a3a',.3,coat=.6),sub=1,name='tongue')
    def brows(s,bid='eyebrow001',dye='#1a100c',a=.9,lash='eyelashes02'):
        pk=pack(bid);s.add(pk,card('brow',pk['map'],dye,.7,a),name='brow')
        if lash:pk=pack(lash);s.add(pk,card('lash',pk['map'],'#0a0605',.6,1),name='lash')
def N2teeth():
    s=N('teeth');t=s.n('TexImage',image=img('teeth_teeth_base.png'));b=s.bsdf(Base_Color=s.mix(1,t.outputs[0],col('#e8dcc4'),'MULTIPLY'),Roughness=.22);b.inputs['Coat Weight'].default_value=.6;b.inputs['Subsurface Weight'].default_value=.1;b.inputs['Subsurface Scale'].default_value=.003;return s.done(b)
# ---- studio
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);IMG.clear();return bpy.context.scene
def setup(w=960,h=540,spp=48,bounces=4):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.03;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=bounces;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.transmission_bounces=4;s.cycles.transparent_max_bounces=12;s.cycles.caustics_reflective=s.cycles.caustics_refractive=False
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';
    try:s.view_settings.look='AgX - Medium High Contrast'
    except Exception as e:print(e)
    s.render.threads_mode='AUTO';s.render.image_settings.file_format='PNG';return s
def world(c='#05070a',e=1):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground');b.inputs[0].default_value=col(c);b.inputs[1].default_value=e;return w
def area(p,t,c,e,sz=1.,shape='DISK'):
    l=bpy.data.lights.new('a','AREA');l.color=col(c)[:3];l.energy=e;l.size=sz;l.shape=shape;o=bpy.data.objects.new('a',l);bpy.context.scene.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
def cam(p,t,f=70,dof=None,fs=2.8):
    c=bpy.data.cameras.new('c');c.lens=f;o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o
    if dof:c.dof.use_dof=True;c.dof.focus_distance=dof;c.dof.aperture_fstop=fs
    return o
def shoot(f):
    import time;t=time.time();s=bpy.context.scene;s.render.filepath=f;bpy.ops.render.render(write_still=True);print('render',f.split('/')[-1],round(time.time()-t,1),'s')
