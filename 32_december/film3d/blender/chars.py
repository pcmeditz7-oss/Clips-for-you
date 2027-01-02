from parts import *
SK=dict(m='skin_young_caucasian_male.jpg',f='skin_young_caucasian_female2.jpg',mid='skin_middleage_caucasian_male.jpg',old='skin_old_caucasian_male.jpg')
CH={}
PM=[]
def char(f):CH[f.__name__]=f;return f
def base(o,expr='calm',pose=None):return Person(o,pose,expr)
def finish(s,sk,iris='#4a2a14',brow=('eyebrow008','#140d0a',.9),g=(0,0),eye=None,lash='eyelashes02',body=True,cut=None):
    s.body(skin(s.name+'sk',sk),1,cut);s.eyes(eye or eyemat(s.name+'e',iris),g);s.mouth()
    if brow:s.brows(brow[0],brow[1],brow[2],lash)
    return s
# ---- hair tools
def hair(s,mask,n,L,flow,c='#120c0a',rad=.00028,nseg=10,lift=.006,stiff=.5,clump=0,jit=.02,gap=.002,crl=None,mat=None,name='hair',Lf=None,rough=.28,grey=0,wet=0,keep=None):
    sc=getattr(s,'sc',None)
    if sc is None:
        k=(HEADW+NECKW>.3)[BQ].all(1)&(BQ<NB).all(1);s.sc=sc=Scalp(s.B,BQ[k])
    P,nn=sc.roots(mask*(SKIN_V),n);l=L*(.75+.35*RNG.random(n))
    if Lf is not None:l=l*Lf((P-s.hp(*HC))/.1)
    S=grow(sc,P,nn,flow,l,nseg,lift,stiff,clump,jit,gap)
    if crl:S=curl(S,*crl)
    if keep:S=[q for q in S if keep(q)]
    return strands(name,S,rad,mat or hairmat(s.name+name,c,rough,grey=grey,wet=wet),s.coll)
def U3(*v):return np.array(v,float)
def down_flow(s,front=0,out=.0,part=0):
    """long hair: from the parting over the skull, then straight down"""
    hc=s.hp(*HC)
    def f(p,t,i):
        r=(p-hc)/.1;sd=1 if r[0]>part else -1;top=np.clip((r[2]-.35)/.6,0,1);side=np.array([sd*1.,.35-.5*front,-.35]);dn=np.array([sd*out*(1-t),0.,-1.]);return side*top+dn*(1-top)
    return f
def beard(s,mat,n,L,low=6.1,cheek=6.95,tash=True,lips=True,only=None,rad=.00022,crl=None,clump=0):
    """chin, jaw and lip hair"""
    a=np.abs(RX);m=np.zeros(NV)
    jaw=(HEADW>.3)&SKIN_V&(RZ>.3)&(RY<6.98)&(RY>low);line=np.interp(a,[0,.25,.4,.55,.75,.85],[6.5,6.5,6.62,6.72,6.95,7.2])
    m=np.clip((line-RY)/.08+.5,0,1)*jaw
    if tash:m=np.maximum(m,np.clip(1-np.abs(RY-6.79-.0*a+a*.25)/.075,0,1)*(a<.34)*(RZ>1.25)*SKIN_V)
    if lips:m*=~((np.abs(RY-6.63)<.1)&(a<.3)&(RZ>1.2))
    m*=~((RZ<1.28)&(a<.3)&(RY>6.5)&(RZ>.6)&(RY<6.8))  # nothing inside the mouth
    if only is not None:m*=only
    def f(p,t,i):
        r=p-s.hp(0,6.6,.9);return np.array([r[0]*2.2,-.35,-1.])
    return hair(s,m,n,L,f,mat=mat,name='beard',rad=rad,stiff=.35,lift=.004,jit=.09,crl=crl,clump=clump,nseg=7)
def glasses(s,c='#101014',r=.0235,w=.0016,sq=0,tint=None,y=7.27,dz=.012,metal=0):
    m=plain('frame',c,.25,metal,0,coat=.5);L=N('lens');g=L.n('BsdfGlass' if False else 'BsdfTransparent',{0:col('#f4f8ff')});gl=L.n('BsdfGlossy',{'Roughness':.03});fr=L.math('ADD',L.math('MULTIPLY',L.n('Fresnel',{'IOR':1.3}).outputs[0],.22),.001);mx=L.n('MixShader',{0:fr,1:g,2:gl});lm=L.done(mx)
    yf=min(s.ec[0][0][1],s.ec[1][0][1])-s.ec[0][1]-dz
    for i in (0,1):
        cx,_,cz=s.ec[i][0];p=[(cx+math.copysign(abs(math.cos(a))**(1-sq*.5),math.cos(a))*r,yf+abs(math.cos(a)*r*.12),cz-.002+math.copysign(abs(math.sin(a))**(1-sq*.5),math.sin(a))*r*(1-.12*sq)) for a in np.linspace(0,2*math.pi,40,endpoint=False)];tube('rim',p,w,m,s.coll,n=0,cyc=True)
        d=ball('lens',(cx,yf,cz-.002),r,lm,(1,.06,1),32,s.coll);sg=1 if cx>0 else -1;e=s.hp(sg*.86,7.3,.42);tube('arm',[(cx+sg*r,yf+.002,cz+.006),(cx+sg*(r+.008),yf+.012,cz+.006),(e[0]+sg*.004,(yf+e[1])/2,cz+.004),(e[0],e[1],e[2])],w*.9,m,s.coll)
    a,b=s.ec[0][0],s.ec[1][0];x0,x1=min(a[0],b[0])+r,max(a[0],b[0])-r;tube('br',[(x0,yf,a[2]+.004),((x0+x1)/2,yf-.003,a[2]+.009),(x1,yf,a[2]+.004)],w,m,s.coll)
