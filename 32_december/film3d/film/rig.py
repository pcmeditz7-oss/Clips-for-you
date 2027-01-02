# turns a finished character into an animation-ready one: meshes baked, bone weights, mouth/eye shapes
import sys,time,json
from view import *
OUT='/tmp/film3d/b3/rigs/'
REC=[];_add=Person.add
def add2(s,p,mat,Pq=None,sub=0,puff=0,name=None,keep=None,comps=None):
    ob=_add(s,p,mat,Pq,sub,puff,name,keep,comps);REC.append((ob,pack(p) if isinstance(p,str) else p,Pq is None,puff,keep,comps));return ob
Person.add=add2
KEYS=dict(open={'mouth-open':.62},wide={'mouth-retraction':.55,'mouth-parling':.35},round={'mouth-pursing':.75,'mouth-protusion':.5},shut={'mouth-compression':.5},blink={'eye-left-closure':1,'eye-right-closure':1},smile={'mouth-corner-puller':1},sad={'mouth-depression':.8},up={'eyebrows-left-inner-up':1,'eyebrows-right-inner-up':1,'eyebrows-left-up':.4,'eyebrows-right-up':.4},down={'eyebrows-left-down':1,'eyebrows-right-down':1},big={'eye-left-opened-up':1,'eye-right-opened-up':1},squint={'eye-left-slit':.6,'eye-right-slit':.6})
KN=list(KEYS)
NOEXP=('hat','fez','band','rim','lens','arm','br','hoop','button','h','x','s2','ant','star','bi','pom','hair','bun','wisp','loose','bang','veil','pt','fr')
EXPN=('body','brow','lash','teeth','tongue','gum','lip','throat','stitch','slime','mask','pit','beard','tash','stub')
def lin(s,i,D):  # body-space deltas of chosen verts -> posed Blender deltas
    w=W[i] if not np.isscalar(i) else W[i:i+1];o=np.zeros_like(D)
    for b in np.nonzero(w.sum(0)>1e-6)[0]:o+=w[:,b:b+1]*(D@s.E[b][:3,:3].T)
    return B3(o)
