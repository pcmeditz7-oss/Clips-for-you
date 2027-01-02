from mon2 import *
@char
def naqli():
    w=.56;top=lambda x:6.77+.40*(abs(x)/w)**2;bot=lambda x:top(x)-.34*max(0,1-(x/w)**2)**.55
    def fin(s):
        E=eyeU(s);P=Paint(seed=31)
        for e in E:P.el(e[0],e[1],.36,.33,(10,6,10),a=.98,blur=.07).el(e[0],e[1],.20,.17,BK,cut=1)
        P.poly(capsule(P,lambda x:top(x)+.05,lambda x:bot(x)-.05,w+.06),(70,6,10),a=.9,blur=.02,wet=.7);P.drips([(x,bot(x)-.02) for x in np.linspace(-.45,.45,13)],(.15,.95),(.014,.036));P.drips([(e[0]+d,e[1]-.16) for e in E for d in (-.08,.0,.09)],(.1,.5),(.01,.022),(30,2,6))
        P.veins([(-.62,7.5),(.62,7.55),(-.6,6.6),(.58,6.7),(-.25,7.85),(.3,7.8),(-.1,6.0),(.2,5.9)],.55,.014,(36,34,70),a=.85);P.poly([(-.50,7.95),(-.36,7.85),(-.2,7.62),(-.24,7.58),(-.42,7.78),(-.54,7.9)],(60,4,10),a=.95,rough=6,wet=.8,hi=.6);P.poly(capsule(P,top,bot,w),None,cut=1)
        s.body(skin('qsk',dict(skin=SK['m'],map=P.save('naqli'),**{**DEAD,'tone':'#aeb8c0','sat':.18,'bump':.4})),1);fr=Front(s);maw(s,w,top,bot,(16,14),(.16,.15),.97,.42,toothmat('#d8ccb0','#4a2414',.5),front=fr,jag=.06,lipr=.018);sockets(s,.20,.26,glow='#ff1208',es=26,gr=.026,fr=fr,dz=.05);s.brows('eyebrow008','#08060a',1,None)
    s=veer(dict(shape={'cheek/lr-cheek-volume':-.9}),'naqli',{'mouth-corner-puller':1,'eyebrows-left-down':.9,'eyebrows-right-down':.9},hc='#0c090a',fin=fin,tee='#5a060c',stub=5000,pose={**pose_LR({'neck01':(6,0,5),'head':(9,0,9),'lowerarm01*':(-22,0,-4)})});s.mood='dead';claws(s,.018,.0036,'#140c0e');s.fz=s.ec[0][0][2]-.05;return s
