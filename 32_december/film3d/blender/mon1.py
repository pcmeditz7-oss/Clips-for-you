from gore import *
def collar_tube(s,mat,r=.066,t=.008,z=.012,gap=.25,tilt=.01,n=30):
    nk=s.jt('neck01');return tube('collar',[nk+np.array([math.sin(a)*r,-.008-math.cos(a)*r*1.06,z-tilt*math.cos(a)]) for a in np.linspace(gap,6.283-gap,n)],t,mat,s.coll,0,res=4)
@char
def girdhari():
    w=.60;top=lambda x:6.76+.36*(abs(x)/w)**2;bot=lambda x:top(x)-.47*max(0,1-(x/w)**2)**.6
    P=Paint(seed=3);P.el(-.307,7.28,.30,.27,DK,a=.9,blur=.05).el(.307,7.28,.30,.27,DK,a=.9,blur=.05);P.poly(capsule(P,lambda x:top(x)+.07,lambda x:bot(x)-.07,w+.05),(92,14,16),a=.85,blur=.028,wet=.5)
    for y in (7.85,7.75,7.66):P.line([(x,y+.03*math.cos(x*7)) for x in np.linspace(-.42,.42,20)],.012,(60,40,40),a=.6,blur=.006,hi=.0)
    P.veins([(-.6,7.6),(.6,7.7),(-.5,6.3),(.55,6.4)],.45,.011,(60,50,84),a=.5);X=np.linspace(-.54,.54,13);holes=[(x,top(x)+.075) for x in X]+[(x,bot(x)-.075) for x in X]
    for h in holes:P.el(h[0],h[1],.02,.02,(50,2,6),wet=1)
    P.drips([h for i,h in enumerate(holes) if i%2==0],(.06,.34),(.010,.02));P.drips([(-.33,7.1),(-.25,7.12),(.3,7.1),(.36,7.14)],(.2,.45),(.012,.022));P.poly(capsule(P,top,bot,w),None,cut=1);mp=P.save('girdhari')
    s=base(dict(name='girdhari',sex='male',age=58,tall=.2,weight=-.55,shape={'cheek/lr-cheek-volume':-.9,'cheek/lr-cheek-bones':.7,'chin/chin-width':-.2,'nose/nose-scale-horiz':-.2,'head/head-oval':.5,'forehead/forehead-scale-vert':.3,'eyes/lr-eye-bag':.8}),{'mouth-corner-puller':.9,'eyebrows-left-inner-up':.6,'eyebrows-right-inner-up':.6})
    s.mood='dead';red=cloth('unif','#7c0a10',rough=.7,sheen=.04,worn=.6,wr=.3,stain=('#1c0406',.40,4.));gold=plain('gold','#b8863a',.28,1,.3,60,grime=.5);blk=cloth('pant','#0c0c10',worn=.5,wr=.3)
    top_=s.shell(torso(s,-.6,.60)|(SKIN_V&(RY>4.9)&(RY<5.95)&(HEADW<.4)&(np.abs(RX)<1.2)),.017,red,'tunic',22,.004);s.wear('male_casualsuit05',blk,comps=[1]);s.wear('shoes04',plain('shoe','#070708',.2,0,.1,coat=.8))
    nk=s.jt('neck01')
    for j in range(3):tube('col',[nk+np.array([math.sin(a)*.071,-.010-math.cos(a)*.076,-.004+.014*j-.010*math.cos(a)]) for a in np.linspace(.10,6.18,34)],.0095,red,s.coll,0,res=4)
    tube('colg',[nk+np.array([math.sin(a)*.072,-.010-math.cos(a)*.077,.038-.010*math.cos(a)]) for a in np.linspace(.12,6.16,34)],.0045,gold,s.coll,0,res=4)
    S=Surf([top_]);bm=plain('btn','#c89a48',.2,1,0,coat=.3);z0=nk[2]-.095;buttons(s,S,[(sg*(.068-.006*i),z0-.085*i) for i in range(5) for sg in (-1,1)],bm,.0125)
    for sg in (-1,1):  # braid
        q=[]
        for z in np.linspace(z0+.03,z0-.40,24):
            h,n=S.front(sg*.006,z);q.append(h+n*.002 if h is not None else None)
        q=[a for a in q if a is not None];tube('line',q,.0016,gold,s.coll,50)
    for i in range(5):
        q=[]
        for x in np.linspace(-.066+.006*i,.066-.006*i,16):
            h,n=S.front(x,z0-.085*i-.012*(1-(x/.066)**2));q.append(h+n*.003) if h is not None else 0
        if len(q)>4:tube('braid',q,.0026,gold,s.coll,40)
    for sd,sg in (('L',1),('R',-1)):
        a=s.jt('upperarm01.'+sd);h,n=S.near(a+np.array([sg*.005,-.01,.10]));o=ball('ep',h+np.array([0,0,.004]),.056,gold,(1,.95,.22),32,s.coll);o.rotation_euler=(0,sg*.32,0)
        for k in np.linspace(-2.0,2.0,34):
            d=np.array([sg*math.cos(k),-math.sin(k)*.95,0]);p=h+d*.052+np.array([0,0,-.008-.016*max(0,math.cos(k))]);tube('fr',[p,p+d*.006+np.array([0,0,-.02]),p+d*.007+np.array([0,0,-.055+RNG.normal()*.004])],.0023,gold,s.coll,6,res=2)
    h,n=S.front(-.115,z0-.17);cd=mesh('tag',[(-.032,-.02,0),(.032,-.02,0),(.032,.02,0),(-.032,.02,0)],[(0,1,2,3)],mat=plain('tg','#b8a888',.5,0,.2,40,grime=.7),coll=s.coll,smooth=False);orient(cd,h+n*.006,n);letters('32',.032,plain('k','#120808',.6),s.coll,h+n*.0066,n,ext=.0002)
    s.body(skin('gsk',dict(skin=SK['old'],map=mp,**{**DEAD,'tone':'#c4b8a4','coat':.35,'rough':.34,'sat':.45})),1);s.add('tongue',plain('tongue','#4a1a1a',.3),name='t') if 0 else None
    fr=maw(s,w,top,bot,(18,16),(.15,.13),.94,mat=toothmat('#d0bc8c','#5a3c18',.15),jag=.12)
    th=plain('thread','#0a0708',.7,0,.5,200);q=s.hq([[0,0,0],[1,0,0]]);k=np.linalg.norm(q[1]-q[0])
    for i,x in enumerate(X):
        a,b=(x,top(x)+.075),(x+RNG.normal()*.03,bot(x)-.075);L=[fr.at(a[0],a[1],.01)[0]]
        for t in (.12,.5,.88):p,n=fr.at(a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t);L.append(p+n*.03)
        L.append(fr.at(b[0],b[1],.01)[0]);tube('stitch',s.hq(L),.0085*k,th,s.coll,16,res=3)
        if i<len(X)-1 and i%3==1:c=(X[i+1],bot(X[i+1])-.075);L=[fr.at(a[0],a[1],.01)[0]]+[fr.at(a[0]*(1-t)+c[0]*t,a[1]*(1-t)+c[1]*t)[0]+np.array([0,0,.05]) for t in (.15,.5,.85)]+[fr.at(c[0],c[1],.01)[0]];tube('stitch',s.hq(L),.008*k,th,s.coll,16,res=3)
    s.ec=[];
    for sg,cc in ((-1,'#15120f'),(1,'#8a6a3a')):
        p=eyefront(fr,sg,.05);c=s.hq(p)[0];d=s.hq(p+np.array([sg*.25,.05,1]))[0]-c;r=.20*k;bm=plain('bt',cc,.22,0,.15,30,coat=.9,grime=.4);o=lathe('button',[(0,.0032),(r*.62,.0032),(r*.72,.0062),(r*.93,.0062),(r,.0035),(r,0),(r*.9,-.003),(0,-.003)],bm,s.coll,n=48,sub=1);orient(o,c,d);M=o.matrix_world
        for a in range(4):
            x,y=math.cos(a*1.5708+.785)*r*.3,math.sin(a*1.5708+.785)*r*.3;bh=ball('h',M@Vector((x,y,.0031)),r*.125,plain('hole','#020101',.9,0,0),(1,1,.35),14,s.coll);bh.rotation_euler=M.to_euler()
        rt=plain('rt','#7a0a10',.6,0,.3,200)
        for a in (0,1):
            x,y=math.cos(a*1.5708+.785)*r*.3,math.sin(a*1.5708+.785)*r*.3
            for dd in (-.0009,.0009):tube('x',[M@Vector((x+dd,y,.002)),M@Vector((x*.5+dd,y*.5,.0062)),M@Vector((-x*.5+dd,-y*.5,.0066)),M@Vector((-x+dd,-y,.002))],.0011,rt,s.coll,12,res=2)
        for a in np.linspace(0,6.283,9)[:-1]+.2:
            p1,_=fr.at(sg*.307+math.cos(a)*.27,7.29+math.sin(a)*.25,-.0);tube('s2',[M@Vector((math.cos(a)*r*.96*(1),math.sin(a)*r*.96,.003)),(np.array(M@Vector((math.cos(a)*r*1.1,math.sin(a)*r*1.1,.004)))),s.hq(p1)[0]],.0008,th,s.coll,8,res=2)
        s.ec.append((c,.012))
    s.brows('eyebrow009','#3a3430',.8,None)
    a=np.degrees(np.arctan2(np.abs(RX),RZ-HC[2]));hair(s,scalp(7.9,7.7,7.05,6.9,6.3,top=7.9)*(a>62),2600,.028,lambda p,t,i:U3(0,.5,-1),mat=hairmat('gh','#4a4440',.4,.4),rad=.00024,lift=.004,jit=.06)
    fz=cloth('fez','#7c0a10',rough=.75,sheen=.04,worn=.6,stain=('#1c0406',.4,6.));tp=s.hp(.02,8.02,.52);up=s.hp(.02,9,.44)-tp;up/=np.linalg.norm(up)
    o=lathe('fez',[(.0935,-.012),(.0945,0),(.083,.095),(.080,.100),(.0,.102)],fz,s.coll,n=64,ell=(.90,1.08));rest_ob(o);orient(o,tp,up,(0,1,0));o2=lathe('band',[(.0955,.008),(.0965,.010),(.0948,.026),(.0935,.027)],gold,s.coll,n=64,ell=(.90,1.08));orient(o2,tp,up,(0,1,0))
    f=tp+up*.064;letters('32',.056,gold,s.coll,f+np.array([0,-.103,.001]),np.array([0,-1,.12]),ext=.0015)
    for i in range(16):b=tp+up*.104;d=np.array([math.cos(i),math.sin(i),0])*.0035;e=b+np.array([.075,-.03,0]);tube('tas',[b,b+up*.004+np.array([.04,-.015,0]),e+d,e+d*1.4+np.array([0,0,-.055])],.0011,gold,s.coll,14,res=2)
    s.H=s.ec[0][0][2]+.34;s.fd=1.2;s.fz=s.ec[0][0][2]+.02;return s