ARMW=bw('upperarm|lowerarm|shoulder|clavicle');HANDW=bw('wrist|finger|metacarpal')
def torso(s,y0,neck=.72,arms=True,v=0,vw=.5,open_=None):
    """verts of a top from height y0 up to the neckline. neck = radius of the neck hole, v = depth of a V in front, open_ = half width left open in front"""
    nr=np.hypot(RX,(RZ-.12)*.95);k=SKIN_V&(HEADW<.2)&~((nr<neck)&(RY>5.0))&((RY>y0)|(ARMW>.3))
    k&=(HANDW<.45) if arms is True else ((ARMW<.55)|(RY>5.0)&(np.abs(RX)<1.9))&(HANDW<.05)&(bw('lowerarm')<.05)
    if arms=='none':k&=RY>y0
    if v:k&=~((RZ>.3)&(RY>5.6-v)&(np.abs(RX)<(RY-(5.6-v))/v*vw*1.0+.02))
    if open_ is not None:k&=~((RZ>.1)&(np.abs(RX)<open_))
    return k
def buttons(s,S,pts,mat,r=.008,d=None):
    for x,z in pts:
        h,n=S.front(x,z)
        if h is None:continue
        o=lathe('btn',[(0,r*.5),(r*.6,r*.45),(r*.9,r*.25),(r,0),(r*.9,-r*.2)],mat,s.coll,n=24);orient(o,h,n)
def wristband(s,sd='L'):
    e=s.jt('wrist.'+sd);a=s.jt('lowerarm02.'+sd);d=(e-a)/np.linalg.norm(e-a);k=np.linalg.norm(s.B[:NB].max(0)[2])/1.75;u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);v=np.cross(d,u);S=Surf([s.bod]);L=[]
    for t in np.linspace(0,6.283,28,endpoint=False):
        q=u*math.cos(t)+v*math.sin(t);c=e+d*.016*k;h,n=S.hit(c+q*.08,-q,.08);L.append(c+q*(.030*k if h is None else max(.018*k,np.linalg.norm(h-c)+.0035)))
    L=np.array(L)
    for _ in range(4):L=(np.roll(L,1,0)+2*L+np.roll(L,-1,0))/4
    m=plain('wb','#0a0a0c',.3,0,.1,coat=.4)
    for o in (-.004,0,.004):tube('wband',L+d*o,.0032,m,s.coll,0,True,res=3)
    h,n=S.hit(e+d*.016*k+np.array([0,-.09,.02]),(0,1,-.1),.15)
# ======================================================= the living
@char
def veer(o=None,name='veer',expr=None,sk=None,eye=None,hc='#24140c',pose=None,fin=None,tee='#8e1016',stub=9000):
    s=base(dict(name=name,sex='male',age=29,tall=.25,weight=-.05,race=dict(caucasian=.75,asian=.15,african=.1),shape={'chin/chin-width':.25,'chin/chin-bones':.35,'chin/chin-prominent':.2,'nose/nose-scale-horiz':-.25,'nose/nose-hump':.15,'eyes/lr-eye-scale':.15,'eyes/lr-eye-height2':-.15,'cheek/lr-cheek-volume':-.3,'cheek/lr-cheek-bones':.3,'head/head-oval':.3,'torso/torso-vshape':.35,'eyebrows/eyebrows-trans':-.2,**((o or {}).get('shape',{}))}),expr or {'eyebrows-left-inner-up':.15,'eyebrows-right-inner-up':.15,'mouth-corner-puller':.12,'eye-left-slit':.55,'eye-right-slit':.55,'eye-left-closure':.20,'eye-right-closure':.20},pose)
    lea=cloth('jacket','#17161a',rough=.36,sheen=0,wst=.08,worn=.5,wr=.35,coat=.25,nm='outfit_male_casualsuit05_normal.jpg');s.wear('male_casualsuit05',lea,comps=[0]);s.wear('male_casualsuit05',cloth('jeans','#1c222e',tex='outfit_male_casualsuit05_dye.jpg',nm='outfit_male_casualsuit05_normal.jpg',rough=.8),comps=[1])
    tee=cloth('tee',tee,worn=.3,wr=.25);t=s.shell(torso(s,.3,.78,'none'),.007,tee,'tee',14);s.wear('shoes04',cloth('sh','#9a9a9a',tex='outfit_shoes04.jpg',nm='outfit_shoes04_normal.jpg',rough=.45))
    S=Surf([t]);h,n=S.front(0,s.jt('neck01')[2]-.19);letters('FM',.07,cloth('pr','#e8dcc6',rough=.7),s.coll,h+np.array([0,-.004,0]),n,ext=.0006)
    fin(s) if fin else finish(s,sk or dict(skin=SK['m'],tone='#dcb592',sat=.88,rough=.42,bump=.2),'#3a4a22',('eyebrow008','#160d08',1),eye=eye)
    hh=s.hp(*HC)
    def fl(p,t,i):
        r=(p-hh)/.1;top=np.clip((r[2]-.45)/.35,0,1);k=.5+.5*math.sin(r[0]*9+r[1]*5);return np.array([.55+.5*k,-1.15-.4*k,.25-.9*t])*top+np.array([np.sign(r[0])*.1,.35,-1.])*(1-top)
    m=scalp(8.0,7.78,6.98,6.95,6.4)
    Lf=lambda r:np.interp(r[:,2],[-.6,.25,.55,.9],[.28,.42,1,1.15])
    hair(s,m,26000,.062,fl,hc,.00026,9,.016,.45,34,.06,Lf=Lf,rough=.3)
    # stubble
    beard(s,hairmat('stub','#1a100a'),stub,.0035,rad=.00013)
    # headphones round the neck
    nk=s.jt('neck01');blk=plain('hp','#0e0e11',.32,0,.05,coat=.3);red=plain('hpr','#a8121a',.3,0,0,coat=.6);pad=cloth('pad','#1a1a1e',rough=.5,sheen=0)
    c=nk+np.array([0,-.005,.03]);tube('band',[c+np.array([-.085,-.055,-.03]),c+np.array([-.095,.01,.012]),c+np.array([-.06,.075,.03]),c+np.array([0,.095,.034]),c+np.array([.06,.075,.03]),c+np.array([.095,.01,.012]),c+np.array([.085,-.055,-.03])],.0075,red,s.coll,40)
    for sg in (-1,1):
        q=c+np.array([sg*.082,-.088,-.055]);d=np.array([sg*.35,-1,.25]);
        for nm,pr,mt in (('cup',[(0,.016),(.026,.016),(.033,.01),(.035,0),(.033,-.01),(.0,-.012)],blk),('ring',[(0,.0175),(.018,.0175),(.019,.016),(.019,.012)],red),('pad',[(.0,-.01),(.022,-.012),(.032,-.014),(.036,-.022),(.032,-.03),(.02,-.03),(0,-.02)],pad)):orient(lathe(nm,pr,mt,s.coll,sub=1),q,d)
    return s

