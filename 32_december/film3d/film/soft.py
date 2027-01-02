# smooth, simple cloth over the chest: takes the pointed shapes out of the front of tops and dresses
import numpy as np,json,sys
from scipy.ndimage import gaussian_filter,distance_transform_edt
D='/tmp/film3d/b3/'
CF={'myra':('top',.034,1,0),'zara':('scrub',.030,1,0),'rosy':('bod',.034,1,0),'girdhari':('tunic',.05,1,1),'pihu':('tee',.05,2,1),'ginni':('frock',.05,2,1),'g1':('top',.034,2,0),'g4':('top',.034,2,0),'g3':('top',.034,2,0),'tareekh':(None,.05,1,0)}
def field(V,T,H,sg,it,flat):
    h=.005;nx,nz=int(.5/h),int(.34*H/h);x0,z0=-.25,.56*H;G=np.full((nx,nz),np.nan)
    m=(T[:,1]<.01);ix=((T[:,0]-x0)/h).astype(int);iz=((T[:,2]-z0)/h).astype(int);k=m&(ix>=0)&(ix<nx)&(iz>=0)&(iz<nz)
    for a,b,y in zip(ix[k],iz[k],T[k,1]):
        if not(G[a,b]<=y):G[a,b]=y
    bad=np.isnan(G);i=distance_transform_edt(bad,return_distances=False,return_indices=True);G=G[tuple(i)];S=G
    for _ in range(it):S=gaussian_filter(S,sg/h,mode='nearest')
    X=(np.arange(nx)+.5)*h+x0;Z=(np.arange(nz)+.5)*h+z0
    if flat:   # no bulge: the front may not stand out more than a straight line from collar to waist
        a=np.searchsorted(Z,.79*H)-1;b=np.searchsorted(Z,.60*H);L=S[:,a][:,None]+(S[:,b]-S[:,a])[:,None]*((Z[a]-Z)/(Z[a]-Z[b]))[None];S=np.where((Z<=Z[a])&(Z>=Z[b]),np.maximum(S,L-.004),S);S=gaussian_filter(S,2.5)
    ss=lambda e0,e1,t:(lambda q:q*q*(3-2*q))(np.clip((t-e0)/(e1-e0),0,1))
    w=ss(.0,.045,.125*H/1.8*1.15-np.abs(X))[:,None]*(ss(.60*H,.65*H,Z)*(1-ss(.785*H,.82*H,Z)))[None];d=np.clip(S-G,-.006,.06);d=gaussian_filter(d,1.2);return (x0,z0,h,nx,nz,d*w),(X,Z,G,S)
def at(F,P):
    x0,z0,h,nx,nz,d=F;u=np.clip((P[:,0]-x0)/h-.5,0,nx-1.01);v=np.clip((P[:,2]-z0)/h-.5,0,nz-1.01);i,j=u.astype(int),v.astype(int);a,b=u-i,v-j
    q=d[i,j]*(1-a)*(1-b)+d[i+1,j]*a*(1-b)+d[i,j+1]*(1-a)*b+d[i+1,j+1]*a*b;return q*np.clip((.03-P[:,1])/.05,0,1)*((np.abs(P[:,0])<.24)&(P[:,2]>z0)&(P[:,2]<z0+nz*h))
if __name__=='__main__':
    for n in sys.argv[1:]:
        g,sg,it,flat=CF[n];z=dict(np.load(D+f'rigs_orig/{n}.npz',allow_pickle=True));i=json.loads(str(z['info']));H=max(float(z[m['key']+'_V'][:,2].max()) for m in i['meta'] if m['n']=='body' and m['key']+'_V' in z);T=[z[m['key']+'_V'] for m in i['meta'] if m['n']==g]
        T=np.concatenate(T);F,(X,Z,G,S)=field(None,T,H,sg,it,flat);jx=[np.argmin(abs(X-q)) for q in (-.09,-.06,-.03,0,.03,.06,.09)]
        print(n,'H',H)
        for q in np.linspace(.60,.80,9):j=np.argmin(abs(Z-q*H));print(round(Z[j],2),'before',(G[jx,j]*100).round(1),'after',((G+F[5])[jx,j]*100).round(1))
        for m in i['meta']:
            k=m['key']+'_V'
            if k in z and m['n'] not in('hair','teeth','tongue','lash','brow','gum','shoes01','stitch','loose'):V=z[k].copy();V[:,1]+=at(F,V).astype(V.dtype);z[k]=V
            elif 'M' in m and 'head' not in str(m.get('bone','')):
                M=np.array(m['M']);M[1,3]+=float(at(F,M[:3,3][None])[0]);m['M']=M.tolist()
        for m in i['meta']:   # scarf hangs from the chest, not from the hands
            if m['n'] in('dup','tie'):k=m['key'];b=i['bones'].index('spine02');z[k+'_J'][:]=b;z[k+'_W'][:]=.2
        z['info']=np.array(json.dumps(i));np.savez(D+f'rigs/{n}.npz',**z)
