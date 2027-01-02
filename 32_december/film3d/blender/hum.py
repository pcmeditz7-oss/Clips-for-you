# People for Blender from the CC0 MakeHuman body packed in the user's 3D file. 1 Blender unit = 1 m, face looks at -Y.
import bpy,math,re,numpy as np,bmesh
from mathutils import Vector,Matrix,Euler
from pack import pack,D,ROOT
BASE=pack('base');SH=pack('shapes');NV=19158;NB=13380
BQ=BASE['faceVerts'].reshape(-1,4).astype(int);BUV=BASE['faceUVs'].reshape(-1,4).astype(int);UVS=BASE['uvs'].reshape(-1,2)
BN=[b['name'] for b in BASE['bones']]
REST=BASE['positions'].reshape(-1,3).astype(np.float64)
# ---- weights as a dense matrix (verts x bones)
W=np.zeros((NV,len(BN)));_o=BASE['wOff']
for v in range(NV):
    s=slice(_o[v],_o[v+1]);np.add.at(W[v],BASE['wBone'][s].astype(int),BASE['wVal'][s])
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
def bw(rx):return W[:,[i for i,n in enumerate(BN) if re.search(rx,n)]].sum(1)
def push(P,n,w):
    t=SH['shapes'].get(n)
    if t is None:
        if 'averageweight' not in n:print('no shape',n)
        return
    if not w:return
    s=slice(t[0],t[0]+t[1]);i=SH['idx'][s].astype(int);P[i]+=np.stack([SH['x'][s],SH['y'][s],SH['z'][s]],1)*.001*w
PAIR=[('decr','incr'),('down','up'),('in','out'),('backward','forward'),('compress','uncompress'),('concave','convex')]
def slide(P,k,v):
    for n in ([k.replace('/lr-','/l-'),k.replace('/lr-','/r-')] if '/lr-' in k else [k]):
        if n in SH['shapes']:push(P,n,v);continue
        for a,b in PAIR:
            if n+'-'+a in SH['shapes'] or n+'-'+b in SH['shapes']:push(P,n+'-'+(a if v<0 else b),abs(v));break
        else:print('no control',n)
RACE=dict(caucasian=.55,african=.17,asian=.28)
def ages(y):return {'child':1} if y<=11 else {'child':(25-y)/14,'young':(y-11)/14} if y<25 else {'young':1-min(1,(y-25)/55),'old':min(1,(y-25)/55)}
def shape(o):
    P=REST.copy();s=o.get('sex','female')
    for a,k in ages(o.get('age',25)).items():
        if not k:continue
        for r,q in o.get('race',RACE).items():push(P,f'macrodetails/{r}-{s}-{a}',k*q)
        w=o.get('weight',0);M={'minweight':-w,'averageweight':1+w} if w<0 else {'maxweight':w,'averageweight':1-w}
        for n,q in M.items():push(P,f'macrodetails/universal-{s}-{a}-averagemuscle-{n}',k*q)
        h=o.get('tall',0)
        if h:push(P,f"macrodetails/height/{s}-{a}-averagemuscle-averageweight-{'min' if h<0 else 'max'}height",k*abs(h))
    for k,v in o.get('shape',{}).items():slide(P,k,v)
    return P
FACE=dict(calm={'eyebrows-left-inner-up':.15,'eyebrows-right-inner-up':.15,'mouth-corner-puller':.05},
 smile={'mouth-corner-puller':.6,'mouth-parling':.05,'eye-left-slit':.12,'eye-right-slit':.12},
 laugh={'mouth-corner-puller':.95,'mouth-open':.22,'mouth-parling':.14,'mouth-elevation':.3,'eye-left-slit':.4,'eye-right-slit':.4},
 fear={'mouth-open':.34,'mouth-retraction':.3,'eyebrows-left-inner-up':1,'eyebrows-right-inner-up':1,'eyebrows-left-up':.5,'eyebrows-right-up':.5,'eye-left-opened-up':.8,'eye-right-opened-up':.8},
 worry={'eyebrows-left-inner-up':.9,'eyebrows-right-inner-up':.9,'mouth-depression':.35},
 stern={'eyebrows-left-down':.6,'eyebrows-right-down':.6,'mouth-compression':.3})
