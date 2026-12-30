// Cloth-and-clay village puppets: sculpted face mask, padded cap, trimmed dupatta, pleated gharara,
// jointed sleeves with gold cuffs. Units are metres, puppets face +z, feet on y=0.
import * as T from 'three';
import {cloth,veil,skin,shade,rng} from './textures.js';
import {FaceMask} from './facemask.js';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z), cl=T.MathUtils.clamp, lerp=T.MathUtils.lerp, ss=T.MathUtils.smoothstep;
const G=(x,y,cx,cy,rx,ry)=>Math.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2));
const mat=(o)=>new T.MeshStandardMaterial({roughness:.86,metalness:0,...o});
const mesh=(g,m,p,s)=>{const o=new T.Mesh(g,m);if(p)o.position.set(...p);if(s)o.scale.set(...(Array.isArray(s)?s:[s,s,s]));o.castShadow=o.receiveShadow=true;return o};

export const PRESETS={ // every look here is a starting point: override any key from film.json
  girl:{kind:'woman',color:'#7d190c',trim:'#b8701f',skin:'#d79a72',eye:'#2a150c',feet:'forward',border:'#d9862a'},
  mother:{kind:'woman',color:'#0c3d33',trim:'#7f9674',skin:'#c98f69',eye:'blind',feet:'reversed',age:.9,nosering:true,anklet:true,border:'#8fb79a'},
  lady:{kind:'woman',color:'#3f164c',trim:'#a06486',skin:'#b97f58',eye:'#1d0f0a',age:.6,feet:'forward',border:'#c07aa0'},
  sister:{kind:'hood',color:'#7d5410',trim:'#74300f',skin:'#dca684',eye:'#24130b',feet:'forward',border:'#8a3b14'},
  witch:{kind:'witch',color:'#0d1420',trim:'#c79a2c',skin:'#5d7a96',eye:'witch',feet:'reversed',border:'#1c2434'},
  man:{kind:'man',color:'#18345f',trim:'#c79a2c',skin:'#bd8258',eye:'#1d0f0a',feet:'forward',age:.4},
  elder:{kind:'man',color:'#3a4630',trim:'#c79a2c',skin:'#cf9a74',eye:'#1d0f0a',feet:'forward',age:.8,moustache:true,cap:'karakul'},
};
export const EMOTIONS={ // brow raise, inner-brow tilt, eye openness, smile, resting mouth gap
  neutral:[0,0,.62,0,0],calm:[.1,.1,.55,.45,0],fear:[.7,.8,1,-.35,.16],shock:[1,.55,1.15,-.1,.42],sad:[.25,.95,.64,-.6,.02],
  cry:[.35,1,.60,-.7,.12],angry:[-.65,-.8,.72,-.5,.05],smile:[.3,.05,.58,.8,.03],grin:[.15,-.75,1.05,1,.34],suspicious:[-.35,-.45,.58,-.25,0],closed:[.1,.6,0,-.2,0]};
const E2=(e)=>Array.isArray(e)?e:(EMOTIONS[e]||EMOTIONS.neutral);

// ---- face surface: one function shared by the head mesh, lips, brows and tears so they always sit flush
const W=.108,H=.146,D=.104,EX=.375,EY=.045,MY=-.53;
function face(fx,fy,front=true,fierce=0){
  const r2=Math.min(.9999,fx*fx+fy*fy);let z=Math.sqrt(1-Math.pow(r2,1.35));
  const taper=fy<0?1-(.40+.06*fierce)*Math.pow(-fy,1.7):1-.06*fy*fy;const x=fx*W*taper;let pz=z*D;
  if(front){
    const s=Math.abs(fx),bridge=ss(-fy,-.16,.27)*(fy<-.27?Math.exp(-(((fy+.27)/.045)**2)):1);
    pz+=.034*Math.exp(-((fx/(.085+.03*ss(-fy,-.05,.25)))**2))*bridge+.013*G(s,fy,.115,-.275,.060,.050); // bridge, tip, wings
    pz+=-.017*G(s,fy,EX,EY+.01,.19,.105)+.009*G(s,fy,.36,.215,.27,.06)+(.010+.006*fierce)*G(s,fy,.56,-.17,.17,.13)-(.005+.013*fierce)*G(s,fy,.56,-.50,.15,.17) // sockets, brow ridge, cheekbones, hollows
      +.011*G(fx,fy,0,MY,.24,.12)+.013*G(fx,fy,0,-.86,.22,.12)-.005*G(fx,fy,0,-.70,.18,.05)-.004*G(fx,fy,0,-.38,.035,.05); // mouth mound, chin, chin crease, philtrum
  }
  return [x,fy*H,pz];
}
function headGeo(fierce){
  const g=new T.SphereGeometry(1,84,84),p=g.attributes.position,uv=g.attributes.uv,jaw=new Float32Array(p.count*3);
  for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i);const q=z>=0?face(x,y,true,fierce):[face(x,y,false)[0],y*H,z*D*1.05];
    p.setXYZ(i,...q);uv.setXY(i,.5+x*.5*(z<0?1.0:1),.5+y*.5);const k=ss(-y,.52,.72)*(z>-.2?1:.0);jaw[i*3+1]=-.036*k;jaw[i*3+2]=-.006*k-(z>0?.015*G(x,y,0,-.64,.40,.19):0)}
  g.morphAttributes.position=[new T.BufferAttribute(jaw,3)];g.morphTargetsRelative=true;g.computeVertexNormals();return g}
