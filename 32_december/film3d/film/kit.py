# building blocks for the places: boxes, pipes, doors, signs; materials use world positions
from parts import *
FB='/tmp/film3d/ep3/fonts/'
import os
SETC=[None]
def C():return SETC[0] or bpy.context.scene.collection
MC={}
def mc(f):
    def g(*a,**k):
        key=(f.__name__,a,tuple(sorted(k.items())))
        if key not in MC:MC[key]=f(*a,**k)
        return MC[key]
    return g
class G(N):
    def wp(s,sc=(1,1,1),off=(0,0,0)):
        q=s.n('Mapping',{'Vector':s.n('NewGeometry').outputs['Position']});q.inputs['Scale'].default_value=sc;q.inputs['Location'].default_value=off;return q.outputs[0]
@mc
def wall_(a,b='#1a120c',rough=.85,dirt=.6,sc=1.,peel=None,bump=.35,wet=0):
    """plaster with stains that run down and chips"""
    s=G('wall');p=s.wp();c=s.mix(s.ramp(s.noise(1.7*sc,5,.62,p),(.35,0.),(.72,float(dirt))),col(a),col(b));st=s.noise(1,4,.6,s.wp((9*sc,9*sc,.7*sc)));c=s.mix(s.ramp(st,(.52,0.),(.75,dirt*.8)),c,col(b));h=s.noise(26*sc,4,.6,p)
    if peel:
        q=s.noise(2.3*sc,5,.6,p,.5);k=s.ramp(q,(.57,0.),(.585,1.));c=s.mix(k,c,s.mix(s.noise(40,3,.6,p),col(peel),s.mix(.5,col(peel),'#ffffff')));h=s.math('SUBTRACT',h,s.math('MULTIPLY',k,2.))
    b=s.bsdf(Base_Color=c,Roughness=s.ramp(st,(.4,rough),(.75,max(.08,rough-.3-wet*.4))),Normal=s.bump(h,bump,.01));return s.done(b)
@mc
def wood(a,b='#0c0502',rough=.45,axis='z',sc=1.,plank=0,coat=.2,worn=.4):
    s=G('wood');sq=dict(z=(14,14,.9),x=(.9,14,14),y=(14,.9,14))[axis];g=s.noise(1.4*sc,5,.65,s.wp(sq),1.2);f=s.noise(6*sc,3,.6,s.wp(tuple(3*x for x in sq)));c=s.mix(s.ramp(g,(.3,0.),(.7,1.)),s.mix(.55,col(a),col(b)),col(a));c=s.mix(s.math('MULTIPLY',f,.35),c,col(b));c=s.mix(s.ramp(s.noise(2.2,4,.6,s.wp()),(.45,0.),(.75,float(worn))),c,col(b));h=s.math('ADD',g,s.math('MULTIPLY',f,.5))
    if plank:
        x,y,z=s.n('SeparateXYZ',{0:s.wp()}).outputs;u=dict(z=s.math('ADD',x,y),x=y,y=x)[axis];fr=s.math('FRACT',s.math('MULTIPLY',u,1/plank));gp=s.math('LESS_THAN',s.math('ABSOLUTE',s.math('SUBTRACT',fr,.5)),.485);idn=s.n('TexWhiteNoise',{'W':s.math('FLOOR',s.math('MULTIPLY',u,1/plank))},noise_dimensions='1D').outputs[0];c=s.mix(s.math('MULTIPLY',idn,.45),c,s.mix(.5,col(a),col(b)));c=s.mix(gp,col('#050302'),c);h=s.math('ADD',h,s.math('MULTIPLY',gp,2.))
    b=s.bsdf(Base_Color=c,Roughness=s.ramp(f,(.3,rough),(.8,min(1,rough+.25))),Normal=s.bump(h,.3,.004));b.inputs['Coat Weight'].default_value=coat;return s.done(b)
@mc
def metal(a='#8a8f96',rust=.3,rough=.35,rc='#4a1e0c',brush=0,bump=.15,met=1.):
    s=G('metal');p=s.wp();k=s.ramp(s.noise(5,6,.68,p),(.66-rust*.35,0.),(.74-rust*.3,1.)) if rust else 0.;c=s.mix(k,col(a),s.mix(s.noise(22,3,.6,p),col(rc),s.mix(.4,col(rc),'#a05020'))) if rust else col(a);n=s.noise(60,3,.6,s.wp((1,1,30)) if brush else p)
    b=s.bsdf(Base_Color=c,Roughness=s.mix(k,s.ramp(n,(.3,rough),(.7,min(1,rough+.15))),.85) if rust else rough,Normal=s.bump(n,bump,.002));s.set(b,'Metallic',s.math('SUBTRACT',met,s.math('MULTIPLY',k,met)) if rust else met);return s.done(b)
