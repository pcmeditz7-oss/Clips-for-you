import sys
sys.path[:0]=['../pylib']
from scipy.spatial import cKDTree
import numpy as np,json,bpy
z=np.load('rigs/girdhari.npz');I=json.loads(str(z['info']))
with bpy.data.libraries.load('rigs/girdhari.blend') as (a,b):b.collections=[c for c in a.collections if c.startswith('rig_')]
ob={o.name.split('.')[0]:o for o in b.collections[0].objects}
m=[m for m in I['meta'] if m['n']=='txt' and m['M'][2][3]>1.8][0];me=ob[m['key']].data;V=np.array([v.co for v in me.vertices]);M=np.array(m['M']);W=V@M[:3,:3].T+M[:3,3];print('text',W.min(0).round(4),W.max(0).round(4),len(W))
print('M',M.round(3).tolist(),'V',V.min(0).round(4),V.max(0).round(4),m)
f=[m for m in I['meta'] if m['n']=='fez'][0];F=z[f['key']+'_V'];print('fez',F.min(0).round(4),F.max(0).round(4),len(F))
fo=ob[f['key']];fo.data.vertices.foreach_set('co',F.ravel());fo.data.update()
print('polys',len(fo.data.polygons),len(fo.data.vertices),[m_.type for m_ in fo.modifiers])
from mathutils.bvhtree import BVHTree
T=BVHTree.FromPolygons([tuple(v) for v in F],[tuple(p.vertices) for p in fo.data.polygons])
n=np.array(M[:3,2])/np.linalg.norm(M[:3,2]);d=[]
for p in W[::max(1,len(W)//60)]:
    h=T.ray_cast(tuple(p+n*.05),tuple(-n));d.append((h[3]-.05) if h[3] else None)
print(d[:5]);d=[x for x in d if x is not None];print('gap text->hat',min(d),max(d),len(d),'axis',n.round(2))
g=[]
for p in W:
    h=T.ray_cast(tuple(p+n*.05),tuple(-n));g.append((h[3]-.05) if h[3] else np.nan)
g=np.array(g);g[np.isnan(g)]=np.nanmax(g);co=V.copy();co[:,2]-=g-.0004-(V[:,2]-V[:,2].min())*0
# keep the thickness: front side stays .4 mm in front of the back side
co[:,2]=V[:,2]-g+np.where(V[:,2]>0,.0006,-.0002)
z=dict(np.load('rigs/girdhari.npz'));z['txt_'+m['key']]=co.astype(np.float32);np.savez('rigs/_g.tmp.npz',**z);import os;os.replace('rigs/_g.tmp.npz','rigs/girdhari.npz');print('saved',co.min(0),co.max(0),m['key'])
