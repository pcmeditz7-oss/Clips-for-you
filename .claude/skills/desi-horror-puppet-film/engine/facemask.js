// Half-real face: a skin picture on a real face mesh (made by scripts/face_rig.py) that blinks, talks and frowns.
// Sits on the same cloth puppet, in the same place as the sculpted face.
import * as T from 'three';
const cl=T.MathUtils.clamp,lerp=T.MathUtils.lerp,CH=['jaw','lidU','lidL','lidZ','brI','brO','smX','smY','cheek'];
// Loop subdivision: rounds the low-poly mesh; every channel is smoothed the same way so picture and motion stay glued to it
function loop(A,K,t){const n=A.length/K,E=new Map(),key=(a,b)=>a<b?a*65536+b:b*65536+a;for(let i=0;i<t.length;i+=3)for(let k=0;k<3;k++){const a=t[i+k],b=t[i+(k+1)%3],c=t[i+(k+2)%3],q=key(a,b);let e=E.get(q);if(!e)E.set(q,e={a,b,o:[],i:0});e.o.push(c)}
  let m=n;for(const e of E.values())e.i=m++;const B=new Float32Array(m*K),nb=Array.from({length:n},()=>[]),bd=Array.from({length:n},()=>[]);for(const e of E.values()){nb[e.a].push(e.b);nb[e.b].push(e.a);if(e.o.length<2){bd[e.a].push(e.b);bd[e.b].push(e.a)}}
  for(let v=0;v<n;v++){const l=bd[v].length?bd[v]:nb[v],k=l.length,w=bd[v].length?.125:(k===3?3/16:3/(8*k)),s=bd[v].length?1-.125*k:1-k*w;for(let c=0;c<K;c++){let x=A[v*K+c]*s;for(const u of l)x+=A[u*K+c]*w;B[v*K+c]=x}}
  for(const e of E.values())for(let c=0;c<K;c++)B[e.i*K+c]=e.o.length<2?(A[e.a*K+c]+A[e.b*K+c])/2:(A[e.a*K+c]+A[e.b*K+c])*.375+(A[e.o[0]*K+c]+A[e.o[1]*K+c])*.125;
  const q=[];for(let i=0;i<t.length;i+=3){const[a,b,c]=[t[i],t[i+1],t[i+2]],x=E.get(key(a,b)).i,y=E.get(key(b,c)).i,z=E.get(key(c,a)).i;q.push(a,x,z,x,b,y,z,y,c,x,y,z)}return[B,q]}
function iris(kind){const S=512,c=document.createElement('canvas');c.width=c.height=S;const g=c.getContext('2d'),m=S/2,blind=kind==='blind',w=kind==='witch';
  g.fillStyle=w?'#d8cfb4':blind?'#d3d6d2':'#e6dcd0';g.fillRect(0,0,S,S);const v=g.createRadialGradient(m,m,S*.16,m,m,S*.34);v.addColorStop(0,'rgba(150,70,50,0)');v.addColorStop(1,w?'rgba(70,20,10,.75)':'rgba(140,60,45,.42)');g.fillStyle=v;g.fillRect(0,0,S,S);
  const R=S*(w?.085:.135),q=g.createRadialGradient(m,m,R*.2,m,m,R),col=w?['#1a120a','#0a0705','#050302']:blind?['#e3eef2','#9fc3d6','#6f97ad']:[kind,kind,'#0d0604'];q.addColorStop(0,col[0]);q.addColorStop(.75,col[1]);q.addColorStop(1,col[2]);g.fillStyle=q;g.beginPath();g.arc(m,m,R,0,7);g.fill();
  if(!w)for(let i=0;i<90;i++){const a=i/90*6.283+Math.sin(i*7)*.03;g.strokeStyle=i%3?`rgba(${blind?'235,246,250':'190,120,70'},${.10+.10*Math.sin(i*3.1)**2})`:'rgba(0,0,0,.22)';g.lineWidth=2;g.beginPath();g.moveTo(m+Math.cos(a)*R*.38,m+Math.sin(a)*R*.38);g.lineTo(m+Math.cos(a)*R*.93,m+Math.sin(a)*R*.93);g.stroke()}
  g.fillStyle=blind?'rgba(226,240,246,.85)':'#050201';g.beginPath();g.arc(m,m,R*(w?.5:.40),0,7);g.fill();if(!w){g.strokeStyle=blind?'rgba(70,100,118,.55)':'rgba(8,3,2,.8)';g.lineWidth=R*.10;g.beginPath();g.arc(m,m,R*.98,0,7);g.stroke()}
  const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t}
