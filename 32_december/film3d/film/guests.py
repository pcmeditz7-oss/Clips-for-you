# party guests: seven different people, used in the roof party and the frozen crowd
from rig import *
import parts
LP=[m for m in (sys.modules.get('chars'),) if m and hasattr(m,'lapels')]
def cone(s,c1,c2):
    hh=s.hp(0,8.42,-.05);m=N('cone'+s.name);p=m.pos();z=m.n('SeparateXYZ',{0:p}).outputs[2];x=m.n('SeparateXYZ',{0:p}).outputs[0];f=m.math('GREATER_THAN',m.math('FRACT',m.math('MULTIPLY',m.math('ADD',z,m.math('MULTIPLY',x,.5)),18)),.5);mt=m.done(m.bsdf(Base_Color=m.mix(f,col(c1),col(c2)),Roughness=.3,Metallic=.2));o=lathe('hat',[(.062,-.012),(.060,0),(.030,.085),(.003,.165)],mt,s.coll,hh,(-.10,.14,0),40);rest_ob(o);ball('pom',hh+np.array([.022,.018,.166]),.014,plain('pom'+s.name,c2,.6),(1,1,1),14,s.coll)
def suit(s,c,shc,tie=None,low=-.9,tr=None):
    bl=cloth('jk'+s.name,c,rough=.75,worn=.25,wr=.22,wst=.2);cw=.34+np.clip((RY-3.0)*.17,0,.5)+np.clip((.8-RY)*.25,0,.6);jk=s.shell(torso(s,low,.72,True,0,0,cw),.025,bl,'jacket',20,.004);s.wear('male_casualsuit05',cloth('tr'+s.name,tr or c,rough=.8,wr=.25),comps=[1]);s.wear('shoes04',plain('shoe'+s.name,'#120a07',.2,0,.03,coat=.8))
    sh=s.shell(torso(s,.3,.72,'none')|(SKIN_V&(RY>4.9)&(RY<6.1)&(HEADW<.45)&(np.abs(RX)<1.2)),.008,cloth('sh'+s.name,shc,worn=.15,wr=.15),'shirt',12);S=Surf([sh]);nk=s.jt('neck01')
    tube('collar',[nk+np.array([math.sin(a)*.068,-.008-math.cos(a)*.072,.012-.01*math.cos(a)]) for a in np.linspace(.25,6.03,30)],.008,cloth('co'+s.name,shc,worn=.1),s.coll,0,res=4)
    if tie:
        q=[]
        for k in np.linspace(0,1,9):
            z=nk[2]-.02-.24*k;h,n=S.front(0,z);q.append(np.array([0,(h[1] if h is not None else -.12)-.007,z]))
        tube('tie',q,.011,cloth('tie'+s.name,tie,rough=.4,worn=.1),s.coll,30)
    J_=Surf([jk,sh]);chars.lapels(s,J_,nk[2]-.03,nk[2]-.28,.055,.034,.055,cloth('lp'+s.name,c,rough=.5,worn=.2));return S,J_
import chars
chars.__dict__.setdefault('lapels',globals().get('lapels'))
def female(name,age,race,shape,**k):return base(dict(name=name,sex='female',age=age,race=race,shape={'torso/torso-scale-horiz':-.45,'torso/torso-vshape':-.5,'forehead/forehead-scale-vert':-.2,**shape},**k),{'eye-left-slit':.45,'eye-right-slit':.45,'eye-left-closure':.12,'eye-right-closure':.12,'mouth-corner-puller':.2})
def male(name,age,race,shape,**k):return base(dict(name=name,sex='male',age=age,race=race,shape=shape,**k),{'eye-left-slit':.5,'eye-right-slit':.5,'eye-left-closure':.15,'eye-right-closure':.15,'mouth-corner-puller':.15})
@char
def g1():   # red party dress, long open hair, cone hat
    s=female('g1',24,dict(caucasian=.45,asian=.35,african=.2),{'eyes/lr-eye-scale':.6,'mouth/mouth-lowerlip-volume':.6,'mouth/mouth-upperlip-volume':.3,'nose/nose-scale-horiz':-.2,'cheek/lr-cheek-bones':.2,'chin/chin-width':-.2},tall=.05,weight=-.1)
    red=cloth('g1d','#a00c18',rough=.35,worn=.2,wr=.3,sheen=.6);top=s.shell(torso(s,.2,.95,True),.010,red,'top',14);st=legs_body(s);skirt_(s,[st,top],s.jt('spine05')[2]+.03,s.jt('lowerleg01.L')[2]-.05,red,'skirt',gap=.01,flare=.55,folds=12,fold=.03,sim=False,nz=22,na=90);drop(st);s.wear('shoes01',plain('g1s','#1a0406',.15,0,0,coat=1))
    finish(s,dict(skin=SK['f'],tone='#dcae88',sat=.95,rough=.38,bump=.12),'#2a160a',('eyebrow001','#0c0706',1));hh=s.hp(*HC);hair(s,scalp(8.02,7.78,7.1,6.9,6.2),15000,.42,drape(hh,.0,.25,.10),mat=hairmat('g1h','#140a07',.24,.2),rad=.0004,nseg=16,lift=.012,stiff=.05,jit=.02,clump=60);cone(s,'#d8b030','#8a1890');return s
