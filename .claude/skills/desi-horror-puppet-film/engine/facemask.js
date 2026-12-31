// Half-real face: a skin picture on a real face mesh that blinks, talks and frowns.
// Sits on the same cloth puppet, in the same place as the sculpted face.
import * as T from 'three';
import {catEye} from './femme.js';
import {formEye} from './forms.js';
const cl=T.MathUtils.clamp,lerp=T.MathUtils.lerp,CH=['jaw','lidU','lidL','lidZ','brI','brO','smX','smY','cheek'];
// Loop subdivision: rounds the low-poly mesh; every channel is smoothed the same way so picture and motion stay glued to it
function loop(A,K,t){const n=A.length/K,E=new Map(),key=(a,b)=>a<b?a*65536+b:b*65536+a;for(let i=0;i<t.length;i+=3)for(let k=0;k<3;k++){const a=t[i+k],b=t[i+(k+1)%3],c=t[i+(k+2)%3],q=key(a,b);let e=E.get(q);if(!e)E.set(q,e={a,b,o:[],i:0});e.o.push(c)}
  let m=n;for(const e of E.values())e.i=m++;const B=new Float32Array(m*K),nb=Array.from({length:n},()=>[]),bd=Array.from({length:n},()=>[]);for(const e of E.values()){nb[e.a].push(e.b);nb[e.b].push(e.a);if(e.o.length<2){bd[e.a].push(e.b);bd[e.b].push(e.a)}}
  for(let v=0;v<n;v++){const l=bd[v].length?bd[v]:nb[v],k=l.length,w=bd[v].length?.125:(k===3?3/16:3/(8*k)),s=bd[v].length?1-.125*k:1-k*w;for(let c=0;c<K;c++){let x=A[v*K+c]*s;for(const u of l)x+=A[u*K+c]*w;B[v*K+c]=x}}
  for(const e of E.values())for(let c=0;c<K;c++)B[e.i*K+c]=e.o.length<2?(A[e.a*K+c]+A[e.b*K+c])/2:(A[e.a*K+c]+A[e.b*K+c])*.375+(A[e.o[0]*K+c]+A[e.o[1]*K+c])*.125;
  const q=[];for(let i=0;i<t.length;i+=3){const[a,b,c]=[t[i],t[i+1],t[i+2]],x=E.get(key(a,b)).i,y=E.get(key(b,c)).i,z=E.get(key(c,a)).i;q.push(a,x,z,x,b,y,z,y,c,x,y,z)}return[B,q]}
function iris(kind,o2){const S=512,c=document.createElement('canvas');c.width=c.height=S;const g=c.getContext('2d'),m=S/2,blind=kind==='blind',w=kind==='witch';
  g.fillStyle=w?'#0b0605':blind?'#64645e':o2?'#bdb0a3':'#e6dcd0';g.fillRect(0,0,S,S);const v=g.createRadialGradient(m,m,S*.16,m,m,S*.34);v.addColorStop(0,'rgba(150,70,50,0)');v.addColorStop(1,w?'rgba(0,0,0,.9)':'rgba(140,60,45,.42)');g.fillStyle=v;g.fillRect(0,0,S,S);
  const R=S*(w?.050:o2||.135),q=g.createRadialGradient(m,m,R*.2,m,m,R),col=w?['#fff3c4','#e2a23c','#3a1406']:blind?['#7d9098','#50707f','#223641']:[kind,kind,'#0d0604'];q.addColorStop(0,col[0]);q.addColorStop(.75,col[1]);q.addColorStop(1,col[2]);g.fillStyle=q;g.beginPath();g.arc(m,m,R,0,7);g.fill();
  if(!w)for(let i=0;i<90;i++){const a=i/90*6.283+Math.sin(i*7)*.03;g.strokeStyle=i%3?`rgba(${blind?'235,246,250':'190,120,70'},${.10+.10*Math.sin(i*3.1)**2})`:'rgba(0,0,0,.22)';g.lineWidth=2;g.beginPath();g.moveTo(m+Math.cos(a)*R*.38,m+Math.sin(a)*R*.38);g.lineTo(m+Math.cos(a)*R*.93,m+Math.sin(a)*R*.93);g.stroke()}
  if(!w){g.fillStyle=blind?'rgba(122,142,150,.75)':'#050201';g.beginPath();g.arc(m,m,R*.40,0,7);g.fill()}if(!w){g.strokeStyle=blind?'rgba(70,100,118,.55)':'rgba(8,3,2,.8)';g.lineWidth=R*.10;g.beginPath();g.arc(m,m,R*.98,0,7);g.stroke()}
  const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t}
