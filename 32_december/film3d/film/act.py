# actors for the film: pose, face, talk. 1 unit = 1 m, an actor at rot 0 looks at -Y
import bpy,json,math,sys,zlib,numpy as np
from mathutils import Matrix,Vector,Euler
RIG='/tmp/film3d/b3/rigs/'
L4=np.array([[.1,0,0,0],[0,0,-.1,0],[0,.1,0,0],[0,0,0,1.]])   # body file -> Blender
def eul(x,y,z):return np.array(Euler((math.radians(x),math.radians(y),math.radians(z)),'XYZ').to_matrix())
def minrot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
def T4(v):m=np.eye(4);m[:3,3]=v;return m
def about(h,R):m=np.eye(4);m[:3,:3]=R;m[:3,3]=h-R@h;return m
def nz(t,f=1.,s=0):  # smooth wandering -1..1
    return (math.sin(t*f*2.1+s*1.7)+math.sin(t*f*3.37+s*4.1+1)+math.sin(t*f*1.13+s*2.9+2))/2.4
def sst(a,b,t):x=min(1,max(0,(t-a)/(b-a) if b!=a else float(t>=b)));return x*x*(3-2*x)
def slim(V,H,arm):   # long dresses: the legs and hips below are made thinner, no skin comes through the cloth
    V=np.array(V,float);z=V[:,2]/H;zs=np.linspace(0,.56,57);k=np.interp(z,[0,.07,.11,.50,.58,.64],[1,1,.58,.62,.72,1.])
    for sd in (-1,1):
        a=(z<.47)&(V[:,0]*sd>0)&~arm;c=[];q=[]
        for u in zs:
            w=a&(abs(z-u)<.012)
            if w.sum()>6:q.append(u);c.append((V[w,0].min()+V[w,0].max(),V[w,1].min()+V[w,1].max()))
        c=np.array(c)/2
        if len(c):
            for j in (0,1):m=np.interp(z[a],q,c[:,j]);V[a,j]=m+(V[a,j]-m)*k[a]
    a=(z>=.47)&(z<.64)&~arm;m=(V[a,1].min()+V[a,1].max())/2;V[a,0]*=.5+.5*k[a];V[a,1]=m+(V[a,1]-m)*k[a];return V
def cuff(s,up=.030,wide=1.7):
    """the left sleeve sits a little higher, so the black band on the wrist can be seen"""
    R=[p for p in s.parts if p['n']=='wband'];get=lambda o:np.array([v.co for v in o.data.vertices],float);Q=[get(p['o']) for p in R]
    if len(R)!=3:return
    C=[q.mean(0) for q in Q];d=C[2]-C[0];d/=np.linalg.norm(d);body=next(p for p in s.parts if p['n']=='body')['V'];hand=body[np.linalg.norm(body-(C[1]+d*.07),axis=1)<.05]
    if len(hand)<50:d=-d
    for p in s.parts:
        if 'W' not in p or 'casualsuit' not in p['n']:continue
        V=np.array(p['V'],float);q=V-C[1];t=q@d;r=np.linalg.norm(q-t[:,None]*d,axis=1);a=(t>-.13)&(t<.05)&(r<.085);f=np.clip((t[a]+.13)/.13,0,1.2);V[a]-=d*(up*f*f)[:,None];p['V']=V.astype(np.float32);p['H']=np.concatenate([p['V'],np.ones((len(V),1),np.float32)],1)
    for p,q,c in zip(R,Q,C):   # a wider band
        for k in range(1):
            r=q-C[1];t=r@d;ax=t-(c-C[1])@d;rad=r-t[:,None]*d;n=np.linalg.norm(rad,axis=1);th=np.arctan2(rad@np.cross(d,[0,0,1.]),rad@np.cross(d,np.cross(d,[0,0,1.])));o=np.argsort(th);m=np.zeros(len(n));w=24;e=np.concatenate([n[o][-w:],n[o],n[o][:w]]);m[o]=np.convolve(e,np.ones(2*w+1)/(2*w+1),'valid');u=rad/n[:,None];V=C[1]+u*(m+.0008+(n-m)*wide)[:,None]+d*((c-C[1])@d*wide+ax*wide)[:,None]
        p['o'].data.vertices.foreach_set('co',V.astype(np.float32).ravel());p['o'].data.update()
