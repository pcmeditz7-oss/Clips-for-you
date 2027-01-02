# films one shot after the other: a still picture of the place + moving actors on top
import bpy,sys,json,os,time,math,importlib,random
from act import *
from hum2 import reset,setup,world,area,col
import kit
S='/tmp/film3d/';F3=S+'b3/f3/';AUD='/home/user/Clips-for-you/32_december/audio/'
TL=json.load(open(AUD+'timeline.json'));LIP=json.load(open(S+'ep3/data/lip3.json'));LN=TL['lines'];MK=TL['marks'];DUR=TL['duration'];FPS=24
def L(i,o=0):return LN[i]['start']+o
def E(i,o=0):return LN[i]['end']+o
def M(k,o=0):return MK[k]+o
def w_(i,word,n=0,o=-.1):
    q=[a for a in LN[i]['words'] if a[0].startswith(word)]
    if len(q)<=n:raise KeyError((i,word,[a[0] for a in LN[i]['words']]))
    return q[n][1]+o
WHO={'वीर':'veer','पहला वीर':'veer1','असली वीर':'veer1','दूसरा वीर':'veer2','नक़ली वीर':'veer2','कार्तिक':'kartik','कार्तिक (video)':'kartik','मायरा':'myra','ज़ारा':'zara','पीहू':'pihu','डिकॉस्टा':'dcosta','डिकॉस्टा (video)':'dcosta','आतिश':'aatish','बत्तीसी':'battisi','तारीख़न':'tareekh','कम्पाउंडर':'compounder','घड़ीमुँहा':'ghadi','गिन्नी':'ginni','गिरधारी':'girdhari'}
SHOTS=[]
def SH(t,pl,cam,who=(),**k):SHOTS.append(dict(t=t,pl=pl,cam=cam,who=list(who),**k))
def A(n,at=(0,0),rot=0,**k):return dict(n=n,at=at if callable(at) or isinstance(at,list) else tuple(at),rot=rot,**k)
FH=dict(eye=.10,xcu=.20,cu=.40,mcu=.58,ms=.86,mls=1.25,ls=2.1)
def on(n,sz='cu',az=0,el=0,lens=50,ox=0.,oz=0.,roll=0,clip=.02,at=None):
    """camera placed from the face: size, angle from its front (+ = its left side), height angle"""
    return dict(n=n,sz=sz,az=az,el=el,lens=lens,ox=ox,oz=oz,roll=roll,clip=clip,at=at)
def rel(n,p,q,lens=35,roll=0):return dict(n=n,p=p,q=q,lens=lens,roll=roll)
def eye0(sh,n):
    a=next(a for a in sh['who'] if a['n']==n);c=actor(n);u=sh.get('camt',.5)*sh['d'];at=num(a['at'],u,sh['d']) if isinstance(a['at'],list) or callable(a['at']) else a['at'];rot=num(a['rot'],sh.get('camt',.5)*sh['d'],sh['d']);k=c.H/1.79;z=num(a.get('z',0),u,sh['d'])+(at[2] if len(at)>2 else 0);r=math.radians(rot);e=c.eye*a.get('sc',1.);dz=(a['sit']-.94*k if a.get('sit') else -.44*k if a.get('kneel') else 0);return np.array([at[0]+e[0]*math.cos(r)-e[1]*math.sin(r),at[1]+e[0]*math.sin(r)+e[1]*math.cos(r),z+e[2]+dz]),rot
def resolve(sh,real=False):
    c=sh['cam0']=sh.get('cam0',sh['cam'])
    if not isinstance(c,dict):return
    if 'p' in c:   # camera given in the space of an actor: x = its left, y = behind it, z up
        a=next(a for a in sh['who'] if a['n']==c['n']);u=sh.get('camt',.5)*sh['d'];at=num(a['at'],u,sh['d']) if isinstance(a['at'],list) or callable(a['at']) else a['at'];r=math.radians(num(a['rot'],u,sh['d']));z=num(a.get('z',0),u,sh['d'])+(at[2] if len(at)>2 else 0);f=lambda q:(at[0]+q[0]*math.cos(r)-q[1]*math.sin(r),at[1]+q[0]*math.sin(r)+q[1]*math.cos(r),z+q[2]);sh['cam']=(f(c['p']),f(c['q']),c['lens']);sh['roll']=c['roll'];return
    ns=c['n'] if isinstance(c['n'],(tuple,list)) else (c['n'],);E_=[eye0(sh,n) for n in ns];e=np.mean([q[0] for q in E_],0);rot=E_[0][1]
    if real:
        e=np.mean([np.array(actor(n).eyes()) for n in ns],0)
        if c.get('at','') and '.' in c['at']:e=actor(ns[0]).pt(c['at'])   # a joint, e.g. wrist.R
        elif c.get('at'):e=np.array(max([p for p in actor(ns[0]).parts if p['n']==c['at']],key=lambda p:p['M'][0,3])['o'].matrix_world.translation)
    fh=FH.get(c['sz'],c['sz']);D=c['lens']*fh/20.25;a=math.radians(rot+c['az']);el=math.radians(c['el']);d=np.array([math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el)]);r=np.array([math.cos(a),math.sin(a),0]);hd={.10:0,.20:.0,.40:.03,.58:.11,.86:.19,1.25:.24,2.1:.28}.get(fh,.15);t=e+np.array([0,0,-(hd+c['oz'])*fh])-r*c['ox']*fh*16/9;sh['cam']=(tuple(t+d*D),tuple(t),c['lens']);sh['roll']=c['roll'];sh['clip']=c['clip']
