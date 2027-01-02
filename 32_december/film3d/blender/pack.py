import gzip,json,struct,os,numpy as np
import os
ROOT=os.environ.get('FILM3D_ROOT','/tmp/film3d')  # work folder: z/ = the 3D file unpacked, ep3/fonts, b3/ = these scripts
D=ROOT+'/z/mela-3d/mela-3d-character-scene/data/'
_c={}
T={'uint32':np.uint32,'float32':np.float32,'uint8':np.uint8,'uint16':np.uint16,'int16':np.int16}
def pack(f):
    if f in _c:return _c[f]
    b=gzip.open(D+f+'.bin').read();n=struct.unpack('<I',b[:4])[0];h=json.loads(b[4:4+n]);o=4+n;a={}
    for k,t,p,l in h['arrays']:a[k]=np.frombuffer(b,T[t],l,o+p).copy()
    a.update(h['meta']);_c[f]=a;return a