@char
def battisi():
    def pre(R):
        P=R.copy();P[:,0]*=.93;P[:,1]+=np.clip(RY-7.15,0,2)*.42*(HEADW>.3);P[:,0]*=1-.10*np.clip(RY-7.4,0,1)*(HEADW>.3)
        for sd,sg in (('L',1),('R',-1)):
            for f in range(1,6):
                bs=sorted([b for b in BASE['bones'] if b['name'].startswith(f'finger{f}-') and b['name'].endswith('.'+sd)],key=lambda b:b['name']);a=joint(R,bs[0]['head']);t=joint(R,bs[-1]['tail']);d=(t-a)/np.linalg.norm(t-a);w_=W[:,[BN.index(b['name']) for b in bs]].sum(1);k=1.7 if f>1 else 1.1;a=a*np.array([.93,1,1]);P+=d*(np.clip((P-a)@d,0,9)*k*np.clip(w_*1.4,0,1))[:,None]
        # arms hang lower, legs longer
        return P*1.16
    D=.66;w=.64;top=lambda x:6.74+.46*(abs(x)/w)**2.2;bot=lambda x:top(x)-(D+.20)*max(0,1-(x/w)**2)**.5
    s=base(dict(name='battisi',sex='male',age=52,tall=1,weight=-1,pre=pre,post=jawdrop(D,.96,wide=-.06),shape={'torso/torso-scale-horiz':-.5,'cheek/lr-cheek-volume':-1,'cheek/lr-cheek-bones':.9,'nose/nose-scale-vert':-.6,'nose/nose-scale-horiz':-.5,'nose/nose-compression':0} if 0 else {'torso/torso-scale-horiz':-.5,'cheek/lr-cheek-volume':-1,'cheek/lr-cheek-bones':.9,'nose/nose-scale-vert':-.5,'nose/nose-scale-horiz':-.5}),{'eye-left-closure':1,'eye-right-closure':1,'mouth-corner-puller':1,'eyebrows-left-inner-up':.3,'eyebrows-right-inner-up':.3},{**pose_LR({'upperarm01*':(10,0,-36),'lowerarm01*':(-46,0,-10),**{f'finger{i}-{j}*':(0,0,-(4+7*j)) for i in range(2,6) for j in (1,2,3)}}),'neck01':(4,0,-3),'head':(-5,0,-6)})
    s.mood='dead';E=eyeU(s);P=Paint(seed=41)
    for e in E:
        x,y=e[:2];P.el(x,y,.31,.24,(46,26,40),a=.85,blur=.06);P.line([(x+u*.20,y-.02-.035*(1-u*u)) for u in np.linspace(-1,1,16)],.018,(14,4,10),a=.95,blur=.003,hi=.6)
        for q in (.06,.11,.155):P.line([(x+u*(.20+q*.3),y-.02-.035*(1-u*u)-q) for u in np.linspace(-1,1,16)],.007,(40,24,34),a=.6,blur=.004)
    P.poly(capsule(P,lambda x:top(x)+.06,lambda x:bot(x)-.05,w+.05),(84,10,16),a=.85,blur=.03,wet=.6);P.veins([(-.5,8.1),(.5,8.05),(-.2,8.2),(.25,8.3),(-.66,7.5),(.66,7.5),(0,7.9),(-.4,7.8),(.45,7.75),(-.5,6.2),(.5,6.2)],.7,.016,(60,40,90),a=.8);P.drips([(x,bot(x)-.02) for x in np.linspace(-.56,.56,17)],(.15,.9),(.014,.034));P.poly(capsule(P,top,bot,w),None,cut=1);mp=P.save('battisi')
    k=cloth('robe','#0a090c',rough=.75,sheen=.03,worn=.6,wr=.5,rag=(6,.25,-.62,.25));k2=cloth('robe2','#0b0a0d',rough=.75,sheen=.03,worn=.6,wr=.5)
    t=s.shell(torso(s,-.2,.72)|(SKIN_V&(RY>4.9)&(RY<5.85)&(HEADW<.35)&(np.abs(RX)<1.3)),.022,k2,'top',12,.004);z=s.jt('spine04')[2];lk=longskirt(s,z,.004,k,.9,15,.028,200,40,.03)
    for sd,sg in (('L',1),('R',-1)):  # torn wide sleeves
        b=next(x for x in BASE['bones'] if x['name']=='lowerarm01.'+sd);a=s.jt('lowerarm01.'+sd);e=s.jt('wrist.'+sd);d=(e-a)/np.linalg.norm(e-a);u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(u,d);V=[];nn=18;nc=48
        for i in range(nn):
            tt=i/(nn-1);c=a+(e-a)*(tt*1.02-.12);r=.050+.030*tt
            for j in range(nc):b_=j/nc*6.283;dn=max(0,-(math.sin(b_)*v[2]+math.cos(b_)*u[2]));V.append(c+(u*math.cos(b_)+v*math.sin(b_))*r*(1+.10*math.sin(b_*7)*tt)+np.array([0,0,-1])*dn*.16*tt**1.6)
        o=mesh('sleeve',V,[(i*nc+j,i*nc+(j+1)%nc,(i+1)*nc+(j+1)%nc,(i+1)*nc+j) for i in range(nn-1) for j in range(nc)],mat=cloth('sl'+sd,'#0b0a0d',rough=.75,sheen=.03,worn=.6,wr=.4,rag=(11,.30)),coll=s.coll,sub=1);rest_ob(o)
    s.body(skin('bsk',dict(skin=SK['old'],map=mp,**{**DEAD,'tone':'#c8cccc','sat':.22,'bump':.45,'rough':.38,'coat':.2})),1);fr=Front(s,(.75,5.75,7.1));maw(s,w,top,bot,(16,16),(.25,.25),.93,.60,toothmat('#d8c89c','#5a3410',.25),front=fr,jag=.13,lipr=.026);s.ec=[(s.hq([e[0],e[1],1.3])[0],.012) for e in E[::-1]]
    hh=s.hp(*HC);aa=np.degrees(np.arctan2(np.abs(RX),RZ-HC[2]));hair(s,scalp(7.95,7.75,7.1,6.9,6.3,top=7.95)*(aa>84),900,.50,drape(hh,0,.6,0,rad=(.095,.125,.16)),mat=hairmat('bh','#3a3634',.4,.3),rad=.0003,nseg=24,lift=.008,jit=.03,clump=5)
    # necklaces of teeth
    S=Surf([t]);nk=s.jt('neck01');tm=toothmat('#cdbd94','#5a3a18',.25);I=[];
    for row,(wd,dp,n) in enumerate(((.085,.10,17),(.115,.18,23),(.14,.27,29))):
        L=[]
        for u in np.linspace(-1,1,60):
            h,nr=S.front(u*wd,nk[2]-.035-dp*(1-abs(u)**2.2));
            if h is not None:L.append((h+nr*.006,nr))
        tube('cord',[a for a,_ in L],.0016,plain('cord','#2a1a10',.8),s.coll,0,res=3);A=np.array([a for a,_ in L]);B=np.array([b for _,b in L]);ln=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))])
        for q in np.linspace(.03,.97,n):
            p=np.array([np.interp(q*ln[-1],ln,A[:,i]) for i in range(3)]);nr=np.array([np.interp(q*ln[-1],ln,B[:,i]) for i in range(3)]);nr/=np.linalg.norm(nr);z=np.array([RNG.normal()*.12,0,1.]);z-=nr*(z@nr);z/=np.linalg.norm(z);x=np.cross(nr,z);H=.026*(1+RNG.normal()*.12);V,F,T=toothshape(.0125,H,.010);I.append((V,F,T,np.stack([x,nr,z],1),p+nr*.005-z*H*.9))
    put(I,'neck_teeth',tm,s.coll);claws(s,.030,.0042,'#1c1210');s.H=s.ec[0][0][2]+.36;s.fz=s.ec[0][0][2]-.07;s.fd=1.45;return s
