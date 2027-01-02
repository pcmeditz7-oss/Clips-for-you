# endless service stairs, every floor is 13. one flight goes up along +X, a landing at each end
from kit import *
import props
WORLD=('#020406',1.)
N,RI,TR=14,.172,.29
def dr13(x,y,z,n,w=1.0):
    st=metal('#4a5c58',.3,.45,'#2a1a10');a=(n[1],-n[0]);f=metal('#2a302e',.6,.5)
    def b(u,zz,sz,m,o=.0,bev=.006):box((x+a[0]*u+n[0]*o,y+a[1]*u+n[1]*o,z+zz),(abs(a[0])*sz[0]+abs(n[0])*sz[1],abs(a[1])*sz[0]+abs(n[1])*sz[1],sz[2]),m,bev)
    b(0,1.10,(w,.05,2.2),st);b(-w/2-.05,1.13,(.10,.12,2.3),f);b(w/2+.05,1.13,(.10,.12,2.3),f);b(0,2.26,(w+.2,.12,.10),f);b(0,1.02,(w*.62,.03,.05),metal('#8a8e90',.3,.3),.07,.012);b(0,1.62,(.34,.02,.34),paint('#8a0f0c',.5,.1,.6),.035)
    text('13',.24,paint('#e8dcc8',.6,0,.3),(x+n[0]*.049,y+n[1]*.049,z+1.62),(*n,0),ext=.001)
def flight(x0,y,z0,sg,mt,ed):
    V=[]
    for i in range(N):
        x=x0+sg*(i+.5)*TR;z=z0+(i+1)*RI;box((x,y,z-RI/2),(TR,1.5,RI),mt,.006);box((x-sg*(TR/2-.02),y,z+.001),(.035,1.5,.006),ed)
    a=math.atan2(N*RI,N*TR);L=math.hypot(N*RI,N*TR);box((x0+sg*N*TR/2,y,z0+N*RI/2-.16),(L,1.5,.16),mt,0,(0,-math.degrees(a)*sg,0))
def rail(P,m,m2):
    rod([(p[0],p[1],p[2]+.98) for p in P],.028,m2);
    for a,b in zip(P,P[1:]):
        n=max(1,int(np.linalg.norm(np.subtract(b,a))/.19))
        for i in range(n):q=np.array(a)+(np.subtract(b,a))*(i+.5)/n;rod([tuple(q),tuple(q+(0,0,.98))],.009,m)
def build(top=0):
    wl=wall_('#4a5a56','#1a1410',dirt=.9,peel='#22302c',wet=.3,bump=.5);ct=concrete('#5a5e5a',wet=.5,crack=.6);ed=metal('#b09a40',.5,.4);m=metal('#1c2422',.6,.45);m2=wood('#3a2012','#120804',axis='x',rough=.3);FL=N*RI;r=np.random.default_rng(4);X=N*TR/2
    for k in range(-1,2):
        z=k*2*FL;flight(-X,-.85,z,1,ct,ed);flight(X,.85,z+FL,-1,ct,ed)
        box((X+.9,0,z+FL-.1),(1.8,3.3,.2),ct);box((-X-.9,0,z+2*FL-.1),(1.8,3.3,.2),ct)
        if k==-1:box((-X-.9,0,z-.1),(1.8,3.3,.2),ct)
        rail([(-X,-.08,z),(X,-.08,z+FL)],m,m2);rail([(X,.08,z+FL),(-X,.08,z+2*FL)],m,m2)
        dr13(X+1.78,0,z+FL,(-1,0));dr13(-X-1.78,0,z+2*FL,(1,0));dr13(X+.9,1.63,z+FL,(0,-1));dr13(-X-.9,-1.63,z+2*FL,(0,1))
        for x,zz,c in ((X+1.72,z+FL+2.55,'#9affd0'),(-X-1.72,z+2*FL+2.55,'#9affd0')):box((x,0,zz),(.08,.34,.14),metal('#3a4240',.5,.4),.01);box((x-math.copysign(.045,x),0,zz),(.012,.28,.09),glow(c,5.));lamp((x-math.copysign(.35,x),0,zz-.05),c,90,.12)
    for s in (-1,1):box((0,s*1.70,0),(2*X+3.8,.1,8*FL),wl);box((s*(X+1.85),0,0),(.1,3.5,8*FL),wl)
    for y,x in ((1.58,-.9),(-1.58,1.3)):rod([(x,y,-9),(x,y,9)],.055,metal('#5a3a2a',.9,.6));rod([(x+.16,y,-9),(x+.16,y,9)],.03,metal('#4a4a48',.8,.6))
    def hp(im,d):W,H=im.size;d.text((W/2,H/2),'मत रुकना',font=fnt('BalooCap.ttf',170),fill=(120,8,8,235),anchor='mm')
    f=sheet('matruk',900,260,hp);o=card((-.1,1.645,FL*1.5+1.55),1.9,.55,(0,-1,0),pic(f,.5,0,True));o.rotation_euler.rotate_axis('Y',math.radians(-28))
    for i in range(34):o=card((r.uniform(-X-1.6,-X-.2),r.uniform(-1.4,1.4),.004+.001*i),.11,.15,(r.normal()*.1,r.normal()*.1,1),paint('#a8a088',.8,0,.5));o.rotation_euler.rotate_axis('Z',r.uniform(0,6))
    for a,b,c,e in (((-.6,-.2,3.9),(.2,-.9,1.0),'#a8d8e8',95),((.6,.25,6.3),(0,.9,3.6),'#a8d8e8',60),((2.6,.2,4.9),(2.9,0,2.4),'#8affd0',34),((-2.7,.2,2.6),(-2.9,0,0),'#ffb890',26)):alight(a,b,c,e,.9)
    return dict(X=X,FL=FL)
def on_step(u,lane=0):
    """place on the first flight: u = step number (may be a fraction)"""
    return (-N*TR/2+(u+.5)*TR,-.85+lane,(int(u)+1)*RI)
MOOD=dict(key='#e8f4ff',ke=24,rim='#5affc0',re=26,rim2='#ff5a30',re2=14,fill='#4a8080',fe=6,g='steel')
EX=.4
VIEWS=dict(a=((-3.3,-.9,1.7),(1.4,-.75,2.3),22),b=((2.6,-.3,4.1),(-2.2,-.7,.9),22))