EMO=dict(calm={},soft=dict(smile=.25,up=.1),smile=dict(smile=.75,squint=.2),grin=dict(smile=1,open=.3,squint=.35),worried=dict(up=.8,sad=.35,big=.2),fear=dict(up=1,big=.8,open=.28,sad=.35),dread=dict(up=1,big=1,open=.55),cry=dict(up=1,sad=1,squint=.5,open=.12),stern=dict(down=.9,shut=.4,squint=.3),plot=dict(down=.35,smile=.4,squint=.5),sleepy=dict(blink=.5,sad=.2),sad=dict(up=.7,sad=.7,blink=.15),angry=dict(down=1,open=.2,wide=.4),scream=dict(open=1.5,up=.9,big=.9,wide=.3),closed=dict(blink=1,up=.8,sad=.4),wonder=dict(up=.6,big=.5,open=.3))
# hands: target in actor space for a 1.75 m body (x = own left +), elbow direction, wrist turn
POSE=dict(low={},
 chest={'R':((-.05,-.20,1.28),(-.8,.2,-.7))},chest2={'R':((-.05,-.19,1.24),(-.8,.2,-.7)),'L':((.05,-.20,1.20),(.8,.2,-.7))},
 mouth={'R':((-.05,-.20,1.44),(-.9,-.1,-.7))},mouth2={'R':((-.045,-.19,1.45),(-.9,0,-.7)),'L':((.045,-.19,1.43),(.9,0,-.7))},
 mic={'R':((-.03,-.235,1.38),(-.9,0,-.6))},phone={'R':((-.12,-.36,1.26),(-.7,.3,-.8))},
 cam={'R':((-.10,-.34,1.46),(-.8,.2,-.8)),'L':((.10,-.34,1.44),(.8,.2,-.8))},
 reach={'R':((-.12,-.62,1.32),(-.5,.2,-1))},reachL={'L':((.12,-.62,1.32),(.5,.2,-1))},reach2={'R':((-.14,-.60,1.30),(-.5,.2,-1)),'L':((.14,-.60,1.30),(.5,.2,-1))},
 point={'R':((-.16,-.60,1.40),(-.6,.2,-1))},pointL={'L':((.16,-.60,1.40),(.6,.2,-1))},torch={'R':((-.16,-.45,1.22),(-.6,.5,-.8))},
 stop={'R':((-.16,-.50,1.42),(-.7,.2,-.8),(-60,0,0))},hips={'R':((-.27,-.02,1.02),(-1,.5,.1)),'L':((.27,-.02,1.02),(1,.5,.1))},
 back={'R':((-.06,.20,.95),(-.8,.6,-.2)),'L':((.06,.20,.95),(.8,.6,-.2))},cheer={'R':((-.28,-.16,1.95),(-1,.1,.1)),'L':((.28,-.16,1.95),(1,.1,.1))},wave={'R':((-.33,-.16,1.78),(-1,.2,-.4))},
 hold={'R':((-.06,-.26,1.10),(-.8,.3,-.6)),'L':((.06,-.28,1.08),(.8,.3,-.6))},claw={'R':((-.20,-.42,1.42),(-.9,.1,-.3)),'L':((.20,-.42,1.40),(.9,.1,-.3))},
 wheel={'R':((-.16,-.42,1.18),(-.8,.1,-.7)),'L':((.16,-.42,1.18),(.8,.1,-.7))},shoulderL={'L':((.42,-.28,1.38),(.5,.3,-1))},shoulderR={'R':((-.42,-.28,1.38),(-.5,.3,-1))})
def key(v,t,lerp=None):
    """v = value or [(time,value),...] with soft steps of .35 s"""
    if not(isinstance(v,list) and v and isinstance(v[0],tuple) and len(v[0])>=2 and isinstance(v[0][0],(int,float))):return v,None,0
    cur=v[0][1];pr=None;u=1
    for q in v[1:]:
        d=q[2] if len(q)>2 else .35
        if t>=q[0]:pr,cur,u=cur,q[1],sst(q[0],q[0]+d,t)
    return cur,pr,u