@char
def g2():   # blue turban, full beard, grey suit
    s=male('g2',46,dict(caucasian=.5,asian=.3,african=.2),{'nose/nose-hump':.3,'nose/nose-scale-vert':.2,'cheek/lr-cheek-volume':.3,'head/head-oval':.2},tall=.2,weight=.25);suit(s,'#3a3e48','#d8d8dc','#7a1018')
    finish(s,dict(skin=SK['mid'],tone='#dcae86',sat=.95,rough=.45,bump=.25),'#2a160a',('eyebrow008','#0c0807',1));beard(s,hairmat('g2b','#15100d',.35,.3,grey=.12),9000,.055,low=5.95,rad=.0004,clump=10)
    tb=cloth('turb','#123a8a',rough=.75,worn=.25,wr=.2);c=s.hp(0,8.0,-.05);o=ball('hat',c+np.array([0,.012,.018]),.112,tb,(1,1.12,.80),32,s.coll)
    for i in range(7):
        t=i/6;q=[]
        for a in np.linspace(0,2*math.pi,48,endpoint=False):
            x,y=math.sin(a)*(.104-.014*t),-math.cos(a)*(.122-.014*t);fr=max(0,math.cos(a));sd=1 if x>0 else -1;q.append(c+np.array([x,y,-.030+.070*t+fr*(.050-.062*(abs(x)/.10))*(1-.3*t)]))
        tube('hat',q,.0125,tb,s.coll,0,True,5)
    return s
@char
def g3():   # elder woman, green kurta with gold dupatta, silver bun
    s=female('g3',62,dict(caucasian=.5,asian=.35,african=.15),{'eyes/lr-eye-bag':.5,'mouth/mouth-laugh-lines':.4,'head/head-age':.4,'cheek/lr-cheek-volume':.3},tall=-.1,weight=.35)
    gr=cloth('g3d','#0e5a3c','#c8a040','dots',34,rough=.5,worn=.2,wr=.3);top=s.shell(torso(s,.1,.78,True),.014,gr,'top',16);st=legs_body(s);skirt_(s,[st,top],s.jt('spine05')[2]+.03,s.jt('lowerleg01.L')[2]-.08,gr,'skirt',gap=.014,flare=.28,folds=8,fold=.02,sim=False,nz=22,na=84);drop(st);s.shell(SKIN_V&(HANDW+ARMW<.05)&(RY<1.)&(RY>-7.55)&(bw('foot|toe')<.3),.012,cloth('g3p','#d8c8a0'),'pant',16);s.wear('shoes01',plain('g3s','#6a4a1a',.3))
    finish(s,dict(skin=SK['f'],tone='#d6a880',sat=.9,rough=.45,bump=.25,spots=.2),'#2a1a10',('eyebrow001','#4a443e',.9));hh=s.hp(*HC);bun=s.hp(0,7.6,-1.05);hm=hairmat('g3h','#a8a49c',.35,.3)
    hair(s,scalp(8.02,7.78,7.15,6.9,6.3),12000,.15,lambda p,t,i:(lambda d:d/np.linalg.norm(d))(bun-p),mat=hm,rad=.0004,nseg=10,lift=.003,stiff=.02,jit=.012,clump=40);ball('bun',bun,.040,plain('g3b','#8a867e',.5),(1,.8,1),24,s.coll)
    S=Surf([top,s.bod]);nk=s.jt('neck01');gd=cloth('dup','#c89a2a',rough=.4,sheen=.5,worn=.15,wr=.4);L=[]
    for sg in (-1,1):
        q=[nk+np.array([0,.085,.0]),nk+np.array([sg*.06,.05,.02])]
        for k in np.linspace(0,1,8):
            x=sg*(.085+.02*k);z=nk[2]-.03-.42*k;h,n=S.front(x,z);q.append(np.array([x,(h[1] if h is not None else -.14)-.012,z]))
        tube('dup',q,.021,gd,s.coll,40)
    o=s.hp(0,7.62,1.42);ball('bi',o+np.array([0,-.003,0]),.0045,plain('bindi','#a00c14',.5),(1,.4,1),12,s.coll);return s