class Actor:
    def __init__(s,rig,name=None,coll=None):
        s.rig=rig;s.name=name or rig
        with bpy.data.libraries.load(RIG+rig+'.blend') as (a,b):b.collections=[c for c in a.collections if c.startswith('rig_')]
        s.coll=b.collections[0];(coll or bpy.context.scene.collection).children.link(s.coll);z=np.load(RIG+rig+'.npz');s.i=json.loads(str(z['info']));s.bn=s.i['bones'];s.ix={n:k for k,n in enumerate(s.bn)}
        s.hd={k:(np.array(a),np.array(b),p) for k,(a,b,p) in s.i['heads'].items()};s.pose0={k:tuple(v) for k,v in s.i['pose'].items()};s.foot=s.i['foot'];s.parts=[];s.order=[]
        obs={o.name.split('.')[0]:o for o in s.coll.objects}
        for m in s.i['meta']:
            k=m['key'];o=obs[k];p=dict(m=m,o=o,n=m['n'])
            if k+'_V' in z:p.update(V=slim(z[k+'_V'],s.i['H'],np.array([any(w in b_ for w in ('arm','wrist','finger','metacarpal','hand','clavicle','shoulder')) for b_ in s.bn])[z[k+'_J'][np.arange(len(z[k+'_J'])),z[k+'_W'].argmax(1)]]).astype(np.float32) if m['n']=='body' and rig in ('battisi','rosy','myra','tareekh') else z[k+'_V'].astype(np.float32),J=z[k+'_J'],W=z[k+'_W'],E={q:(z[f'{k}_I{q}'],z[f'{k}_E{q}']) for q in ('open','wide','round','shut','blink','smile','sad','up','down','big','squint') if f'{k}_I{q}' in z});p['H']=np.concatenate([p['V'],np.ones((len(p['V']),1),np.float32)],1)
            if 'M' in m:p['M']=np.array(m['M'])
            if 'txt_'+k in z:o.data.vertices.foreach_set('co',z['txt_'+k].ravel());o.data.update()   # letters bent around the hat
            if m['n'] in ('tutu','pants','veil') and 'W' in p:   # skirts must not follow the hands
                arm=np.array([any(w in b_ for w in ('arm','wrist','finger','metacarpal')) for b_ in s.bn]);J_=p['J'].copy();W_=p['W'].copy();J_[arm[J_]]=s.bn.index('spine05' if m['n']!='veil' else 'spine02');p['J']=J_
            if rig=='pihu' and m['n']=='body':   # the skin of the shoulder stays under the sleeve
                V=np.array(p['V'],float);J_,W_=p['J'],p['W'];pt=lambda n:(L4@T4((0,-s.foot,0))@np.append(s.hd[n][0],1))[:3]
                for sd in 'RL':
                    ok=np.array([b_ in ('shoulder01.'+sd,'upperarm01.'+sd,'upperarm02.'+sd) for b_ in s.bn]);w=(W_*ok[J_]).sum(1);i_=np.nonzero(w>.02)[0];P=[pt('shoulder01.'+sd),pt('upperarm01.'+sd),pt('lowerarm01.'+sd)];q=V[i_];best=None;bd=None
                    for a_,b_ in zip(P[:-1],P[1:]):
                        d_=b_-a_;u=np.clip(((q-a_)@d_)/(d_@d_),0,1)[:,None];c_=a_+u*d_;e_=np.linalg.norm(q-c_,axis=1)
                        if best is None:best,bd=c_,e_
                        else:k_=e_<bd;best=np.where(k_[:,None],c_,best);bd=np.minimum(bd,e_)
                    V[i_]=best+(q-best)*(1-.17*w[i_])[:,None]
                p['V']=V.astype(np.float32);p['H']=np.concatenate([p['V'],np.ones((len(V),1),np.float32)],1)
            s.parts.append(p)
        if rig=='veer':cuff(s)
        done=set()
        def go(n):
            if n in done:return
            q=s.hd[n][2]
            if q:go(q)
            done.add(n);s.order.append(n)
        for n in s.bn:go(n)
        s.A=L4@T4((0,-s.foot,0));s.Ai=np.linalg.inv(s.A);s.E0=s.mats({});s.E0i=np.linalg.inv(s.E0);s.last=None;s.loc=(0,0,0);s.rot=0;s.E=s.E0;s.X=np.tile(np.eye(4),(len(s.bn),1,1));s.H=s.i['H'];s.eye=np.array(s.i['eye']).mean(0);s.seed=zlib.crc32(s.name.encode())%97;s.ch={n:[c for c in s.bn if s.hd[c][2]==n] for n in s.bn};s.sc=1.
        s.fb0=min((s.E0[s.ix[n]]@np.append(s.hd[n][1],1))[1] for n in s.bn if re_foot(n))
    def b2q(s,p):return np.array([p[0]*10,p[2]*10+s.foot,-p[1]*10])   # actor space -> body file
    def mats(s,add,hand=None,legs=None,root=(0,0,0),absol=None):
        M={};hand=hand or {};legs=legs or {}
        for n in s.order:
            h,t,p=s.hd[n];m=M[p] if p else T4((root[0]*10,root[2]*10,-root[1]*10));r=s.pose0.get(n);a=add.get(n)
            if absol and n in absol:r,a=absol[n],None
            sd=n[-1];b=n[:-2]
            if b=='upperarm01' and sd in hand:
                tg,pole=hand[sd][:2];tg=s.b2q(tg);S=(m@np.append(h,1))[:3];el=s.hd['lowerarm01.'+sd][0];wr=s.hd['wrist.'+sd][0];M[n]=m@about(h,s.ik(m,h,el,wr,S,tg,pole,0));s._ik=(tg,);continue
            if b=='lowerarm01' and sd in hand:
                tg=s.b2q(hand[sd][0]);S=(m@np.append(h,1))[:3];wr=s.hd['wrist.'+sd][0];M[n]=m@about(h,minrot(wr-h,m[:3,:3].T@(tg-S)));continue
            if b=='wrist' and sd in hand and len(hand[sd])>2 and hand[sd][2] is not None:M[n]=m@about(h,eul(*hand[sd][2]));continue
            if b=='upperleg01' and sd in legs:
                tg,pole=legs[sd][:2];tg=s.b2q(tg);S=(m@np.append(h,1))[:3];M[n]=m@about(h,s.ik(m,h,s.hd['lowerleg01.'+sd][0],s.hd['foot.'+sd][0],S,tg,pole,0));continue
            if b=='lowerleg01' and sd in legs:
                tg=s.b2q(legs[sd][0]);S=(m@np.append(h,1))[:3];M[n]=m@about(h,minrot(s.hd['foot.'+sd][0]-h,m[:3,:3].T@(tg-S)));continue
            if b=='foot' and sd in legs:  # foot flat, toes lifted by angle
                R=np.array(M['root'][:3,:3]);pr=m[:3,:3];M[n]=m@about(h,pr.T@R@eul(legs[sd][2] if len(legs[sd])>2 else 0,0,0));continue
            if r is not None or a is not None:
                R=eul(*(r or (0,0,0)))
                if a is not None:R=eul(*a)@R
                m=m@about(h,R)
            M[n]=m
        return np.stack([M[n] for n in s.bn])
    def ik(s,m,h,el,wr,S,tg,pole,_):
        a=np.linalg.norm(el-h);b=np.linalg.norm(wr-el);d=tg-S;L=np.linalg.norm(d);L=min(max(L,abs(a-b)+.05),(a+b)*.997);d=d/max(np.linalg.norm(d),1e-6);pole=np.array([pole[0],pole[2],-pole[1]],float);pole=pole-d*(pole@d);pole/=max(np.linalg.norm(pole),1e-6);c=(a*a+L*L-b*b)/(2*a*L);e=d*(a*c)+pole*(a*math.sqrt(max(0,1-c*c)));return minrot(el-h,m[:3,:3].T@e)
    def world(s):
        r=math.radians(s.rot);return np.array(Matrix.Translation(s.loc)@Matrix.Rotation(r,4,'Z')@Matrix.Scale(s.sc,4))
    def apply(s,st):
        """st: add (bone->deg), hand, legs, root, face, gaze, loc, rot"""
        if 'loc' in st:s.loc=tuple(st['loc'])+(0,)*(3-len(st['loc']))
        if 'rot' in st:s.rot=st['rot']
        E=s.mats(st.get('add',{}),st.get('hand'),st.get('legs'),st.get('root',(0,0,0)),st.get('absol'));s.E=E;X=s.A@(E@s.E0i)@s.Ai;s.X=X;Wd=s.world();WM=Matrix(Wd.tolist());f=st.get('face',{});gz=st.get('gaze',(0,0))
        for p in s.parts:
            o=p['o'];m=p['m']
            if 'V' in p:
                H=p['H'];E_=[(k,f[k]) for k in p['E'] if abs(f.get(k,0))>.004]
                if E_:
                    H=H.copy()
                    for k,v in E_:i,d=p['E'][k];H[i,:3]+=d*float(v)
                J,W=p['J'],p['W'];X32=X[:,:3].astype(np.float32);out=np.zeros((len(H),3),np.float32)
                ub=p.get('ub')
                if ub is None:
                    ub=p['ub']=[]
                    for c in range(J.shape[1]):
                        for b in np.unique(J[:,c]):
                            k=np.nonzero((J[:,c]==b)&(W[:,c]>1e-4))[0]
                            if len(k):ub.append((b,k,W[k,c][:,None]))
                for b,k,w in ub:out[k]+=w*(H[k]@X32[b].T)
                if o.type=='MESH':
                    o.data.vertices.foreach_set('co',out.ravel());o.data.update()
                else:o.data.attributes['position'].data.foreach_set('vector',out.ravel());o.data.update_tag()
                o.matrix_world=WM
            else:
                if 'bones' in m:R=sum(w*X[s.ix[b]] for b,w in zip(m['bones'],m['bw']))
                else:R=X[s.ix[m.get('bone','head')]]
                if m.get('eye'):
                    c=p['M'][:3,3];Q=about(c,np.array((Matrix.Rotation(math.radians(gz[0]),3,'Z')@Matrix.Rotation(math.radians(gz[1]),3,'X'))));o.matrix_world=Matrix((Wd@R@Q@p['M']).tolist())
                else:o.matrix_world=Matrix((Wd@R@p['M']).tolist())
    def pt(s,bone,tail=False):  # joint in world
        h=s.hd[bone][1 if tail else 0];q=s.A@(s.E[s.ix[bone]]@np.append(h,1));return (s.world()@q)[:3]
    def eyes(s):return (s.world()@s.X[s.ix['head']]@np.append(s.eye,1))[:3]
    def grip(s,sd='R'):
        """4x4 frame in the palm: x = along the fingers, z = out of the palm side up"""
        w=s.pt('wrist.'+sd);a=s.pt('finger2-1.'+sd);b=s.pt('finger5-1.'+sd);c=(a+b)/2;x=c-w;x/=np.linalg.norm(x);y=a-b;y-=x*(y@x);y/=np.linalg.norm(y);z=np.cross(x,y);m=np.eye(4);m[:3,0]=x;m[:3,1]=y;m[:3,2]=z;m[:3,3]=c;return m
    def show(s,cam=True,render=True):
        for p in s.parts:p['o'].visible_camera=cam;p['o'].hide_render=not render
    def drop(s,*names):
        for p in s.parts:
            if p['n'] in names:p['o'].hide_render=True
