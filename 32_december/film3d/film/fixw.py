# repairs bone weights inside rigs/*.npz: hats follow the head, collars/belts follow the clothes they lie on
import sys,os,json,glob,shutil
sys.path[:0]=['../pylib']
import numpy as np
from scipy.spatial import cKDTree
HEAD={'compounder':('cap',),'g1':('hat',),'g6':('hat',),'ghadi':('hat','band'),'girdhari':('fez',)}
CLO={'battisi':('sleeve',),'dcosta':('lapel',),'g2':('lapel',),'g6':('lapel',),'g7':('lapel',),'ghadi':('lapel',),'ginni':('belt','tie'),'pihu':('star',),'zara':('lapel',)}
BASE=('body','jacket','top','shirt','coat','frock','vest','scrub','tee','tunic','puffer','male_casualsuit05')
for n in sorted(set(HEAD)|set(CLO)):
    f=f'rigs/{n}.npz'
    if not os.path.exists('rigs_old/'+n+'.npz'):shutil.copy(f,'rigs_old/')
    z=dict(np.load('rigs_old/'+n+'.npz'));I=json.loads(str(z['info']));bn=I['bones'];hd=bn.index('head');M=[m for m in I['meta'] if m['key']+'_J' in z and m['key']+'_V' in z]
    bad=CLO.get(n,());rv=[];rj=[];rw=[]
    for m in M:
        if m['n'] in BASE and m['n'] not in bad:k=m['key'];rv.append(z[k+'_V']);rj.append(z[k+'_J']);rw.append(z[k+'_W'])
    c=max(j.shape[1] for j in rj);rj=np.concatenate([np.pad(j,((0,0),(0,c-j.shape[1]))) for j in rj]);rw=np.concatenate([np.pad(w,((0,0),(0,c-w.shape[1]))) for w in rw]);rv=np.concatenate(rv);T=cKDTree(rv)
    for m in M:
        k=m['key'];J=z[k+'_J'];W=z[k+'_W'];V=z[k+'_V']
        if m['n'] in HEAD.get(n,()):J=np.full_like(J,hd);W=np.zeros_like(W);W[:,0]=1
        elif m['n'] in bad:
            K=6 if m['n']=='sleeve' else 4;d,i=T.query(V,k=K);q=1/np.maximum(d,1e-4);q/=q.sum(1,keepdims=True);A=np.zeros((len(V),len(bn)),np.float32)
            for a in range(K):
                for e in range(c):np.add.at(A,(np.arange(len(V)),rj[i[:,a],e]),(q[:,a]*rw[i[:,a],e]).astype(np.float32))
            s=J.shape[1];t=np.argsort(-A,1)[:,:s];W=np.take_along_axis(A,t,1).astype(W.dtype);W/=W.sum(1,keepdims=True);J=t.astype(J.dtype)
        else:continue
        z[k+'_J']=J;z[k+'_W']=W;print(n,m['n'],len(V))
    np.savez(f'rigs/_{n}.tmp.npz',**z);os.replace(f'rigs/_{n}.tmp.npz',f)
# Girdhari: no eyelid skin in front of the buttons, the number lies flat on the hat
z=dict(np.load('rigs/girdhari.npz'));I=json.loads(str(z['info']));B=[np.array(m['M']) for m in I['meta'] if m['n']=='button']
for m in I['meta']:
    k=m['key']
    if m['n'] in('body','brow','lash') and k+'_V' in z:
        V=z[k+'_V'].astype(np.float64)
        for M in B:
            a=M[:3,2]/np.linalg.norm(M[:3,2]);d=(V-M[:3,3])@a;r=np.linalg.norm(V-M[:3,3]-d[:,None]*a,axis=1);lim=np.interp(r,[.0205,.0265],[-.0035,.012]);s=(r<.0265)&(d>lim)&(d<.05);V[s]-=((d[s]-lim[s])[:,None])*a;print('eye',m['n'],int(s.sum()))
        z[k+'_V']=V.astype(np.float32)
    if m['n']=='txt' and m['M'][2][3]>1.8 and not m.get('moved'):m['M'][1][3]+=.0048;m['moved']=1
z['info']=np.array(json.dumps(I));np.savez('rigs/_g.tmp.npz',**z);os.replace('rigs/_g.tmp.npz','rigs/girdhari.npz')
