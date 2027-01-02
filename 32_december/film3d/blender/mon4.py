from mon3 import *
def atlas():
    """calendar pages 1..32 as one picture (8 x 4)"""
    f=TEXD+'pages.png';W_,H_=256,300;A=Image.new('RGB',(8*W_,4*H_));r=np.random.default_rng(5);days=['SUN','MON','TUE','WED','THU','FRI','SAT']
    for i in range(32):
        g=r.random((H_//10,W_//10));n=Image.fromarray((g*255).astype(np.uint8)).resize((W_,H_),3).filter(ImageFilter.GaussianBlur(6));base=Image.new('RGB',(W_,H_),(206,194,164));dark=Image.new('RGB',(W_,H_),(120,92,58));im=Image.composite(dark,base,n.point(lambda z:int(max(0,z-120)*1.1)));d=ImageDraw.Draw(im);red=i==31 or i%7==3;d.rectangle([0,0,W_,54],fill=(112,14,18) if red else (34,42,62));d.text((W_/2,28),'DECEMBER',font=ImageFont.truetype(F_B,34),fill=(214,200,170),anchor='mm');d.text((W_/2,168),str(i+1),font=ImageFont.truetype(F_B,170),fill=(140,12,16) if red else (26,24,30),anchor='mm');d.text((W_/2,276),days[i%7],font=ImageFont.truetype(F_B,30),fill=(60,50,46),anchor='mm')
        if r.random()<.35 or i==31:
            b=Image.new('L',(W_,H_),0);q=ImageDraw.Draw(b);x,y=r.integers(30,220),r.integers(70,240)
            for _ in range(26):a=r.random()*6.28;k=r.random()**2*80;z=r.random()*13+2;q.ellipse([x+math.cos(a)*k-z,y+math.sin(a)*k-z,x+math.cos(a)*k+z,y+math.sin(a)*k+z],fill=230)
            for _ in range(4):xx=x+r.integers(-30,30);q.line([xx,y,xx,y+r.integers(50,160)],fill=230,width=int(r.integers(4,9)))
            im=Image.composite(Image.new('RGB',(W_,H_),(74,6,10)),im,b)
        d=ImageDraw.Draw(im);d.rectangle([0,0,W_-1,H_-1],outline=(70,52,34),width=4);A.paste(im,((i%8)*W_,(i//8)*H_))
    A.save(f);return f
def pagemat():
    s=N('page');t=s.n('TexImage',image=bpy.data.images.load(atlas()));b=s.bsdf(Base_Color=t.outputs[0],Roughness=.7,Normal=s.bump(s.noise(40,5,.6,s.n('TexCoord').outputs['Object']),.35,.002));tl=s.n('BsdfTranslucent',{0:t.outputs[0]});return s.done(s.n('MixShader',{0:.14,1:b,2:tl}))
def pages(s,L,mat,pin=True):
    """L = (centre, normal, up, width, number 0..31, roll deg, curl)"""
    V=[];F=[];U=[];UI=[];nx,ny=5,6;pins=[]
    for c,nr,up,w,num,roll,cu in L:
        z=up-nr*(up@nr);z/=np.linalg.norm(z);x=np.cross(z,nr);a=math.radians(roll);x,z=x*math.cos(a)+z*math.sin(a),z*math.cos(a)-x*math.sin(a);h=w*1.17;b=len(V);ph=RNG.random()*6
        for j in range(ny):
            t=j/(ny-1)
            for i in range(nx):
                u=i/(nx-1)-.5;off=.004+cu*t**2.2*h*(1+.5*math.sin(ph+u*5))+.10*w*(u*u)*math.cos(ph)*t;V.append(c+x*u*w+z*(.5-t)*h+nr*off);U.append(((num%8+.01+(u+.5)*.98)/8,1-(num//8+.01+t*.98)/4))
        for j in range(ny-1):
            for i in range(nx-1):q=[b+j*nx+i,b+j*nx+i+1,b+(j+1)*nx+i+1,b+(j+1)*nx+i];F.append(q);UI.append(q)
        pins.append(c+z*.42*h+nr*.006)
    o=mesh('pages',V,F,U,UI,mat,s.coll,1);m=o.modifiers.new('sol','SOLIDIFY');m.thickness=.0005
    if pin:
        pm=plain('pin','#8a0a10',.15,0,0,coat=1);b=ball('pinb',(0,0,0),.0042,pm,coll=s.coll,seg=10);P=b.data;bpy.data.objects.remove(b)
        for q in pins:k=bpy.data.objects.new('pin',P);k.location=q;k.scale=(.0042,)*3;s.coll.objects.link(k)
    return o
def scatter(P,Nn,d,n=9999):
    """points with a minimum distance"""
    o=[];I=RNG.permutation(len(P));K=np.zeros((0,3))
    for i in I:
        if len(K) and ((K-P[i])**2).sum(1).min()<d*d:continue
        K=np.concatenate([K,P[i][None]]);o.append(i)
        if len(o)>=n:break
    return o
@char
def tareekh():
    w=.36;top=lambda x:6.76+.20*(abs(x)/w)**2;bot=lambda x:top(x)-.30*max(0,1-(x/w)**2)**.55
    s=base(dict(name='tareekh',sex='female',age=31,tall=.35,weight=-.7,shape={'torso/torso-scale-horiz':-.5,'cheek/lr-cheek-volume':-.9,'cheek/lr-cheek-bones':.7,'head/head-oval':.5,'eyes/lr-eye-scale':1,'nose/nose-scale-horiz':-.4}),{'mouth-corner-puller':.8,'eye-left-opened-up':1,'eye-right-opened-up':1},pose_LR({'upperarm01*':(6,0,-34),'lowerarm01*':(-30,0,-6),'neck01':(3,0,4),'head':(2,0,7)}));s.mood='dead'
    E=eyeU(s);P=Paint(seed=51)
    for e in E:P.el(e[0],e[1],.33,.30,(26,14,24),a=.95,blur=.07);P.drips([(e[0]+d,e[1]-.12) for d in (-.08,0,.08)],(.1,.5),(.01,.02),(20,2,6))
    P.poly(capsule(P,lambda x:top(x)+.05,lambda x:bot(x)-.05,w+.05),(76,6,12),a=.9,blur=.02,wet=.7);P.drips([(x,bot(x)-.02) for x in np.linspace(-.28,.28,10)],(.15,.8),(.014,.03));P.veins([(-.6,7.6),(-.5,6.5),(.5,6.4),(-.3,7.9),(-.15,6.0)],.5,.013,a=.8);P.poly(capsule(P,top,bot,w),None,cut=1);mp=P.save('tareekh')
    dk=cloth('dress','#14121a',worn=.6,wr=.3);t=s.shell(torso(s,-.3,.6),.008,dk,'top',12);z=s.jt('spine04')[2]+.02;sk=longskirt(s,z,.01,cloth('hem','#14121a',worn=.6,wr=.4,rag=(8,.3,-.66,.15)),.55,9,.012,120,40,.012)
    s.body(skin('tsk',dict(map=mp,**{**DEAD,'tone':'#b9c6d2','sat':.18})),1);fr=Front(s);maw(s,w,top,bot,(12,11),(.15,.13),.95,.4,toothmat('#c8b890','#4a2c12',.4),front=fr,jag=.12,lipr=.018)
    s.eyes(eyemat('te','#9aa8b4',.5,sclera='#cfd6d8'),(0,0));s.brows('eyebrow001','#0c0a0c',.8,None)
    pg=pagemat();up=np.array([0,0,1.]);L=[]
    k=torso(s,-.3,.75)&(HANDW<.3);ix=np.nonzero(k)[0];tv=s.B[ix]+s.bn[ix]*.010;arm=(ARMW[ix]>.55)
    for i in scatter(tv[~arm],0,.056):L.append((tv[~arm][i],s.bn[ix][~arm][i],up,RNG.uniform(.075,.095),int(RNG.integers(32)),RNG.normal()*11,RNG.uniform(.02,.22)))
    for sd in 'LR':
        a=s.jt('wrist.'+sd)-s.jt('upperarm01.'+sd);q=arm&((tv[:,0]>0)==(sd=='L'))
        for i in scatter(tv[q],0,.043):L.append((tv[q][i],s.bn[ix][q][i],-a/np.linalg.norm(a),RNG.uniform(.05,.064),int(RNG.integers(32)),RNG.normal()*14,RNG.uniform(.02,.2)))
    me=sk.data;v=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);n=np.zeros(len(me.vertices)*3);me.vertex_normals.foreach_get('vector',n);n=n.reshape(-1,3);c0=s.jt('spine04');rd=v-np.array([0,c0[1],0]);rd[:,2]=0;n=n*np.sign((n*rd).sum(1))[:,None];q=v[:,2]>.07
    for i in scatter(v[q],0,.066):L.append((v[q][i],n[q][i],up,RNG.uniform(.09,.12),int(RNG.integers(32)),RNG.normal()*12,RNG.uniform(.05,.35)))
    pages(s,L,pg)
    # pages nailed on the face
    u=s.hq([[0,0,0],[0,1,0]]);hu=u[1]-u[0];kk=np.linalg.norm(hu);hu/=kk;L=[]
    for x,y,ww,num,ro,cu in ((.36,7.30,.58,31,-7,.10),(.30,7.86,.48,2,12,.06),(-.34,7.90,.40,29,-14,.08),(.44,6.66,.40,28,16,.16),(-.56,6.72,.30,7,-12,.14),(.02,8.02,.36,12,-4,.06),(.12,6.24,.28,22,8,.2)):
        p,nn=fr.at(x,y);p=eyefront(fr,1,.06)+np.array([x-.307,y-7.29,0]) if num==31 else p;nn=np.array([.25,0,1.]) if num==31 else nn;nn=nn+np.array([0,0,.9]);nn/=np.linalg.norm(nn);c=s.hq(p+nn*.07);e=s.hq(p+nn*1.07);d=(e-c)[0];L.append((c[0],d/np.linalg.norm(d),hu,ww*kk,num,ro,cu))
    pages(s,L,pg)
    hh=s.hp(*HC);hm=hairmat('th','#070607',.16,.1,wet=.8);a=np.degrees(np.arctan2(np.abs(RX),RZ-HC[2]));hair(s,scalp(8.04,7.85,7.15,6.9,6.25)*((a>40)|(RY>8.3)),24000,.80,drape(hh,0,.55,.05,1.9),mat=hm,rad=.00028,nseg=26,lift=.010,stiff=.04,jit=.010,clump=45)
    hair(s,scalp(8.04,7.85)*((a<70)&(RY>7.9)),120,.60,lambda p,t,i:U3((p-hh)[0]*(2.4-2.4*t),-.7*(1-t)**2,-1.),mat=hm,rad=.00034,nseg=24,lift=.02,jit=.04,clump=8,name='face')
    claws(s,.022,.0038,'#120c0e');s.ec=s.ec;s.H=s.ec[0][0][2]+.25;s.fz=s.ec[0][0][2]-.03;return s
def charmat(name='char',eye=1.,amt=1.,mp=None,es=8.):
    """burnt skin: black crust, glowing cracks"""
    s=N(name);p=s.pos();w=s.n('VectorMath',{0:p,1:s.n('VectorMath',{0:s.n('TexNoise',{'Scale':16,'Detail':4,'Vector':p}).outputs[1],3:.035},operation='SCALE').outputs[0]},operation='ADD').outputs[0]
    e1=s.n('TexVoronoi',{'Scale':17,'Vector':w},feature='DISTANCE_TO_EDGE').outputs[0];e2=s.n('TexVoronoi',{'Scale':58,'Vector':w},feature='DISTANCE_TO_EDGE').outputs[0];hot=s.ramp(s.math('ADD',s.noise(5.5,4,.6,p),s.math('MULTIPLY',s.ramp(s.n('SeparateXYZ',{0:p}).outputs[2],(.60,0.),(.66,1.)),.075)),(.47,0.),(.64,1.))
    c1=s.math('MULTIPLY',s.ramp(e1,(.0,1.),(.050,0.)),hot);c2=s.math('MULTIPLY',s.math('MULTIPLY',s.ramp(e2,(.0,1.),(.07,0.)),.42),s.ramp(s.noise(9,4,.6,p),(.55,0.),(.7,1.)));cr=s.math('MAXIMUM',c1,c2);h=s.math('SUBTRACT',s.math('ADD',s.math('MULTIPLY',s.ramp(e1,(0,0.),(.16,1.)),1.3),s.math('ADD',s.math('MULTIPLY',s.ramp(e2,(0,0.),(.25,1.)),.6),s.math('MULTIPLY',s.noise(140,8,.7,p),.5))),0)
    base_=s.mix(s.ramp(s.noise(24,7,.7,p),(.35,0.),(.7,1.)),col('#0a0706'),col('#3a2018'));raw=s.ramp(s.noise(7,5,.6,p),(.56,0.),(.62,1.));base_=s.mix(s.math('MULTIPLY',raw,.75),base_,col('#5a1410'));cut=None
    if mp:base_,cut,wet,_=s.overlay(base_,mp)
    glow=s.mix(s.ramp(cr,(.3,0.),(.9,1.)),col('#ff4200'),col('#ffb838'));b=s.bsdf(Base_Color=base_,Roughness=s.ramp(s.noise(30,5,.6,p),(.3,.35),(.7,.85)),Normal=s.bump(h,.9,.004));b.inputs['Coat Weight'].default_value=.12
    s.set(b,'Emission Color',glow);s.set(b,'Emission Strength',s.math('MULTIPLY',s.math('POWER',cr,1.6),es*amt))
    if cut is not None:s.set(b,'Alpha',s.math('SUBTRACT',1.,cut,clamp=True));s.set(b,'Emission Strength',s.math('MULTIPLY',s.math('MULTIPLY',s.math('POWER',cr,1.6),es*amt),s.math('SUBTRACT',1,wet,clamp=True)))
    return s.done(b)
def rocket(s,p,d,c1,c2,L=.20,r=.022,fire=False):
    d=np.array(d,float);d/=np.linalg.norm(d);m=N('rk'+c1);z=m.n('SeparateXYZ',{0:m.n('TexCoord').outputs['Object']}).outputs;an=m.math('ARCTAN2',z[1],z[0]);f=m.math('GREATER_THAN',m.math('FRACT',m.math('ADD',m.math('MULTIPLY',z[2],12),m.math('MULTIPLY',an,.159))),.62);g=m.ramp(m.noise(26,6,.65),(.52,0.),(.7,1.));m=m.done(m.bsdf(Base_Color=m.mix(m.math('MULTIPLY',g,.6),m.mix(f,col(c1),col(c2)),col('#120c08')),Roughness=.5))
    o=lathe('rocket',[(0,0),(r,0),(r,L*.62),(r*1.35,L*.63),(.0005,L)],m,s.coll,n=28);orient(o,p,d);tube('stick',[p-d*.16,p+d*L*.5],.0028,plain('stk','#3a2614',.7),s.coll,8);k=p-d*.0;tube('fuse',[k,k-d*.012+np.array([.006,-.01,-.006]),k-d*.02+np.array([.012,-.02,-.02])],.0012,plain('fs','#201810'),s.coll,8);ball('sp',k-d*.02+np.array([.012,-.02,-.02]),.0045,plain('spk','#ffc060',.4,0,0,emit='#ffb040',es=90),coll=s.coll,seg=12)
@char
def aatish():
    w=.44;top=lambda x:6.84+.10*(abs(x)/w)**2;bot=lambda x:top(x)-.42*max(0,1-(x/w)**2)**.45
    s=base(dict(name='aatish',sex='male',age=44,tall=.35,weight=-.6,shape={'cheek/lr-cheek-volume':-1,'cheek/lr-cheek-bones':1,'nose/nose-scale-vert':-.5,'nose/nose-compression':.8} if 'nose/nose-compression-compress' in SH['shapes'] else {'cheek/lr-cheek-volume':-1,'cheek/lr-cheek-bones':1,'nose/nose-scale-vert':-.5,'torso/torso-vshape':.2}),{'mouth-open':.3,'eyebrows-left-down':.6,'eyebrows-right-down':.6},pose_LR({'upperarm01*':(8,0,-24),'lowerarm01*':(-36,0,-10),'neck01':(8,0,0),'head':(2,0,-4)}));s.mood='fire';E=eyeU(s);P=Paint(seed=61)
    for e in E:P.el(e[0],e[1],.33,.30,(4,2,2),a=.9,blur=.05,wet=1).el(e[0],e[1],.215,.20,BK,cut=1)
    P.poly([(0,7.20),(.07,7.06),(.15,6.94),(.10,6.90),(.03,6.95),(0,6.99),(-.03,6.95),(-.10,6.90),(-.15,6.94),(-.07,7.06)],BK,wet=1).poly([(0,7.17),(.055,7.05),(.125,6.95),(.09,6.915),(.03,6.965),(0,7.01),(-.03,6.965),(-.09,6.915),(-.125,6.95),(-.055,7.05)],None,cut=1)
    P.poly(capsule(P,lambda x:top(x)+.07,lambda x:bot(x)-.07,w+.07),(60,10,8),a=.8,blur=.03,wet=1);P.poly(capsule(P,top,bot,w),None,cut=1);mp=P.save('aatish')
    sh=N('rags');p=sh.pos();x,y,z=sh.n('SeparateXYZ',{0:p}).outputs;t=sh.noise(5.5,7,.62,p,.8);b=sh.bsdf(Base_Color=sh.mix(sh.ramp(sh.noise(12,6,.6,p),(.35,0.),(.7,1.)),col('#15110e'),col('#4a3a2c')),Roughness=.9,Normal=sh.bump(sh.math('ADD',sh.math('MULTIPLY',sh.noise(7,6,.6,p,1.2),6),sh.noise(120,6,.7,p)),.9,.006));sh.set(b,'Alpha',sh.math('GREATER_THAN',t,.47));sh.set(b,'Emission Color',col('#ff4a08'));sh.set(b,'Emission Strength',sh.ramp(t,(.47,2.5),(.480,0.)));rg=sh.done(b)
    s.shell(torso(s,-.2,.9),.016,rg,'rags',20,.002,hide=False);s.shell(SKIN_V&(RY<1.4)&(RY>-6.2),.018,rg,'pants',14,.002,hide=False)
    s.body(charmat('burn',mp=mp),2);fr=Front(s);maw(s,w,top,bot,(13,12),(.24,.22),.96,.45,toothmat('#b0986a','#1a0e08',.1),front=fr,jag=.06,lipr=.02,lip='#2a0a06',gum='#3a0c08',tongue=False);c=sockets(s,.215,.26,mat=plain('pit','#0a0302',.8,0,1,80,emit='#ff3a04',es=.06),glow='#ff9020',es=11,gr=.07,fr=fr,dz=.03)
    V=[];  # nose hole
    for j in range(6):
        for i in range(20):a=i/20*6.283;t=j/5;q,_=fr.at(math.cos(a)*.15*(1-t),7.03+math.sin(a)*.17*(1-t));V.append(q+np.array([0,0,-.02-.22*t]))
    mesh('nose',s.hq(V),[(j*20+i,j*20+(i+1)%20,(j+1)*20+(i+1)%20,(j+1)*20+i) for j in range(5) for i in range(20)],mat=plain('nz','#060201',.95),coll=s.coll)
    S=Surf([s.bod]);zc=s.jt('spine02')[2]
    for x,z,d,a,b in ((-.085,zc+.04,(-.45,-.6,.8),'#2450b8','#c8b060'),(.075,zc+.09,(.50,-.55,.85),'#d0b020','#a01818'),(.02,zc-.12,(.25,-.9,.45),'#b01828','#c8c0a8'),(-.13,zc-.16,(-.6,-.7,.25),'#1a6a3a','#c8b060')):
        h,n=S.front(x,z)
        if h is not None:rocket(s,h,d,a,b)
    a=s.jt('upperarm01.L');h,n=S.near(a+np.array([.02,-.05,.05]));rocket(s,h,(.7,-.4,.9),'#8a1420','#c8b060')
    wm=plain('wire','#4a4440',.4,1,0);hot=plain('hot','#ffb050',.3,0,0,emit='#ff8a1c',es=16);hc_=s.hp(0,7.3,.5)
    for i in range(34):
        a=RNG.random()*6.283;t=RNG.random()**.5*.85;d=np.array([math.cos(a)*math.sin(t),math.sin(a)*math.sin(t),math.cos(t)]);h,n=S.hit(hc_+d*.5,-d)
        if h is None:continue
        L=RNG.uniform(.03,.09);e=h+d*L+RNG.normal(size=3)*.008;tube('w',[h-d*.004,h+d*L*.5+RNG.normal(size=3)*.003,e],.0009,wm,s.coll,8,res=2)
        if RNG.random()<.6:
            ball('h',e,.0013,hot,coll=s.coll,seg=10)
            for _ in range(16):u=RNG.normal(size=3);u/=np.linalg.norm(u);tube('r',[e,e+u*RNG.uniform(.005,.026)],.00022,hot,s.coll,2,res=1)
    for i in range(70):  # embers in the air
        q=np.array([RNG.normal()*.32,RNG.normal()*.22-.05,RNG.uniform(.5,s.ec[0][0][2]+.3)]);ball('em',q,RNG.uniform(.0005,.0015),hot,coll=s.coll,seg=8)
    area(tuple(s.jt('spine02')+np.array([0,-.55,-.25])),tuple(s.jt('spine02')),'#ff6a1a',5,.3);claws(s,.022,.0045,'#0c0807');s.H=s.ec[0][0][2]+.27;s.fz=s.ec[0][0][2]-.01;s.fd=1.2;return s