def re_foot(n):return n.startswith('foot') or n.startswith('toe')
# ------- talking: mouth shapes from the written words
VOW={'ा':'a','आ':'a','ै':'a','ऐ':'a','ौ':'o','औ':'o','ो':'o','ओ':'o','ॉ':'o','ऑ':'o','ु':'u','ू':'u','उ':'u','ऊ':'u','ि':'i','ी':'i','इ':'i','ई':'i','े':'e','ए':'e'}
LAB='मपबभफ'
def visemes(word):
    o=[];w=word.strip('।,.!?…"\'');latin=all(ord(c)<128 for c in w)
    if latin:
        for c in w.lower():
            if c in 'aeiou':o.append({'a':'a','e':'e','i':'i','o':'o','u':'u'}[c])
            elif c in 'mpbfv':o.append('M')
        return o or ['a']
    i=0
    while i<len(w):
        c=w[i]
        if c in VOW:o.append(VOW[c])
        elif '\u0915'<=c<='\u0939' or '\u0958'<=c<='\u095f':
            if c in LAB:o.append('M')
            nx=w[i+1] if i+1<len(w) else ''
            if nx=='़':nx=w[i+2] if i+2<len(w) else ''
            if nx!='्' and nx not in VOW and i<len(w)-1:o.append('x')
        i+=1
    return o or ['x']
SHP=dict(a=(1.,.25,0),x=(.5,.2,0),e=(.5,.7,0),i=(.28,.9,0),o=(.62,0,.75),u=(.28,0,1.),M=(0,0,0))
def talk_track(lines,lip,dur,fps=24):
    """per frame open, wide, round for one speaker. lines: timeline entries"""
    n=int(dur*fps)+2;T=np.zeros((n,3))
    for l in lines:
        for w,a,b in l['words']:
            v=visemes(w);k=max(b-a,.08)/len(v)
            for j,q in enumerate(v):
                i0=int((a+j*k)*fps);i1=max(i0+1,int((a+(j+1)*k)*fps))
                T[i0:i1+1]=SHP[q]
    A=np.zeros(n);m=min(n,len(lip));A[:m]=np.array(lip[:m])
    k=np.array([.2,.6,.2]);A=np.convolve(A,k,'same');T[:,0]*=.35+.85*A;T[:,1:]*=(.25+.75*np.minimum(1,A*2))[:,None]
    for c in range(3):T[:,c]=np.convolve(T[:,c],[.22,.56,.22],'same')
    return T