function teethTex(bad){const c=document.createElement('canvas');c.width=512;c.height=96;const g=c.getContext('2d');g.fillStyle='#3a1210';g.fillRect(0,0,512,96);const w=[34,38,44,50,54,54,50,44,38,34];let x=(512-w.reduce((a,b)=>a+b)-0)/2;w.forEach((k,i)=>{const h=bad?58+((i*37)%30):[60,66,76,72,84,84,72,76,66,60][i];const q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,bad?'#6d5a34':'#b9a98e');q.addColorStop(.35,bad?'#b7a468':'#e6dcc6');q.addColorStop(1,bad?'#8d7b48':'#d8ccb4');g.fillStyle=q;g.beginPath();bad&&i%3!==1?(g.moveTo(x+2,0),g.lineTo(x+k-2,0),g.lineTo(x+k*(.70),h*.75),g.lineTo(x+k*(.45+.1*(i%2)),h+6)):g.roundRect(x+1.5,-10,k-3,h+10,9);g.fill();if(bad){g.fillStyle='rgba(40,18,8,.55)';g.fillRect(x,0,k,12);g.fillRect(x-1,0,3,h)}x+=k});const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t}

export class FaceMask{
  constructor(rig,map,o={}){
    const K=5+CH.length,n=rig.p.length/3;let A=new Float32Array(n*K);for(let i=0;i<n;i++){A[i*K]=rig.p[i*3];A[i*K+1]=rig.p[i*3+1];A[i*K+2]=rig.p[i*3+2];A[i*K+3]=rig.uv[i*2];A[i*K+4]=rig.uv[i*2+1];CH.forEach((c,j)=>A[i*K+5+j]=rig.ch[c][i])}
    let t=rig.t;for(let k=0;k<2;k++)[A,t]=loop(A,K,t);this.A=A;this.K=K;this.n=A.length/K;this.rig=rig;this.o=o;const N=this.n,uv=new Float32Array(N*2);for(let i=0;i<N;i++){uv[i*2]=A[i*K+3];uv[i*2+1]=A[i*K+4]}
    const g=this.geo=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(N*3),3));g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setIndex(t);
    this.g=new T.Group();this.mat=o.bump?new T.MeshPhysicalMaterial({map,bumpMap:o.bump,bumpScale:o.witch?3.2:.75,roughness:o.witch?.62:.70,sheen:o.witch?0:.30,sheenRoughness:.5,sheenColor:new T.Color('#c8684a'),side:T.DoubleSide,color:o.tint||'#fff'}):new T.MeshStandardMaterial({map,roughness:o.witch?.55:.60,metalness:0,side:T.DoubleSide,color:o.tint||'#fff'});const m=this.mesh=new T.Mesh(g,this.mat);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;this.g.add(m);
    // eyeballs sit just behind the lids
    const eyeM=new T.MeshStandardMaterial({map:iris(o.witch?'witch':o.eye,o.doll?(o.irisR||.158):0),roughness:.10});if(o.witch||o.eye==='blind'){eyeM.emissive=new T.Color(o.witch?'#ffe2a0':'#cfe8f4');eyeM.emissiveMap=eyeM.map;eyeM.emissiveIntensity=o.witch?1.5:.05}if(o.glow){this.mat.emissive=new T.Color('#fff');this.mat.emissiveMap=o.glow;this.mat.emissiveIntensity=o.glowK??1.4}if(o.wet){this.mat.roughness=.40;this.mat.sheen=0;this.mat.clearcoat=.35;this.mat.clearcoatRoughness=.38}if(o.gloss){this.mat.roughness=.50;this.mat.sheen=.12;this.mat.clearcoat=.22;this.mat.clearcoatRoughness=.34}if(o.matte){this.mat.roughness=.84;this.mat.bumpScale=1.5;this.mat.sheen=.30;this.mat.sheenColor=new T.Color('#a88a78')}if(o.dark){this.mat.sheen=0;this.mat.roughness=.95;this.mat.specularIntensity=.12}
    const FX=o.eyeFx&&o.eyeFx!=='cat'?[].concat(o.eyeFx).map(k=>{const e=formEye(k),m=new T.MeshStandardMaterial({map:e.map,roughness:e.rough});if(e.em){m.emissive=new T.Color('#fff');m.emissiveMap=e.em;m.emissiveIntensity=e.k}return m}):null;
    if(o.eyeFx==='cat'){const k=catEye();eyeM.map=k.map;eyeM.emissive=new T.Color('#ffb060');eyeM.emissiveMap=k.em;eyeM.emissiveIntensity=1.35}this.eyeM=eyeM;
    const shine=new T.MeshBasicMaterial({color:'#fff',transparent:true,opacity:o.eye==='blind'?.45:.85});
    this.eyes=rig.eyes.map((e,ei)=>{const r=e.w*.47,q=new T.Group(),s=new T.SphereGeometry(r,32,24),u=s.attributes.uv,nr=s.attributes.normal;for(let i=0;i<u.count;i++)u.setXY(i,.5+nr.getX(i)*.5*.72,.5+nr.getY(i)*.5*.72);const b=new T.Mesh(s,FX?FX[ei%FX.length]:eyeM);q.add(b);q.position.set((e.c[0]),(e.c[1]),e.z-r*.60);
      const h=new T.Mesh(new T.SphereGeometry(r*.075,8,8),shine);h.position.set(r*.20,r*.24,r*.965);q.add(h);this.g.add(q);return{q,b,h,r}});
    // mouth: dark inside, two rows of teeth on an arc, tongue
    const[mx,my,mz,mw]=rig.mouth,tm=new T.MeshStandardMaterial({map:teethTex(o.witch),roughness:.35,side:T.DoubleSide,transparent:false});this.m=[mx,my,mz,mw];const arc=(h,flip)=>{const q=new T.CylinderGeometry(mw*.86,mw*.80,h,28,1,true,-1.05,2.1);if(flip){const u=q.attributes.uv;for(let i=0;i<u.count;i++)u.setY(i,1-u.getY(i))}const e=new T.Mesh(q,tm);e.scale.z=.62;return e};
    const dark=new T.Mesh(new T.SphereGeometry(1,20,14),new T.MeshBasicMaterial({color:o.witch?'#070303':'#120404',side:T.BackSide}));dark.scale.set(mw*1.05,mw*.95,mw*.72);dark.position.set(mx,my-.008,mz-mw*.80);this.g.add(dark);
    this.tU=arc(o.witch?.0135:.0100,false);this.tL=arc(.0085,true);this.g.add(this.tU,this.tL);const tg=this.tongue=new T.Mesh(new T.SphereGeometry(1,16,12),new T.MeshStandardMaterial({color:o.witch?'#2a1012':'#7c2f2b',roughness:.4}));tg.scale.set(mw*.55,.005,mw*.45);this.g.add(tg);
    if(o.fangs){const f=new T.MeshStandardMaterial({color:'#d6c79c',roughness:.3});this.fangs=[-1,1].map(s=>{const c=new T.Mesh(new T.ConeGeometry(.0030,.0165,8),f);c.rotation.x=Math.PI;c.position.set(mx+s*mw*.50,my-.004,mz-.0075);this.g.add(c);return c})}
    if(o.doll&&!o.witch){ // lashes, only on the painted doll face
      const lc=document.createElement('canvas');lc.width=512;lc.height=64;const lg=lc.getContext('2d');lg.strokeStyle='#070302';for(let i=0;i<46;i++){const x=6+i*11+Math.sin(i*5)*3,h=30+20*Math.abs(Math.sin(i*2.3));lg.lineWidth=5;lg.beginPath();lg.moveTo(x,64);lg.quadraticCurveTo(x+2,64-h*.6,x+(i-23)*.35,64-h);lg.stroke()}lg.fillStyle='#070302';lg.fillRect(0,52,512,12);const lt=new T.CanvasTexture(lc);
      const lm=new T.MeshStandardMaterial({map:lt,alphaTest:.35,transparent:false,side:T.DoubleSide,roughness:.9});this.lash=[0,1].map(()=>{const q=new T.BufferGeometry(),M=25,uv=[],ix=[];for(let r=0;r<3;r++)for(let i=0;i<M;i++)uv.push(i/(M-1),r/2);for(let r=0;r<2;r++)for(let i=0;i<M-1;i++){const a=r*M+i,b=a+M;ix.push(a,b,a+1,a+1,b,b+1)}q.setAttribute('position',new T.BufferAttribute(new Float32Array(M*9),3));q.setAttribute('uv',new T.Float32BufferAttribute(uv,2));q.setIndex(ix);const m=new T.Mesh(q,lm);m.frustumCulled=false;this.g.add(m);return q})}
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
    if(this.lash)[[33,246,161,160,159,158,157,173,133],[263,466,388,387,386,385,384,398,362]].forEach((L,e)=>{const cv=new T.CatmullRomCurve3(L.map(i=>new T.Vector3(p[i*3],p[i*3+1],p[i*3+2]))),q=this.lash[e].attributes.position,s=e?1:-1,v=1-1.75*shut;for(let i=0;i<25;i++){const t=i/24,c=cv.getPoint(t),l=(o.man?.0026:o.femme?.0080:.0052)*(1-.62*t)*Math.min(1,.45+t*8)*Math.min(1,(1-t)*5+.1);for(let r=0;r<3;r++)q.setXYZ(r*25+i,c.x+s*l*r*.5*(.75-t),c.y+l*(r===2?1:.38)*v*(r?1:0)-(r?0:.0004),c.z+.0006+l*r*.36)}q.needsUpdate=true;this.lash[e].computeVertexNormals()});
    this.follow?.();this.geo.attributes.position.needsUpdate=true;this.geo.computeVertexNormals();
    for(const y of this.eyes){y.b.rotation.set(-gaze[1]*.42,gaze[0]*.50,0);y.h.visible=!o.witch&&open>.25}
    const[,,,mw]=this.m,zz=mz-mw*.62-.0085;this.tU.position.set(mx,my+.0010+sm*.001,zz);const dy=-.0085,dz=0;const jy=my-.0068,Y=hy+(jy-hy)*ca-(mz-hz)*sa*.80;this.tL.position.set(mx,Math.min(jy-.001,Y+.0045),zz-.003-gap*.004);this.tongue.position.set(mx,this.tL.position.y-.001,zz+mw*.18);if(o.witch){this.tU.scale.set(.96,1,.60);this.tL.scale.set(.90,1,.56)}else if(o.doll){this.tU.visible=this.tL.visible=this.tongue.visible=gap>.05;this.tU.scale.set(.80,1,.50);this.tL.scale.set(.74,1,.46);this.tU.position.z-=.003;this.tL.position.z-=.004}if(this.fangs)this.fangs.forEach(f=>f.visible=gap>.05)}
}