@mc
def carpet(a,b=None,sc=6,worn=.5):
    s=G('carpet');p=s.wp();c=col(a)
    if b:
        v=s.n('TexVoronoi',{'Scale':sc,'Vector':p,'Randomness':0.});c=s.mix(s.ramp(v.outputs[0],(.20,1.),(.24,0.)),col(a),col(b));v2=s.n('TexVoronoi',{'Scale':sc*2,'Vector':p,'Randomness':0.});c=s.mix(s.ramp(v2.outputs[0],(.07,1.),(.09,0.)),c,col(b))
    c=s.mix(s.ramp(s.noise(1.6,5,.65,p),(.42,0.),(.72,float(worn))),c,col('#0a0605'));f=s.noise(170,2,.6,p);c=s.mix(.3,c,s.mix(1,c,s.ramp(f,(.3,.2),(.7,1.)),'MULTIPLY'));b_=s.bsdf(Base_Color=c,Roughness=.95,Normal=s.bump(f,.7,.006));b_.inputs['Sheen Weight'].default_value=.25;return s.done(b_)
@mc
def tiles(a,b,size=.3,gap=.02,rough=.2,grout='#0c0c0c',dirt=.5,face='xy',checker=1,sz2=None,off=0):
    s=G('tiles');x,y,z=s.n('SeparateXYZ',{0:s.wp()}).outputs;u,v=dict(xy=(x,y),xz=(x,z),yz=(y,z),wall=(s.math('ADD',x,y),z))[face];size2=sz2 or size;v_=s.math('MULTIPLY',v,1/size2);u_=s.math('MULTIPLY',u,1/size)
    if off:u_=s.math('ADD',u_,s.math('MULTIPLY',s.math('FLOORED_MODULO',s.math('FLOOR',v_),2),.5))
    iu,iv=s.math('FLOOR',u_),s.math('FLOOR',v_);ck=s.math('FLOORED_MODULO',s.math('ADD',iu,iv),2);r=s.n('TexWhiteNoise',{'Vector':s.n('CombineXYZ',{0:iu,1:iv}).outputs[0]}).outputs[0];c=s.mix(ck,col(a),col(b)) if checker else s.mix(r,col(a),col(b));c=s.mix(s.math('MULTIPLY',r,.25),c,col('#000000'))
    d=lambda q,sz:s.math('MULTIPLY',s.math('SUBTRACT',.5,s.math('ABSOLUTE',s.math('SUBTRACT',s.math('FRACT',q),.5))),sz);e=s.math('MINIMUM',d(u_,size),d(v_,size2));g=s.ramp(s.math('MULTIPLY',e,1/gap),(.25,0.),(.45,1.));dr=s.ramp(s.noise(1.5,5,.65,s.wp()),(.42,0.),(.75,float(dirt)));c=s.mix(dr,c,col('#140d08'));c=s.mix(g,col(grout),c)
    b_=s.bsdf(Base_Color=c,Roughness=s.mix(g,.9,s.mix(dr,rough,min(1,rough+.35))),Normal=s.bump(s.math('ADD',g,s.math('MULTIPLY',s.noise(8,3,.6,s.wp()),.15)),.5,.004));return s.done(b_)
@mc
def brick(a,b,mort='#2a2622',sc=1.,face='wall',dirt=.5):
    s=G('brick');x,y,z=s.n('SeparateXYZ',{0:s.wp()}).outputs;vec=s.n('CombineXYZ',{0:dict(wall=s.math('ADD',x,y),xz=x,yz=y)[face],1:z}).outputs[0];t=s.n('TexBrick',{'Vector':vec,'Color1':col(a),'Color2':col(b),'Mortar':col(mort),'Scale':4*sc,'Mortar Size':.018,'Bias':-.2,'Brick Width':.9,'Row Height':.3});n=s.noise(20,4,.65,s.wp());c=s.mix(.5,t.outputs[0],s.mix(1,t.outputs[0],s.ramp(n,(.3,.25),(.7,1.)),'MULTIPLY'));c=s.mix(s.ramp(s.noise(1.1,4,.6,s.wp()),(.42,0.),(.75,float(dirt))),c,col('#0a0806'));b_=s.bsdf(Base_Color=c,Roughness=.9,Normal=s.bump(s.math('SUBTRACT',s.math('MULTIPLY',n,.4),t.outputs[1]),.7,.01));return s.done(b_)