function strip(n){const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(n*3*3),3));const ix=[];for(let r=0;r<2;r++)for(let i=0;i<n-1;i++){const a=r*n+i,b=a+n;ix.push(a,b,a+1,a+1,b,b+1)}g.setIndex(ix);return g}
function surf(nu,nv){const g=new T.BufferGeometry(),uv=[],ix=[];for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++)uv.push(i/nu,1-j/nv);for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+nu+1;ix.push(a,b,a+1,a+1,b,b+1)}
  g.setAttribute('position',new T.BufferAttribute(new Float32Array((nu+1)*(nv+1)*3),3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(ix);return g}
function eyeTex(kind){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');const d=(r,f)=>{g.fillStyle=f;g.beginPath();g.arc(128,128,r,0,7);g.fill()};
  if(kind==='witch'){g.fillStyle='#050406';g.fillRect(0,0,256,256);d(30,'#8f8456');d(24,'#050406');d(12,'#fffbe6')}
  else if(kind==='blind'){g.fillStyle='#cfd6d6';g.fillRect(0,0,256,256);const q=g.createRadialGradient(128,128,4,128,128,58);q.addColorStop(0,'#dff0fa');q.addColorStop(.45,'#7fb2d2');q.addColorStop(.9,'#4f86a8');q.addColorStop(1,'#9fb9c6');d(60,q);d(20,'rgba(226,242,250,.95)')}
  else if(kind==='white'){g.fillStyle='#f3f1ea';g.fillRect(0,0,256,256)}
  else{g.fillStyle='#efe6da';g.fillRect(0,0,256,256);g.strokeStyle='rgba(170,60,40,.35)';for(let i=0;i<16;i++){const a=i*.39+.2;g.beginPath();g.moveTo(128+Math.cos(a)*122,128+Math.sin(a)*122);g.lineTo(128+Math.cos(a+.1)*78,128+Math.sin(a+.1)*78);g.stroke()}const q=g.createRadialGradient(128,128,10,128,128,56);q.addColorStop(0,shade(kind,.12));q.addColorStop(.7,kind);q.addColorStop(1,'#070302');d(62,q);d(29,'#040202');g.fillStyle='#fff';g.beginPath();g.arc(106,104,11,0,7);g.fill()}
  const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t}

const hc={};function hairTex(a,b,N=230){if(hc[a+b])return hc[a+b];const c=document.createElement('canvas');c.width=1024;c.height=512;const g=c.getContext('2d'),r=rng(77);for(let i=0;i<N;i++){const x=r()*1024,l=512*((N>300?.8:.55)+(N>300?.2:.45)*r()),w=1.2+r()*2.6;g.strokeStyle=r()>.35?shade(a,(r()-.6)*.5):b;for(let k=0;k<10;k++){g.lineWidth=w*(1-k/11);g.beginPath();g.moveTo(x+Math.sin(k*.5+i)*5,l*k/10);g.lineTo(x+Math.sin((k+1)*.5+i)*5,l*(k+1)/10+1);g.stroke()}}const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=T.RepeatWrapping;return hc[a+b]=t}
class Hand{ // fingers +y, palm +z
  constructor(side,m){this.g=new T.Group();this.f=[];const cap=(r,l)=>new T.CapsuleGeometry(r,l,5,10);
    this.g.add(mesh(new T.SphereGeometry(1,18,14),m,[0,.045,0],[.041,.054,.017]));this.g.add(mesh(new T.SphereGeometry(1,14,10),m,[side*.022,.03,.006],[.021,.034,.016]));this.g.add(mesh(cap(.022,.05),m,[0,-.02,0],[1,1,.8]));
    [[-.029,.046,.0085],[-.010,.054,.0092],[.0105,.050,.009],[.029,.039,.0078]].forEach(([x,l,r])=>{const a=new T.Group(),b=new T.Group();a.position.set(-side*x,.088,0);a.add(mesh(cap(r,l*.72),m,[0,l*.42,0]));b.position.set(0,l*.9,0);b.add(mesh(cap(r*.88,l*.62),m,[0,l*.36,0]));a.add(b);a.rotation.z=x*side*3;this.g.add(a);this.f.push([a,b])});
    const t=new T.Group();t.position.set(side*.036,.022,.006);t.rotation.z=-side*.75;t.add(mesh(cap(.0105,.036),m,[0,.026,0]));const t2=new T.Group();t2.position.y=.052;t2.add(mesh(cap(.0092,.022),m,[0,.012,0]));t.add(t2);this.g.add(t);this.th=t}
  curl(c){this.f.forEach(([a,b],i)=>{const k=Array.isArray(c)?c[i]:c;a.rotation.x=k*1.35;b.rotation.x=k*1.5})}
}
function footGeo(m){const g=new T.Group();const s=new T.SphereGeometry(1,22,16);
  const body=new T.SphereGeometry(1,28,20),p=body.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);const w=.034+.012*ss(z,-.3,.7);const h=z>0?lerp(.045,.016,z):.045;p.setXYZ(i,x*w+.004*z,Math.max(-.0,y*h+.026)-(y<0?.004:0),z*.098+.03)}body.computeVertexNormals();
  g.add(mesh(body,m));g.add(mesh(s,m,[0,.030,-.050],[.031,.033,.036]));g.add(mesh(s,m,[0,.052,-.012],[.027,.034,.050]));[[-.030,.0085,.020],[-.016,.0095,.027],[0,.0105,.031],[.016,.0115,.032],[.034,.0165,.028]].forEach(([x,r,z])=>g.add(mesh(s,m,[x,r,.105+z],[r,r*.95,r*1.5])));
  const pr=[[.031,.03],[.026,.075],[.0255,.10],[.031,.16],[.041,.26],[.046,.33],[.043,.42],[.047,.52],[.052,.66]].map(([r,y])=>new T.Vector2(r,y));const leg=mesh(new T.LatheGeometry(new T.SplineCurve(pr).getPoints(30),20),m,[0,0,-.030]);g.add(leg);for(const s of[-1,1])g.add(mesh(new T.SphereGeometry(1,12,10),m,[s*.023,.078,-.028],[.012,.014,.014]));return g}