def skirt_(s,obs,z1,z0,mat,name='skirt',sim=True,gap=.012,flare=.3,folds=11,fold=.02,na=84,nz=32,pinr=.07,open_=None,frames=40,sub=1,solid=.0015,fn=None,cols=None,stiff=12,bend_=.3,mass=.25,sh=0,**k):
    V,F=radial(s,obs,z1,z0,na,nz,gap,flare,folds,fold,open_=open_,fn=fn);o=mesh(name,V,F,None,None,mat,s.coll);rest_ob(o,s.foot*.1)
    if sim:
        zt=V[:,2];pin=np.clip((zt-(z1-pinr*(z1-z0)))/(pinr*(z1-z0)+1e-6)*3,0,1);simulate(o,cols or obs,pin,frames,mass,stiff,bend_,sh=sh,**k)
    if solid:m=o.modifiers.new('sol','SOLIDIFY');m.thickness=solid
    if sub:m=o.modifiers.new('sub','SUBSURF');m.levels=m.render_levels=sub
    return o
def legs_body(s):
    """plain body used only as a stand-in for cloth to fall on"""
    k=((ARMW<.5)&(HANDW<.05))[BQ].all(1)&SKIN_V[BQ].all(1);o=mesh('stand',s.B,BQ[k],coll=s.coll);clean(o);return o