@mc
def concrete(a='#4a4a48',wet=.0,crack=.5,rough=.85):
    s=G('conc');p=s.wp();n=s.noise(2.2,6,.65,p);c=s.mix(s.ramp(n,(.3,0.),(.75,1.)),s.mix(.55,col(a),'#000000'),col(a));ck=s.n('TexVoronoi',{'Scale':1.1,'Vector':s.n('VectorMath',{0:p,1:s.n('TexNoise',{'Scale':3.,'Detail':3.,'Vector':p}).outputs[1]},operation='ADD').outputs[0]},feature='DISTANCE_TO_EDGE').outputs[0];k=s.ramp(ck,(.0,float(crack)),(.018,0.));c=s.mix(k,c,col('#050505'));w=s.ramp(s.noise(.8,3,.5,p),(.5,0.),(.56,float(wet)));c=s.mix(s.math('MULTIPLY',w,.6),c,col('#050608'));b=s.bsdf(Base_Color=c,Roughness=s.mix(w,rough,.06),Normal=s.bump(s.math('SUBTRACT',s.math('MULTIPLY',s.noise(30,4,.6,p),s.math('SUBTRACT',1,w)),k),.3,.006));return s.done(b)
@mc
def paint(c,rough=.35,coat=.3,dirt=.3,metallic=0.):
    s=G('paint');p=s.wp();k=s.mix(s.ramp(s.noise(3.5,5,.65,p),(.45,0.),(.75,float(dirt))),col(c),col('#0a0604'));b=s.bsdf(Base_Color=k,Roughness=rough,Metallic=metallic,Normal=s.bump(s.noise(35,3,.6,p),.08,.003));b.inputs['Coat Weight'].default_value=coat;return s.done(b)
@mc
def glow(c,e=5.,name='glow'):
    s=G(name);return s.done(s.n('Emission',{0:col(c),1:e}))
@mc
def mirror(rough=.02,dirt=.4,c='#c8ccd0'):
    s=G('mirror');p=s.wp();k=s.ramp(s.noise(3,6,.7,p),(.5,0.),(.8,float(dirt)));b=s.bsdf(Base_Color=s.mix(k,col(c),col('#0a0a0a')),Metallic=1.,Roughness=s.mix(k,rough,.5));return s.done(b)
@mc
def glassy(c='#dfe8ee',rough=.03,mix=.12):
    s=G('glassy');g=s.n('BsdfGlossy',{0:col(c),'Roughness':rough});t=s.n('BsdfTransparent',{0:col(c)});return s.done(s.n('MixShader',{0:mix,1:t,2:g}))
@mc
def pic(f,rough=.6,emit=0.,alpha=False,tint='#ffffff',coat=0.):
    """picture on a flat card (uses its uv)"""
    s=G('pic');t=s.n('TexImage',image=bpy.data.images.load(f,check_existing=True));c=s.mix(1,t.outputs[0],col(tint),'MULTIPLY');b=s.bsdf(Base_Color=c,Roughness=rough);b.inputs['Coat Weight'].default_value=coat
    if emit:s.set(b,'Emission Color',c);b.inputs['Emission Strength'].default_value=emit
    if alpha:s.set(b,'Alpha',t.outputs[1])
    return s.done(b)
# ---- shapes
def box(c,size,mat,bev=.0,rot=None,name='box',seg=2):
    b=bmesh.new();bmesh.ops.create_cube(b,size=1);bmesh.ops.scale(b,vec=size,verts=b.verts)
    if bev:bmesh.ops.bevel(b,geom=b.edges[:],offset=min(bev,min(size)*.49),segments=seg,profile=.5,affect='EDGES')
    m=bpy.data.meshes.new(name);b.to_mesh(m);b.free();o=bpy.data.objects.new(name,m);C().objects.link(o);o.location=c
    if rot:o.rotation_euler=[math.radians(a) for a in rot]
    m.materials.append(mat);return o