export class Puppet{
  constructor(spec){
    const P=typeof spec==='string'?PRESETS[spec]:{...PRESETS[spec.preset||'girl'],...spec};this.s=P;const wom=P.kind==='woman',witch=P.kind==='witch',hood=P.kind==='hood',man=P.kind==='man';
    this.seed=(P.seed??[...(P.name||P.color)].reduce((a,c)=>a*31+c.charCodeAt(0)|0,7))>>>0;const R=rng(this.seed);
    this.root=new T.Group();this.body=new T.Group();this.root.add(this.body);this.head=new T.Group();this.body.add(this.head);
    const mS=mat({map:P.faceMap||skin(P.skin,{age:P.age||0,dead:witch?1:0,hair:man?0:1,stubble:man?1:0}),roughness:.62});
    const md=P.maskData;const mH=mat({color:witch?'#587590':md?md.rig.skin:P.skin,roughness:.68});if(!witch)mH.color.lerp(new T.Color('#e0b8a0'),.10);if(witch){mS.emissive=new T.Color('#1d3a5c');mS.emissiveMap=mS.map;mS.emissiveIntensity=1.1;mH.emissive=new T.Color('#0a1826')}this.mS=mS;this.mH=mH;
    // dress
    this.mD=mat({map:cloth(P.color,P.border||P.trim,{border:.10,band:P.band||null}),side:T.DoubleSide});this.dress=mesh(surf(132,26),this.mD);this.body.add(this.dress);
    const mC=mat({map:cloth(P.color,P.trim)});this.mC=mC;const mG=mat({color:P.trim,roughness:.42,metalness:.25});
    [[1.375,.088,.034],[1.335,.112,.038],[1.29,.136,.040],[1.245,.150,.036],[1.205,.150,.030]].slice(0,man?3:5).forEach(([y,r,t],i)=>{const tg=new T.TorusGeometry(r,t,14,72),tp=tg.attributes.position,k0=R()*6;for(let j=0;j<tp.count;j++){const x=tp.getX(j),y2=tp.getY(j),z=tp.getZ(j),an=Math.atan2(y2,x),q=1+.10*Math.sin(an*7+k0+z*40)+.06*Math.sin(an*17+k0*2+z*70);const cx=Math.cos(an)*r,cy=Math.sin(an)*r;tp.setXYZ(j,cx+(x-cx)*q,cy+(y2-cy)*q,z*q)}tg.computeVertexNormals();const o=mesh(tg,mC,[0,y,.012],[1,1,.82]);o.rotation.set(Math.PI/2+(R()-.5)*.16+.10,(R()-.5)*.14,0);o.scale.set(1.05,.86,.9);this.body.add(o)});
    if(man)for(let i=0;i<5;i++)this.body.add(mesh(new T.SphereGeometry(.009,10,8),mat({color:'#e8e2d0',roughness:.4}),[0,1.17-i*.075,.142+i*.003]));
    // head
    const hd=this.head;hd.position.set(0,1.375,0);const off=this.fo=new T.Group();off.position.set(0,.135,.022);hd.add(off);
    this.skull=mesh(headGeo(witch?1:0),mS);off.add(this.skull);this.neck=mesh(new T.CapsuleGeometry(.043,.09,6,14),witch?mat({color:'#0d1118'}):mH,[0,-.13,-.02]);off.add(this.neck);this.body.add(mesh(new T.SphereGeometry(1,20,14),mC,[0,1.33,-.005],[.095,.055,.085]));
    const black=mat({color:witch?'#0c1016':'#090706',roughness:.95});
    // eyes
    this.eyes=[];const mE=new T.MeshStandardMaterial({map:eyeTex(P.eye),roughness:.16});if(witch||P.eye==='blind'){mE.emissive=new T.Color('#fff');mE.emissiveMap=mE.map;mE.emissiveIntensity=witch?.55:.16}this.mE=mE;
    const lidM=witch?mat({color:'#16181c'}):mat({color:shade(P.skin,-.22),roughness:.65});
    for(const s of[-1,1]){const g=new T.Group(),e=face(s*EX,EY,true,witch?1:0);const r=witch?.0235:.0232;g.position.set(e[0],e[1],e[2]-.0070);g.scale.set(1.16,.92,1);off.add(g);
      const bg=new T.SphereGeometry(r,28,20);bg.rotateY(-Math.PI/2);const uv=bg.attributes.uv;for(let i=0;i<uv.count;i++){const n=V().fromBufferAttribute(bg.attributes.normal,i);uv.setXY(i,.5+n.x*.5*(n.z>0?1:0)+(n.z>0?0:.5),.5+n.y*.5)}
      const ball=mesh(bg,mE);ball.castShadow=false;g.add(ball);const half=new T.SphereGeometry(r*1.10,24,12,0,Math.PI*2,0,Math.PI/2);const up=mesh(half,lidM),lo=mesh(half,lidM);lo.scale.y=-1;lidM.side=T.DoubleSide;
      const lash=mesh(new T.TorusGeometry(r*1.10,man?.0014:.0026,6,28,Math.PI),black);lash.rotation.x=Math.PI/2;up.add(lash);g.add(up,lo);this.eyes.push({g,ball,up,lo})}
    // brows
    const browM=mat({color:witch?'#0c1016':P.age>.7?'#2a211c':'#130c09',roughness:1,side:T.DoubleSide});
    this.brows=[-1,1].map(s=>{const n=14,g=new T.Group(),geo=strip(n),a=geo.attributes.position,m=face(s*.38,.235);for(let i=0;i<n;i++){const u=i/(n-1),x=lerp(.15,.66,u),y=.215+.055*Math.sin(Math.min(1,u*1.25)*Math.PI*.62)-.05*u*u*u,th=(witch?.022:man?.040:P.age>.5?.024:.031)*Math.pow(Math.sin(Math.PI*(.13+.87*u)),.6);[th,0,-th].forEach((d,r)=>{const q=face(s*x,y+d);a.setXYZ(r*n+i,q[0]-m[0],q[1]-m[1],q[2]-m[2]+(r===1?.0032:.0010))})}geo.computeVertexNormals();const o=mesh(geo,browM);o.castShadow=false;g.add(o);g.position.set(...m);off.add(g);g.userData={s,y:m[1]};g.visible=P.brows??!P.faceMap;return g});
    // mouth (rebuilt each frame from the same face function)
    this.N=19;const lip=new T.Color(witch?'#2c2a2e':shade(P.skin,-.30)).lerp(new T.Color('#9a2f2a'),witch?0:man?.12:.34);const mL=mat({color:lip,roughness:.45,side:T.DoubleSide});
    this.cav=mesh(strip(this.N),new T.MeshBasicMaterial({color:'#0b0304',side:T.DoubleSide}));this.uL=mesh(strip(this.N),mL);this.lL=mesh(strip(this.N),mL);const mT=mat({color:witch?'#cbbf98':'#eee6d4',roughness:.35,side:T.DoubleSide});this.te=mesh(strip(this.N),mT);
    [this.cav,this.uL,this.lL,this.te].forEach(o=>{o.castShadow=false;o.frustumCulled=false;off.add(o)});this.fangs=[];
    if(witch||P.fangs)for(const s of[-1,1]){const f=mesh(new T.ConeGeometry(.0048,.020,8),mT);f.rotation.x=Math.PI;f.userData.s=s;off.add(f);this.fangs.push(f)}
    if(P.nosering){const q=face(.15,-.30);const o=mesh(new T.TorusGeometry(.009,.0014,6,20),mG,[q[0]+.004,q[1]-.004,q[2]+.003]);o.rotation.y=1.1;off.add(o)}
    if(P.moustache&&!md){const n=22,geo=strip(n),a=geo.attributes.position;for(let i=0;i<n;i++){const x=(i/(n-1)*2-1)*.40,k=Math.abs(x)/.40,y=-.405-.115*k*k,th=.052*Math.pow(1-k*k*.96,.7);[th,0,-th].forEach((d,r)=>{const q=face(x,y+d);a.setXYZ(r*n+i,q[0],q[1],q[2]+(r===1?.0075:.0012))})}geo.computeVertexNormals();off.add(mesh(geo,browM))}
    this.tears=[-1,1].map(s=>{const pts=[];for(let i=0;i<7;i++){const q=face(s*(EX-.03+.07*Math.sin(i*.55)),-.09-.092*i);pts.push(V(q[0],q[1],q[2]+.0015))}const o=mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),18,.0017,6),new T.MeshStandardMaterial({color:'#e8d6cc',roughness:.02,metalness:.1,transparent:true,opacity:.34}));o.visible=false;off.add(o);return o});
    if(md){ // the half-real face replaces the clay one; everything else on the puppet stays
      const fm=this.fm=new FaceMask(md.rig,md.map,{witch,eye:P.eye,fangs:witch||P.fangs,tint:P.tint});off.add(fm.g);[this.skull,this.cav,this.uL,this.lL,this.te,...this.fangs,...this.brows,...this.eyes.map(e=>e.g)].forEach(o=>o.visible=false);
      if(witch){fm.mat.emissive=new T.Color('#1d3a5c');fm.mat.emissiveMap=md.map;fm.mat.emissiveIntensity=.8}
      this.tears.forEach((o,i)=>{const s=i?1:-1,E=md.rig.eyes[i],pts=[];for(let k=0;k<7;k++){const x=E.c[0]+s*(.002+.006*Math.sin(k*.5)),y=E.c[1]-E.h*.5-.002-.0125*k;pts.push(V(x,y,fm.at(x,y)+.0006))}o.geometry=new T.TubeGeometry(new T.CatmullRomCurve3(pts),20,.0011,6)});
      const n=off.children.find(o=>o.geometry?.type==='TorusGeometry'&&o.geometry.parameters.radius===.009);if(n){const v=md.rig.p.slice(md.rig.ring*3,md.rig.ring*3+3);n.position.set(v[0]+.001,v[1]-.004,v[2]+.002);n.scale.setScalar(.72)}}
    // headgear
    off.add(mesh(new T.SphereGeometry(1,28,20),black,[0,.012,-.038],md?[.100,.138,.070]:[.108,.142,.112]));
    if(wom){off.add(Object.assign(mesh(new T.TorusGeometry(.083,.044,16,40),mC,[0,.128,-.02],[1.12,1.06,.92]),{}));off.children.at(-1).rotation.x=Math.PI/2-.16;off.add(mesh(new T.SphereGeometry(1,28,16),mC,[0,.150,-.026],[.112,.050,.108]))}
    if(man){const kar=P.cap==='karakul';const mk=kar?mat({color:'#0b0a0b',roughness:1}):mC;for(let i=0;i<(kar?4:4);i++){const o=mesh(new T.TorusGeometry(kar?.082:.088-.004*i,kar?.030:.034,12,36),mk,[(R()-.5)*.008,.095+i*(kar?.022:.030),-.014],[1.1,1,.9]);o.rotation.set(Math.PI/2-.1+(R()-.5)*.12,(R()-.5)*.14,0);off.add(o)}off.add(mesh(new T.SphereGeometry(1,24,14),mk,[0,.165+(kar?0:.022),-.014],[.085,.035,.085]))}
    // hair
    this.hair=new T.Group();off.add(this.hair);const hm=new T.MeshStandardMaterial({map:hairTex(witch?'#22394f':'#0d0908',witch?'#060b12':'#020101',witch?230:560),alphaTest:.35,side:T.DoubleSide,roughness:witch?.6:1,color:witch?'#3a5684':'#5a5a5a'});const n=witch?54:hood||wom?7:0;this.st=[];if(witch){hm.emissive=new T.Color('#2b4a72');hm.emissiveMap=hm.map;hm.emissiveIntensity=.9}
    if(!man)for(let i=0;i<n;i++)for(const s of witch?[i%2?1:-1]:[-1,1]){const L=witch?.40+R()*.32:hood?.22+R()*.14:.22+R()*.20,a=witch?(.66+Math.pow(R(),1.2)*2.4):(.86+i*.085),wd=witch?.075+R()*.045:.040;const q=new T.Group(),r0=witch?.112:.104;q.position.set(s*Math.sin(a)*r0,witch?.095+R()*.03:.078,Math.cos(a)*(witch?.104:.098)-.004);
      const cg=new T.PlaneGeometry(wd,L,3,8),cp=cg.attributes.position,b1=(R()-.5)*.05,o0=R()*.75;for(let k=0;k<cp.count;k++){const v=.5-cp.getY(k)/L;cp.setZ(k,(witch?.05:.012)*Math.sin(v*2.2)-Math.pow(cp.getX(k)/wd*2,2)*.012);cp.setX(k,cp.getX(k)*(1-.35*v)+b1*v*v)}const uv=cg.attributes.uv;for(let k=0;k<uv.count;k++)uv.setX(k,o0+uv.getX(k)*.25);cg.computeVertexNormals();
      const o=mesh(cg,hm,[0,-L/2,0]);const h=new T.Group();h.rotation.y=s*a;h.add(o);o.castShadow=!witch||i%3==0;q.add(h);q.userData={s,a,k:R(),L};this.hair.add(q);this.st.push(q)}
    if(witch){off.add(mesh(new T.TorusGeometry(.086,.032,12,36),mat({color:'#10192a'}),[0,.112,-.02],[1.12,1.08,.8]));off.children.at(-1).rotation.x=Math.PI/2-.12;off.add(mesh(new T.SphereGeometry(1,24,14),mat({color:'#10192a'}),[0,.13,-.022],[.106,.042,.102]))}
    if(wom||hood){this.mV=mat({map:hood?cloth(P.color,P.trim):veil(P.color,P.trim),side:T.DoubleSide});this.veil=mesh(surf(72,30),this.mV);this.body.add(this.veil);this.veil.frustumCulled=false}
    // arms
    this.arms=[-1,1].map(s=>{const up=mesh(new T.CapsuleGeometry(.052,1,8,16),mC),lo=mesh(new T.CapsuleGeometry(.045,1,8,16),mC),h=new Hand(s>0?-1:1,mH);const cu=new T.Group();for(let i=0;i<4;i++){const o=mesh(new T.TorusGeometry(.046-.001*i,.0072,8,26),mG,[0,-.012-i*.018,0]);o.rotation.x=Math.PI/2;cu.add(o)}const el=mesh(new T.SphereGeometry(.05,16,12),mC);this.body.add(up,lo,el,h.g,cu);return{s,up,lo,h,cu,el}});
    // feet
    this.feet=[-1,1].map(s=>{const f=footGeo(mH);if(s>0)f.scale.x=-1;const g=new T.Group();g.add(f);if(P.feet==='reversed')f.rotation.y=Math.PI;if(P.anklet||witch){const a=mesh(new T.TorusGeometry(.036,.006,8,24),mat({color:'#8a5a1c',roughness:.4,metalness:.5}),[0,.085,P.feet==='reversed'?.035:-.035]);a.rotation.x=Math.PI/2;g.add(a)}
      if(P.bite&&s<0)for(let i=0;i<7;i++){const a=i/6*3.1;g.add(mesh(new T.SphereGeometry(.0052,8,6),new T.MeshStandardMaterial({color:'#8a1a12'}),[.030+.002*Math.sin(a),.052+.020*Math.sin(a),-.052+.022*Math.cos(a)]))}g.position.set(s*.075,0,.01);this.root.add(g);return g});
    this.pose=null;
  }
  // pose: {lh,rh:[x,y,z], lp,rp: palm normal, lf,rf: finger dir, curlL, curlR, lean, bend, y, lift, mode, step}
  update(o){
    const{t=0,dt=0}=o,s=this.s,witch=s.kind==='witch',p=o.pose||{},br=Math.sin(t*1.9+this.seed%7)*.004,sw=Math.sin(t*.9+this.seed%5);
    const mode=p.mode||'stand',hang=mode==='hang',crawl=mode==='crawl';
    this.root.position.set(...(o.pos||[0,0,0]));this.root.rotation.set(0,T.MathUtils.degToRad(o.face||0),0);const b=this.body;b.position.set(0,p.y||0,0);b.rotation.set((p.lean||0),0,(p.tilt||0)+sw*.008);
    if(crawl){b.position.set(0,.10+(p.y||0)+Math.sin(t*2.2)*.008,-1.2);b.rotation.set(1.30,0,sw*.04);}
    if(hang){this.root.rotation.z=Math.PI;this.root.position.y+=3.05+sw*.012}
    // head
    const hy=T.MathUtils.degToRad(o.yaw||0)+sw*.03,hp=T.MathUtils.degToRad(o.pitch||0)+Math.sin(t*1.3)*.014+(o.talk||0)*-.03,hr=T.MathUtils.degToRad(o.roll||0)+Math.sin(t*.7+1)*.02;
    this.head.position.set(0,1.375+br,0);this.head.rotation.set(hp+(crawl?-1.30:0),hy,hr,'YXZ');if(crawl)this.head.position.set(0,1.35,.415);this.neck.visible=!crawl;
    const e=E2(o.emotion),blinkT=(t+this.seed%13*.31)%(2.7+this.seed%3*.5),blink=(witch||o.noblink)?0:Math.max(0,1-Math.abs(blinkT-.08)/.075),open=cl((s.eye==='blind'&&e[2]>.1?Math.max(e[2],.88):e[2])*(1-blink),0,1.2),talk=cl(o.talk||0,0,1);
    const gz=o.gaze||[0,0],jit=Math.sin(t*2.3)>.86?.06:0;
    for(const y of this.eyes){y.ball.rotation.set(-gz[1]*.5,gz[0]*.55+jit,0);const c=lerp(.34,-.92,open/1.1);y.up.rotation.x=c;y.lo.rotation.x=lerp(-.36,.52,cl(open,0,1));if(witch){y.up.visible=y.lo.visible=false}}
    this.brows.forEach(g=>{const{s:q,y}=g.userData;g.position.y=y+e[0]*.010-(e[1]<0?-e[1]*.004:0);g.rotation.z=-q*e[1]*.42});
    this.tears.forEach(x=>x.visible=!!o.tears);
    const gap=cl(Math.max(e[4]*(talk?.5:1)+talk*(witch?.95:.62),talk?0:e[4]),0,1.1);if(this.fm)this.fm.pose(e,open,gap,[gz[0]+jit*2,gz[1]]);else{this.skull.morphTargetInfluences[0]=gap;this.mouth(gap,e[3],talk)}
    // hair, veil, dress
    for(const q of this.st){const{s:k,a,k:r}=q.userData;const f=witch?(crawl?.26:.16):.05;q.rotation.set(-Math.cos(a)*f*.5+Math.sin(t*1.7+r*9)*.03-(crawl?-.15:0),0,k*(Math.sin(a)*f*(.4+r)+.02)+Math.sin(t*1.4+r*7)*.025+(p.hairSpread||0)*k*r);q.scale.y=hang?-1:1}
    if(this.veil)this.drape(hy,hp,t,p);this.skirt(t,p,crawl);
    const vis=mode==='stand'||hang;this.feet.forEach((f,i)=>{f.visible=!crawl;const st=p.step?Math.sin(t*p.step*6.28+(i?Math.PI:0)):0;f.position.set((i?1:-1)*(p.stance||.075),(p.y||0)+Math.max(0,st)*.07,.01+st*.09);f.rotation.y=(i?1:-1)*.12+(p.footTurn||0)});
    // arms
    const def={lh:[.215,.80,.05],rh:[-.215,.80,.05],lp:[-1,0,.2],rp:[1,0,.2],lf:[0,-1,.12],rf:[0,-1,.12]};
    for(const A of this.arms){const L=A.s>0,k=L?'l':'r';let h=p[k+'h']||def[k+'h'];const sh=V(A.s*.158,1.245+br,-.01),to=V(...h);if(!p[k+'h'])to.y+=br;const wob=p.shake?Math.sin(t*31+A.s)*.006*p.shake:Math.sin(t*1.6+A.s*2)*.004;to.y+=wob;
      const F=V(...(p[k+'f']||(p[k+'h']?to.clone().sub(sh).normalize().toArray():def[k+'f']))).normalize(),N=V(...(p[k+'p']||def[k+'p']));N.addScaledVector(F,-N.dot(F)).normalize();
      const wr=to.clone(),d=wr.distanceTo(sh);let l1=witch?.44:.27,l2=witch?.42:.26;const need=d/(l1+l2)*1.004;if(need>1){l1*=need;l2*=need}const c=cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1),ax=wr.clone().sub(sh).normalize(),pole=V(...(p.pole||(crawl?[A.s*.75,.35,-1.25]:[A.s*.8,-.7,-.6])));pole.addScaledVector(ax,-pole.dot(ax)).normalize();
      const el=sh.clone().addScaledVector(ax,l1*c).addScaledVector(pole,l1*Math.sqrt(1-c*c));limb(A.up,sh,el,.052,1);limb(A.lo,el,wr,.045,1);A.el.position.copy(el);
      const m=new T.Matrix4().makeBasis(V().crossVectors(F,N),F,N);A.h.g.quaternion.setFromRotationMatrix(m);A.h.g.position.copy(wr).addScaledVector(F,.018);A.h.curl(p['curl'+(L?'L':'R')]??p.curl??.18);
      A.cu.position.copy(wr);A.cu.quaternion.setFromUnitVectors(V(0,1,0),wr.clone().sub(el).normalize())}
    this.root.updateMatrixWorld(true);
  }
  mouth(gap,smile,talk){const n=this.N,w=.295+smile*.045+(this.s.kind==='witch'?.10:0)-talk*.03,f=(o,fn)=>{const a=o.geometry.attributes.position;for(let i=0;i<n;i++){const u=i/(n-1)*2-1,q=fn(u);for(let r=0;r<3;r++)a.setXYZ(r*n+i,...q[r])}a.needsUpdate=true;o.geometry.computeVertexNormals()};
    const cv=u=>1-u*u,mid=u=>MY+smile*(smile<0?.095:.060)*u*u-.010,up=u=>mid(u)+.004+gap*.018*cv(u),lo=u=>mid(u)-.004-gap*.27*Math.sqrt(cv(u)*.999+.0001),fc=this.s.kind==='witch'?1:0,at=(u,y,dz)=>{const q=face(u*w,y,true,fc);return[q[0],q[1],q[2]+dz]};
    const cz=this._z=(u,y)=>.0015;f(this.cav,u=>[at(u,up(u),.0010),at(u,(up(u)+lo(u))/2,.0008),at(u,lo(u),.0010)]);const th=.034,tl=.046;
    f(this.uL,u=>[at(u*1.03,up(u)+th*Math.pow(cv(u),.6)*(1-.25*Math.exp(-((u/.16)**2))),.0004),at(u*1.02,up(u)+th*.4*cv(u),.0046*cv(u)+.0012),at(u,up(u)-.002,.0016)]);
    f(this.lL,u=>[at(u,lo(u)+.002,.0016),at(u*1.01,lo(u)-tl*.42*cv(u),.0058*cv(u)+.0012),at(u*1.02,lo(u)-tl*Math.pow(cv(u),.7),.0003)]);
    const show=cl(gap*3.2,0,1),H1=.046*show*(fc?1.25:1);f(this.te,u=>{const k=u*.86,z=.55+.45*Math.abs(Math.sin(u*n*.92));return[at(k,up(k)+.004,.0019),at(k,up(k)-H1*.5*cv(k*.8),.0025),at(k,Math.max(lo(k)+.004,up(k)-H1*z*cv(k*.8)),.0019)]});
    for(const x of this.fangs){const u=x.userData.s*.62,q=at(u,up(u)-.030,.0035);x.position.set(q[0],q[1]-.004,q[2]);x.visible=gap>.08}}
  drape(hy,hp,t,p){const nu=72,nv=30,a=this.veil.geometry.attributes.position,hood=this.s.kind==='hood',bottom=hood?1.20:(p.veilLow??.93),tp=hood?1.700:1.735;
    for(let j=0;j<=nv;j++){const v=j/nv;const dome=Math.min(1,v/.17);let y=v<.17?tp-.052*(1-Math.cos(dome*1.45)):lerp(tp-.052*(1-Math.cos(1.45)),bottom,(v-.17)/.83);const d=ss(v,.17,.62);
      let rx=v<.17?.150*Math.sin(dome*1.5)+.004:lerp(.150,hood?.172:.262,d),rz=v<.17?(hood?.168:.150)*Math.sin(dome*1.5)+.004:lerp(hood?.168:.150,.185,d);const e=ss(v,.6,1);if(!hood){rx+=e*.05;rz+=e*.03}else{y=Math.max(y,1.24)}
      const op=v<.17?lerp(.0,.80,ss(dome,.62,1.0)):lerp(.80,hood?.95:.74,d)-e*.10;
      for(let i=0;i<=nu;i++){const u=i/nu,ph=op+(2*Math.PI-2*op)*u;const fold=(Math.sin(ph*11+v*3)*.0055+Math.sin(ph*23+1)*.003)*ss(v,.12,.8)*(1+e*1.4);const edge=Math.pow(Math.abs(u*2-1),14)*.012;
        let x=Math.sin(ph)*(rx+fold+edge),z=Math.cos(ph)*(rz+fold+edge)-.018,yy=y+Math.sin(t*1.1+ph*2)*.004*v+(e*.03*Math.sin(ph*3));const w=1-ss(v,.25,.72),cx=Math.cos(hy*w),sx=Math.sin(hy*w);const X=x*cx+z*sx,Z=-x*sx+z*cx;const dy=(yy-1.375);const c2=Math.cos(hp*w),s2=Math.sin(hp*w);
        a.setXYZ(j*(nu+1)+i,X,1.375+dy*c2-Z*s2*.0-0*0+(-Z*s2),Z*c2+dy*s2)}}
    a.needsUpdate=true;this.veil.geometry.computeVertexNormals()}
  skirt(t,p,crawl){const nu=132,nv=26,a=this.dress.geometry.attributes.position,man=this.s.kind==='man'||this.s.kind==='hood',w=this.s.kind==='witch',lift=p.lift||0,hem=(this.s.hem??(man?.14:.125))+lift*.42;const R=[[1.36,.075],[1.30,.135],[1.24,.168],[1.12,.168],[.98,man?.165:.150],[.86,man?.175:.178],[.55,man?.20:w?.20:.285],[0,man?.235:w?.24:.410]];
    const rad=y=>{for(let i=0;i<R.length-1;i++)if(y<=R[i][0]&&y>=R[i+1][0]){const k=(R[i][0]-y)/(R[i][0]-R[i+1][0]);return lerp(R[i][1],R[i+1][1],k*k*(3-2*k)*.5+k*.5)}return R[0][1]};
    for(let j=0;j<=nv;j++){const v=j/nv,y0=1.36*(1-v),y=lerp(1.36,hem,v);const pl=ss(1-y0/1.36,.15,1);for(let i=0;i<=nu;i++){const ph=i/nu*6.2832;const c=Math.sin(ph*(man?9:22));const r=rad(crawl?Math.max(y0,.5):y0)+(.004+.026*pl*(man?.4:1))*c+Math.sin(ph*3+t*1.2)*.006*pl;a.setXYZ(j*(nu+1)+i,Math.sin(ph)*r,y+(j===nv?c*.004:0),Math.cos(ph)*r*.80)}}
    a.needsUpdate=true;this.dress.geometry.computeVertexNormals()}
  anchor(n){/* world position the camera can aim at */if(n==='upper'){return this.body.localToWorld(V(0,1.0,0))}const v=V();const at=(o)=>o.getWorldPosition(v);if(n==='feet'){at(this.feet[0]);const b=this.feet[1].getWorldPosition(V());v.lerp(b,.5);v.y+=.06}else if(n==='hem'){at(this.root);v.y+=.32}else if(n==='handL')at(this.arms[1].h.g);else if(n==='handR')at(this.arms[0].h.g);else if(n==='hands'){at(this.arms[0].h.g);v.lerp(this.arms[1].h.g.getWorldPosition(V()),.5)}else if(n==='chest'){this.body.localToWorld(v.set(0,1.20,0))}else if(n==='body'){this.body.localToWorld(v.set(0,.85,0))}else this.fo.localToWorld(v.set(0,.005,.05));return v}
}
function limb(m,a,b,r,L){const d=b.clone().sub(a),l=d.length();m.position.copy(a).addScaledVector(d,.5);m.quaternion.setFromUnitVectors(V(0,1,0),d.multiplyScalar(1/l));m.scale.set(1,l/(L+r*.9),1)}