def face(P,f):
    P=P.copy()
    for k,v in (FACE[f] if isinstance(f,str) else f).items():push(P,'face/'+k,v)
    return P
B3=lambda P:np.stack([P[...,0],-P[...,2],P[...,1]],-1)*.1   # to Blender axes, metres
# ---- skeleton
J=BASE['joints']
def joint(P,n):return P[np.array(J[n],int)].mean(0)
S_=lambda a,b,c:(a,b,c)
def pose_LR(d):
    o={}
    for k,(a,b,c) in d.items():
        if k.endswith('*'):o[k[:-1]+'.L']=(a,b,c);o[k[:-1]+'.R']=(a,-b,-c)
        else:o[k]=(a,b,c)
    return o
RELAX={f'finger{i}-{j}*':(0,0,-(10+4*j+2*i)) for i in range(2,6) for j in (1,2,3)}
STAND=pose_LR({'upperarm01*':(4,0,-40),'lowerarm01*':(-10,0,-2),'clavicle*':(0,0,-3),'upperleg01*':(0,0,-4),**RELAX})
def mats(P,pose):
    by={b['name']:b for b in BASE['bones']};M={}
    def get(n):
        if n in M:return M[n]
        b=by[n];m=get(b['parent']).copy() if b['parent'] else np.eye(4);r=pose.get(n)
        if r:
            h=joint(P,b['head']);T=np.eye(4);T[:3,3]=h;U=np.eye(4);U[:3,3]=-h;R=np.array(Euler([math.radians(x) for x in r],'XYZ').to_matrix().to_4x4())
            m=m@T@R@U
        M[n]=m;return m
    return np.stack([get(n) for n in BN])
def bend(E,w,P):
    H=np.concatenate([P,np.ones((len(P),1))],1);out=np.zeros((len(P),3))
    for b in np.nonzero(w.sum(0)>1e-6)[0]:out+=w[:,b:b+1]*(H@E[b].T)[:,:3]
    return out
def fit(p,P):
    r=p['refs'].reshape(-1,3).astype(int);w=p['weights'].reshape(-1,3).astype(float);f=p['offsets'].reshape(-1,3).astype(float)
    s=np.array([abs(P[a,i]-P[b,i])/d for i,(a,b,d) in enumerate(p['scale'])])
    return (P[r]*w[...,None]).sum(1)+f*s,(W[r]*w[...,None]).sum(1)
def polys(p):
    F=[];U=[];o=0
    for s in p['faceSizes'].astype(int).tolist():F.append(p['faceVerts'][o:o+s].astype(int).tolist());U.append(p['faceUVs'][o:o+s].astype(int).tolist());o+=s
    return F,U
# ---- Blender objects
def col(c,a=1):
    if isinstance(c,str):
        c=c.lstrip('#');c=[int(c[i:i+2],16)/255 for i in (0,2,4)];c=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
    return (*c,a)
def mesh(name,V,F,uv=None,uvi=None,mat=None,coll=None,sub=0,smooth=True):
    V=np.asarray(V,float);m=bpy.data.meshes.new(name);m.from_pydata(V.tolist(),[],[list(map(int,f)) for f in F]);
    if uv is not None:
        l=m.uv_layers.new(name='uv');l.data.foreach_set('uv',np.asarray(uv)[np.concatenate([np.asarray(u) for u in uvi]).astype(int)].astype(np.float32).ravel())
    m.update();ob=bpy.data.objects.new(name,m);(coll or bpy.context.scene.collection).objects.link(ob)
    if smooth:m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    if mat:m.materials.append(mat)
    if sub:
        s=ob.modifiers.new('sub','SUBSURF');s.levels=s.render_levels=sub
    return ob
def clean(ob):  # drop loose verts
    b=bmesh.new();b.from_mesh(ob.data);bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS');b.to_mesh(ob.data);b.free();return ob
def restattr(ob,Q,name='rest'):
    a=ob.data.attributes.new(name,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.asarray(Q,np.float32).ravel())