function teethTex(bad){const c=document.createElement('canvas');c.width=512;c.height=96;const g=c.getContext('2d');g.fillStyle='#3a1210';g.fillRect(0,0,512,96);const w=[34,38,44,50,54,54,50,44,38,34];let x=(512-w.reduce((a,b)=>a+b)-0)/2;w.forEach((k,i)=>{const h=bad?58+((i*37)%30):[60,66,76,72,84,84,72,76,66,60][i];const q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,bad?'#6d5a34':'#b9a98e');q.addColorStop(.35,bad?'#b7a468':'#e6dcc6');q.addColorStop(1,bad?'#8d7b48':'#d8ccb4');g.fillStyle=q;g.beginPath();bad&&i%2?(g.moveTo(x+1,0),g.lineTo(x+k-1,0),g.lineTo(x+k*.55,h)):g.roundRect(x+1.5,-10,k-3,h+10,9);g.fill();x+=k});const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t}

export class FaceMask{
  constructor(rig,map,o={}){
    const K=5+CH.length,n=rig.p.length/3;let A=new Float32Array(n*K);for(let i=0;i<n;i++){A[i*K]=rig.p[i*3];A[i*K+1]=rig.p[i*3+1];A[i*K+2]=rig.p[i*3+2];A[i*K+3]=rig.uv[i*2];A[i*K+4]=rig.uv[i*2+1];CH.forEach((c,j)=>A[i*K+5+j]=rig.ch[c][i])}
    let t=rig.t;for(let k=0;k<2;k++)[A,t]=loop(A,K,t);this.A=A;this.K=K;this.n=A.length/K;this.rig=rig;this.o=o;const N=this.n,uv=new Float32Array(N*2);for(let i=0;i<N;i++){uv[i*2]=A[i*K+3];uv[i*2+1]=A[i*K+4]}
    const g=this.geo=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(N*3),3));g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setIndex(t);
    this.g=new T.Group();this.mat=new T.MeshStandardMaterial({map,roughness:o.witch?.55:.60,metalness:0,side:T.DoubleSide,color:o.tint||'#fff'});const m=this.mesh=new T.Mesh(g,this.mat);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;this.g.add(m);
    // eyeballs sit just behind the lids
    const eyeM=new T.MeshStandardMaterial({map:iris(o.witch?'witch':o.eye),roughness:.10});if(o.witch||o.eye==='blind'){eyeM.emissive=new T.Color(o.witch?'#fff0c8':'#cfe8f4');eyeM.emissiveMap=eyeM.map;eyeM.emissiveIntensity=o.witch?.55:.22}this.eyeM=eyeM;
    const shine=new T.MeshBasicMaterial({color:'#fff',transparent:true,opacity:o.eye==='blind'?.35:.85});
    this.eyes=rig.eyes.map(e=>{const r=e.w*.47,q=new T.Group(),s=new T.SphereGeometry(r,32,24),u=s.attributes.uv,nr=s.attributes.normal;for(let i=0;i<u.count;i++)u.setXY(i,.5+nr.getX(i)*.5*.72,.5+nr.getY(i)*.5*.72);const b=new T.Mesh(s,eyeM);q.add(b);q.position.set((e.c[0]),(e.c[1]),e.z-r*.60);
      const h=new T.Mesh(new T.SphereGeometry(r*.075,8,8),shine);h.position.set(r*.20,r*.24,r*.965);q.add(h);this.g.add(q);return{q,b,h,r}});
    // mouth: dark inside, two rows of teeth on an arc, tongue
    const[mx,my,mz,mw]=rig.mouth,tm=new T.MeshStandardMaterial({map:teethTex(o.witch),roughness:.35,side:T.DoubleSide,transparent:false});this.m=[mx,my,mz,mw];const arc=(h,flip)=>{const q=new T.CylinderGeometry(mw*.86,mw*.80,h,28,1,true,-1.05,2.1);if(flip){const u=q.attributes.uv;for(let i=0;i<u.count;i++)u.setY(i,1-u.getY(i))}const e=new T.Mesh(q,tm);e.scale.z=.62;return e};
    const dark=new T.Mesh(new T.SphereGeometry(1,20,14),new T.MeshBasicMaterial({color:o.witch?'#070303':'#120404',side:T.BackSide}));dark.scale.set(mw*1.05,mw*.95,mw*.72);dark.position.set(mx,my-.008,mz-mw*.80);this.g.add(dark);
    this.tU=arc(o.witch?.0135:.0100,false);this.tL=arc(.0085,true);this.g.add(this.tU,this.tL);const tg=this.tongue=new T.Mesh(new T.SphereGeometry(1,16,12),new T.MeshStandardMaterial({color:o.witch?'#2a1012':'#7c2f2b',roughness:.4}));tg.scale.set(mw*.55,.005,mw*.45);this.g.add(tg);
    if(o.fangs){const f=new T.MeshStandardMaterial({color:'#d6c79c',roughness:.3});this.fangs=[-1,1].map(s=>{const c=new T.Mesh(new T.ConeGeometry(.0030,.0165,8),f);c.rotation.x=Math.PI;c.position.set(mx+s*mw*.50,my-.004,mz-.0075);this.g.add(c);return c})}
    this.pose([0,0,.62,0,0],.62,0,[0,0]);
  }
  at(x,y){/* skin depth at a point, for tears and rings */const{A,K}=this;let b=1e9,z=0;for(let i=0;i<this.n;i++){const d=(A[i*K]-x)**2+(A[i*K+1]-y)**2;if(d<b){b=d;z=A[i*K+2]}}return z}
  // e:[brow raise, inner tilt, eye open, smile, gap]
  pose(e,open,gap,gaze){
    const{A,K,n}=this,p=this.geo.attributes.position.array,o=this.o,shut=cl((.58-open)/.58,0,1),wide=cl((open-.62)/.5,0,1),up=shut-wide*.34,br=e[0]*.0085,ti=e[1],sm=e[3],[mx,my,mz]=this.m,ang=gap*(o.witch?.30:.22),ca=Math.cos(ang),sa=Math.sin(ang),hy=my+.052,hz=-.012;
    for(let i=0;i<n;i++){const k=i*K;let x=A[k],y=A[k+1],z=A[k+2];const jw=A[k+5];
      y+=A[k+6]*up+A[k+7]*(shut+(ti<0?-ti*1.2:0));z+=A[k+8]*shut;
      y+=A[k+9]*(br+ti*(ti>0?.0065:.0080))+A[k+10]*(br*.8-ti*.0038);x+=ti<0?A[k+9]*(x>0?1:-1)*ti*.0032:0;
      x+=A[k+11]*(sm>0?sm*.0060:sm*.0015)-A[k+11]*gap*.0030;y+=A[k+12]*(sm>0?sm*.0062:sm*.0068);z+=A[k+12]*(sm>0?-sm*.0024:0)+A[k+13]*(sm>0?sm*.0046:0);y+=A[k+13]*(sm>0?sm*.0035:0);
      if(jw){const dy=y-hy,dz=z-hz,Y=hy+dy*ca-dz*sa,Z=hz+dz*ca+dy*sa;y+=(Y-y)*jw;z+=(Z-z)*jw}
      p[i*3]=x;p[i*3+1]=y;p[i*3+2]=z}
    this.geo.attributes.position.needsUpdate=true;this.geo.computeVertexNormals();
    for(const y of this.eyes){y.b.rotation.set(-gaze[1]*.42,gaze[0]*.50,0);y.h.visible=!o.witch&&open>.25}
    const[,,,mw]=this.m,zz=mz-mw*.62-.0085;this.tU.position.set(mx,my+.0010+sm*.001,zz);const dy=-.0085,dz=0;const jy=my-.0068,Y=hy+(jy-hy)*ca-(mz-hz)*sa*.80;this.tL.position.set(mx,Math.min(jy-.001,Y+.0045),zz-.003-gap*.004);this.tongue.position.set(mx,this.tL.position.y-.001,zz+mw*.18);if(this.fangs)this.fangs.forEach(f=>f.visible=gap>.05)}
}