def build(i,out=None,fn=None,**kw):
    t0=time.time();reset();setup(480,270,4);REC.clear();s=(fn or CH[i])(**kw)
    if i in ('veer','myra','kartik','zara','dcosta','pihu','naqli'):wristband(s)
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    hw=HEADW>.5;WS=W.copy();hd=BN.index('head');fb=[j for j,n in enumerate(BN) if re.search(r'^(jaw|eye|levator|oculi|orbic|oris|risor|special|temporalis|tongue|head)',n)];WS[:,hd]=WS[:,fb].sum(1);WS[:,[j for j in fb if j!=hd]]=0
    T4=np.argsort(-WS,1)[:,:5];V4=np.take_along_axis(WS,T4,1);V4/=V4.sum(1,keepdims=True)
    used=np.zeros(NV,bool);used[BQ[(BQ<NB).all(1)]]=True;ui=np.nonzero(used)[0]
    from scipy.spatial import cKDTree
    Kp=cKDTree(s.B[ui]);Kr=cKDTree(s.rest[ui]);R0b=B3(s.R0);K0=cKDTree(R0b[ui]);KA=cKDTree(s.rest)
    PK={k:face(s.P,d) for k,d in KEYS.items()};RK={k:face(s.R0,d) for k,d in KEYS.items()};dP={k:PK[k]-s.P for k in KN};dB={k:lin(s,np.arange(NV),dP[k]) for k in KN}
    chin=np.nonzero((np.abs(RX)<.3)&(RY>6.15)&(RY<6.5)&(RZ>.9)&SKIN_V)[0];cd=dB['open'][chin].mean(0);print(i,'chin',cd.round(4))
    obs=[o for o in s.coll.all_objects if o.type in('MESH','CURVE','FONT','CURVES')];data={};meta=[];nc=0;new=bpy.data.collections.new('rig_'+i);bpy.context.scene.collection.children.link(new)
    Mh=np.linalg.inv(s.E[hd]);upper=True;recs={r[0].name:r for r in REC};nv=0
    def wts(D,K,V,k=6,pw=2):
        d,j=K.query(V,k=k);q=1/np.maximum(d,1e-5)**pw;q/=q.sum(1,keepdims=True);A=np.zeros((len(V),len(BN)),np.float32)
        for c in range(k):
            jj=ui[j[:,c]]
            for e in range(5):np.add.at(A,(np.arange(len(V)),T4[jj,e]),q[:,c]*V4[jj,e])
        return A,ui[j],q
    for o in obs:
        nm=o.name.split('.')[0];M=np.array(o.matrix_world);key=f'{i}_{len(meta)}'
        if o.type=='CURVES':
            c=o.data;P=np.zeros(len(c.points)*3,np.float32);c.attributes['position'].data.foreach_get('vector',P);P=P.reshape(-1,3);n=np.array([q.points_length for q in c.curves]);st=np.concatenate([[0],np.cumsum(n)[:-1]]);o2=o.copy();o2.data=c;o2.name=key;new.objects.link(o2);m=dict(k='hair',n=nm)
            q=np.concatenate([P/.1,np.ones((len(P),1))],1);yz=np.stack([P[:,0]*10,P[:,2]*10+s.foot,-P[:,1]*10,np.ones(len(P))],1);U=s.inv((yz@Mh.T)[:,:3]);low=smoothstep(6.3-U[:,1],0,1.1)
            A=np.zeros((len(P),len(BN)),np.float32);A[:,hd]=1
            if low.max()>.05:
                B_,_,_=wts(None,Kp,P,8,1);A=A*(1-low*.85)[:,None]+B_*(low*.85)[:,None];m['deform']=1
            if nm in('beard','tash','stub'):
                m['deform']=1;_,r=Kp.query(P[st]);r=ui[r];E={k:np.repeat(dB[k][r],n,0) for k in KN}
            else:E={}
            if m.get('deform'):data[key+'_V']=P;nv+=len(P)
            else:m['bone']='head'
        else:
            e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg);n=len(me.vertices);V=np.zeros(n*3,np.float32);me.vertices.foreach_get('co',V);V=V.reshape(-1,3);VW=V@M[:3,:3].T+M[:3,3]
            if n==0:continue
            o2=bpy.data.objects.new(key,me);new.objects.link(o2);m=dict(k='mesh',n=nm)
            for sl,mt in enumerate([x.material for x in o.material_slots]):
                if sl<len(me.materials):me.materials[sl]=mt
                else:me.materials.append(mt)
            ctr=VW.mean(0);size=np.ptp(VW,axis=0).max();cu=s.inv((np.array([[ctr[0]*10,ctr[2]*10+s.foot,-ctr[1]*10,1]])@Mh.T)[:,:3])[0];E={};A=None;isexp=nm in EXPN
            if nm=='eye':m.update(k='rigid',bone='head',eye=1)
            elif nm=='glow' or (cu[1]>6.15 and abs(cu[0])<1.4 and size<.45 and not isexp and 'rest' not in me.attributes):m.update(k='rigid',bone='head')
            elif 'rest' not in me.attributes and not isexp and size<.25:
                A,_,_=wts(None,Kp,VW,4);a=A.mean(0);j=np.argsort(-a)[:5];a=a[j]/a[j].sum();m.update(k='rigid',bones=[BN[x] for x in j],bw=a.tolist())
            else:
                M=np.eye(4)
                if np.abs(V-VW).max()>1e-6:me.vertices.foreach_set('co',VW.astype(np.float32).ravel());V=VW.astype(np.float32)
                own=False
                if 'rest' in me.attributes:
                    r=np.zeros(n*3,np.float32);me.attributes['rest'].data.foreach_get('vector',r);r=r.reshape(-1,3);dz=(r-V);own=np.ptp(dz,axis=0).max()<1e-4
                if 'rest' in me.attributes and not own:A,_,_=wts(None,Kr if 'pos' in me.attributes else K0,r,4)
                else:A,J_,Q_=wts(None,Kp,V,8,1)
                if nm in('gown','skirt','under','tutu','hem','coatlow') or (own and size>.5 and V[:,2].min()<.5*s.B[:NB,2].max()*.6):
                    # cloth hanging from the waist follows the hips, not one single leg
                    lg=[j for j,b in enumerate(BN) if re.search('leg|foot|toe',b)];pv=BN.index('spine05');z1=s.jt('spine05')[2];x=np.clip(.5+V[:,0]/.20,0,1);t=np.clip((z1-V[:,2])/z1,0,1);L=A[:,lg].sum(1);A[:,lg]=0;ar=A.sum(1);A[:,pv]+=1-ar
                    for sd,f in(('L',x),('R',1-x)):
                        j=BN.index('upperleg01.'+sd);A[:,j]+=L*f*np.clip(t*1.6,0,.8);A[:,pv]-=L*f*np.clip(t*1.6,0,.8)
                m['deform']=1;data[key+'_V']=V.copy();nv+=n
                # mouth and eye shapes
                if o.name in recs:
                    _,p,fx,puff,keep,comps=recs[o.name]
                    if fx and cu[1]>6:
                        def co(P_):q,w=fit(p,P_);q=bend(s.E,w,q);q[:,1]-=s.foot;return B3(q)
                        base=co(s.P);full=np.zeros((len(o.data.vertices),3));cur=np.zeros(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',cur);cur=cur.reshape(-1,3);_,ix=cKDTree(base).query(cur);
                        for k in KN:E[k]=(co(PK[k])-base)[ix]
                        E=ev(o,cur,E,V,M)
                elif nm=='body':
                    cur=np.zeros(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',cur);cur=cur.reshape(-1,3);r0=np.zeros_like(cur).ravel();o.data.attributes['rest'].data.foreach_get('vector',r0);_,ix=KA.query(r0.reshape(-1,3));E=ev(o,cur,{k:dB[k][ix] for k in KN},V,M)
                elif isexp:
                    if nm=='teeth':
                        if not upper:E={'open':np.tile(cd,(n,1))}
                        upper=not upper
                    elif nm=='gum':E={'open':np.tile(cd,(n,1))} if cu[1]<6.55 and gums[0]%2 else {};gums[0]+=1
                    elif nm=='tongue':E={'open':np.tile(cd*.6,(n,1))}
                    else:
                        _,J_,Q_=wts(None,Kp,V,4);E={k:(dB[k][J_]*Q_[...,None]).sum(1) for k in KN}
        if A is not None and m['k']!='rigid':
            j=np.argsort(-A,1)[:,:5];w=np.take_along_axis(A,j,1);w/=w.sum(1,keepdims=True);data[key+'_J']=j.astype(np.uint8);data[key+'_W']=w.astype(np.float32)
        for k,d in E.items():
            z=np.nonzero(np.abs(d).max(1)>2e-5)[0]
            if len(z):data[f'{key}_E{k}']=d[z].astype(np.float32);data[f'{key}_I{k}']=z.astype(np.int32)
        if m['k']=='rigid' or (m['k']=='hair' and not m.get('deform')):m['M']=M.tolist()
        m['key']=key;meta.append(m)
    hp={b['name']:(joint(s.R0,b['head']).tolist(),joint(s.R0,b['tail']).tolist(),b['parent']) for b in BASE['bones']}
    info=dict(id=i,meta=meta,bones=BN,heads=hp,pose={k:list(v) for k,v in s.pose.items()},foot=float(s.foot),eye=[np.asarray(e[0]).tolist() for e in s.ec],HA=s.HA.tolist(),H=float(getattr(s,'H',s.ec[0][0][2]+.28)),mood=getattr(s,'mood','live'))
    np.savez_compressed(OUT+(out or i)+'.npz',info=json.dumps(info),**data)
    for c in list(bpy.data.collections):
        if c!=new and c.name!=new.name:
            for o in list(c.objects):bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.collections.remove(c)
    new.name='rig_'+(out or i);bpy.data.libraries.write(OUT+(out or i)+'.blend',{new},fake_user=True,compress=False);print(i,'rig',len(meta),'parts',nv,'moving points',round(time.time()-t0,1),'s')
gums=[0]
def ev(o,cur,E,V,M):
    """push shapes through thickness and smoothing"""
    out={}
    for k,d in E.items():
        if np.abs(d).max()<2e-5:continue
        o.data.vertices.foreach_set('co',(cur+d).astype(np.float32).ravel());o.data.update();bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();q=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',q);e.to_mesh_clear();out[k]=q.reshape(-1,3)-V
    o.data.vertices.foreach_set('co',cur.ravel());o.data.update();return out
if __name__=='__main__':
    for i in sys.argv[1].split(','):build(i)