// Named poses. Hands are wrist targets in body space (y=1.25 is shoulder height, z is forward).
export const POSES={
  idle:{},
  pray:{lh:[.10,1.14,.30],rh:[-.10,1.14,.30],lp:[-.25,.25,-1],rp:[.25,.25,-1],lf:[.12,1,.25],rf:[-.12,1,.25],curl:.12},
  plead:{lh:[.20,1.08,.34],rh:[-.20,1.08,.34],lp:[-.2,1,.1],rp:[.2,1,.1],lf:[.2,.3,1],rf:[-.2,.3,1],curl:.25},
  wide:{lh:[.62,1.08,.20],rh:[-.62,1.08,.20],lp:[0,.2,1],rp:[0,.2,1],lf:[1,.25,.1],rf:[-1,.25,.1],curl:.12},
  lift:{lh:[.21,.66,.23],rh:[-.21,.66,.23],lf:[0,-1,.2],rf:[0,-1,.2],lp:[-1,0,0],rp:[1,0,0],curl:.75,lift:.62},
  reachL:{lh:[.50,1.06,.24],lf:[1,-.05,.2],lp:[0,-1,.2],curlL:.22},reachR:{rh:[-.50,1.06,.24],rf:[-1,-.05,.2],rp:[0,-1,.2],curlR:.22},
  reachFwd:{rh:[-.12,1.12,.52],rf:[.05,.05,1],rp:[.3,.9,0],curlR:.2},
  pointR:{rh:[-.30,1.18,.46],rf:[-.25,.05,1],rp:[0,-1,0],curlR:[.02,.95,.95,.95]},
  offer:{lh:[.09,1.06,.40],rh:[-.09,1.06,.40],lf:[-.2,0,1],rf:[.2,0,1],lp:[0,1,0],rp:[0,1,0],curl:.3},
  hideEyes:{lh:[.075,1.36,.20],rh:[-.075,1.36,.20],lf:[-.25,1,0],rf:[.25,1,0],lp:[0,0,-1],rp:[0,0,-1],curl:.25},
  torch:{rh:[-.27,1.12,.30],rf:[.6,0,.6],rp:[.4,0,.8],curlR:.95},
  push:{lh:[.17,1.22,.50],rh:[-.17,1.22,.50],lf:[0,1,.2],rf:[0,1,.2],lp:[0,0,1],rp:[0,0,1],curl:.06},
  bent:{lean:.42},hunch:{lean:.28,lh:[.30,.86,.34],rh:[-.30,.86,.34],lf:[0,-.3,1],rf:[0,-.3,1],lp:[0,-1,0],rp:[0,-1,0],curl:.5},
  crawl:{mode:'crawl',lh:[.50,1.50,.50],rh:[-.50,1.50,.50],lf:[.12,.96,.27],rf:[-.12,.96,.27],lp:[0,-.27,.96],rp:[0,-.27,.96],curl:.32},
  hang:{mode:'hang',lh:[.24,1.62,.36],rh:[-.24,1.62,.36],lf:[-.2,1,.1],rf:[.2,1,.1],lp:[0,0,1],rp:[0,0,1],curl:.4},
};