def drop(o):bpy.data.objects.remove(o,do_unlink=True)
@char
def myra():
    s=base(dict(name='myra',sex='female',age=25,tall=.2,weight=-.3,race=dict(caucasian=.7,asian=.25,african=.05),shape={'torso/torso-scale-horiz':-.45,'torso/torso-vshape':-.5,'forehead/forehead-scale-vert':-.35,'eyes/lr-eye-scale':.55,'eyes/lr-eye-corner2':.35,'nose/nose-scale-horiz':-.5,'nose/nose-width3':-.4,'nose/nose-point':.25,'mouth/mouth-lowerlip-volume':.55,'mouth/mouth-upperlip-volume':.45,'mouth/mouth-scale-horiz':-.15,'chin/chin-width':-.45,'chin/chin-jaw-drop':-.3,'cheek/lr-cheek-bones':.45,'head/head-oval':.5}),{'eye-left-slit':.45,'eye-right-slit':.45,'eye-left-closure':.13,'eye-right-closure':.13,'mouth-corner-puller':.1})
    def lip(n,p,c):
        sx=n.n('SeparateXYZ',{0:p}).outputs;e=n.math('ADD',n.math('POWER',n.math('DIVIDE',sx[0],.0262),2),n.math('POWER',n.math('DIVIDE',n.math('SUBTRACT',sx[2],.6635),.0098),2));f=n.math('MULTIPLY',n.ramp(e,(.75,1.),(1.25,0.)),n.math('LESS_THAN',sx[1],-.13));c=n.mix(n.math('MULTIPLY',f,.82),c,col('#8e0c1e'));ey=n.math('SUBTRACT',n.math('ABSOLUTE',sx[0]),.0308);q=n.math('ADD',n.math('POWER',n.math('DIVIDE',ey,.021),2),n.math('POWER',n.math('DIVIDE',n.math('SUBTRACT',sx[2],.7325),.0125),2));return n.mix(n.math('MULTIPLY',n.math('MULTIPLY',n.ramp(q,(.3,1.),(1.2,0.)),.55),n.math('LESS_THAN',sx[1],-.1)),c,col('#2a1a24'))
    s.body(skin('mysk',dict(tone='#ecc8a8',sat=.88,rough=.36,bump=.1,extra=lip,spots=.02,blotch=.2)),1);s.eyes(eyemat('mye','#3a5a72',.12),(0,0));s.mouth();s.brows('eyebrow001','#0e0908',1,'eyelashes04')
    sil=N('seq');p=sil.pos();v=sil.n('TexVoronoi',{'Scale':330,'Vector':p});nn=sil.n('Bump',{'Height':v.outputs[0],'Strength':.9,'Distance':.002}).outputs[0];sep=sil.n('SeparateColor',{0:v.outputs[1]}).outputs;c=sil.mix(sep[0],col('#7c8290'),col('#e8ecf4'));nm=sil.n('VectorMath',{0:nn,1:sil.n('VectorMath',{0:v.outputs[1],3:.42},operation='SCALE').outputs[0]},operation='ADD').outputs[0];b=sil.bsdf(Base_Color=c,Metallic=.85,Roughness=.24,Normal=nm);silv=sil.done(b)
    top=s.shell(torso(s,.4,.8)&(RY<5.05)&~((RZ>.9)&(RY>4.62+np.abs(RX)*.55)),.004,silv,'top',6)
    st=legs_body(s);z1=s.jt('spine03')[2]+.02;sk=skirt_(s,[st],z1,.03,silv,'gown',gap=.006,flare=.32,folds=7,fold=.03,nz=46,na=96,frames=45,bend_=.15);drop(st);s.wear('shoes01',silv)
    hh=s.hp(*HC);blk=hairmat('bob','#0a0707',.2,.12)
    fl=drape(hh,0,.2,.10)
    a=np.degrees(np.arctan2(np.abs(RX),RZ-HC[2]));m=scalp(8.05,7.8,7.1,6.9,6.25)
    zc=s.hp(0,6.38,0)[2]
    def cut(q):
        q[:,2]=np.maximum(q[:,2],zc+RNG.random()*.004);return True
    def fr(p,t,i):r=(p-hh)/.1;return np.array([r[0]*.12,-1.2*(r[2]>.72)-.05,-1.]) 
    bang=(a<50)*(RY>7.9)*SKIN_V
    zb=s.hp(0,7.5,0)[2]
    hair(s,m*(~((a<48)&(RY<8.18))),30000,.24,fl,mat=blk,rad=.00028,nseg=18,lift=.012,stiff=.05,jit=.008,clump=70,keep=cut)
    def cut2(q):
        q[:,2]=np.maximum(q[:,2],zb+RNG.random()*.003);return True
    hair(s,np.clip(scalp(8.0,7.8)*(a<56)*(RY<8.42),0,1),9000,.085,fr,mat=blk,rad=.00027,nseg=11,lift=.01,stiff=.1,jit=.01,clump=50,keep=cut2,name='bang')
    hp=plain('hoop','#d8dce4',.12,1,0)
    for sg in (-1,1):
        e=s.hp(sg*.84,6.93,.38);tube('hoop',[e+np.array([0,math.sin(k)*.02,-.021+math.cos(k)*.021]) for k in np.linspace(0,6.283,30,endpoint=False)],.0013,hp,s.coll,0,True)
    S=Surf([s.bod]);ch=[]
    for u in np.linspace(-1,1,25):
        h,n=S.front(u*.052,s.jt('neck01')[2]-.012-.055*(1-u*u));
        if h is not None:ch.append(h+n*.0015)
    if len(ch)>5:
        tube('chain',ch,.0008,plain('gold','#d8a848',.2,1,0),s.coll,60);h=ch[len(ch)//2];ball('ruby',h+np.array([0,-.003,-.007]),.006,plain('ruby','#b00818',.05,0,0,coat=1),(1,.6,1.2),24,s.coll)
    return s
@char
def kartik():
    s=base(dict(name='kartik',sex='male',age=30,weight=.55,tall=.05,shape={'chin/chin-width':.3,'cheek/lr-cheek-volume':.4,'nose/nose-scale-horiz':.3,'head/head-round':.4,'eyes/lr-eye-scale':.2,'torso/torso-scale-horiz':.1}),{'mouth-corner-puller':.5,'mouth-parling':.1,'mouth-open':.06,'eye-left-slit':.42,'eye-right-slit':.42,'eyebrows-left-up':.25,'eyebrows-right-up':.25})
    s.wear('male_casualsuit05',cloth('jeans','#8a8070',tex='outfit_male_casualsuit05_dye.jpg',nm='outfit_male_casualsuit05_normal.jpg'),comps=[1]);s.wear('shoes02',cloth('sh','#ffffff',tex='outfit_shoes02.jpg',rough=.5))
    # quilted jacket: rings of stuffing
    pf=N('puff');p=pf.pos();c=pf.mix(.5,col('#c98a12'),pf.mix(1,col('#c98a12'),pf.ramp(pf.noise(9,6,.6,p),(.3,'#7a6a5a'),(.7,'#ffffff')),'MULTIPLY'));b=pf.bsdf(Base_Color=c,Roughness=.42,Normal=pf.bump(pf.noise(38,5,.6,p,.8),.55,.006));b.inputs['Sheen Weight'].default_value=.1;b.inputs['Coat Weight'].default_value=.15;puf=pf.done(b)
    k=torso(s,.05,.62)|(SKIN_V&(RY>4.9)&(RY<5.9)&(HEADW<.35)&(np.abs(RX)<1.3));s.hide|=torso(s,.5,1.2)&(bw('lowerarm02')<.3);f=BQ[k[BQ].all(1)];B=relax(s.B,f,26);n=normals(B,f);arm=bw('upperarm|lowerarm');
    # distance along the arm or down the body decides the rings
    L=np.where(arm>.5,np.abs(REST[:,0])*1.0,RY);ring=np.abs(np.sin(L*math.pi/.62))**.55;amp=np.where(arm>.5,.019,.030);V=B+n*(amp*ring+.012)[:,None]
    ob=mesh('puffer',V,f,mat=puf,coll=s.coll);restattr(ob,s.rest);clean(ob);m=ob.modifiers.new('sub','SUBSURF');m.levels=m.render_levels=2;jk=ob
    nk=s.jt('neck01');c0=nk+np.array([0,-.012,.0]);
    for j,(r,dz) in enumerate([(.112,-.03),(.104,.006),(.094,.038)]):tube('col',[c0+np.array([math.sin(a)*r,-math.cos(a)*r*1.03,dz+.012*-math.cos(a)*0+(.012 if abs(a-3.14)<1.5 else 0)]) for a in np.linspace(0,6.283,28,endpoint=False)],.023,puf,s.coll,0,True,8)
    S=Surf([jk]);zp=plain('zip','#b8bcc4',.25,1,0);z=[]
    for zz in np.linspace(nk[2]-.06,s.jt('spine05')[2]-.1,40):
        h,n=S.front(0,zz)
        if h is not None:z.append(h+np.array([0,-.002,0]))
    tube('zip',z,.004,zp,s.coll,80)
    finish(s,dict(skin=SK['m'],tone='#c69670',sat=.88,rough=.42,bump=.18),'#2e180c',('eyebrow009','#0e0807',1))
    hh=s.hp(*HC);cu=hairmat('curl','#0c0807',.3,.2)
    def fl(p,t,i):r=p-hh;r=r/np.linalg.norm(r);return r*(1-t*.7)+np.array([0,-.15,-.55*t])
    hair(s,scalp(7.98,7.75,7.0,6.95,6.4),15000,.050,fl,mat=cu,rad=.00032,nseg=8,lift=.014,stiff=.6,jit=.08,clump=26,crl=(.0065,2.0),gap=.003,Lf=lambda r:np.interp(r[:,2],[-.4,.2,.7],[.45,.7,1.2]))
    beard(s,hairmat('brd','#0d0807',.35,.25),16000,.026,low=6.0,rad=.00026,crl=(.0016,1.6))
    glasses(s,'#0c0c10',.0265,.0021)
    sc_=Surf([jk]);zc=s.jt('spine02')[2]-.05;h,n=sc_.front(0,zc);cb=plain('cam','#0c0c0e',.45,0,.5,160,coat=.1);ch=plain('chr','#a8acb4',.2,1,0);cc=h+np.array([0,-.036,0])
    def box(c0,sx,sy,sz,m,bv=.006):
        b=bmesh.new();bmesh.ops.create_cube(b,size=1);me=bpy.data.meshes.new('box');b.to_mesh(me);b.free();o=bpy.data.objects.new('box',me);s.coll.objects.link(o);o.location=c0;o.scale=(sx,sy,sz);me.materials.append(m);return o
    box(cc,.135,.045,.078,cb);box(cc+np.array([0,0,.048]),.05,.04,.03,cb);box(cc+np.array([.045,0,.043]),.022,.022,.010,ch);orient(lathe('lens',[(0,.030),(.022,.034),(.026,.058),(.031,.060),(.033,.054),(.033,.02),(.036,.018),(.036,0)],cb,s.coll,n=40,sub=1),cc+np.array([0,-.018,0]),(0,-1,0));orient(lathe('glass',[(0,.050),(.014,.048),(.0245,.044)],plain('lg','#141830',.02,0,0,coat=1),s.coll,n=40),cc+np.array([0,-.018,0]),(0,-1,0));orient(lathe('ring',[(.0335,.046),(.0345,.048),(.0335,.050)],plain('rr','#b01018',.3),s.coll,n=40),cc+np.array([0,-.018,0]),(0,-1,0));ball('rec',cc+np.array([-.05,-.024,.026]),.0035,plain('rec','#ff1010',.3,emit='#ff1010',es=12),coll=s.coll,seg=10)
    for sg in (-1,1):
        q=[cc+np.array([sg*.067,0,.03])]
        for t in np.linspace(.15,1,9):x=sg*(.067+.050*t);z=cc[2]+.03+(nk[2]+.0-cc[2]-.03)*t;h,n=sc_.front(x,z);q.append(h+np.array([0,-.006,0])) if h is not None else 0
        q.append(nk+np.array([sg*.10,.05,.03]));tube('cst',q,.0055,cloth('cs%d'%sg,'#141418',rough=.6),s.coll,50,res=3)
    # party hat and the camera on a strap
    h=N('hat');q=h.n('TexCoord').outputs['Object'];x,y,zz=h.n('SeparateXYZ',{0:q}).outputs;an=h.math('ARCTAN2',y,x);st=h.math('GREATER_THAN',h.math('FRACT',h.math('ADD',h.math('MULTIPLY',zz,14),h.math('MULTIPLY',an,.3183))),.5);bb=h.bsdf(Base_Color=h.mix(st,col('#1550a8'),col('#f0c020')),Roughness=.35);bb.inputs['Coat Weight'].default_value=.6;hm=h.done(bb)
    tp=s.hp(.26,8.62,.55);o=lathe('hat',[(.056,-.01),(.028,.085),(.001,.18)],hm,s.coll,n=40);orient(o,tp,np.array([.28,-.1,1]));tp2=tp+np.array(Vector((.28,-.1,1)).normalized())*.18
    for i in range(70):
        d=RNG.normal(size=3);d/=np.linalg.norm(d);tube('pom',[tp2,tp2+d*.02],.0007,plain('pm%d'%(i%3),['#e02030','#f0c020','#ffffff'][i%3],.5),s.coll,2,res=1)
    s.fd=1.28;s.fz=s.ec[0][0][2]+.035;s.H=s.ec[0][0][2]+.40
    return s
@char
def zara():
    s=base(dict(name='zara',sex='female',age=35,tall=.1,weight=-.1,shape={'torso/torso-scale-horiz':-.45,'torso/torso-vshape':-.5,'forehead/forehead-scale-vert':-.15,'eyes/lr-eye-scale':.4,'eyes/lr-eye-bag':.5,'nose/nose-scale-horiz':-.25,'mouth/mouth-lowerlip-volume':.2,'chin/chin-width':-.25,'cheek/lr-cheek-bones':.3,'head/head-oval':.35}),{'eyebrows-left-inner-up':.55,'eyebrows-right-inner-up':.55,'mouth-depression':.12,'eye-left-slit':.45,'eye-right-slit':.45,'eye-left-closure':.13,'eye-right-closure':.13})
    teal=cloth('scr','#1d6a70',worn=.3,wr=.35);top=s.shell(torso(s,.2,.72,'none',1.0,.55)&(np.abs(RX)<np.clip(1.2+(4.6-RY)*.5,1.05,2.2)),.012,teal,'scrub',20)
    leg=s.shell(SKIN_V&(HANDW+ARMW<.05)&(RY<1.3)&(RY>-7.55)&(bw('foot|toe')<.3),.016,teal,'pant',18);s.wear('shoes02',cloth('sh','#ffffff',tex='outfit_shoes02.jpg'))
    wh=cloth('coat','#d9dcdc',worn=.35,wr=.35,stain=('#5a0a0c',.335,4.2));w=(.50+np.clip((4.6-RY)*.06,0,.5));ct=torso(s,-.3,.92,True,0,0,w);co=s.shell(ct,.024,wh,'coat',30,.003)
    s.hide|=torso(s,-.3,.80)&((np.abs(RX)>1.0)|(RZ<.1));lapels(s,Surf([co,top]),s.jt('neck01')[2]-.02,s.jt('neck01')[2]-.25,.062,.050,.050,wh)
    st=legs_body(s);lo=skirt_(s,[st,top,leg],s.jt('spine04')[2]+.02,s.jt('lowerleg01.L')[2]+.06,wh,'coatlow',gap=.03,flare=.2,folds=9,fold=.012,open_=.38,nz=26,na=72,sim=False,solid=.003);drop(st)
    finish(s,dict(tone='#d6a985',sat=.88,rough=.42,bump=.16,spots=.06),'#3a200f',('eyebrow001','#140c09',1))
    hh=s.hp(*HC);bun=s.hp(0,8.35,-.35);hm=hairmat('zh','#120b08',.26,.2)
    def fl(p,t,i):d=bun-p;n=np.linalg.norm(d);return d/n
    hair(s,scalp(8.02,7.78,7.15,6.9,6.25),21000,.15,fl,mat=hm,rad=.00026,nseg=12,lift=.003,stiff=.02,jit=.012,clump=40,Lf=lambda r:np.linalg.norm(r-(bun-hh)/.1,axis=1)*.68)
    Sx=[]
    for i in range(2600):
        a0=RNG.random()*6.283;b0=RNG.normal()*.5;rr=.030+.004*RNG.random();q=[]
        for t in np.linspace(0,1.1,16):a=a0+t*3.2;q.append(bun+np.array([math.cos(a)*rr*math.cos(b0+t),.006+math.sin(b0+t*1.2)*rr*.75,.018+math.sin(a)*rr*math.cos(b0+t)]))
        Sx.append(np.array(q))
    strands('bun',Sx,.00027,hm,s.coll);ball('bunin',bun+np.array([0,.006,.018]),.025,plain('bi','#0c0807',.7),(1,.8,1),24,s.coll)
    def lo_(p,t,i):r=p-hh;return np.array([np.sign(r[0])*.25*(1-t),-.25*(1-t),-1.])
    a=np.degrees(np.arctan2(np.abs(RX),RZ-HC[2]));hair(s,scalp()*((a>42)&(a<66)&(RY<7.9)),70,.11,lo_,mat=hm,rad=.00025,nseg=12,lift=.012,jit=.05,name='loose')
    # stethoscope and card
    S=Surf([top,co,s.bod]);nk=s.jt('neck01');rb=plain('steth','#101014',.35,0,0,coat=.5);mt=plain('chrome','#c8ccd2',.15,1,0);L=[];
    for sg in (-1,1):
        q=[nk+np.array([sg*.055,.05,.022]),nk+np.array([sg*.078,.0,.018])]
        for k in np.linspace(0,1,7):
            x=sg*(.082-.07*k**2);z=nk[2]-.03-.20*k;h,n=S.front(x,z);q.append((h if h is not None else np.array([x,-.13,z]))+np.array([0,-.007,0]))
        tube('st',q,.0042,rb,s.coll,50)
    h,n=S.front(.02,nk[2]-.30);h=h if h is not None else np.array([.02,-.15,nk[2]-.3]);tube('st2',[nk+np.array([0,-.16 if h is None else h[1]-nk[1]-.007,-.23]),h+np.array([0,-.009,0])],.0042,rb,s.coll,20);orient(lathe('disc',[(0,.008),(.014,.008),(.019,.004),(.0195,-.004),(0,-.005)],mt,s.coll),h+np.array([0,-.01,-.012]),(0,-1,0))
    h,n=Surf([co]).front(.105,nk[2]-.19)
    if h is not None:
        cd=mesh('card',[(-.026,-.036,0),(.026,-.036,0),(.026,.036,0),(-.026,.036,0)],[(0,1,2,3)],mat=plain('cd','#e8e8e4',.3,0,0,coat=.6),coll=s.coll,smooth=False);orient(cd,h+n*.005,n);cd2=mesh('card2',[(-.026,.018,0),(.026,.018,0),(.026,.036,0),(-.026,.036,0)],[(0,1,2,3)],mat=plain('cd2','#a81822',.3,0,0),coll=s.coll,smooth=False);orient(cd2,h+n*.0055,n);letters('DR',.018,plain('cdt','#20242c'),s.coll,h+n*.0057+np.array([0,0,-.006]),n,ext=.0001)
    return s
@char
def dcosta():
    s=base(dict(name='dcosta',sex='male',age=72,weight=-.15,tall=.1,race=dict(caucasian=.95,asian=.05),shape={'nose/nose-scale-horiz':.15,'nose/nose-hump':.5,'nose/nose-scale-vert':.25,'cheek/lr-cheek-volume':-.6,'cheek/lr-cheek-bones':.3,'chin/chin-prominent':.25,'eyes/lr-eye-bag':.9,'eyes/lr-eye-scale':-.1,'forehead/forehead-scale-vert':.2,'mouth/mouth-laugh-lines':.5,'head/head-age':.6,'torso/torso-scale-horiz':-.2}),{'eyebrows-left-down':.25,'eyebrows-right-down':.25,'mouth-corner-puller':.28,'eye-left-slit':.5,'eye-right-slit':.5,'mouth-compression':.2})
    bl=cloth('tux','#08080b',rough=.6,sheen=.05,wst=.15,worn=.25,wr=.22);cw=.34+np.clip((3.4-RY)*.0,0,.5)+np.clip((RY-3.0)*.17,0,.5)+np.clip((.8-RY)*.25,0,.6);jk=s.shell(torso(s,-1.1,.72,True,0,0,cw),.027,bl,'jacket',22,.004);s.wear('male_casualsuit05',cloth('tr','#08080b',rough=.6,sheen=.05,wr=.2),comps=[1]);s.wear('shoes04',plain('shoe','#070708',.12,0,.03,coat=1))
    wh=cloth('shirt','#e6e2da',worn=.15,wr=.15);sh=s.shell(torso(s,.3,.72,'none')|(SKIN_V&(RY>4.9)&(RY<6.12)&(HEADW<.45)&(np.abs(RX)<1.2)),.008,wh,'shirt',14);S=Surf([sh]);nk=s.jt('neck01')
    tube('collar',[nk+np.array([math.sin(a)*.066,-.008-math.cos(a)*.070,.012-.01*math.cos(a)]) for a in np.linspace(.25,6.03,30)],.008,wh,s.coll,0,res=4)
    h,n=S.front(0,nk[2]-.03);h=np.array([0,(h[1] if h is not None else nk[1]-.07)-.014,nk[2]-.008]);rd=plain('bow','#8a0c16',.28,0,.1,coat=.3)
    for sg in (-1,1):
        o=ball('bow',h+np.array([sg*.030,0,0]),.03,rd,(1,.34,.62),32,s.coll)
        for v in o.data.vertices:
            t=abs(v.co.x*sg*.5+.5);v.co.z*=.42+.75*t;v.co.y*=.6+.5*t
    ball('knot',h+np.array([0,-.005,0]),.0115,rd,(1,.8,1.1),24,s.coll);buttons(s,S,[(0,nk[2]-.085-.062*i) for i in range(4)],plain('stud','#08080a',.1,0,0,coat=1),.0062)
    J_=Surf([jk,sh]);lapels(s,J_,nk[2]-.03,nk[2]-.30,.058,.030,.058,cloth('satin','#0c0c11',rough=.34,sheen=0,worn=.3,coat=.15));buttons(s,J_,[(.034,nk[2]-.345)],plain('jb','#0a0a0c',.15,coat=1),.010);h,n=J_.front(-.128,nk[2]-.13)
    if h is not None:
        rs=plain('rose','#8c0a14',.45,0,.2)
        for i in range(14):
            a=i*2.4;r=.0022*math.sqrt(i)*1.9;o=ball('p',h+np.array([math.cos(a)*r,-.008+.0008*i,math.sin(a)*r]),.0075,rs,(1,.55,1),12,s.coll)
    finish(s,dict(skin=SK['old'],tone='#e2bd9c',sat=.88,rough=.45,bump=.3,spots=.3,blotch=.5),'#4a6478',('eyebrow009','#c8c2ba',1))
    hh=s.hp(*HC);gr=hairmat('grey','#b9b4ac',.35,.3);a=np.degrees(np.arctan2(np.abs(RX),RZ-HC[2]));m=scalp(7.9,7.7,7.05,6.9,6.3,top=7.95)*((a>58))
    def fl(p,t,i):r=(p-hh)/.1;return np.array([np.sign(r[0])*.45,.9,-.35-.5*t])
    hair(s,m,9000,.05,fl,mat=gr,rad=.00026,lift=.012,stiff=.35,jit=.10,clump=18);hair(s,scalp(7.95,7.85)*(RY>7.9),260,.05,lambda p,t,i:U3((p-hh)[0]*3,.9,.1),mat=gr,rad=.0002,lift=.006,jit=.06,name='wisp')
    mm=np.clip(1-np.abs(RY-6.80+np.abs(RX)*.22)/.085,0,1)*(np.abs(RX)<.32)*(RZ>1.25)*SKIN_V*(RY>6.66);hair(s,mm,3600,.019,lambda p,t,i:U3(np.sign((p-hh)[0])*1.1,-.45,-.65+.5*t),mat=gr,rad=.00026,lift=.004,stiff=.25,jit=.05,nseg=7,name='tash',clump=12)
    glasses(s,'#b08a3a',.0215,.0011,metal=1)
    return s
def starshape(n=5,r=1,q=.45):
    return [(math.sin(i*math.pi/n)*(r if i%2==0 else r*q),math.cos(i*math.pi/n)*(r if i%2==0 else r*q)) for i in range(2*n)]
def star(s,p,nrm,r,mat,th=.006):
    P=starshape(r=r);V=[(x,y,0) for x,y in P]+[(0,0,th),(0,0,-th)];F=[(i,(i+1)%10,10) for i in range(10)]+[((i+1)%10,i,11) for i in range(10)];return orient(mesh('star',V,F,mat=mat,coll=s.coll,smooth=False),p,nrm)
@char
def pihu():
    s=base(dict(name='pihu',sex='female',age=8.5,shape={'torso/torso-scale-horiz':-.5,'eyes/lr-eye-scale':.6,'head/head-round':.5,'cheek/lr-cheek-volume':.6,'nose/nose-scale-vert':-.3,'nose/nose-scale-horiz':-.2,'mouth/mouth-scale-horiz':-.15,'chin/chin-width':-.1,'forehead/forehead-scale-vert':-.3}),{'eyebrows-left-inner-up':.35,'eyebrows-right-inner-up':.35,'mouth-corner-puller':.3,'eye-left-slit':.25,'eye-right-slit':.25,'eye-left-closure':.10,'eye-right-closure':.10})
    tq=cloth('tee','#1c8f8a',worn=.25,wr=.3);t=s.shell(torso(s,.3,.8),.014,tq,'tee',16);wt=cloth('leg','#e6dfd2',b='#b8202c',pat='stripe',sc=42);l=s.shell(SKIN_V&(RY<1.6)&(RY>-8)&(bw('toe')<.9)&(HANDW+ARMW<.05),.005,wt,'legg',6);s.wear('shoes01',plain('sh','#b01824',.3,0,.05,coat=.7))
    S=Surf([t]);z=s.jt('spine01')[2];h,n=S.front(0,z-.02)
    # star follows the shirt
    P=starshape(r=.052);V=[];c=[0,0]
    for x,y in P+[(0,0)]:q,_=S.front(x,z-.01+y);V.append(q+np.array([0,-.0025,0]))
    o=mesh('star',V,[(i,(i+1)%10,10) for i in range(10)],mat=cloth('starm','#f0e2b0',rough=.6),coll=s.coll);rest_ob(o);m=o.modifiers.new('sub','SUBSURF');m.subdivision_type='SIMPLE';m.levels=m.render_levels=3;m=o.modifiers.new('sw','SHRINKWRAP');m.target=t;m.offset=.0025
    st=legs_body(s);zw=s.jt('spine05')[2]+.045
    for L in range(4):
        tu=N('tut%d'%L);p=tu.n('BsdfPrincipled',{'Base Color':col(['#5a3a9a','#7a52c0','#9468d0','#6a44b0'][L]),'Roughness':.6});tr=tu.n('BsdfTransparent');tl=tu.n('BsdfTranslucent',{0:col('#a87ae0')});mx=tu.n('MixShader',{0:.3,1:p,2:tl});tm=tu.done(tu.n('MixShader',{0:.28,1:mx,2:tr}))
        ph=L*.7;V,F=radial(s,[st],zw-.004*L,zw-.155+.022*L,240,9,.012,0,fn=lambda r,a,t,L=L,ph=ph:r+t*(.155-.018*L)+.016*t*math.sin(a*26+ph)+.009*t*math.sin(a*41+ph*3));o=mesh('tutu',V,F,mat=tm,coll=s.coll);m=o.modifiers.new('sub','SUBSURF');m.levels=m.render_levels=1
    drop(st)
    wb=[];
    finish(s,dict(tone='#d4a684',sat=.88,rough=.38,bump=.07,spots=.02,blotch=.25),'#341a0c',('eyebrow001','#1a100c',.75))
    hh=s.hp(*HC);hm=hairmat('ph','#150d0a',.26,.2);B2=[s.hp(sg*.68,8.42,.12) for sg in (-1,1)]
    def fl(p,t,i):d=B2[0 if p[0]<0 else 1]-p;return d/np.linalg.norm(d)
    hair(s,scalp(8.02,7.78,7.05,6.9,6.25),20000,.13,fl,mat=hm,rad=.00026,nseg=12,lift=.003,stiff=.02,jit=.012,clump=40,Lf=lambda r:np.minimum(np.linalg.norm(r-(B2[0]-hh)/.1,axis=1),np.linalg.norm(r-(B2[1]-hh)/.1,axis=1))*.77)
    for b in B2:
        Sx=[];c=b+np.array([np.sign(b[0])*.012,0,.02])
        for i in range(2000):
            u=RNG.normal(size=3);u/=np.linalg.norm(u);v=np.cross(u,RNG.normal(size=3));v/=np.linalg.norm(v);r=.032*(.85+.2*RNG.random());Sx.append(np.array([c+(u*math.cos(a)+v*math.sin(a))*r for a in np.linspace(0,2.2+RNG.random(),12)]))
        strands('bun',Sx,.00028,hm,s.coll);ball('bi',c,.028,plain('bi','#0c0807',.7),coll=s.coll)
    rd=cloth('band','#a01220',rough=.5,sheen=.1);top=[]
    S=Surf([s.bod])
    for a in np.linspace(-1.75,1.75,33):
        d=np.array([math.sin(a),-.12,math.cos(a)]);o0=s.hp(0,7.35,.62);h,n=S.hit(o0+d*.4,-d,.5);top.append((h if h is not None else o0+d*.085)+d/np.linalg.norm(d)*.006)
    tube('band',top,.0062,rd,s.coll,80)
    sp=plain('spring','#c8ccd2',.2,1,0);yl=plain('ys','#f2c21a',.25,0,0,coat=1,emit='#f2b81a',es=.25)
    for sg in (-1,1):
        k=top[16+sg*5];e=k+np.array([sg*.022,-.005,.072]);tube('ant',[k,(k+e)/2+np.array([sg*-.004,0,.004]),e],.0011,sp,s.coll,16);star(s,e+np.array([0,0,.012]),(0,-1,.08),.019,yl,.0055)
    s.fd=1.15;s.fz=s.ec[0][0][2]+.025;s.H=s.ec[0][0][2]+.27
    return s