def num(v,t,d):
    if callable(v):return v(t,d)
    if isinstance(v,list):
        ks=v
        if t<=ks[0][0]:return ks[0][1]
        for a,b in zip(ks,ks[1:]):
            if t<b[0]:u=sst(a[0],b[0],t);return a[1]+(b[1]-a[1])*u if np.isscalar(a[1]) else tuple(x+(y-x)*u for x,y in zip(a[1],b[1]))
        return ks[-1][1]
    if isinstance(v,tuple) and len(v)==2 and np.isscalar(v[0]):return v[0]+(v[1]-v[0])*sst(0,d,t)
    return v
ACT={};PROPS={}
def actor(n):
    if n not in ACT:
        rig,nm=(n.split(':')+[n.split(':')[0]])[:2]
        rig={'veer1':'veer','veer2':'veer'}.get(rig,rig);ACT[n]=Actor(rig,n.split(':')[-1]);ACT[n].show(False,False)   # not seen until a shot asks for it
        if n=='veer2':
            for p in ACT[n].parts:  # the letters on the shirt are mirrored, as in a mirror
                if p['n']=='txt':p['o'].data=p['o'].data.copy();p['o'].data.transform(Matrix.Scale(-1,4,(1,0,0)))
    return ACT[n]
TALK={}
def talk(n):
    k=n.split(':')[-1]
    if k not in TALK:TALK[k]=talk_track([l for l in LN if WHO.get(l['who'])==k],LIP,DUR)
    return TALK[k]
def blinkf(seed,T):
    r=random.Random(seed*7+1);t=r.uniform(.5,3);o=[]
    while t<T:o.append(t);t+=r.uniform(1.9,5.2)
    return o
