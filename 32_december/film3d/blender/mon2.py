from mon1 import *
def bob(s,mat,zc=6.38,zb=7.5,n=30000):
    """straight bob with a fringe"""
    hh=s.hp(*HC);a=np.degrees(np.arctan2(np.abs(RX),RZ-HC[2]));m=scalp(8.05,7.8,7.1,6.9,6.25);z1=s.hp(0,zc,0)[2];z2=s.hp(0,zb,0)[2]
    def cut(q):q[:,2]=np.maximum(q[:,2],z1+RNG.random()*.004);return True
    def cut2(q):q[:,2]=np.maximum(q[:,2],z2+RNG.random()*.003);return True
    hair(s,m*(~((a<48)&(RY<8.18))),n,.24,drape(hh,0,.2,.10),mat=mat,rad=.00028,nseg=18,lift=.012,stiff=.05,jit=.008,clump=70,keep=cut)
    hair(s,np.clip(scalp(8.0,7.8)*(a<56)*(RY<8.42),0,1),n//3,.085,lambda p,t,i:U3((p-hh)[0]*1.2,-1.2*((p-hh)[2]>.072)-.05,-1.),mat=mat,rad=.00027,nseg=11,lift=.01,stiff=.1,jit=.01,clump=50,keep=cut2,name='bang')
def hang(s,obs,x0,x1,z1,z0,mat,name='apron',gap=.012,nx=40,nz=60,wid=None,solid=.0015):
    """sheet hanging in front: rests on the chest, then falls straight"""
    S=Surf(obs);X=np.linspace(-1,1,nx);V=np.zeros((nz,nx,3));run=np.full(nx,9.)
    for j,z in enumerate(np.linspace(z1,z0,nz)):
        w=wid(j/(nz-1)) if wid else 1;cx,hw=(x0+x1)/2,(x1-x0)/2*w;y=np.array([(lambda h:h[1]-gap if h is not None else 9.)(S.front(cx+u*hw,z)[0]) for u in X])
        for i in range(1,nx):y[i]=min(y[i],y[i-1]+.03) if y[i]>8 else y[i]
        for i in range(nx-2,-1,-1):y[i]=min(y[i],y[i+1]+.03) if y[i]>8 else y[i]
        run=np.minimum(run+.0012,y)
        for _ in range(3):run=np.concatenate([[run[0]],(run[:-2]+2*run[1:-1]+run[2:])/4,[run[-1]]])
        run=np.minimum(run,y);V[j]=np.stack([cx+X*hw,run+.006*np.sin(X*9+j*.05)*(j/nz),np.full(nx,z)],1)
    o=mesh(name,V.reshape(-1,3),[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(nz-1) for i in range(nx-1)],mat=mat,coll=s.coll,sub=1);rest_ob(o,s.foot*.1);m=o.modifiers.new('sol','SOLIDIFY');m.thickness=solid;return o,V
def grip(sd,a=(55,70,45)):
    sg=1 if sd=='R' else -1;return {**{f'finger{i}-{j}.{sd}':(0,0,sg*a[j-1]) for i in range(2,6) for j in (1,2,3)},f'finger1-2.{sd}':(0,0,sg*20),f'finger1-3.{sd}':(0,0,sg*25)}
@char
def compounder():
    s=base(dict(name='compounder',sex='male',age=47,tall=.45,weight=.2,shape={'head/head-square':.5,'nose/nose-scale-horiz':.3,'chin/chin-width':.3}),'stern',{**pose_LR({'upperarm01*':(6,0,-34),'lowerarm01*':(-38,0,-6)}),'lowerarm01.R':(-88,0,-14),'upperarm01.R':(-4,0,32),'neck01':(8,0,0),'head':(4,0,-5),**grip('R'),**grip('L',(25,35,25))})
    s.mood='dead'
    P=Paint(seed=11);P.spots(-.8,.8,6.9,8.3,130,.06,BL,wet=1);P.veins([(-.6,7.6),(.6,7.5),(.1,7.9)],.5,.012,a=.6);P.el(0,7.28,.75,.25,DK,a=.6,blur=.08);P.el(0,6.60,.50,.36,None,cut=1);mp=P.save('comp')
    M=Paint(seed=27);M.el(-.06,6.58,.17,.23,(84,4,8),a=.95,rough=7,wet=.7).el(.10,6.74,.10,.09,(84,4,8),a=.9,rough=6,wet=.7).el(.02,6.66,.36,.30,(84,6,10),a=.35,blur=.06);M.drips([(x,6.55) for x in np.linspace(-.14,.2,8)],(.15,.45),(.015,.035));M.spots(-.7,.7,6.1,7.1,90,.05,BL,wet=.8);mm=M.save('comp_m')
    B=Paint((-3,3,-8,6),150,seed=13);B.poly([(-1.5,2.6),(-.9,3.1),(-.1,2.6),(.0,1.6),(-.5,.8),(-1.3,1.0),(-1.7,1.8)],(76,4,8),a=.95,rough=16,wet=.7);B.poly([(.2,.2),(1.0,.6),(1.4,-.3),(.8,-1.3),(.3,-.9)],(70,4,8),a=.9,rough=16,wet=.6);B.drips([(x,2.0-abs(x+.7)) for x in np.linspace(-1.4,-.05,15)],(1,4.6),(.03,.1),wet=.7);B.drips([(x,0) for x in np.linspace(.3,1.3,11)],(1,3.4),(.03,.09),wet=.7);B.spots(-2.4,2.4,-4,4.6,420,.12,(70,4,8),wet=.7)
    for dx in (0,.17,.34,.52):B.line([(1.15+dx*.5,3.6-dx*.3),(1.05+dx*.5,2.9-dx*.3),(.85+dx*.45,2.1-dx*.2)],(.11,.05),(76,4,8),a=.8,blur=.03,wet=.5)
    bm=B.save('comp_a');g=cloth('scr','#2c4a3e',worn=.8,wr=.4,bmap=bm,stain=('#1a1410',.38,5.));top=s.shell(torso(s,-.5,.86,'none',.7,.5),.014,g,'scrub',20);slv=s.shell(torso(s,3.2,.86)&(bw('lowerarm')<.55)&(np.abs(RX)>1.1),.016,g,'slv',12);leg=s.shell(SKIN_V&(HANDW+ARMW<.05)&(RY<1.3)&(RY>-7.5)&(bw('foot|toe')<.3),.018,g,'pant',18);s.wear('shoes04',plain('boot','#8a8a80',.35,0,.3,20,coat=.4,grime=.9))
    nk=s.jt('neck01');ap=cloth('apron','#a39a86',rough=.42,sheen=0,worn=.8,wr=.5,bmap=bm,stain=('#3a2a18',.40,3.),coat=.2);st=legs_body(s);wd=lambda t:float(np.interp(t,[0,.17,.27,1],[.62,.72,1.08,1.16]));o,V=hang(s,[st,top,leg],-.185,.185,nk[2]-.10,s.jt('lowerleg01.L')[2]-.12,ap,wid=wd);drop(st)
    for sg,i in ((-1,0),(1,-1)):q=V[0][i];tube('strap',[q,(q+nk)/2+np.array([sg*.02,-.045,.055]),nk+np.array([sg*.06,.0,.03]),nk+np.array([sg*.03,.07,.03])],.006,ap,s.coll,24,res=3)
    zz=int(.27*59);S=Surf([top]);
    for i,sg in ((0,-1),(-1,1)):q=V[zz][i];tube('tie',[q,q+np.array([sg*.02,.08,.0]),q+np.array([-sg*.03,.2,.0])],.005,ap,s.coll,20,res=3)
    gl=plain('glove','#6a060c',.16,0,.35,90,coat=1);s.shell((HANDW>.15)|((bw('lowerarm02')>.55)&SKIN_V&(np.abs(RX)>3.6)),.0028,gl,'glove',1,.0008)
    a=np.degrees(np.arctan2(np.abs(RX),RZ-HC[2]));capv=SKIN_V&(HEADW>.3)&(RY>np.interp(a,[0,40,75,110,150,180],[7.66,7.62,7.40,7.30,6.75,6.7]))&~((np.abs(RX)>.76)&(RY<7.5))
    s.hide&=~capv;cap=cloth('cap','#2f5244',worn=.7,wr=.9,pos=None,stain=('#4a0408',.36,13.));f=BQ[capv[BQ].all(1)];C=relax(s.B,f,8,rim=True);n=normals(C,f);ang=np.arctan2(RX,RZ-HC[2]);hgt=np.clip((RY-7.5)/.6,0,1);d=.008+.012*np.sin(np.clip(hgt,0,1)*2.2)+.0035*np.sin(ang*22)*(1-hgt*.6);co=mesh('cap',C+n*d[:,None],f,mat=cap,coll=s.coll,sub=2);restattr(co,s.rest);clean(co)
    E=adj(f,NV);e=np.concatenate([np.sort(np.stack([f[:,i],f[:,(i+1)%4]],1),1) for i in range(4)]);u,cn=np.unique(e,axis=0,return_counts=True);rb=u[cn==1];nb={};[nb.setdefault(a_,[]).append(b_) or nb.setdefault(b_,[]).append(a_) for a_,b_ in rb];loop=[rb[0][0]];seen={loop[0]}
    while True:
        k=[x for x in nb[loop[-1]] if x not in seen]
        if not k:break
        loop.append(k[0]);seen.add(k[0])
    if len(loop)>20:
        q=(C+n*.008)[loop];
        for _ in range(3):q=(np.roll(q,1,0)+2*q+np.roll(q,-1,0))/4
        tube('capr',q,.006,cap,s.coll,0,True,res=4)
    s.body(skin('csk',dict(skin=SK['mid'],map=mp,**{**DEAD,'tone':'#c0c4b4'})),1);fr=Front(s)
    # mask with pleats
    nx,ny=46,40;V=[]
    G=np.zeros((ny,nx,3));GN=np.zeros((ny,nx))
    for j in range(ny):
        t=j/(ny-1);y=7.10-.98*t
        for i in range(nx):u=i/(nx-1)*2-1;p,nn=fr.at(u*(.72-.10*(2*t-1)**2),y-.10*abs(u)**2*(1-t)+.16*abs(u)**2*t);G[j,i]=p;GN[j,i]=nn[0]
    Z=G[...,2].copy()
    for _ in range(260):  # stretched cloth: no lips to be seen under it
        Z[1:-1,1:-1]=(Z[:-2,1:-1]+Z[2:,1:-1]+Z[1:-1,:-2]+Z[1:-1,2:])/4;Z[:12]=np.maximum(Z[:12],G[:12,:,2])
    G[...,2]=Z
    for j in range(ny):
        t=j/(ny-1);y=7.10-.98*t
        for i in range(nx):
            u=i/(nx-1)*2-1;w=.72-.10*(2*t-1)**2;x=u*w;p,nn=G[j,i],[GN[j,i]];bl=(1-u*u)*math.sin(math.pi*min(1,t*.96+.03))**.6;V.append(p+np.array([0,0,.06+.135*bl+.018*(1-u*u)**.5*((t*4.2)%1-.5)])+np.array([nn[0],0,0])*.03)
    mk=cloth('mask','#7f9a92',rough=.8,worn=.6,pos=mm,wr=.25);o=mesh('mask',s.hq(V),[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],mat=mk,coll=s.coll,sub=1);restattr(o,B3(np.array(V)));restattr(o,np.array(V),'pos');m=o.modifiers.new('sol','SOLIDIFY');m.thickness=.0012
    V=np.array(V).reshape(ny,nx,3)
    for sg,i in ((-1,0),(1,-1)):
        for j,ey in ((1,7.45),(-2,6.88)):tube('loop',s.hq([V[j][i],(V[j][i]+np.array([sg*.86,ey,.5]))/2+np.array([sg*.06,0,.03]),[sg*.90,ey,.42]]),.0014,mk,s.coll,14,res=2)
    # goggles
    k=np.linalg.norm(np.diff(s.hq([[0,0,0],[1,0,0]]),axis=0));br=plain('ggl','#2a2420',.35,.6,.5,60,grime=.6);bs=plain('ggb','#7a5a30',.3,1,.4,60,grime=.6);rd=plain('ggr','#a00808',.06,0,0,coat=1,emit='#ff1408',es=2.2);s.ec=[]
    for sg in (1,-1):
        p=eyefront(fr,sg,.03);c=s.hq(p)[0];d=s.hq(p+np.array([sg*.20,-.02,1]))[0]-c;r=.235*k
        orient(lathe('gog',[(r*.95,-.012),(r*1.12,-.008),(r*1.10,.010),(r*1.0,.020),(r*.90,.021),(r*.86,.014)],br,s.coll,n=48,sub=1),c,d);orient(lathe('gogb',[(r*1.0,.014),(r*1.10,.016),(r*1.08,.025),(r*.93,.027),(r*.90,.018)],bs,s.coll,n=48,sub=1),c,d);o=lathe('lens',[(r*.92,.017),(r*.7,.0225),(r*.4,.0255),(.0001,.0265)],rd,s.coll,n=40);orient(o,c,d)
        for a_ in np.linspace(0,6.283,7)[:-1]:ball('scr',o.matrix_world@Vector((math.cos(a_)*r*1.01,math.sin(a_)*r*1.01,.0275)),.0022,bs,coll=s.coll,seg=10)
        g2=ball('pin',o.matrix_world@Vector((0,0,.0262)),.007,plain('pn','#ffd0a0',.3,0,0,emit='#ffb070',es=14),(1,.5,1),16,s.coll);s.ec.append((c,.012))
        q=[c+np.array([sg*r*1.05,.004,0])]+list(s.hq([[sg*.80,7.33,.95],[sg*.93,7.36,.35],[sg*.80,7.4,-.15],[sg*.35,7.45,-.48],[0,7.45,-.52]]));tube('strap',q,.0068,plain('strp','#14100e',.7,0,.4),s.coll,40)
    tube('bridge',[s.ec[0][0]+np.array([-.235*k,0,.0]),(s.ec[0][0]+s.ec[1][0])/2+np.array([0,-.012,.006]),s.ec[1][0]+np.array([.235*k,0,0])],.0042,bs,s.coll,14)
    # bone saw in the right fist
    wr,pm,i0,l0,t1=handf(s,'R');ax=(i0-l0)/np.linalg.norm(i0-l0);c=(pm+t1)/2;c=c+np.cross(ax,(i0-wr)/np.linalg.norm(i0-wr))*0;sd_=(i0-wr)/np.linalg.norm(i0-wr);sd_=sd_-ax*(sd_@ax);sd_/=np.linalg.norm(sd_);nn=np.cross(ax,sd_)
    st_=N('steel');tc=st_.n('TexCoord').outputs['Object'];f_=st_.ramp(st_.noise(16,6,.7,tc,.6),(.50,0.),(.56,1.));st_=st_.done(st_.bsdf(Base_Color=st_.mix(f_,col('#a8acb0'),col('#5a0508')),Metallic=st_.math('SUBTRACT',1,f_),Roughness=st_.ramp(st_.noise(30,5,.6,tc),(.3,.18),(.7,.45))))
    L=.36;hh_=.062;nt=46;pts=[(0,hh_),(L*.8,hh_*.95),(L,hh_*.45),(L,0)]+[q for i in range(nt) for q in ((L-L*i/nt,0),(L-L*(i+.5)/nt,-.007))]+[(0,0)];V=[];T=.0011
    for z in (-T,T):V+=[c+ax*(.055+x)+sd_*(y-.02)+nn*z for x,y in pts]
    n_=len(pts);o=mesh('saw',V,[tuple(range(n_))[::-1],tuple(range(n_,2*n_))]+[(i,(i+1)%n_,n_+(i+1)%n_,n_+i) for i in range(n_)],mat=st_,coll=s.coll,smooth=False);tube('spine',[c+ax*.05+sd_*(hh_-.02),c+ax*(.055+L*.8)+sd_*(hh_*.95-.02)],.004,bs,s.coll,10);tube('hnd',[c-ax*.07,c-ax*.03+sd_*-.004,c+ax*.02,c+ax*.07+sd_*.006],np.array([1,.8,.9,1.1])*.0145,plain('hw','#2e1a10',.45,0,.5,50,coat=.3),s.coll,20)
    s.H=s.ec[0][0][2]+.27;return s
@char
def ginni():
    s=base(dict(name='ginni',sex='female',age=9.5,weight=-.4,shape={'torso/torso-scale-horiz':-.55,'head/head-round':.2,'cheek/lr-cheek-volume':-.3,'eyes/lr-eye-scale':.7,'mouth/mouth-scale-horiz':.2,'chin/chin-width':-.3}),{'mouth-corner-puller':.75,'mouth-compression':.1,'eyebrows-left-inner-up':.3,'eyebrows-right-inner-up':.3},{'neck01':(5,0,8),'head':(4,0,12)});s.mood='dead'
    E=eyeU(s);P=Paint(seed=21)
    for e in E:x,y=e[:2];P.el(x,y,.34,.31,(18,10,18),a=.97,blur=.06).el(x,y,.215,.195,BK,cut=1);P.drips([(x+d,y-.14) for d in (-.14,-.08,-.02,.05,.11)],(.35,1.5),(.014,.036),(8,4,8))
    P.veins([(-.6,7.6),(.62,7.5),(-.5,6.6),(.5,6.5),(.25,7.9),(-.3,6.2),(.1,6.1)],.55,.013,(44,40,78),a=.8);P.el(0,6.66,.34,.11,(46,20,34),a=.7,blur=.035);[P.line([(sg*.19,6.68),(sg*.30,6.75),(sg*.42,6.88),(sg*.50,7.02)],(.035,.008),(40,2,8),a=.95,blur=.004,wet=.9,hi=.5) for sg in (-1,1)];P.drips([(sg*x,y) for sg in (-1,1) for x,y in ((.30,6.74),(.42,6.87))],(.08,.25),(.010,.018));mp=P.save('ginni')
    fk=cloth('frock','#46506a',worn=.7,wr=.35,stain=('#16141c',.38,4.));t=s.shell(torso(s,.9,.62)|(SKIN_V&(RY>4.9)&(RY<5.6)&(HEADW<.3)&(np.abs(RX)<1.2)),.012,fk,'frock',14)
    z=s.jt('spine04')[2]+.02;longskirt(s,z,s.jt('lowerleg01.L')[2]-.01,fk,.75,15,.016,200,22,.016,solid=.002);zb=z+.004;st=legs_body(s);V,F=radial(s,[st],zb+.018,zb-.018,60,4,.026);drop(st);o=mesh('belt',V,F,mat=cloth('belt','#101014',rough=.5),coll=s.coll,sub=1);rest_ob(o)
    nr=np.hypot(RX,(RZ-.12)*.95);wh=cloth('coll','#c9bfb4',worn=.7,stain=('#4a2a1a',.36,9.));s.shell(SKIN_V&(nr<1.12)&(nr>.40)&(RY>4.75)&(RY<5.75)&(HEADW<.3)&~((np.abs(RX)<.05+np.clip(5.45-RY,0,1)*.28)&(RZ>.5)),.021,wh,'collar',10,.0025)
    S=Surf([t]);nk=s.jt('neck01');z0=nk[2]-.012;q=[];
    V=[]
    for j,tt in enumerate(np.linspace(0,1,14)):
        zz=z0-.02-.155*tt;w=np.interp(tt,[0,.08,.85,1],[.011,.010,.024,.002]);h,n=S.front(0,zz);h=h if h is not None else np.array([0,-.1,zz])
        for u in np.linspace(-1,1,5):V.append([u*w,h[1]-.014-.004*(1-u*u),zz])
    bk=cloth('tie','#0c0c10',rough=.6);o=mesh('tie',V,[(j*5+i,j*5+i+1,j*5+i+6,j*5+i+5) for j in range(13) for i in range(4)],mat=bk,coll=s.coll,sub=1);rest_ob(o);m=o.modifiers.new('sol','SOLIDIFY');m.thickness=.003;ball('knot',np.array([0,V[2][1]-.002,z0-.018]),.013,bk,(1,.7,1),20,s.coll)
    sk=cloth('sock','#b8b0a4',worn=.8,b='#a8a094',pat='column',sc=160,stain=('#2a1a12',.36,8.));s.shell(SKIN_V&(RY<-4.9)&(RY>-8)&(bw('toe')<.9),.0045,sk,'sock',3,.0015);s.wear('shoes01',plain('shoe','#08080a',.16,0,.1,coat=1))
    s.body(skin('nsk',dict(map=mp,**{**DEAD,'tone':'#ccd2d4','sat':.22,'bump':.2,'spots':.25})),1);fr=Front(s,(.3,6.45,6.8));sockets(s,.215,.34,fr=fr,mat=plain('pit','#060102',.35,0,1,70,coat=.6));s.brows('eyebrow001','#0c0808',.7,None)
    hm=hairmat('nh','#0b0808',.22,.15);bob(s,hm,6.30,7.56,24000);rd=plain('bow','#8a0a12',.32,0,.25,60,coat=.35);c=s.hp(0,8.62,.50);a=np.array(s.hp(1,8.62,.5)-c);a/=np.linalg.norm(a)
    for sg in (-1,1):
        V=[];nu,nv=15,20
        for i in range(nu):
            u=i/(nu-1);r=.007+.030*math.sin(u*math.pi*.62)**.8
            for j in range(nv):b=j/nv*6.283;V.append(c+a*sg*(.004+.072*u)+np.array([0,math.sin(b)*r*.45*(1-.5*u*u),math.cos(b)*r+.010*u]))
        o=mesh('bow',V,[(i*nv+j,i*nv+(j+1)%nv,(i+1)*nv+(j+1)%nv,(i+1)*nv+j) for i in range(nu-1) for j in range(nv)]+[tuple((nu-1)*nv+j for j in range(nv))],mat=rd,coll=s.coll,sub=1)
        V=[];
        for i in range(10):
            u=i/9;p=c+a*sg*(.006+.030*u)+np.array([0,-.012-.040*math.sin(u*1.5),-.006-.058*u*u]);w=.006+.010*u;V+=[p-a*w,p+a*w]
        o=mesh('tail',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(9)],mat=rd,coll=s.coll,sub=2);m=o.modifiers.new('sol','SOLIDIFY');m.thickness=.0015
    ball('kn',c,.0135,rd,(1,.8,1.1),20,s.coll);claws(s,.008,.002,'#1a1416');s.H=s.ec[0][0][2]+.30;s.fz=s.ec[0][0][2]+.005;s.fd=1.1;return s