@char
def g4():   # yellow dress, big curls, star glasses
    s=female('g4',21,dict(caucasian=.3,asian=.25,african=.45),{'eyes/lr-eye-scale':.4,'mouth/mouth-lowerlip-volume':.7,'mouth/mouth-upperlip-volume':.7,'nose/nose-scale-horiz':.3},tall=.1,weight=.05)
    ye=cloth('g4d','#d8a010',rough=.55,worn=.15,wr=.25);top=s.shell(torso(s,.2,.86,True),.010,ye,'top',14);st=legs_body(s);skirt_(s,[st,top],s.jt('spine05')[2]+.03,s.jt('lowerleg01.L')[2]+.06,ye,'skirt',gap=.012,flare=.9,folds=14,fold=.05,sim=False,nz=18,na=96);drop(st);s.shell(SKIN_V&(HANDW+ARMW<.05)&(RY<1.)&(RY>-7.55)&(bw('foot|toe')<.3),.008,cloth('g4l','#16121a'),'pant',16);s.wear('shoes01',plain('g4s','#e8e0d0',.3))
    finish(s,dict(skin=SK['f'],tone='#b07c58',sat=1.,rough=.36,bump=.12),'#1a0e08',('eyebrow001','#080504',1));hh=s.hp(*HC)
    hair(s,scalp(8.02,7.78,7.1,6.9,6.3),9000,.13,lambda p,t,i:(lambda r:r/np.linalg.norm(r)*(1-t*.5)+np.array([0,0,-.35*t]))(p-hh),mat=hairmat('g4h','#0e0806',.35,.2),rad=.0005,nseg=18,lift=.02,stiff=.3,jit=.05,crl=(.010,3.5));glasses(s,'#e01880',.026,.0024);return s
@char
def g5():   # bald, beard, flower shirt
    s=male('g5',38,dict(caucasian=.35,asian=.2,african=.45),{'nose/nose-scale-horiz':.3,'cheek/lr-cheek-volume':.3,'chin/chin-width':.3},tall=.1,weight=.45)
    sh=cloth('g5s','#0a6a78','#e87828','dots',14,rough=.7,worn=.2,wr=.35);s.shell(torso(s,-1.2,.80,True,.55,.35),.018,sh,'shirt',20);s.wear('male_casualsuit05',cloth('g5p','#b8a888',rough=.85,wr=.25),comps=[1]);s.wear('shoes02',cloth('g5h','#d8d8d8',tex='outfit_shoes02.jpg'))
    finish(s,dict(skin=SK['mid'],tone='#c09068',sat=1.,rough=.36,bump=.22),'#1e1008',('eyebrow008','#080504',1));beard(s,hairmat('g5b','#0e0907',.35,.25),8000,.035,low=6.05,rad=.00036,clump=10);return s
@char
def g6():   # young man, maroon blazer: the one who turns to ash
    s=male('g6',23,dict(caucasian=.6,asian=.3,african=.1),{'nose/nose-scale-horiz':-.2,'head/head-oval':.4,'cheek/lr-cheek-bones':.3,'eyes/lr-eye-scale':.25},tall=.15,weight=-.2);suit(s,'#5a1020','#e8e4dc','#101014',tr='#14141a')
    finish(s,dict(skin=SK['m'],tone='#d8a882',sat=.9,rough=.4,bump=.14),'#3a200f',('eyebrow008','#100a07',1));hh=s.hp(*HC);hair(s,scalp(8.0,7.78,7.0,6.95,6.4),12000,.05,lambda p,t,i:np.array([.3,.9,-.15-.5*t]),'#160d08',.0004,8,.012,.3,20,.05);cone(s,'#20a0a8','#e8e0d0');return s
@char
def g7():   # the new manager: navy suit, side parting, moustache, name badge
    s=male('g7',34,dict(caucasian=.45,asian=.4,african=.15),{'nose/nose-hump':.1,'chin/chin-width':.1,'cheek/lr-cheek-volume':-.1},tall=.1);S,J_=suit(s,'#141c3a','#e8e8ec','#a8862a')
    finish(s,dict(skin=SK['m'],tone='#d8aa80',sat=.95,rough=.42,bump=.18),'#2a160a',('eyebrow008','#0c0807',1));hh=s.hp(*HC);hair(s,scalp(8.0,7.78,7.0,6.95,6.4),12000,.05,lambda p,t,i:np.array([1.2 if (p-hh)[0]>-.02 else -.8,.35,-.15-.6*t]),'#0c0807',.0004,8,.008,.15,30,.03)
    mm=np.clip(1-np.abs(RY-6.80+np.abs(RX)*.20)/.06,0,1)*(np.abs(RX)<.28)*(RZ>1.25)*SKIN_V*(RY>6.68);hair(s,mm,1500,.011,lambda p,t,i:U3(np.sign((p-hh)[0])*.9,-.5,-.6),mat=hairmat('g7t','#0c0807',.35),rad=.00036,lift=.003,stiff=.25,jit=.05,nseg=6,name='tash')
    h,n=J_.front(-.10,s.jt('neck01')[2]-.17)
    if h is not None:
        cd=mesh('card',[(-.032,-.010,0),(.032,-.010,0),(.032,.010,0),(-.032,.010,0)],[(0,1,2,3)],mat=plain('g7c','#d8b048',.25,1,0),coll=s.coll,smooth=False);orient(cd,h+n*.005,n);letters('MANAGER',.011,plain('g7l','#141008'),s.coll,h+n*.0057,n,ext=.0001)
    return s
if __name__=='__main__':
    for i in sys.argv[1].split(','):build(i)