def cyl(c,r,h,mat,axis='z',n=32,r2=None,bev=0,name='cyl'):
    b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if bev:bmesh.ops.bevel(b,geom=[e for e in b.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.9],offset=bev,segments=2,affect='EDGES')
    m=bpy.data.meshes.new(name);b.to_mesh(m);b.free()
    for p in m.polygons:p.use_smooth=len(p.vertices)==4
    o=bpy.data.objects.new(name,m);C().objects.link(o);o.location=c;o.rotation_euler=dict(z=(0,0,0),x=(0,1.5708,0),y=(1.5708,0,0))[axis];m.materials.append(mat);return o
def quad(P,mat,name='quad',uv=((0,0),(1,0),(1,1),(0,1))):
    return mesh(name,P,[(0,1,2,3)],uv,[[0,1,2,3]],mat,C(),0,False)
def card(c,w,h,nrm,mat,up=(0,0,1),name='card'):
    o=mesh(name,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],[[0,1,2,3]],mat,C(),0,False);return orient(o,c,nrm,up)
def rod(pts,r,mat,n=0,cyc=False,res=4):return tube('rod',pts,r,mat,C(),n,cyc,res)
def turn(prof,mat,c,rot=None,n=40,sub=0,name='turn'):return lathe(name,prof,mat,C(),c,rot,n,sub)
def text(s,size,mat,p,nrm,font='BalooCap.ttf',ext=.001,up=(0,0,1)):return letters(s,size,mat,C(),p,nrm,FB+font,ext,up)
def inst(o,loc,rot=(0,0,0),sc=1.):
    q=o.copy();C().objects.link(q);q.location=loc;q.rotation_euler=[math.radians(a) for a in rot];q.scale=(sc,)*3 if np.isscalar(sc) else sc;return q
def lamp(p,c,e,r=.05,soft=None):
    l=bpy.data.lights.new('pt','POINT');l.color=col(c)[:3];l.energy=e;l.shadow_soft_size=r;o=bpy.data.objects.new('pt',l);C().objects.link(o);o.location=p;o.visible_camera=False;o['nocam']=1;o.visible_glossy=False;return o
def alight(p,t,c,e,sz=.5,sy=None):
    o=area(p,t,c,e,sz);
    if sy:o.data.shape='RECTANGLE';o.data.size_y=sy
    if SETC[0]:
        bpy.context.scene.collection.objects.unlink(o);C().objects.link(o)
    o.visible_camera=False;o['nocam']=1;return o
def spot(p,t,c,e,ang=40,blend=.5,r=.05):
    l=bpy.data.lights.new('sp','SPOT');l.color=col(c)[:3];l.energy=e;l.spot_size=math.radians(ang);l.spot_blend=blend;l.shadow_soft_size=r;o=bpy.data.objects.new('sp',l);C().objects.link(o);o.location=p;o.visible_camera=False;o['nocam']=1;o.visible_glossy=False;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
def sheet(name,w,h,draw,k=1):
    """make a picture with PIL and give its path"""
    f=TX+name+'.png'
    if not os.path.exists(f):
        im=Image.new('RGBA',(w*k,h*k),(0,0,0,0));draw(im,ImageDraw.Draw(im));im.save(f)
    return f
from PIL import Image,ImageDraw,ImageFont,ImageFilter
TX='/tmp/film3d/b3/stex/';os.makedirs(TX,exist_ok=True)
def fnt(n,s):return ImageFont.truetype(FB+n,s)
def old(im,seed=1,a=.5,c=(60,36,16)):
    """age a paper picture"""
    r=np.random.default_rng(seed);A=np.asarray(im.convert('RGBA'),float).copy();h,w=A.shape[:2];n=np.zeros((h,w))
    for k,q in ((6,.5),(18,.3),(60,.2)):n+=np.asarray(Image.fromarray((r.random((max(2,h*k//max(h,w)),max(2,w*k//max(h,w))))*255).astype(np.uint8)).resize((w,h),3),float)/255*q
    k=np.clip((n-.45)*3,0,1)[...,None]*a;A[...,:3]=A[...,:3]*(1-k)+np.array(c)*k;return Image.fromarray(A.clip(0,255).astype(np.uint8),'RGBA')