def state(a,sh,t,d,T0):
    """everything one actor does at time t of the shot"""
    c=actor(a['n']);k=c.H/1.79;n=c.seed;st=dict(loc=(*(num(a['at'],t,d) if isinstance(a['at'],list) or callable(a['at']) else a['at']),0)[:3],rot=num(a['rot'],t,d),add={},face={},hand={})
    if 'z' in a:st['loc']=(st['loc'][0],st['loc'][1],num(a['z'],t,d))
    still=a.get('still',0);ms=a.get('ms',1.)*(0 if still else 1)
    ad=st['add'];br=math.sin(t*1.9+n)*ms
    ad['spine03']=(-.8*br,0,0);ad['spine01']=(.5*br,nz(t,.25,n)*1.2*ms,nz(t,.2,n+3)*.9*ms)
    st['root']=(nz(t,.18,n+5)*.006*ms,0,0)
    # face
    e,e0,u=key(a.get('emo','calm'),t);f=dict(EMO[e]) if isinstance(e,str) else dict(e)
    if e0 is not None and u<1:
        g=EMO[e0] if isinstance(e0,str) else e0;f={q:g.get(q,0)*(1-u)+f.get(q,0)*u for q in {*g,*f}}
    if not a.get('mute') and not still:
        q=talk(a.get('as',a['n']))[min(int((T0+t)*FPS),int(DUR*FPS))];f['open']=max(f.get('open',0)*.5*(q[0]<.02)+f.get('open',0)*.5,f.get('open',0)*.35+q[0]*a.get('amp',1.));f['wide']=max(f.get('wide',0),q[1]*.8);f['round']=q[2]*.8
        amp=q[0];ad['head']=(-amp*2.2+nz(t,1.1,n)*1.6*(amp>.05),0,0)
    else:ad['head']=(0,0,0)
    if not still and not a.get('noblink'):
        for b in blinkf(n+int(T0),d+1):
            x=t-b
            if 0<=x<.24:f['blink']=max(f.get('blink',0),sst(0,.07,x)*(1-sst(.12,.24,x)))
    for q,v in a.get('face',{}).items():f[q]=num(v,t,d)
    st['face']=f
    # look
    lk,l0,u=key(a.get('look',(0,0)),t)
    def yp(x):
        if x is None:return (0,0)
        if isinstance(x,tuple) and len(x)==2:return x
        P=np.array(sh['cam'][0]) if x=='cam' else actor(x).eyes() if isinstance(x,str) else np.array(x)
        ey=np.array(st['loc'])+np.array([0,0,c.eye[2]*c.sc+(a['sit']-.94*k if a.get('sit') else 0)]);v=P-ey;yw=math.degrees(math.atan2(v[0],-v[1]))-st['rot'];yw=(yw+180)%360-180;return yw,math.degrees(math.atan2(-v[2],math.hypot(v[0],v[1])))
    y,p=yp(lk)
    if l0 is not None and u<1:y0,p0=yp(l0);y,p=y0+(y-y0)*u,p0+(p-p0)*u
    Y=max(-62,min(62,y));P=max(-35,min(38,p));nk,hd=.30*Y,.52*Y;gy=max(-26,min(26,y-nk-hd));gp=max(-16,min(16,p*.35));P*=.75
    wob=ms*a.get('wob',1.);h=ad['head'];ad['neck01']=(P*.35,nk,0);ad['head']=(h[0]+P*.65+nz(t,.42,n)*1.0*wob,hd+nz(t,.36,n+2)*1.7*wob,nz(t,.31,n+4)*1.3*wob+num(a.get('tilt',0),t,d))
    st['gaze']=(gy+ms*2.5*round(nz(t,.9,n+7)*1.3),gp+ms*1.2*round(nz(t,.7,n+8)))
    if 'lean' in a:v=num(a['lean'],t,d);ad['spine05']=(v,0,0)
    if 'bend' in a:v=num(a['bend'],t,d);ad['spine04']=(v*.5,0,0);ad['spine02']=(v*.5,0,0)
    for q,v in a.get('add',{}).items():v=num(v,t,d);o=ad.get(q,(0,0,0));ad[q]=tuple(x+y_ for x,y_ in zip(o,v))
    # hands
    def hands(x):
        if isinstance(x,str):x=POSE[x]
        return {s:(tuple(np.array(v[0])*k),v[1],v[2] if len(v)>2 else None) for s,v in x.items()}
    ps,p0,u=key(a.get('pose','low'),t);H=hands(ps)
    if p0 is not None and u<1:
        G=hands(p0);o={}
        for s_ in {*H,*G}:
            x0=G.get(s_) or rest_hand(c,s_);x1=H.get(s_) or rest_hand(c,s_);o[s_]=(tuple(np.array(x0[0])*(1-u)+np.array(x1[0])*u),tuple(np.array(x0[1],float)*(1-u)+np.array(x1[1],float)*u),x1[2] if u>.5 else x0[2])
        H=o
    for s_ in H:q=H[s_];j=ms*.006*k;H[s_]=((q[0][0]+nz(t,.5,n+11)*j,q[0][1]+nz(t,.45,n+12)*j,q[0][2]+nz(t,.55,n+13)*j+.003*br),q[1],q[2])
    st['hand']=H
    if a.get('sit'):
        z=a['sit'];st['root']=(0,0,z-.94*k);st['legs']={s_:((x*.13*k,-.46*k,.10*k),(0,-1,.6)) for s_,x in (('L',1),('R',-1))}
    if a.get('kneel'):st['root']=(0,0,-.44*k);st['legs']={s_:((x*.12*k,.36*k,.08*k),(0,-1,.1),35) for s_,x in (('L',1),('R',-1))}
    if a.get('walk') or a.get('run'):
        rn=bool(a.get('run'));sp=a.get('walk') or a.get('run');sp=num(sp,t,d);ph=(a.get('ph',n*.13)+t*(1.55 if rn else .95))*2*math.pi*(1 if np.isscalar(a.get('walk') or a.get('run')) else 1);lo=.38 if a['n'].split(':')[0] in('battisi','rosy','myra','tareekh') else 1.;stp=(.42 if rn else .27)*k*lo;lg={};z0=.10*k   # long skirts: small steps
        for s_,o in (('L',0),('R',math.pi)):
            q=ph+o;lg[s_]=((.085*k*(1 if s_=='L' else -1),math.sin(q)*stp-.02,z0+max(0,math.cos(q))*(.26 if rn else .11)*k*lo),(0,-1,.15),max(0,-math.cos(q+.6))*(38 if rn else 22))
        st['legs']=lg;st['root']=(math.sin(ph)*.012,0,-(.055 if rn else .022)*k+abs(math.cos(ph))*.028*k);ad['spine01']=(ad['spine01'][0]+(12 if rn else 3),math.sin(ph)*(9 if rn else 5),0)
        sw=.22 if rn else .15
        for s_,o,x in (('L',math.pi,1),('R',0,-1)):
            if s_ not in H:
                q=math.sin(ph+o);H[s_]=((x*.27*k,(-.02+q*sw*1.2)*k,(.92+max(0,-q)*.05)*k),(x*.4,1,-.1),None) if not rn else ((x*(.185+q*.055)*k,(-.15+q*.20)*k,(1.0-q*.13)*k),(x*.12,.65+.35*q,-.55+.35*q),None)
    fn=a.get('fn')
    if fn:fn(st,t,d,c)
    return st
def rest_hand(c,sd):
    if not hasattr(c,'rh'):c.rh={q:((c.A@(c.E0[c.ix['wrist.'+q]]@np.append(c.hd['wrist.'+q][0],1)))[:3],((1 if q=='L' else -1)*.5,1,-.2),None) for q in 'LR'}
    return c.rh[sd]