def longskirt(s,z1,z0,mat,flare,folds,fold,na=150,nz=30,gap=.014,open_=None,solid=0,name='skirt',fn=None,sub=1):
    st=legs_body(s);o=skirt_(s,[st],z1,z0,mat,name,sim=False,gap=gap,flare=flare,folds=folds,fold=fold,na=na,nz=nz,open_=open_,solid=solid,fn=fn,sub=sub);drop(st);return o
@char
def rosy():
    D=.95;w=.33;top=lambda x:6.70+.10*math.sqrt(max(0,1-(x/w)**2))-.0;bot=lambda x:6.66-.14-D*max(0,1-(x/w)**4)**.5
    P=Paint(seed=5);
    for sg in (-1,1):P.el(sg*.307,7.27,.36,.33,(20,12,18),a=.97,blur=.06).el(sg*.307,7.28,.21,.18,BK,cut=1)
    P.poly(capsule(P,lambda x:top(x)+.06,lambda x:bot(x)-.05,w+.07),(60,8,12),a=.8,blur=.03,wet=.5);P.veins([(-.7,7.4),(.7,7.5),(-.55,6.5),(.55,6.6),(-.3,8.0),(.3,7.95),(.6,6.9),(-.65,7.0)],.6,.014,(48,36,70),a=.8);P.drips([(sg*(.307+d),7.12) for sg in (-1,1) for d in (-.15,-.08,-.01,.06,.13)],(.35,1.25),(.016,.038),(8,4,8));P.drips([(x,5.56) for x in np.linspace(-.22,.22,8)],(.2,.7),(.014,.03));P.drips([(-.28,6.1),(.28,6.0),(-.3,6.3),(.3,6.25)],(.2,.6),(.012,.022));P.poly(capsule(P,top,bot,w),None,cut=1);mp=P.save('rosy')
    s=base(dict(name='rosy',sex='female',age=24,tall=.25,weight=-.75,post=jawdrop(D,.86,wide=.16),shape={'torso/torso-scale-horiz':-.55,'cheek/lr-cheek-volume':-1,'cheek/lr-cheek-bones':.8,'head/head-oval':.6,'eyes/lr-eye-scale':.6,'nose/nose-scale-horiz':-.5,'chin/chin-width':-.4}),{'eyebrows-left-inner-up':1,'eyebrows-right-inner-up':1,'mouth-open':.1},pose_LR({'upperarm01*':(8,0,-30),'lowerarm01*':(-34,0,-8),'neck01':(-6,0,3),'head':(-3,0,4)}))
    s.mood='dead';B=Paint((-3,3,-8,6),150,seed=8);B.drips([(x,4.9+.4*B.r.random()) for x in np.linspace(-.55,.55,16)],(.8,4.2),(.03,.10),(64,4,8),wet=.6);B.poly([(-.5,5.2),(.5,5.2),(.45,4.3),(.1,3.7),(-.4,4.2)],(70,4,8),a=.9,rough=10,wet=.6);B.spots(-1.6,1.6,-3,4.6,160,.10,(60,4,8),wet=.5);B.poly([(-3,-8),(3,-8),(3,-6.2),(-3,-6.0)],(46,36,26),a=.8,blur=.35);bm=B.save('rosy_d')
    def lace(n,p):
        q=n.n('Mapping',{'Vector':p});q.inputs['Scale'].default_value=(1,1,1);v=n.n('TexVoronoi',{'Scale':85,'Vector':q.outputs[0]},feature='DISTANCE_TO_EDGE').outputs[0];v2=n.n('TexVoronoi',{'Scale':19,'Vector':q.outputs[0]}).outputs[0];return n.math('MAXIMUM',n.math('LESS_THAN',v,.13),n.math('LESS_THAN',v2,.36))
    lc=cloth('lace','#cfc6ba',worn=.5,bmap=bm,alpha=lace,rough=.8);sat=cloth('satin','#c8bfb2',rough=.36,sheen=.1,worn=.7,wr=.45,bmap=bm);hem=cloth('hem','#c6bdb0',rough=.5,worn=.8,wr=.45,bmap=bm,rag=(7,.30,-.62,.22))
    s.shell(torso(s,.3,.56)|(SKIN_V&(RY>4.9)&(RY<5.7)&(HEADW<.3)&(np.abs(RX)<1.2)),.004,lc,'lace',6,0,hide=False);s.shell(torso(s,-.4,.9,'none')&(RY<4.75),.008,sat,'bod',10)
    z=s.jt('spine04')[2]+.02;longskirt(s,z,.005,hem,1.5,17,.035,220,40,.012);longskirt(s,z-.01,.02,sat,1.1,13,.03,180,30,.006,name='under')
    s.body(skin('rsk',dict(map=mp,**{**DEAD,'tone':'#c3cbd0','sat':.2})),1);fr=Front(s,(.60,5.5,7.02));maw(s,w,top,bot,(11,9),(.17,.16),.9,.55,toothmat('#b8a070','#3a2410',.35),front=fr,jag=.22,lipr=.026,cav='#120104');sockets(s,.21,.30,glow='#e8f0ff',es=9,gr=.020,fr=fr)
    sl=plain('slime','#b8b0a8',.05,0,.2,60,coat=1,trans=.85)
    for i in range(11):
        x=RNG.uniform(-.24,.24);a,_=fr.at(x,top(x)-.12,.09);b,_=fr.at(x+RNG.normal()*.03,bot(x)+.12,.09);tube('slime',s.hq([a,(a+b)/2+np.array([0,0,-.02]),b]),np.array([1,.28,.24,.3,1])*.0011*RNG.uniform(.6,1.5),sl,s.coll,18,res=3)
    s.brows('eyebrow001','#0c0808',.7,None);hh=s.hp(*HC);hm=hairmat('rh','#0a0708',.22,.15,wet=.5);a=np.degrees(np.arctan2(np.abs(RX),RZ-HC[2]))
    hair(s,scalp(8.02,7.85,7.15,6.9,6.25),22000,.52,drape(hh,0,.2,.0),mat=hm,rad=.00027,nseg=22,lift=.008,stiff=.05,jit=.012,clump=55)
    hair(s,scalp(8.02,7.85)*((a<62)&(RY>7.85)),110,.36,lambda p,t,i:U3((p-hh)[0]*(3-4*t),-.5*(1-t)**2,-1.),mat=hm,rad=.00032,nseg=20,lift=.006,jit=.05,clump=7,name='face')
    # veil
    vm=N('veil');p=vm.n('BsdfPrincipled',{'Base Color':col('#d8d2ca'),'Roughness':.8});tl=vm.n('BsdfTranslucent',{0:col('#d8d2ca')});mx=vm.n('MixShader',{0:.5,1:p,2:tl});ps=vm.pos();h_=vm.ramp(vm.noise(5,6,.65,ps,.8),(.33,0.),(.37,1.));vm=vm.done(vm.n('MixShader',{0:vm.math('SUBTRACT',1,vm.math('MULTIPLY',h_,vm.ramp(vm.noise(60,3,.6,ps),(.2,.24),(.8,.5)))),1:mx,2:vm.n('BsdfTransparent')}))
    cz=hh[2];R=[(.0,.118),(.05,.112),(.085,.085),(.103,.045),(.112,0),(.116,-.06),(.128,-.14),(.20,-.22),(.235,-.34),(.25,-.5),(.28,-.75),(.33,-1.05),(.38,-cz+.03 if cz<1.3 else -1.3)]
    V=[];na=120
    for j,(r,z) in enumerate(R):
        for i,a in enumerate(np.linspace(-2.25,2.25,na)):
            f=max(0,-z-.02);k=min(1,f*3);rr=r*(1+.10*k*math.sin(a*13+j*.15)+.06*k*math.sin(a*29));V.append((math.sin(a)*rr*(1.04),hh[1]+.012+math.cos(a)*rr*1.12+.01*k,cz+z+(0 if j else .0)))
    o=mesh('veil',V,[(j*na+i,j*na+i+1,(j+1)*na+i+1,(j+1)*na+i) for j in range(len(R)-1) for i in range(na-1)],mat=vm,coll=s.coll,sub=2);rest_ob(o)
    # dried flower crown, pearls
    fl=[plain('fl%d'%i,c,.8,0,.8,120) for i,c in enumerate(['#3a1c16','#4a2a20','#5a1a1e'])];lf=plain('leaf','#2a2818',.8)
    for i,a in enumerate(np.linspace(-2.2,2.2,17)):
        c=hh+np.array([math.sin(a)*.098,-math.cos(a)*.115+.005,.070+.014*math.cos(a)+RNG.normal()*.003]);r=.019*(1+RNG.normal()*.15)
        for j in range(15):
            b=j*2.4;q=r*math.sqrt(j/15);nrm=np.array([math.sin(a),-math.cos(a),.55]);nrm/=np.linalg.norm(nrm);t1=np.cross(nrm,[0,0,1]);t1/=np.linalg.norm(t1);t2=np.cross(nrm,t1);o=ball('pt',c+t1*math.cos(b)*q+t2*math.sin(b)*q+nrm*(.008*(1-j/15)),r*.55,fl[(i+j//5)%3],(1,.9,.35),10,s.coll);o.rotation_euler=Vector(nrm+ (t1*math.cos(b)+t2*math.sin(b))*.9).to_track_quat('Z','Y').to_euler()
    S=Surf([o for o in s.coll.objects if o.name.startswith('bod') or o.name.startswith('lace')]);pm=plain('pearl','#d8cfc0',.18,0,0,coat=1)
    for row in (0,1):
        for u in np.linspace(-1,1,27+row*6):
            h,n=S.front(u*(.060+.012*row),s.jt('neck01')[2]-.02-(.07+.05*row)*(1-u*u))
            if h is not None:ball('pearl',h+n*.004,.0043,pm,coll=s.coll,seg=14)
    claws(s,.02,.0036,'#2a1c1c');s.H=s.ec[0][0][2]+.28;s.fz=s.ec[0][0][2]-.06;s.fd=1.15;return s