IMG={}
def img(f,data=False):
    k=(f,data)
    if k not in IMG:
        i=bpy.data.images.load(D+f);i=i if not data else i;
        if data:i=i.copy();i.colorspace_settings.name='Non-Color'
        IMG[k]=i
    return IMG[k]
class N:  # small helper to write node materials
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s,typ,inp={},**kw):
        q=s.t.nodes.new('ShaderNode'+typ)
        for k,v in kw.items():setattr(q,k,v)
        for k,v in inp.items():s.set(q,k,v)
        return q
    def sock(s,q,k):return q.inputs[k]
    def set(s,q,k,v):
        i=q.inputs[k]
        if hasattr(v,'bl_idname') and hasattr(v,'outputs'):v=v.outputs[0]
        if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,i)
        else:
            if isinstance(v,str):v=col(v)
            if i.type=='RGBA' and isinstance(v,(int,float)):v=(v,v,v,1)
            i.default_value=v
    def math(s,op,a,b=0,c=0,clamp=False):
        q=s.t.nodes.new('ShaderNodeMath');q.operation=op;q.use_clamp=clamp
        for i,v in enumerate((a,b,c)):s.set(q,i,v)
        return q.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        q=s.t.nodes.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type=mode;s.set(q,0,f);s.set(q,6,a);s.set(q,7,b);return q.outputs[2]
    def ramp(s,f,*st,interp='LINEAR'):
        q=s.t.nodes.new('ShaderNodeValToRGB');q.color_ramp.interpolation=interp;e=q.color_ramp.elements
        while len(e)<len(st):e.new(.5)
        for i,(p,c) in enumerate(st):e[i].position=p;e[i].color=col(c) if isinstance(c,str) else (c,c,c,1) if isinstance(c,(int,float)) else c
        s.set(q,0,f);return q.outputs[0]
    def noise(s,scale,detail=4,rough=.55,vec=None,dist=0):
        i={'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist}
        if vec is not None:i['Vector']=vec
        return s.n('TexNoise',i).outputs[0]
    def pos(s,scale=(1,1,1)):
        a=s.n('Attribute',attribute_name='rest').outputs['Vector'];q=s.n('Mapping',{'Vector':a});q.inputs['Scale'].default_value=scale;return q.outputs[0]
    def overlay(s,c,f,attr='pos',box=(-1.3,1.3,4.6,8.8),k=1.,front=(.05,.3)):
        """painted picture thrown from the front onto skin or cloth. gives colour, cut, wet, height"""
        a=s.n('Attribute',attribute_name=attr).outputs['Vector'];x,y,z=s.n('SeparateXYZ',{0:a}).outputs
        if attr=='rest':x,y,z=s.math('MULTIPLY',x,10),s.math('MULTIPLY',z,10),s.math('MULTIPLY',y,-10)
        u=s.math('DIVIDE',s.math('SUBTRACT',x,box[0]),box[1]-box[0]);v=s.math('DIVIDE',s.math('SUBTRACT',y,box[2]),box[3]-box[2]);uv=s.n('CombineXYZ',{0:u,1:v,2:0}).outputs[0]
        ft=s.math('DIVIDE',s.math('SUBTRACT',z,front[0]),front[1]-front[0],clamp=True) if front else 1.
        t=s.n('TexImage',{'Vector':uv},image=bpy.data.images.load(f+'_c.png'),extension='CLIP');g=s.n('TexImage',{'Vector':uv},image=bpy.data.images.load(f+'_m.png'),extension='CLIP');g.image.colorspace_settings.name='Non-Color';r,w,b=s.n('SeparateColor',{0:g.outputs[0]}).outputs
        return s.mix(s.math('MULTIPLY',s.math('MULTIPLY',t.outputs[1],ft),k),c,t.outputs[0]),s.math('MULTIPLY',r,ft),s.math('MULTIPLY',w,ft),s.math('MULTIPLY',b,ft)
    def bump(s,h,st=.3,dist=.002,normal=None):
        i={'Height':h,'Strength':st,'Distance':dist}
        if normal is not None:i['Normal']=normal
        return s.n('Bump',i).outputs[0]
    def done(s,sh,disp=None):
        s.set(s.out,'Surface',sh)
        if disp is not None:s.set(s.out,'Displacement',disp)
        return s.m
    def bsdf(s,**i):
        return s.n('BsdfPrincipled',{k.replace('_',' '):v for k,v in i.items()})
def skin(name,o):
    s=N(name);p=s.pos();tx=s.n('TexImage',image=img(o.get('skin','skin_young_caucasian_female2.jpg')))
    c=tx.outputs[0]
    if 'sat' in o:c=s.n('HueSaturation',{'Saturation':o['sat'],'Value':o.get('val',1.),'Color':c}).outputs[0]
    c=s.mix(1,c,col(o.get('tone','#f0c8a8')),'MULTIPLY')
    c=s.mix(o.get('blotch',.35),c,s.mix(1,c,s.ramp(s.noise(9,6,.6,p),(.3,'#c88878'),(.7,'#fff2e4')),'MULTIPLY'))
    pore=s.n('TexVoronoi',{'Scale':260,'Vector':p},feature='DISTANCE_TO_EDGE').outputs[0];fine=s.noise(90,8,.65,p)
    h=s.math('ADD',s.math('MULTIPLY',s.ramp(pore,(0,0.),(.12,1.)),.35),fine)
    sp=s.ramp(s.noise(34,3,.5,p),(.66,0.),(.72,1.));c=s.mix(s.math('MULTIPLY',sp,o.get('spots',.12)),c,'#4a2418')
    if 'extra' in o:c=o['extra'](s,p,c)
    cut=wet=None
    if 'map' in o:
        c,cut,wet,hh=s.overlay(c,o['map'],front=o.get('front',(.05,.3)));h=s.math('ADD',h,s.math('MULTIPLY',hh,6.))
    b=s.bsdf(Base_Color=c,Roughness=s.ramp(s.noise(20,4,.6,p),(.3,o.get('rough',.42)-.06),(.7,o.get('rough',.42)+.1)),Normal=s.bump(h,o.get('bump',.16),.0012))
    b.inputs['Subsurface Weight'].default_value=o.get('sss',.18);b.inputs['Subsurface Radius'].default_value=(1,.35,.18);b.inputs['Subsurface Scale'].default_value=.008
    b.inputs['Coat Weight'].default_value=o.get('coat',.06);b.inputs['Coat Roughness'].default_value=.35
    if wet is not None:
        q=b.inputs['Roughness'].links[0].from_socket;s.set(b,'Roughness',s.mix(wet,q,.12));s.set(b,'Coat Weight',s.mix(wet,o.get('coat',.06),.9));s.set(b,'Alpha',s.math('SUBTRACT',1.,cut,clamp=True))
    if 'glow' in o:o['glow'](s,p,b)
    return s.done(b)
def card(name,tx,dye,rough=.5,alpha=1,cut=None):  # brows and lashes: pictures on thin cards
    s=N(name);t=s.n('TexImage',image=img(tx));b=s.bsdf(Base_Color=s.mix(1,t.outputs[0],col(dye),'MULTIPLY'),Roughness=rough);s.set(b,'Alpha',s.math('MULTIPLY',t.outputs[1],alpha));return s.done(b)
def cloth(name,a,b=None,pat=None,sc=1,rough=.85,weave=900,wst=.25,worn=.35,sheen=.25,metal=0,stain=None,wr=.0,nm=None,tex=None,coat=0,bmap=None,pos=None,alpha=None,rag=None):
    """woven cloth. pat: stripe column check dots houndst. stain=(colour,amount)"""
    s=N(name);p=s.pos();sx=s.n('SeparateXYZ',{0:p});x,y,z=sx.outputs
    c=col(a)
    if tex:c=s.mix(1,s.n('TexImage',image=img(tex)).outputs[0],col(a),'MULTIPLY')
    if pat:
        if pat=='stripe':f=s.math('GREATER_THAN',s.math('FRACT',s.math('MULTIPLY',z,sc)),.5)
        elif pat=='column':f=s.math('GREATER_THAN',s.math('FRACT',s.math('MULTIPLY',x,sc)),.5)
        elif pat=='check':f=s.math('MULTIPLY',s.math('ADD',s.math('GREATER_THAN',s.math('FRACT',s.math('MULTIPLY',z,sc)),.55),s.math('GREATER_THAN',s.math('FRACT',s.math('MULTIPLY',x,sc)),.55)),.5)
        elif pat=='dots':
            v=s.n('TexVoronoi',{'Scale':sc,'Vector':p,'Randomness':0.});f=s.math('LESS_THAN',v.outputs[0],.22)
        elif pat=='specks':
            v=s.n('TexVoronoi',{'Scale':sc,'Vector':p});f=s.math('LESS_THAN',v.outputs[0],.25)
        c=s.mix(f,c,col(b))
    c=s.mix(worn,c,s.mix(1,c,s.ramp(s.noise(7,7,.62,p),(.3,'#6a6260'),(.68,'#ffffff')),'MULTIPLY'))
    if stain:
        for q in (stain if isinstance(stain,list) else [stain]):
            sc2=q[2] if len(q)>2 else 5;f=s.ramp(s.noise(sc2,5,.6,p,.6),(1-q[1],0.),(1-q[1]+.05,1.));c=s.mix(f,c,col(q[0]))
    cut=wet=None
    if bmap:c,cut,wet,_=s.overlay(c,bmap,'rest',(-3,3,-8,6),front=(.0,.15))
    if pos:c,cut,wet,_=s.overlay(c,pos)
    wv=s.math('MULTIPLY',s.math('SINE',s.math('MULTIPLY',x,weave*3)),s.math('SINE',s.math('MULTIPLY',z,weave*3)));fz=s.noise(160,5,.7,p)
    n=None
    if nm:
        q=s.n('NormalMap',{'Color':s.n('TexImage',image=img(nm,True)).outputs[0],'Strength':1.0});n=q.outputs[0]
    nn=s.bump(s.math('ADD',s.math('MULTIPLY',wv,.10),fz),wst,.0008,n)
    if wr:nn=s.bump(s.noise(5,6,.5,p,1.2),wr,.03,nn)
    b=s.bsdf(Base_Color=c,Roughness=rough,Metallic=metal,Normal=nn);b.inputs['Sheen Weight'].default_value=sheen;b.inputs['Sheen Roughness'].default_value=.5;b.inputs['Coat Weight'].default_value=coat
    if wet is not None:s.set(b,'Roughness',s.mix(wet,rough,.3));s.set(b,'Alpha',s.math('SUBTRACT',1.,cut,clamp=True))
    if rag:  # torn holes and hem: (scale, amount, height where it gets torn, how far)
        t=s.noise(rag[0],6,.65,p,.8)
        if len(rag)>2:t=s.math('SUBTRACT',t,s.math('MULTIPLY',s.math('DIVIDE',s.math('SUBTRACT',rag[2],z),rag[3],clamp=True),.45))
        s.set(b,'Alpha',s.math('GREATER_THAN',t,rag[1]))
    if alpha:s.set(b,'Alpha',alpha(s,p))
    return s.done(b)
def plain(name,c,rough=.5,metal=0,bump=.1,bs=40,emit=None,es=1,coat=0,trans=0,grime=0,ior=1.45):
    s=N(name);tc=s.n('TexCoord').outputs['Object'];k=col(c)
    if grime:k=s.mix(s.ramp(s.noise(6,7,.65,tc),(.4,0.),(.7,float(grime))),k,'#140c08')
    b=s.bsdf(Base_Color=k,Roughness=rough,Metallic=metal)
    if bump:s.set(b,'Normal',s.bump(s.noise(bs,6,.6,tc),bump,.002))
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Transmission Weight'].default_value=trans;b.inputs['IOR'].default_value=ior
    if emit:b.inputs['Emission Color'].default_value=col(emit);b.inputs['Emission Strength'].default_value=es
    return s.done(b)