def vec(st,pm):
    o=[]
    for b in sorted(st['add']):o+=[x*.0022*pm*(1 if 'spine' not in b else 3) for x in st['add'][b]]
    for b in ('open','wide','round','blink','smile','sad','up','down','big','squint'):o.append(st['face'].get(b,0)*.014*pm)
    for s_ in 'LR':
        h=st['hand'].get(s_);o+=[x*pm for x in h[0]] if h else [0,0,0]
        g=(st.get('legs') or {}).get(s_);o+=[x*pm*.5 for x in g[0]] if g else [0,0,0]
    o+=[x*pm for x in st['loc']]+[st['rot']*.004*pm]+[x*pm for x in st.get('root',(0,0,0))]+[x*.00022*pm for x in st['gaze']];return np.array(o)
def keytimes(V,mn=2,mx=10,dev=7.,mv=70.):
    n=len(V);K=[0];i=0
    while i<n-1:
        j=min(i+mn,n-1);best=j
        for q in range(j+1,min(i+mx,n-1)+1):
            if np.abs(V[q]-V[i]).max()>mv:break
            u=np.linspace(0,1,q-i+1)[1:-1,None];I=V[i]*(1-u)+V[q]*u
            if np.abs(I-V[i+1:q]).max()>dev:break
            best=q
        K.append(best);i=best
    return K
EXT=[]
def lit(sh,mood,focus):
    """film lights round the main face: key, rim, fill"""
    for o in EXT:bpy.data.objects.remove(o,do_unlink=True)
    EXT.clear();m={**mood,**sh.get('lit',{})}
    if focus is None or m.get('off'):return
    c=np.array(sh['cam'][0],float);f=np.array(focus,float);d=f-c;d[2]=0;d/=max(np.linalg.norm(d),1e-6);r=np.array([d[1],-d[0],0]);sd=m.get('side',1);k=m.get('dist',1.5)
    def put(p,c_,e,sz):
        if e:o=area(tuple(p),tuple(f),c_,e,sz);o.visible_glossy=m.get('glossy',True);EXT.append(o)
    put(f-d*k*.62+r*sd*k*.78+np.array([0,0,k*.42]),m['key'],m['ke']*(k/1.5)**2,m.get('ks',.55));put(f+d*k*.75-r*sd*k*.62+np.array([0,0,k*.38]),m['rim'],m['re']*(k/1.5)**2,.4)
    if m.get('rim2'):put(f+d*k*.75+r*sd*k*.68+np.array([0,0,k*.3]),m['rim2'],m.get('re2',m['re'])*(k/1.5)**2,.4)
    put(f-d*k*1.1-r*sd*k*.5+np.array([0,0,-.1]),m['fill'],m['fe']*(k/1.5)**2,1.4)
    if EXT:EXT[-1].visible_glossy=False
    q=m.get('torch')   # somebody holds a torch: (from, to, strength, angle)
    if q:o=kit.spot(tuple(q[0]),tuple(q[1]),m.get('tc','#eaf4ff'),q[2],q[3] if len(q)>3 else 42,.6,.03);EXT.append(o)
CUR={};LOCK=[0]
def setcam(sh):
    p,q,f=sh['cam'];o=CUR.get('cam')
    if o is None:cd=bpy.data.cameras.new('c');o=CUR['cam']=bpy.data.objects.new('c',cd);bpy.context.scene.collection.objects.link(o);cd.clip_start=.02;cd.clip_end=400
    o.location=p;o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.data.lens=f;o.data.clip_start=sh.get('clip',.02);roll=sh.get('roll',0)
    if roll:o.rotation_euler.rotate_axis('Z',math.radians(roll))
    bpy.context.scene.camera=o;return o
def proj(cam,P,W,H):
    M_=np.array(cam.matrix_world.inverted());q=np.concatenate([P,np.ones((len(P),1))],1)@M_.T;z=np.maximum(-q[:,2],.05);f=cam.data.lens/36*W;return np.stack([W/2+q[:,0]/z*f,H/2-q[:,1]/z*f],1)
def cloud(c):
    o=[]
    for p in c.parts:
        ob=p['o']
        if ob.hide_render:continue
        if ob.type=='MESH':
            n=len(ob.data.vertices);v=np.zeros(n*3,np.float32);ob.data.vertices.foreach_get('co',v);v=v.reshape(-1,3)[::max(1,n//300)]
        else:
            n=len(ob.data.points);v=np.zeros(n*3,np.float32);ob.data.attributes['position'].data.foreach_get('vector',v);v=v.reshape(-1,3)[::max(1,n//400)]
        M_=np.array(ob.matrix_world);o.append(v@M_[:3,:3].T+M_[:3,3])
    return np.concatenate(o)
def skinpt(c,x,z):
    """point on the front of the skin: x to its left, z from the eyes (metres, actor standing at rot 0)"""
    p=next(p for p in c.parts if p['n']=='body');n=len(p['o'].data.vertices);v=np.zeros(n*3,np.float32);p['o'].data.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    if 'fv' not in p:
        r=p['H'][:,:3];e=c.eye;q=p['fv']={};q['r']=r
    k=p['fv'].get((round(x,3),round(z,3)))
    if k is None:
        r=p['fv']['r'];d=(r[:,0]-x)**2+(r[:,2]-c.eye[2]-z)**2;i=np.nonzero(d<.007**2)[0];i=i if len(i) else np.argsort(d)[:6];k=p['fv'][(round(x,3),round(z,3))]=i[np.argmin(r[i,1])]
    return np.array(p['o'].matrix_world@Vector(v[k]))
def tear(sh,n,x=.030,t0=.4,t1=2.2,drop=.075):
    """a tear runs down the cheek"""
    m=kit.glassy('#f4fbff',.01,.55);o=kit.ball('tear',(0,0,0),.0036,m,(1,1,1.5),14,kit.C());o['live']=1
    def f(t,d):u=max(0,min(1,(t-t0)/(t1-t0)))**1.5;c=actor(n);P=skinpt(c,x,-.012-drop*u);o.location=P;g=.0036 if t>t0 else .0007;o.scale=(g,g,1.5*g)
    sh.setdefault('props',[]).append(dict(fn=f));o_=sh.get('pv');sh['pv']=(lambda t,d:(o_(t,d) if o_ else ())+(max(0,min(1,(t-t0)/(t1-t0)))*.1,))
def placeprops(sh,t,d):
    for q in sh.get('props',[]):q['fn'](t,d)
def run(ids,res=(1280,720),pres=(1600,900),spp=3,pspp=4,thr=1,force=False,only=None):
    global F3
    if only=='mid':res=pres=(640,360);spp=4;pspp=6;F3=S+'b3/pv/'+sys.argv[1]+'/';force=True
    scn=setup(*pres,pspp,3);r=scn.render;r.threads_mode='FIXED';r.threads=thr;c=scn.cycles;c.transparent_max_bounces=8;c.use_adaptive_sampling=True;r.use_persistent_data=True;c.sample_clamp_indirect=3.;c.sample_clamp_direct=12.
    setn=None
    for i in ids:
        sh=SHOTS[i];t0=sh['t'];t1=SHOTS[i+1]['t'] if i+1<len(SHOTS) else sh.get('end',DUR);d=t1-t0;D=F3+f'{i:03d}/'
        if os.path.exists(D+'done') and not force:continue
        os.makedirs(D,exist_ok=True)
        if LOCK[0]:   # several helpers share one list: whoever makes the lock takes the shot
            rss=int(open('/proc/self/statm').read().split()[1])*4096/1e9
            if setn is not None and rss>2.6:print('MEMORY',round(rss,1),'GB: fresh start',flush=True);return   # worker.sh starts a new process
            for q_ in range(60):   # not enough memory for a new set: wait for the others
                if setn is not None or int([l for l in open('/proc/meminfo') if 'MemAvailable' in l][0].split()[1])/1e6>3.4:break
                time.sleep(10)
            try:f_=os.open(D+'lock',os.O_CREAT|os.O_EXCL|os.O_WRONLY);os.write(f_,str(os.getpid()).encode());os.close(f_)
            except FileExistsError:continue
        tm=time.time();key_=(sh['pl'],json.dumps(sh.get('opt',{}),sort_keys=True))
        if key_!=setn:
            EXT.clear();CUR.clear();ACT.clear();reset();scn=setup(*pres,pspp,3);r=scn.render;r.threads_mode='FIXED';r.threads=thr;c=scn.cycles;c.transparent_max_bounces=8;r.use_persistent_data=True;c.sample_clamp_indirect=3.;c.sample_clamp_direct=12.;kit.MC.clear();import hum;hum.IMG.clear();__import__('parts').FNT.clear()
            pm=importlib.import_module('pl_'+sh['pl']);sc_=bpy.data.collections.new('SET');scn.collection.children.link(sc_);kit.SETC[0]=sc_;world(*getattr(pm,'WORLD',('#04060a',1.)));an=pm.build(**sh.get('opt',{}));CUR.update(sc=sc_,pm=pm,an=an);setn=key_
            for o in sc_.objects:o['h0']=o.hide_render
        pm=CUR['pm'];sc_=CUR['sc'];sh['d']=d;N=int(round(t1*FPS))-int(round(t0*FPS));tt=[(k+ (int(round(t0*FPS))/FPS-t0)) for k in range(N)];tt=[k/FPS for k in range(N)]
        for o in list(CUR.get('tmp',[])):bpy.data.objects.remove(o,do_unlink=True)
        kit.SETC[0]=bpy.data.collections.get('TMP') or bpy.data.collections.new('TMP')
        if 'TMP' not in scn.collection.children:scn.collection.children.link(kit.SETC[0])
        sh['P']={};b4=set(kit.SETC[0].objects)
        for k_ in ('props','pv'):   # made new by pre each time
            if sh.get('pre') and k_ in sh and not sh.get('_p0'):sh.pop(k_)
        for f_ in (sh['pre'] if isinstance(sh.get('pre'),(list,tuple)) else [sh['pre']] if sh.get('pre') else []):f_(CUR['an'],sh)
        CUR['tmp']=[o for o in kit.SETC[0].objects if o not in b4];tmp=CUR['tmp']
        names={a['n'] for a in sh['who']}
        for a in sh['who']:actor(a['n'])
        for n,x in ACT.items():x.show(True,n in names);
        for a in sh['who']:
            x=actor(a['n']);x.sc=a.get('sc',1.)
            if a.get('drop'):x.drop(*a['drop'])
        for o in sc_.objects:o.hide_render=bool(o['h0']) or any(o.name.split('.')[0]==h for h in sh.get('hide',()));o.visible_camera=not o.get('nocam');o.is_holdout=False
        live=[a for a in sh['who'] if not a.get('plate')];stat=[a for a in sh['who'] if a.get('plate')]
        for a in sh['who']:x=actor(a['n']);q=num(a['at'],0,d) if isinstance(a['at'],list) or callable(a['at']) else a['at'];x.loc=(*q,0)[:3];x.rot=num(a['rot'],0,d)
        resolve(sh);cam=setcam(sh)
        for q in range(2):
            u=sh.get('camt',.5)*d
            for a in sh['who']:actor(a['n']).apply(state(a,sh,u,d,t0))
            if isinstance(sh['cam0'],dict):resolve(sh,True);cam=setcam(sh)
        fc=sh.get('focus',live[0]['n'] if live else stat[0]['n'] if stat else None);fp=actor(fc).eyes() if isinstance(fc,str) else fc
        lit(sh,{**pm.MOOD,**sh.get('mood',{})},fp);scn.view_settings.exposure=sh.get('ex',0)+getattr(pm,'EX',0)
        for o in sc_.objects:   # no lamp of the strings hangs right in front of the lens
            if o.name.split('.')[0]=='fb' and np.linalg.norm(np.array(o.location)-np.array(sh['cam'][0]))<2.3:o.hide_render=True
        if any(o.get('guest') for o in sc_.objects):   # nobody from the crowd stands in front of the lens or inside an actor
            cp=np.array(sh['cam'][0]);tg=np.array(fp if fp is not None else sh['cam'][1]);ab=(tg-cp)[:2];L2=max(1e-6,float(ab@ab));apos=[np.array(actor(a['n']).eyes())[:2] for a in sh['who']]
            for o in sc_.objects:
                if not o.get('guest'):continue
                p_=np.array(o.location)[:2];u_=float(np.clip((p_-cp[:2])@ab/L2,0,1));seg=np.linalg.norm(p_-cp[:2]-ab*u_)
                if np.linalg.norm(p_-cp[:2])<sh.get('gnear',1.15) or (seg<.55 and u_<.97) or any(np.linalg.norm(p_-q)<.62 for q in apos):o.hide_render=True
        cd=cam.data;cd.dof.use_dof=bool(sh.get('fs'))
        if sh.get('fs'):cd.dof.focus_distance=float(np.linalg.norm(np.array(sh.get('fp',fp) if sh.get('fp',fp) is not None else sh['cam'][1])-np.array(sh['cam'][0])));cd.dof.aperture_fstop=sh['fs']
        # key times
        Vs=[];K=[0]
        mvp=[o for o in tmp if o.get('live')]
        if live or mvp:
            dist=np.linalg.norm(np.array(fp if fp is not None else sh['cam'][1])-np.array(sh['cam'][0]));pmx=cd.lens/36*1920/max(dist,.2);Vs=np.stack([np.concatenate([vec(state(a,sh,t,d,t0),pmx) for a in live]+([np.array(sh['pv'](t,d))*pmx] if sh.get('pv') else [])) for t in tt]);K=keytimes(Vs,*sh.get('kt',(2,10)))
        if only=='mid':K=[int(N*sh.get('mid',.6))]
        meta=dict(i=i,t0=int(round(t0*FPS)),n=N,K=K,pres=pres,res=res,live=bool(live or mvp))
        if only=='plan':print(i,round(d,2),'s keys',len(K),[a['n'] for a in live]);continue
        for mt in bpy.data.materials:   # fine noise nobody sees costs a lot of time
            if mt.get('lite') or not mt.node_tree:continue
            mt['lite']=1
            for nd in mt.node_tree.nodes:
                if nd.type=='TEX_NOISE' and not nd.inputs['Detail'].is_linked:nd.inputs['Detail'].default_value=min(3.,nd.inputs['Detail'].default_value)
        # plate
        pg={**pm.MOOD,**sh.get('mood',{})}.get('pg',True);gl=[o.visible_glossy for o in EXT]
        if not pg:
            for o in EXT:o.visible_glossy=False
        for a in live:actor(a['n']).show(False,True);[setattr(p['o'],'hide_render',True) for p in actor(a['n']).parts if p['n'] in (a.get('drop') or ())]
        for o in mvp:o.visible_camera=False
        r.resolution_x,r.resolution_y=pres;r.use_border=False;r.film_transparent=False;c.samples=sh.get('pspp',pspp) if only!='mid' else pspp;c.max_bounces=3;c.diffuse_bounces=2;c.glossy_bounces=2;c.denoising_quality='HIGH';c.denoising_prefilter='ACCURATE';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.filepath=D+'tmp.png'
        if force or not os.path.exists(D+'plate.png'):bpy.ops.render.render(write_still=True);os.replace(D+'tmp.png',D+'plate.png')
        tp=time.time()-tm
        for o,g in zip(EXT,gl):o.visible_glossy=g
        if live or mvp:
            for o in list(sc_.objects)+[q for q in tmp if not q.get('live')]:
                if o.type=='LIGHT':continue
                if sh.get('occ'):o.is_holdout=True
                else:o.visible_camera=False
            for a in stat:
                if sh.get('occ') or a.get('front'):
                    for p in actor(a['n']).parts:p['o'].is_holdout=True
                else:actor(a['n']).show(False,True)
            for a in live:actor(a['n']).show(True,True);[setattr(p['o'],'hide_render',True) for p in actor(a['n']).parts if p['n'] in (a.get('drop') or ())]
            for o in mvp:o.visible_camera=True
            W_,H_=res;B=[1e9,1e9,-1e9,-1e9]
            for k in sorted({K[int(q)] for q in np.linspace(0,len(K)-1,5)}):
                for a in live:actor(a['n']).apply(state(a,sh,tt[k],d,t0))
                placeprops(sh,tt[k],d);bpy.context.view_layer.update()
                for pc in [cloud(actor(a['n'])) for a in live]+[np.array([o.matrix_world@Vector(v) for v in o.bound_box]) for o in mvp]:q=proj(cam,pc,W_,H_);B=[min(B[0],q[:,0].min()),min(B[1],q[:,1].min()),max(B[2],q[:,0].max()),max(B[3],q[:,1].max())]
            m=W_*.03;x0,y0,x1,y1=max(0,B[0]-m),max(0,B[1]-m),min(W_,B[2]+m),min(H_,B[3]+m);x0,y0,x1,y1=[int(v) for v in (x0//2*2,y0//2*2,-(-x1//2)*2,-(-y1//2)*2)]
            r.resolution_x,r.resolution_y=res;r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/W_,x1/W_,1-y1/H_,1-y0/H_;r.film_transparent=True;c.samples=min(4,sh.get('spp',spp)) if only!='mid' else spp;c.max_bounces=1;c.diffuse_bounces=1;c.glossy_bounces=1;c.denoising_quality='BALANCED';c.denoising_prefilter='ACCURATE';r.image_settings.color_mode='RGBA';r.image_settings.color_depth='8';meta['crop']=[x0,y0,x1,y1]
            for k in K:
                if os.path.exists(D+f'k{k:04d}.png') and not force:
                    b_=open(D+f'k{k:04d}.png','rb').read(24)   # kept only when it has the same size
                    if (int.from_bytes(b_[16:20],'big'),int.from_bytes(b_[20:24],'big'))==(x1-x0,y1-y0):continue
                for a in live:actor(a['n']).apply(state(a,sh,tt[k],d,t0))
                placeprops(sh,tt[k],d);r.filepath=D+'tmp.png';bpy.ops.render.render(write_still=True);os.replace(D+'tmp.png',D+f'k{k:04d}.png')
            for a in stat:
                for p in actor(a['n']).parts:p['o'].is_holdout=False
        meta['tm']=[round(tp,1),round(time.time()-tm,1)];json.dump(meta,open(D+'meta.json','w'));open(D+'done','w').close();print('SHOT',i,sh['pl'],[a['n'] for a in live],'len',round(d,2),'keys',len(K),'plate',round(tp,1),'total',round(time.time()-tm,1),flush=True)
if __name__=='__main__':
    for m in sys.argv[1].split(','):importlib.import_module(m)
    import film as _f
    _f.F3+=sys.argv[1]+'/'
    _f.LOCK[0]='q' in sys.argv
    _f.run([int(x) for x in sys.argv[2].split(',')],thr=int(sys.argv[3]) if len(sys.argv)>3 else 2,force='force' in sys.argv,only='plan' if 'plan' in sys.argv else 'mid' if 'mid' in sys.argv else None)
