// Cloth-and-clay village puppets: sculpted face mask, padded cap, trimmed dupatta, pleated gharara,
// jointed sleeves with gold cuffs. Units are metres, puppets face +z, feet on y=0.
import * as T from 'three';
import {headJewels,neckJewels,Drape,BODY,radius,horns,cobraHood,METAL} from './femme.js';
import {distress} from './forms.js';
import {cloth,veil,skin,shade,rng} from './textures.js';
import {FaceMask} from './facemask.js';
import {relief} from './real.js';
import {RealHand} from './hand.js';
import {Jacket} from './jacket.js';
import {paintFace} from './dollskin.js';
import {longHair,braid} from './longhair.js';
import {shapeFace,ribbons,hairMat,beard,witchHair,shortHair,ear,pagri,shamla,domeHair,karakul,curlTex,vest,sash,tick,topi,crop,glasses} from './looks.js';
import {Suit,shell as mshell,SHOULDER,HY0,HS,sleeveM,forearm,strap,roll,cuff,neck as mneck,shoe} from './menswear.js';
import {skull as mskull,bun,underJaw,faceHair,manHair,safa,cap as mcap,DARK} from './menshead.js';
let DOLL=null;export const setDoll=r=>{DOLL=r};
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z), cl=T.MathUtils.clamp, lerp=T.MathUtils.lerp, ss=T.MathUtils.smoothstep;
const G=(x,y,cx,cy,rx,ry)=>Math.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2));
const mat=(o)=>new T.MeshStandardMaterial({roughness:.86,metalness:0,...o});
// woven cloth: relief from real linen plus a soft fuzz of light at the edges
const fab=(o,c)=>relief(new T.MeshPhysicalMaterial({roughness:.96,metalness:0,sheen:.34,sheenRoughness:.6,sheenColor:new T.Color(c).lerp(new T.Color('#c9b8a0'),.30),...o}),3.0);
// wrapped scarf: folds run diagonally around the neck, pinch and merge, with sharp valleys like real cloth
function cowl(R,man,drop=0){const nu=220,nv=92,g=surf(nu,nv),a=g.attributes.position,k=[R()*6,R()*6,R()*6,R()*6],top=1.415,bot=man?1.245:1.165;
  for(let j=0;j<=nv;j++){const v=j/nv;for(let i=0;i<=nu;i++){const ph=i/nu*6.28318+Math.PI,s1=Math.sin(ph+k[0]),s2=Math.sin(2*ph+k[1]),s3=Math.sin(3*ph+k[2]);
    const base=lerp(.086,man?.172:.186,Math.pow(Math.sin(Math.min(1,v*1.12)*1.5708),.8))*(v>.88?1-.30*((v-.88)/.12)**2:1);
    const w=v*(man?3.6:5.1)+.42*s1+.20*s2+.10*s3,f=Math.abs(Math.sin(w*Math.PI*.5+k[3])),fold=Math.pow(f,.62);const w2=v*9.5-.85*Math.sin(ph*1+k[2])+.35*Math.sin(ph*4+k[1]),f2=Math.pow(Math.abs(Math.sin(w2*1.5708)),.8);
    const env=Math.sin(Math.min(1,v*1.02+.04)*Math.PI)**.45,cr=.0022*Math.sin(ph*31+v*22+2.4*s2)+.0016*Math.sin(ph*57-v*40+3*s3)+.0030*Math.sin(ph*13+v*9+k[1]);const q=base+env*(.040*fold+.013*f2*(.5+.5*s2)+cr)-.020;
    const y=lerp(top-drop*Math.pow(Math.max(0,Math.cos(ph)),1.3),bot,v)+.010*s1*(1-v)+.012*s2*env-.012*(1-fold)*env+.010*Math.cos(ph)*(v-.3)*-1;a.setXYZ(j*(nu+1)+i,Math.sin(ph)*q,y,Math.cos(ph)*q*.86+.012)}}
  const u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*1.5,u.getY(i)*.62+.1);g.computeVertexNormals();const n=g.attributes.normal;for(let j=0;j<=nv;j++){const p=j*(nu+1),q=p+nu,x=n.getX(p)+n.getX(q),y=n.getY(p)+n.getY(q),z=n.getZ(p)+n.getZ(q),l=Math.hypot(x,y,z)||1;n.setXYZ(p,x/l,y/l,z/l);n.setXYZ(q,x/l,y/l,z/l)}return g}
// sleeve: a tube of cloth that bunches at the elbow and cuff
function sleeve(r,sd,open){const pts=[];for(let i=0;i<=8;i++){const a=(i/8-1)*Math.PI/2;pts.push(new T.Vector2(Math.max(1e-4,Math.cos(a)*r),-.5+Math.sin(a)*r))}for(let i=1;i<44;i++)pts.push(new T.Vector2(r,-.5+i/44));for(let i=0;i<=8;i++){const a=i/8*Math.PI/2;pts.push(new T.Vector2(Math.max(1e-4,Math.cos(a)*r),.5+Math.sin(a)*r))}const g=new T.LatheGeometry(pts,48),p=g.attributes.position;{const q=g.attributes.uv;for(let i=0;i<q.count;i++)q.setY(i,(p.getY(i)+.55)*.95)}for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),a=Math.atan2(z,x),q=Math.hypot(x,z)/r,e=.35+.65*Math.pow(Math.min(1,Math.abs(y)*2),2.2),f=Math.pow(Math.abs(Math.sin(y*13+Math.sin(a+sd)*1.5+Math.sin(a*2+sd*2)*.8)),.6),d=q*e*(.0085*(f-.55)+.0022*Math.sin(y*41+a*3+sd));p.setX(i,x+Math.cos(a)*d);p.setZ(i,z+Math.sin(a)*d);if(open&&y>.5)p.setY(i,.5-(y-.5)*3.2)}g.computeVertexNormals();const u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*.34+.1,u.getY(i)*.34+.2);return g}
// gathered padded cap
function gathered(g,amp,n,seed){const p=g.attributes.position,nr=g.attributes.normal;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),a=Math.atan2(y,x),d=amp*(-Math.pow(Math.abs(Math.sin(a*n*.5+seed+Math.sin(a*3+seed)*1.5+Math.sin(a*7+seed*3)*.55+z*26+Math.sin(z*60+a*5)*.5)),.5)+.6)+amp*.5*Math.sin(a*5+seed*2+z*30);p.setXYZ(i,x+nr.getX(i)*d,y+nr.getY(i)*d,z+nr.getZ(i)*d)}g.computeVertexNormals();return g}
const mesh=(g,m,p,s)=>{const o=new T.Mesh(g,m);if(p)o.position.set(...p);if(s)o.scale.set(...(Array.isArray(s)?s:[s,s,s]));o.castShadow=o.receiveShadow=true;return o};

export const PRESETS={ // every look here is a starting point: override any key from film.json. face/look keys: looks.js, dollskin.js
  girl:{kind:'woman',color:'#7d190c',trim:'#b8701f',skin:'#d79a72',eye:'#2a150c',feet:'forward',border:'#d9862a'},
  mother:{kind:'woman',color:'#0c3d33',trim:'#7f9674',skin:'#c98f69',eye:'blind',feet:'reversed',age:.9,nosering:true,anklet:true,border:'#8fb79a',hair:'salt',motif:'rib',height:.985,face:{wide:.045,jaw:.09,jowl:1.1,droop:1.1,noseW:.18,noseL:.25,lip:-.18,eye:-.10,cheek:.35,hollow:.2},look:{brow:.8,bags:.55,blush:.7,browHair:'70,58,50'}},
  lady:{kind:'woman',color:'#3f164c',trim:'#a06486',skin:'#b97f58',eye:'#1d0f0a',age:.6,feet:'forward',border:'#c07aa0',motif:'rib',height:1.02,face:{wide:.012,jaw:.13,bone:.9,noseL:.45,hump:.9,droop:.45,eye:-.05,chin:.35,lip:.12,hollow:.35,ridge:.35},look:{brow:1.35,bags:.35,mole:425,blush:.6}},
  sister:{kind:'hood',color:'#7d5410',trim:'#8a3b14',skin:'#c99a7a',eye:'#24130b',feet:'forward',border:'#8a3b14',motif:'plain',sash:'#5c2412',height:.95,face:{wide:-.012,jaw:-.09,eye:.13,noseL:-.25,noseW:-.05,chin:-.45,cheek:.25,hollow:.35,lip:.10},look:{brow:.85,bags:.9,blush:.5,lips:'#8a4a40'}},
  witch:{kind:'witch',color:'#0b0c12',trim:'#c79a2c',skin:'#54443a',eye:'witch',feet:'reversed',border:'#14161e',motif:'rib',hair:'wet',height:1.05,face:{wide:-.015,jaw:-.10,bone:2.0,hollow:1.7,noseL:.55,hump:1.5,hook:1.2,chin:1.1,eye:.16,ridge:1.3,mouthW:.34,lip:-.35}},
  man:{kind:'man',color:'#18345f',trim:'#c79a2c',skin:'#a9714a',eye:'#1d0f0a',feet:'forward',age:.4,cap:'pagri',capColor:'#2a5596',motif:'plain',vest:'#0f1c33',tache:.020,height:1.06,face:{wide:.03,jaw:.24,chin:.5,ridge:1.1,noseW:.24,noseL:.6,hump:.7,eye:-.13,lip:-.18,bone:.4},look:{stubble:.8}},
  villager:{kind:'man',color:'#3b2f1c',trim:'#8a6a34',skin:'#b98560',eye:'#1d0f0a',feet:'forward',age:.3,cap:'karakul',motif:'plain',vest:'#1d1810',tache:.030,curl:true,height:1.0,face:{wide:.075,jaw:.20,cheek:.9,noseW:.34,eye:-.08,ridge:.5,lip:.05,jowl:.5},look:{brow:1.7,stubble:.4}},
  elder:{kind:'man',color:'#6b6250',trim:'#8d8468',skin:'#b07d5a',eye:'#2a1a12',feet:'forward',age:1,cap:'pagri',capColor:'#a89f8c',motif:'check',vest:'#2e2a22',tache:.026,beard:.105,hair:'white',height:.97,face:{wide:-.005,jaw:.04,hollow:1.1,jowl:.6,droop:1.5,noseL:.9,noseW:.28,hook:.7,hump:.6,ridge:.9,eye:-.18,lip:-.3,bone:.7},look:{brow:1.5,browHair:'176,168,156',bags:.7,blush:.6}},
};
PRESETS.khala=PRESETS.witch;PRESETS.ammi=PRESETS.mother;PRESETS.sana=PRESETS.sister;PRESETS.baba=PRESETS.elder;
export const EMOTIONS={ // brow raise, inner-brow tilt, eye openness, smile, resting mouth gap
  neutral:[0,0,.62,0,0],calm:[.1,.1,.55,.45,0],fear:[.7,.8,1,-.35,.16],shock:[1,.55,1.15,-.1,.42],sad:[.25,.95,.64,-.6,.02],
  jabra:[.18,-.80,1.08,1.25,.72],
  cry:[.35,1,.60,-.7,.12],angry:[-.65,-.8,.72,-.5,.05],smile:[.3,.05,.58,.8,.03],grin:[.15,-.75,1.05,1,.34],suspicious:[-.35,-.45,.58,-.25,0],closed:[.1,.6,0,-.2,0],
  smirk:[.18,-.45,.95,.85,.04],hot:[.35,-.3,1.0,1,.20],sing:[.4,.1,.95,.5,.5]};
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
  const pr=[[.031,.03],[.026,.075],[.0255,.10],[.031,.16],[.041,.26],[.046,.33],[.043,.42],[.047,.52],[.052,.66]].map(([r,y])=>new T.Vector2(r,y));const leg=mesh(new T.LatheGeometry(new T.SplineCurve(pr).getPoints(30),20),m,[0,0,-.030]);g.add(leg);g.userData.leg=leg;for(const s of[-1,1])g.add(mesh(new T.SphereGeometry(1,12,10),m,[s*.023,.078,-.028],[.012,.014,.014]));return g}

export class Puppet{
  constructor(spec){
    const P=typeof spec==='string'?PRESETS[spec]:{...PRESETS[spec.preset||'girl'],...spec};this.s=P;const wom=P.kind==='woman',witch=P.kind==='witch',hood=P.kind==='hood',man=P.kind==='man',fem=!!P.femme,wK=witch&&(!fem||!!P.wface);this.wK=wK;this.fem=fem;const nm=this.nm=man&&P.wear!==false&&!P.faceMap;
    this.seed=(P.seed??[...(P.name||P.color)].reduce((a,c)=>a*31+c.charCodeAt(0)|0,7))>>>0;const R=rng(this.seed);
    this.root=new T.Group();this.body=new T.Group();this.root.add(this.body);this.chest=new T.Group();this.body.add(this.chest);this.head=new T.Group();this.chest.add(this.head);
    const mS=mat({map:P.faceMap||skin(P.skin,{age:P.age||0,dead:witch?1:0,hair:man?0:1,stubble:man?1:0}),roughness:.62});
    const F=P.face||{},hw=1+(F.wide||0),plain=P.motif||'buti';const md=P.maskData||(DOLL&&!P.faceMap?{rig:{...shapeFace(DOLL,F),skin:P.skin},...paintFace(DOLL,P)}:null);const mH=mat({color:wK?'#4c5a62':md?md.rig.skin:P.skin,roughness:.68});if(!witch)mH.color.lerp(new T.Color('#e0b8a0'),.10);if(wK){mS.emissive=new T.Color('#1d3a5c');mS.emissiveMap=mS.map;mS.emissiveIntensity=1.1;mH.emissive=new T.Color('#05090d')}this.mS=mS;this.mH=mH;
    // dress
    this.mD=fab({map:cloth(P.color,P.border||P.trim,{border:man||hood?0:.10,band:P.band||null,motif:plain}),side:T.DoubleSide},P.color);this.nv=fem?52:nm?1:26;this.dress=mesh(surf(132,this.nv),this.mD);if(!nm)this.body.add(this.dress);
    const mC=fab({map:cloth(P.color,P.trim,{motif:plain==='rib'?'plain':plain})},P.color),mC2=fab({map:cloth(P.color,P.trim,{key:'scarf',motif:plain==='rib'?'plain':plain}),side:T.DoubleSide},P.color);this.mC=mC;const mG=mat({color:new T.Color(P.trim).lerp(new T.Color('#d8a040'),.5),roughness:.34,metalness:.85});
    {const o=this.cowl=mesh(cowl(R,man,P.beard>.05?.070:0),mC2);if(!fem&&!nm)this.chest.add(o)}
    if(nm){const W=P.wear||{waistcoat:P.vest?{color:P.vest}:null};this.suit=new Suit(P,W,fab,mH,this.seed);this.body.add(this.suit.g);this.root.add(this.suit.lg)}
    if(man&&!nm)for(let i=0;i<5;i++)this.chest.add(mesh(new T.SphereGeometry(.0075,14,10),mG,[0,1.17-i*.075,.144+i*.003],[1,1,.55]));
    if(man&&!nm&&P.vest)this.chest.add(mesh(vest(R),fab({map:cloth(P.vest,P.vest,{motif:'plain',key:'vest'}),side:T.DoubleSide},P.vest)));
    if(P.sash&&!nm)for(let i=0;i<6;i++){const o=mesh(sash(R,i),fab({map:cloth(i%2?P.sash:shade(P.sash,.10),P.sash,{motif:'plain',key:'sash'})},P.sash),[0,1.145-i*.026-(i>2?.03:0),.006]);o.rotation.z=(R()-.5)*.16;this.chest.add(o)}
    // head
    const hd=this.head;this.hy0=fem?1.418:nm?HY0:1.375;hd.position.set(0,this.hy0,0);if(nm)hd.scale.setScalar(HS);const off=this.fo=new T.Group();off.position.set(0,.135,.022);hd.add(off);
    this.skull=mesh(headGeo(witch?1:0),mS);off.add(this.skull);this.neck=mesh(new T.CapsuleGeometry(.043,.09,6,14),wK?mat({color:'#0d1118'}):mH,[0,-.13,-.02]);if(nm){this.neck=mneck(mH);this.chest.add(this.neck)}else off.add(this.neck);if(!fem&&!nm)this.chest.add(mesh(new T.SphereGeometry(1,20,14),mC,[0,1.33,-.005],[.095,.055,.085]));if(fem||nm){this.stretch=mesh(new T.TubeGeometry(new T.CatmullRomCurve3([[0,1.26,-.01],[0,1.36,-.005],[0,1.45,.035],[0,1.50,.13],[0,1.505,.21]].map(v=>new T.Vector3(...v))),24,.043,14),mH);this.stretch.visible=false;this.chest.add(this.stretch)} // the long bent neck of somebody who crawls
    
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
      const fm=this.fm=new FaceMask(md.rig,md.map,{witch:wK,femme:fem,eye:P.eye,fangs:P.teeth?false:P.fangs??witch,teeth:P.teeth,eyeFx:P.eyeFx||(fem&&!P.mk?'cat':null),glow:md.glow,glowK:P.glowK,wet:P.wet,gloss:P.gloss,dark:P.mk==='void',matte:P.mk==='beauty'||P.mk==='sada',irisR:P.mk==='beauty'?.182:0,tint:P.tint,bump:md.bump,doll:!!md.bump,man});off.add(fm.g);[this.skull,this.cav,this.uL,this.lL,this.te,...this.fangs,...this.brows,...this.eyes.map(e=>e.g)].forEach(o=>o.visible=false);
      if(wK){fm.mat.emissive=new T.Color('#2a3a48');fm.mat.emissiveMap=md.map;fm.mat.emissiveIntensity=.35}if(nm){const fh=faceHair(fm,R,{brow:P.look?.brow??1.4,browHair:P.browHair,skin:P.skin,stubble:P.beard?0:P.look?.stubble,beard:P.beard,tache:P.tache,curl:P.curl,hair:P.hair,style:P.tacheStyle},hw),uj=underJaw(fm,mH);fm.g.add(...fh.g,uj);fm.follow=()=>{fh.follow();uj.userData.run()}}else if(P.beard||P.tache)beard(fm,R,{beard:P.beard,tache:P.tache,curl:P.curl,hair:P.hair},hw);
      this.tears.forEach((o,i)=>{const s=i?1:-1,E=md.rig.eyes[i],pts=[];for(let k=0;k<7;k++){const x=E.c[0]+s*(.002+.006*Math.sin(k*.5)),y=E.c[1]-E.h*.5-.002-.0125*k;pts.push(V(x,y,fm.at(x,y)+.0006))}o.geometry=new T.TubeGeometry(new T.CatmullRomCurve3(pts),20,.0011,6)});
      const n=off.children.find(o=>o.geometry?.type==='TorusGeometry'&&o.geometry.parameters.radius===.009);if(n){const v=md.rig.p.slice(md.rig.ring*3,md.rig.ring*3+3);n.position.set(v[0]+.001,v[1]-.004,v[2]+.002);n.scale.setScalar(.72)}}
    // headgear
    if(nm||fem&&P.hairdo&&md?.bump&&!P.bald)off.add(mskull(P.hairdo==='none'?mH:mat({color:DARK[P.hair||'black']||'#0d0907',roughness:.95}),hw));else off.add(mesh(new T.SphereGeometry(1,28,20),black,[0,.012,-.038],md?(man||witch?[.100*hw,.138,.084]:[.100*hw,.138,.070]):[.108,.142,.112]));
    if(fem&&P.hairdo&&md?.bump&&!P.bald){off.add(manHair(this.fm,R,P.hairdo||'part',P.hair||'black',hw));if(P.hairdo==='bun'){if(!P.braid)off.add(bun(R,P.hair||'black'));if(P.ears!==false)for(const s of[-1,1])off.add(ear(mH,s,hw))};if(wom||hood)this.noStrips=true}if(wom&&fem){}else if(wom&&P.pad===false)off.add(domeHair(R,P.hair||'black',hw));else if(wom){off.add(mesh(gathered(new T.TorusGeometry(.083,.042,40,220),.0062,23,this.seed%7),mC,[0,.128,-.02],[1.12,1.06,.92]));off.children.at(-1).rotation.x=Math.PI/2-.16;off.add(mesh(new T.SphereGeometry(1,28,16),mC,[0,.139,-.026],[.100,.040,.096]))}
    if(man){const cc=P.capColor||P.color;if(P.cap==='none'){}else if(nm&&P.cap==='topi')off.add(mcap(hw,cc,R));else if(P.cap==='topi')off.add(mesh(topi(hw),fab({map:cloth(cc,P.border||cc,{motif:P.capMotif||'check',key:'topi'}),side:T.DoubleSide},cc)));else if(P.cap==='karakul')off.add(mesh(karakul(R,hw),new T.MeshStandardMaterial({map:curlTex(),roughness:.92,color:'#d8ccc0',side:T.DoubleSide})));else{const mP=fab({map:cloth(cc,cc,{motif:'plain',key:'pagri'}),side:T.DoubleSide},cc);if(nm){mP.map.wrapS=mP.map.wrapT=T.RepeatWrapping;off.add(safa(R,mP,hw))}else off.add(mesh(pagri(R,hw),mP),mesh(shamla(R),mP))}
      if(md?.bump){if(nm&&P.hairdo!=='none')off.add(manHair(this.fm,R,P.hairdo||(P.long?'slick':P.cap==='none'?'side':'short'),P.hair||'black',hw,P.cap!=='none'));if(!nm&&P.crop!==undefined)off.add(crop(R,P.hair||'black',hw,P.crop));if(P.long){this.wh=witchHair(R,false,P.hair||'black',P.hairColor,true);off.add(this.wh)}if(!P.bald&&!nm)off.add(shortHair(R,P.hair||'black',hw));this.ears=[-1,1].map(s=>{const e=ear(mH,s,hw);if(nm){e.scale.multiplyScalar(1.28);e.position.set(s*.1035*hw,-.006,-.020);e.rotation.set(0,s*1.18,s*-.12)}off.add(e);return e})}}
    if(md?.bump&&!man&&!witch&&!P.bald&&!fem){ // parted hair: a dark core, then ~70 ribbons of fine strands each side, a few loose ones
      const core=mat({color:'#080403',roughness:1}),hs=hairMat(P.hair||'black');
      for(const s of[-1,1]){const at=(x,y,o)=>V(s*x*hw,y,this.fm.at(s*x*hw,y)+o);const cv=new T.CatmullRomCurve3([at(.001,.096,.002),at(.022,.090,.004),at(.048,.070,.005),at(.067,.040,.004),at(.0765,.002,.003),at(.0800,-.040,.004),V(s*.0815*hw,-.085,.016),V(s*.083*hw,-.200,.016)]);
        const rad=k=>.0165*lerp(.72,1.12,Math.min(1,k*2.2))*(1-.35*Math.max(0,k-.6)),M=30,F=[];for(let k=0;k<=M;k++){const p=cv.getPointAt(k/M),t=cv.getTangentAt(k/M),n=V(p.x*.9,.25*p.y,p.z+.10);n.addScaledVector(t,-n.dot(t)).normalize();F.push([p,n,V().crossVectors(t,n).normalize()])}
        const tg=new T.TubeGeometry(cv,60,.0135,10),tp=tg.attributes.position,c0=V();for(let i=0;i<tp.count;i++){const k=Math.floor(i/11)/60;cv.getPointAt(Math.min(1,k),c0);const w=rad(k)/.0165*1.02;tp.setXYZ(i,c0.x+(tp.getX(i)-c0.x)*w,c0.y+(tp.getY(i)-c0.y)*w,c0.z+(tp.getZ(i)-c0.z)*w)}tg.computeVertexNormals();off.add(mesh(tg,core));
        const pos=[],uv=[],ix=[],nrm=[],clr=[],N=86;for(let c=0;c<N;c++){const loose=c>N-7,th0=(c/(N-7)*2-1)*2.0+(R()-.5)*.25,tw=(R()-.5)*.7,wd=loose?.0022:.0052+R()*.0034,lift=loose?.004+R()*.005:R()*.0030,k0=loose?.05+R()*.4:0,k1=loose?k0+.25+R()*.3:.80+.20*R(),sl=(R()*12|0)/12,wv=R()*6,b=pos.length/3,br=.40+Math.pow(R(),1.8)*2.3,nt=(R()-.5)*.9;
          for(let q=0;q<=22;q++){const k=lerp(k0,k1,q/22),f=k*M,i0=Math.min(M-1,f|0),e=f-i0,A=F[i0],B=F[i0+1],p=A[0].clone().lerp(B[0],e),n=A[1].clone().lerp(B[1],e),bi=A[2].clone().lerp(B[2],e),th=th0+tw*k+.16*Math.sin(k*7+wv),rr=rad(k)*1.10+lift*(loose?Math.sin(q/22*3.14):1)+.0010*Math.sin(k*19+wv);
            const o=n.clone().multiplyScalar(Math.cos(th)).addScaledVector(bi,Math.sin(th)),ta=n.clone().multiplyScalar(-Math.sin(th)).addScaledVector(bi,Math.cos(th));p.addScaledVector(o,rr);const w=wd*(1-.55*Math.max(0,q/22-.7)/.3);for(const z of[-1,1]){const x=p.clone().addScaledVector(ta,z*w);pos.push(x.x,x.y,x.z);const nn=o.clone().addScaledVector(ta,nt+z*.35).normalize();nrm.push(nn.x,nn.y,nn.z);const kk=br*(.75+.35*Math.sin(k*9+wv));clr.push(kk,kk*.97,kk*.94);uv.push(sl+(z+1)/24*.98,1-q/22)}if(q<22){const a=b+q*2;ix.push(a,a+2,a+1,a+1,a+2,a+3)}}}
        const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(ix);g.setAttribute('normal',new T.Float32BufferAttribute(nrm,3));g.setAttribute('color',new T.Float32BufferAttribute(clr,3));off.add(mesh(g,hs))}this.noStrips=true;if(hood&&!P.bald)off.add(domeHair(R,P.hair||'black',hw))}
    // hair
    this.hair=new T.Group();off.add(this.hair);const hm=new T.MeshStandardMaterial({map:hairTex(witch?'#22394f':'#0d0908',witch?'#060b12':'#020101',witch?230:560),alphaTest:.35,side:T.DoubleSide,roughness:witch?.6:1,color:witch?'#3a5684':'#5a5a5a'});const n=witch?(md?0:54):this.noStrips||P.bald?0:hood||wom?7:0;this.st=[];if(witch){hm.emissive=new T.Color('#2b4a72');hm.emissiveMap=hm.map;hm.emissiveIntensity=.9}
    if(!man)for(let i=0;i<n;i++)for(const s of witch?[i%2?1:-1]:[-1,1]){const L=witch?.40+R()*.32:hood?.22+R()*.14:.22+R()*.20,a=witch?(.66+Math.pow(R(),1.2)*2.4):(.86+i*.085),wd=witch?.075+R()*.045:.040;const q=new T.Group(),r0=witch?.112:.104;q.position.set(s*Math.sin(a)*r0,witch?.095+R()*.03:.078,Math.cos(a)*(witch?.104:.098)-.004);
      const cg=new T.PlaneGeometry(wd,L,3,8),cp=cg.attributes.position,b1=(R()-.5)*.05,o0=R()*.75;for(let k=0;k<cp.count;k++){const v=.5-cp.getY(k)/L;cp.setZ(k,(witch?.05:.012)*Math.sin(v*2.2)-Math.pow(cp.getX(k)/wd*2,2)*.012);cp.setX(k,cp.getX(k)*(1-.35*v)+b1*v*v)}const uv=cg.attributes.uv;for(let k=0;k<uv.count;k++)uv.setX(k,o0+uv.getX(k)*.25);cg.computeVertexNormals();
      const o=mesh(cg,hm,[0,-L/2,0]);const h=new T.Group();h.rotation.y=s*a;h.add(o);o.castShadow=!witch||i%3==0;q.add(h);q.userData={s,a,k:R(),L};this.hair.add(q);this.st.push(q)}
    if(P.braid){this.br=braid(R,{pal:P.hair||'black',...(P.braid===true?{}:P.braid)});off.add(this.br)}else if(P.long3&&md){const L={flare:P.flare,...P.long3};this.wh=longHair(R,L);off.add(this.wh);this.mkHang=()=>{this.whH=longHair(rng(this.seed+1),L,true);off.add(this.whH)}}else if(witch&&md){this.wh=witchHair(R,false,P.hair||'wet',P.hairColor,false,fem,P.hairFace);off.add(this.wh);this.mkHang=()=>{this.whH=witchHair(rng(this.seed+1),true,P.hair||'wet',P.hairColor);off.add(this.whH)}}else if(witch){off.add(mesh(new T.TorusGeometry(.086,.032,12,36),mat({color:'#10192a'}),[0,.112,-.02],[1.12,1.08,.8]));off.children.at(-1).rotation.x=Math.PI/2-.12;off.add(mesh(new T.SphereGeometry(1,24,14),mat({color:'#10192a'}),[0,.13,-.022],[.106,.042,.102]))}
    if((wom||hood||P.drape==='head')&&!P.noveil){this.mV=fab({map:veil(fem?P.dupatta||P.color:P.veilColor||P.color,hood?P.border||P.trim:P.trim,plain==='rib'?'plain':plain),side:T.DoubleSide},P.color);this.veil=mesh(surf(72,30),this.mV);this.chest.add(this.veil);this.veil.frustumCulled=false}
    // arms
    const mHand=mH.clone();if(!wK){mHand.color.set(shade(md?.rig.skin||P.skin,-.24));mH.color.copy(mHand.color)}mHand.roughness=mH.roughness=.72;if(md?.bump){mHand.bumpMap=md.bump;mHand.bumpScale=.5}
    const mR=mat({color:P.jewel?.bangle||'#7a0a18',roughness:.25,metalness:.35});if(P.jewel?.metal){const q=METAL[P.jewel.metal];mG.color.set(q[0]);mG.roughness=q[1];mG.metalness=q[2]}if(P.hand)mHand.color.set(P.hand);this.arms=[-1,1].map(s=>{const mT=nm?this.suit.mSl||this.suit.mTop:null,rl=nm&&(P.wear?.rolled||P.wear?.top==='tee'&&!P.wear.over),up=mesh(nm?sleeveM(.0600,.0500,s*3+1,false,!!P.old):sleeve(fem?.042:.052,s*3+1),nm?mT:mC2),lo=nm?rl?forearm(mHand):mesh(sleeveM(.0490,.0420,s*5+2,true,!!P.old),mT):mesh(sleeve(fem?.0365:.045,s*5+2,true),mC2),h=new RealHand(s>0?-1:1,mHand,{witch:wK,nail:P.nails,dip:P.dip});const cu=new T.Group();if(nm&&!rl)cu.add(cuff(mT,.0452));if(rl){const b=strap(h.r0,h.r1,s>0);b.position.copy(h.base);b.position.y-=.009;h.g.add(b)}for(let i=0;i<(nm?0:man?2:fem?7:4);i++){const o=mesh(new T.TorusGeometry(man?.0455:fem?.0375:.046-.001*i,man?.0048:fem?(i%3?.0034:.0050):.0072,10,40),man?mC:fem&&i%3?mR:mG,[0,-.004-i*(man?.030:fem?.0092:.018),0]);o.rotation.x=Math.PI/2;cu.add(o)}const el=mesh(new T.SphereGeometry(fem?.0385:nm?(rl?.0415:.0492):.05,20,14),nm?rl?mHand:mT:mC);const sb=nm?mesh(new T.SphereGeometry(.0602,28,20),mT):null,ro=rl?roll(mT,.0500,s):null;if(sb)this.chest.add(sb);if(ro)this.chest.add(ro);const wj=mesh(new T.CapsuleGeometry((h.r0+h.r1)*.5,1,8,20),mHand);this.chest.add(up,lo,el,h.g,cu,wj);return{s,up,lo,h,cu,el,wj,sb,ro,rl}});
    // feet
    this.feet=[-1,1].map(s=>{const f=footGeo(mH);if(s>0)f.scale.x=-1;const g=new T.Group();g.add(f);g.userData.leg=f.userData.leg;if(nm){const sh=P.wear?.shoes||{kind:'jutti'};if(sh.kind!=='bare'){const q=shoe(sh.kind,sh.color);g.add(q);if(sh.kind!=='chappal')f.children.forEach(c=>c.visible=false);else f.position.y=.012}f.userData.leg.visible=false;if(sh.kind==='bare')f.scale.multiplyScalar(1.10)}if(P.feet==='reversed')f.rotation.y=Math.PI;if(P.anklet||witch){const a=mesh(new T.TorusGeometry(.036,.006,8,24),mat({color:'#8a5a1c',roughness:.4,metalness:.5}),[0,.085,P.feet==='reversed'?.035:-.035]);a.rotation.x=Math.PI/2;g.add(a)}
      if(P.bite&&s<0)for(let i=0;i<7;i++){const a=i/6*3.1;g.add(mesh(new T.SphereGeometry(.0052,8,6),new T.MeshStandardMaterial({color:'#8a1a12'}),[.030+.002*Math.sin(a),.052+.020*Math.sin(a),-.052+.022*Math.cos(a)]))}g.position.set(s*.075,0,.01);this.root.add(g);return g});
    this.pose=null;this.mC2=mC2;if(fem){this.jw=headJewels(off,this.fm,md.rig,hw,P.jewel);this.chest.add(neckJewels(P.jewel));if(P.hood==='cobra')off.add(cobraHood());const dm=fab({map:veil(P.dupatta||'#15090d',P.border||P.trim,'buti'),side:T.DoubleSide},P.dupatta||'#15090d');this.mDu=dm;this.dr=new Drape(dm,P.jewel,P.drape);this.body.add(this.dr.g)}
    if(P.pad){const mk=mC.clone();for(const[q,a,sc]of[[gathered(new T.TorusGeometry(.083,.042,40,220),.0062,23,this.seed%7),[0,.128,-.02],[1.12*hw,1.06,.92]],[new T.SphereGeometry(1,28,16),[0,.139,-.026],[.100*hw,.040,.096]]]){const e=mesh(q,mk,a,sc);if(sc[1]>1)e.rotation.x=Math.PI/2-.16;off.add(e)}}
    if(P.horns)off.add(horns(hw,P.horns===true?{}:P.horns));if(P.glasses)off.add(glasses(this.fm,md.rig,P.glasses));
    if(P.old){const O=P.old;for(const[m,k]of[...(this.suit?this.suit.mats.map(m=>Array.isArray(m)?m:[m,1]):[]),[this.mD,1],[this.mC,0],[this.mC2,0],[this.mV,.55],[this.mDu,.8]])if(m){m.map=distress(m.map,{...O,amount:(O.amount??.6)*(k===0?.55:1),torn:(O.torn||0)*k},this.seed%97+1);if(k&&O.torn){m.alphaTest=.5}m.needsUpdate=true}}
    if(P.jacket){ // worn from the start, or put on in the middle of a shot: wear(true)
      const J=this.J=new Jacket({back:P.jacket.back,color:P.jacket.color});this.chest.add(J.g);if(this.wh){this.whJ=witchHair(rng(this.seed+2),false,P.hair||'wet',P.hairColor,true);off.add(this.whJ)}this.wear(P.jacket.on!==false)}
  }
  // pose: {lh,rh:[x,y,z], lp,rp: palm normal, lf,rf: finger dir, curlL, curlR, lean, bend, y, lift, mode, step}
  wear(on){this.on=on;this.J.g.visible=on;this.cowl.visible=!on;if(this.wh)this.wh.visible=!on;if(this.whJ)this.whJ.visible=on;for(const A of this.arms){A.up.material=A.lo.material=A.el.material=on?this.J.mat2:this.nm?this.suit.mTop:this.mC2;if(A.sb)A.sb.material=A.up.material}}
  update(o){
    const{t=0,dt=0}=o,s=this.s,witch=s.kind==='witch',p=o.pose||{},br=Math.sin(t*1.9+this.seed%7)*.004,sw=Math.sin(t*.9+this.seed%5);
    const mode=p.mode||'stand',hang=mode==='hang',crawl=mode==='crawl';
    tick(t);this.root.scale.setScalar(s.height||1);this.root.position.set(...(o.pos||[0,0,0]));this.root.rotation.set(0,T.MathUtils.degToRad(o.face||0),0);const b=this.body;b.position.set(0,p.y||0,0);b.rotation.set((p.lean||0),0,(p.tilt||0)+sw*.008);
    if(crawl){b.position.set(0,.10+(p.y||0)+Math.sin(t*2.2)*.008,-1.2);b.rotation.set(1.30,0,sw*.04);}
    if(hang){this.root.rotation.z=Math.PI;this.root.position.y+=3.05+sw*.012}if(this.wh){if(hang&&!this.whH)this.mkHang();this.wh.visible=!hang&&!this.on;if(this.whH)this.whH.visible=hang;this.wh.rotation.set(Math.sin(t*1.3)*.012,0,Math.sin(t*.9)*.014)}
    // dance: hips (hipX,hipY,hipZ,hipTw) move the skirt, the chest turns on the waist (chLean,chTw,chTilt, degrees)
    const RD=T.MathUtils.degToRad,q0=o.lag||p,hX=p.hipX||0,hY=p.hipY||0,hZ=p.hipZ||0,ch=this.chest;ch.rotation.set(RD(p.chLean||0),RD(p.chTw||0),RD(p.chTilt||0),'YXZ');ch.position.set(0,-.95,0).applyEuler(ch.rotation).add(V(hX,hY+.95,hZ));ch.updateMatrix();
    this.sk={hX,hY,hZ,tw:RD(p.hipTw||0),lx:q0.hipX||0,lz:q0.hipZ||0,ltw:RD(q0.hipTw||0)+RD(o.spinLag||0),spin:Math.abs(o.spinLag||0)/40};
    if(o.wear!==undefined&&this.J&&o.wear!==this.on)this.wear(o.wear);if(this.J&&this.on)this.J.set({zip:Math.min(p.zip??1,s.zip??1),pop:p.pop??0,flap:cl((q0.hipX||0)-hX+RD(o.spinLag||0)*.5,-1,1)});
    // head
    const hy=T.MathUtils.degToRad((o.yaw||0)+(p.hy||0))+sw*.03,hp=T.MathUtils.degToRad((o.pitch||0)+(p.hp||0))+Math.sin(t*1.3)*.014+(o.talk||0)*-.03,hr=T.MathUtils.degToRad((o.roll||0)+(p.hr||0))+Math.sin(t*.7+1)*.02;
    this.head.position.set(0,this.hy0+br,0);this.head.rotation.set(hp+(crawl?-1.30:0),hy,hr,'YXZ');if(crawl)this.head.position.set(...(this.stretch?[0,1.505,.215]:[0,1.35,.415]));this.neck.visible=!crawl;if(!this.nm&&mode==='stand'){const k=Math.max(0,-hp)*.85,o=this.neck.parent.position,y=-.13+o.y,z=-.02+o.z,c=Math.cos(k),q=Math.sin(k);this.neck.position.set(0,y*c-z*q-o.y,y*q+z*c-o.z);this.neck.rotation.x=k} // looking up: the neck stays inside the collar
    if(this.stretch)this.stretch.visible=crawl;
    const e=E2(o.emotion),blinkT=(t+this.seed%13*.31)%(2.7+this.seed%3*.5),bG=o.grid,blink=(this.wK||o.noblink)?0:bG===undefined?Math.max(0,1-Math.abs(blinkT-.08)/.075):(()=>{const P=2.7+this.seed%3*.5,ph=this.seed%13*.31-.08,tc=Math.round((t+ph)/P)*P-ph,g=4/24,c=bG+Math.round((tc-bG)/g)*g;return Math.max(0,1-Math.abs(t-c)/g)})(),open=cl((s.eye==='blind'&&e[2]>.1?Math.max(e[2],.88):e[2])*(1-blink),0,s.fangs||s.eyeFx||witch?1.2:.94),talk=cl(o.talk||0,0,1);
    const gz=o.gaze||[0,0],jit=Math.sin(t*2.3)>.86?.06:0;
    for(const y of this.eyes){y.ball.rotation.set(-gz[1]*.5,gz[0]*.55+jit,0);const c=lerp(.34,-.92,open/1.1);y.up.rotation.x=c;y.lo.rotation.x=lerp(-.36,.52,cl(open,0,1));if(witch){y.up.visible=y.lo.visible=false}}
    this.brows.forEach(g=>{const{s:q,y}=g.userData;g.position.y=y+e[0]*.010-(e[1]<0?-e[1]*.004:0);g.rotation.z=-q*e[1]*.42});
    this.tears.forEach(x=>x.visible=!!o.tears);
    const gap=cl(Math.max(e[4]*(talk?.5:1)+talk*(witch?.95:.62),talk?0:e[4]),0,1.1);if(this.fm)this.fm.pose(e,open,gap,[gz[0]+jit*2,gz[1]]);else{this.skull.morphTargetInfluences[0]=gap;this.mouth(gap,e[3],talk)}
    // hair, veil, dress
    for(const q of this.st){const{s:k,a,k:r}=q.userData;const f=witch?(crawl?.26:.16):.05;q.rotation.set(-Math.cos(a)*f*.5+Math.sin(t*1.7+r*9)*.03-(crawl?-.15:0),0,k*(Math.sin(a)*f*(.4+r)+.02)+Math.sin(t*1.4+r*7)*.025+(p.hairSpread||0)*k*r);q.scale.y=hang?-1:1}
    this.skirt(t,p,crawl);
    const vis=mode==='stand'||hang;this.feet.forEach((f,i)=>{f.visible=!crawl;const st=p.step?Math.sin(t*p.step*6.28+(i?Math.PI:0)):0;const fo=p[i?'fl':'fr']||[0,0,0];f.position.set((i?1:-1)*(p.stance||.075)+fo[0],(p.y||0)+Math.max(0,st)*.07+fo[1],.01+st*.09+fo[2]);if(o.lag&&!this.nm)f.userData.leg.scale.y=.62;f.rotation.y=(i?1:-1)*.12+(p.footTurn||0)});
    // arms
    const hx=s.kind==='woman'?.262:this.nm?.250:.232,hyy=(()=>{const L=((s.arm?.[0]??(witch?.44:.27))+(s.arm?.[1]??(witch?.42:.26)))*.978,x0=this.nm?SHOULDER[0]:.136,y0=this.nm?SHOULDER[1]:1.252;return Math.max(.46,y0-Math.sqrt(Math.max(.05,L*L-(hx-x0)**2-.005)))})(),def={lh:[hx,hyy,.05],rh:[-hx,hyy,.05],lp:[-1,0,.2],rp:[1,0,.2],lf:[0,-1,.12],rf:[0,-1,.12]};
    for(const A of this.arms){const L=A.s>0,k=L?'l':'r';let h=p[k+'h']||def[k+'h'];const sh=this.nm?V(A.s*SHOULDER[0],SHOULDER[1]+br,-.006):V(A.s*(this.fem?.136:.158),(this.fem?1.252:1.245)+br,-.01),to=V(...h);if(!p[k+'h'])to.y+=br;if(this.nm&&mode==='stand'){const w=(1-ss(Math.abs(to.y-.955),.05,.10))*(1-ss(to.z,.12,.20)),x=Math.abs(to.x);if(w>0&&x>.15&&x<.275)to.x=Math.sign(to.x)*lerp(x,.275,w)}const wob=p.shake?Math.sin(t*31+A.s)*.006*p.shake:Math.sin(t*1.6+A.s*2)*.004;to.y+=wob;
      const F=V(...(p[k+'f']||(p[k+'h']?to.clone().sub(sh).normalize().toArray():def[k+'f']))).normalize(),N=V(...(p[k+'p']||def[k+'p']));N.addScaledVector(F,-N.dot(F)).normalize();
      const wr=to.clone(),d=wr.distanceTo(sh);let l1=s.arm?.[0]??(witch?.44:.27),l2=s.arm?.[1]??(witch?.42:.26);const need=d/(l1+l2)*1.004;if(need>1){l1*=need;l2*=need}const c=cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1),ax=wr.clone().sub(sh).normalize(),pole=V(...(p[k+'pole']||p.pole||(crawl?[A.s*.75,.35,-1.25]:[A.s*.8,-.7,-.6])));pole.addScaledVector(ax,-pole.dot(ax)).normalize();
      const el=sh.clone().addScaledVector(ax,l1*c).addScaledVector(pole,l1*Math.sqrt(1-c*c));A.kn=[el.clone(),el.clone().lerp(sh,.30),el.clone().lerp(wr,.26)];const jk=this.on?1.20:1;limb(A.up,sh,el,this.fem?.042:this.nm?.058:.052,jk);limb(A.lo,el,this.on?wr.clone().lerp(el,.17):wr,this.fem?.0365:.045,jk);if(A.sb){A.sb.position.copy(sh);A.sb.scale.setScalar(jk)}if(A.ro){A.ro.position.copy(el).lerp(wr,.10);A.ro.quaternion.setFromUnitVectors(V(0,1,0),wr.clone().sub(el).normalize())}A.el.position.copy(el);A.el.scale.setScalar(this.on?1.12:1);
      const m=new T.Matrix4().makeBasis(V().crossVectors(F,N),F,N);A.h.g.quaternion.setFromRotationMatrix(m);A.h.g.position.copy(wr).addScaledVector(F,.018);A.h.g.updateMatrix();{const rr=(A.h.r0+A.h.r1)*.5;limb(A.wj,A.h.base.clone().applyMatrix4(A.h.g.matrix),wr.clone().lerp(el,.22),rr*1.03,1)}A.h.curl(p['curl'+(L?'L':'R')]??p.curl??.18);
      A.cu.position.copy(wr);A.cu.quaternion.setFromUnitVectors(V(0,1,0),wr.clone().sub(el).normalize())}
    if(this.nm)this.suit.lay(this.put,{crawl,feet:this.feet,body:this.body.matrix});if(this.veil)this.drape(hy,hp,t,p);this.root.updateMatrixWorld(true);
    for(const w of[this.wh,this.whJ,this.br])if(w?.visible&&w.userData.U){const U=w.userData.U;(U.uF??={value:0}).value=w===this.br?0:(o.float||0);const A=new T.Quaternion(),Bq=new T.Quaternion();this.fo.getWorldQuaternion(A).invert();this.root.getWorldQuaternion(Bq).multiply(new T.Quaternion().setFromAxisAngle(V(0,1,0),RD((p.chTw||0)*.7)-RD(o.spinLag||0)*.6));A.multiply(Bq);U.uG.value.setFromMatrix4(new T.Matrix4().makeRotationFromQuaternion(A));const d=V(((q0.hipX||0)-hX)*.9+((q0.chTilt||0)-(p.chTilt||0))*-.004,k_lift(o.spinLag),((q0.hipZ||0)-hZ)*.9).applyQuaternion(A);U.uL.value.copy(d)}
  }
  mouth(gap,smile,talk){const n=this.N,w=.295+smile*.045+(this.s.kind==='witch'?.10:0)-talk*.03,f=(o,fn)=>{const a=o.geometry.attributes.position;for(let i=0;i<n;i++){const u=i/(n-1)*2-1,q=fn(u);for(let r=0;r<3;r++)a.setXYZ(r*n+i,...q[r])}a.needsUpdate=true;o.geometry.computeVertexNormals()};
    const cv=u=>1-u*u,mid=u=>MY+smile*(smile<0?.095:.060)*u*u-.010,up=u=>mid(u)+.004+gap*.018*cv(u),lo=u=>mid(u)-.004-gap*.27*Math.sqrt(cv(u)*.999+.0001),fc=this.s.kind==='witch'?1:0,at=(u,y,dz)=>{const q=face(u*w,y,true,fc);return[q[0],q[1],q[2]+dz]};
    const cz=this._z=(u,y)=>.0015;f(this.cav,u=>[at(u,up(u),.0010),at(u,(up(u)+lo(u))/2,.0008),at(u,lo(u),.0010)]);const th=.034,tl=.046;
    f(this.uL,u=>[at(u*1.03,up(u)+th*Math.pow(cv(u),.6)*(1-.25*Math.exp(-((u/.16)**2))),.0004),at(u*1.02,up(u)+th*.4*cv(u),.0046*cv(u)+.0012),at(u,up(u)-.002,.0016)]);
    f(this.lL,u=>[at(u,lo(u)+.002,.0016),at(u*1.01,lo(u)-tl*.42*cv(u),.0058*cv(u)+.0012),at(u*1.02,lo(u)-tl*Math.pow(cv(u),.7),.0003)]);
    const show=cl(gap*3.2,0,1),H1=.046*show*(fc?1.25:1);f(this.te,u=>{const k=u*.86,z=.55+.45*Math.abs(Math.sin(u*n*.92));return[at(k,up(k)+.004,.0019),at(k,up(k)-H1*.5*cv(k*.8),.0025),at(k,Math.max(lo(k)+.004,up(k)-H1*z*cv(k*.8)),.0019)]});
    for(const x of this.fangs){const u=x.userData.s*.62,q=at(u,up(u)-.030,.0035);x.position.set(q[0],q[1]-.004,q[2]);x.visible=gap>.08}}
  drape(hy,hp,t,p){const nu=72,nv=30,a=this.veil.geometry.attributes.position,hood=this.s.kind==='hood',bottom=hood?1.20:(p.veilLow??.93),up=this.fem?.045:0,ft=this.s.veilFit||0,tp=(hood?1.700:1.735)+up-(this.s.pad===false?.040:0)-ft*.030;
    for(let j=0;j<=nv;j++){const v=j/nv;const dome=Math.min(1,v/.17);let y=v<.17?tp-.052*(1-Math.cos(dome*1.45)):lerp(tp-.052*(1-Math.cos(1.45)),bottom,(v-.17)/.83);const d=ss(v,.17,.62);
      let rx=v<.17?.150*Math.sin(dome*1.5)+.004:lerp(.150,hood?.172:.262,d),rz=v<.17?(hood?.168:.150)*Math.sin(dome*1.5)+.004:lerp(hood?.168:.150,.185,d);const e=ss(v,.6,1);if(ft){const q=1-ss(v,.30,.62);rx*=1-.14*ft*q;rz*=1-.02*ft*q}if(!hood){rx+=ss(v,.45,.85)*.075;rz+=e*.045}else{y=Math.max(y,1.24)}
      const op=hood?Math.asin(Math.min(.80,.116*Math.sqrt(1-cl((y-1.545)/(tp-1.545),0,1)**2)/Math.max(rx,.001))):v<.17?lerp(.0,.80,ss(dome,.62,1.0)):lerp(.80,hood?.95:.74,d)-e*.10;
      for(let i=0;i<=nu;i++){const u=i/nu,ph=op+(2*Math.PI-2*op)*u;const fold=(Math.sin(ph*11+v*3)*.0055+Math.sin(ph*23+1)*.003)*ss(v,.12,.8)*(1+e*1.4);const edge=Math.pow(Math.abs(u*2-1),14)*.012;
        let x=Math.sin(ph)*(rx+fold+edge),z=Math.cos(ph)*(rz+fold+edge)-.018,yy=y+Math.sin(t*1.1+ph*2)*.004*v+(e*.03*Math.sin(ph*3));const w=1-ss(v,.25,.72),cx=Math.cos(hy*w),sx=Math.sin(hy*w);const X=x*cx+z*sx,Z=-x*sx+z*cx;const pv=1.375+up,dy=(yy-pv);const c2=Math.cos(hp*w),s2=Math.sin(hp*w);
        let fx=X,fy=pv+dy*c2-Z*s2,fz=Z*c2+dy*s2;if(!hood&&v>.3){const l=Math.hypot(fx,fz)||1,ux=fx/l,uz=fz/l;let out=l;for(const A of this.arms)for(const q of A.kn){const b=ux*q.x+uz*q.z;if(b<=0||q.y>1.36)continue;const m2=q.x*q.x+q.z*q.z-b*b,dy2=(fy-q.y)*(fy>q.y?.62:.45),h2=.0064-m2-dy2*dy2;if(h2>0)out=Math.max(out,lerp(l,Math.min(l+.15,b+Math.sqrt(h2)),cl((1.36-q.y)/.14,0,1)))}fx=ux*out;fz=uz*out}a.setXYZ(j*(nu+1)+i,fx,fy,fz)}}
    a.needsUpdate=true;this.veil.geometry.computeVertexNormals()}
  skirt(t,p,crawl){const nu=132,nv=this.nv,fem=this.fem,a=this.dress.geometry.attributes.position,man=this.s.kind==='man'||this.s.kind==='hood',w=this.s.kind==='witch'&&this.s.skirt!=='full',lift=p.lift||0,hem=(this.s.hem??(man?.14:.125))+lift*.42;const R=[[1.36,.075],[1.30,.135],[1.24,.168],[1.12,.168],[.98,man?.165:.150],[.86,man?.175:.178],[.55,man?.20:w?.20:.285],[0,man?.235:w?.24:.410]];
    const bd=this.s.build||0;const rad=y=>{if(fem)return radius(BODY,y)+(bd?bd*(.024*Math.exp(-(((y-.965)/.095)**2))+.006*Math.exp(-(((y-1.16)/.07)**2))):0);for(let i=0;i<R.length-1;i++)if(y<=R[i][0]&&y>=R[i+1][0]){const k=(R[i][0]-y)/(R[i][0]-R[i+1][0]);return lerp(R[i][1],R[i+1][1],k*k*(3-2*k)*.5+k*.5)}return R[0][1]};
    const k=this.sk,cm=this.chest.matrix,vv=V(),fl=this.s.flare||1,ft=(p.fl||p.fr)?[p.fr||[0,0,0],p.fl||[0,0,0]]:null,GH=p.hold>.01?[p.rh,p.lh].map(h=>{const a=Math.atan2(h[0],h[2]/.8),r=rad(.62);return{a,d:[h[0]-Math.sin(a)*r,h[1]-.07-.62,h[2]-Math.cos(a)*r*.8]}}):null;
    const put=(x,y,z,y0)=>{const w=ss(y0,.84,1.10),lo=1-Math.min(1,y0/.92),f=(1+(fl-1)*Math.pow(lo,1.1))*(1+k.spin*.55*lo*lo);let X=x*f,Z=z*f;const a=k.tw*(1-lo*.55)+(k.ltw-k.tw)*lo*lo,c=Math.cos(a),s=Math.sin(a);[X,Z]=[X*c+Z*s,Z*c-X*s];const h=ss(y0,.12,.92),e=.42*(1-h);X+=k.hX*h+k.lx*e;Z+=k.hZ*h+k.lz*e;let Y=y+k.hY*h+k.spin*.10*lo*lo;
      if(GH&&y0<1.0){const an=Math.atan2(x,z/.8),wx=y0>.62?Math.pow(cl((.96-y0)/.34,0,1),1.15):.50+.50*ss(y0,-.15,.62),wy=y0>.62?wx:.35+.65*ss(y0,-.1,.62);for(const q of GH){let da=Math.abs(an-q.a);da=Math.min(da,6.2832-da);const m=Math.exp(-((da/.52)**2))*p.hold;X+=q.d[0]*m*wx;Y+=q.d[1]*m*wy;Z+=q.d[2]*m*wx}}
      if(ft&&y0<.75)for(let i=0;i<2;i++){const q=ft[i],fx=(i?1:-1)*(p.stance||.075)+q[0],m=Math.exp(-(((X-fx)/.11)**2))*(1-y0/.75);if(Z>0&&q[2]>0)Z+=Math.max(0,q[2]+.11-Z)*m*.8;else if(Z<0&&q[2]<0)Z+=Math.min(0,q[2]-.09-Z)*m*.8;Y+=q[1]*m*.55;if(Math.abs(q[0])>.04&&Math.sign(q[0])===Math.sign(X))X+=q[0]*(1-y0/.75)*.6}
      if(w<=0)return[X,Y,Z];vv.set(x,y,z).applyMatrix4(cm);return[lerp(X,vv.x,w),lerp(Y,vv.y,w),lerp(Z,vv.z,w)]};if(this.nm){this.body.updateMatrix();this.put=put;return}
    for(let j=0;j<=nv;j++){const v=j/nv,tp=fem?1.392:1.36,y0=tp*(1-v),y=lerp(tp,hem,v);const pl=ss(1-y0/1.36,.15,1);for(let i=0;i<=nu;i++){const ph=i/nu*6.2832;const c=Math.sin(ph*(man?9:22));const r=rad(crawl?Math.max(y0,.5):y0)+(fem?.0012+.032*Math.pow(ss(.93-y0,0,.93),.8):.004+.026*pl*(man?.4:1))*c+Math.sin(ph*3+t*1.2)*.006*pl;a.setXYZ(j*(nu+1)+i,...put(Math.sin(ph)*r,y+(j===nv?c*.004:0),Math.cos(ph)*r*.80,y0))}}
    a.needsUpdate=true;this.dress.geometry.computeVertexNormals();if(this.dr){this.dr.lay(put,{lx:k.lx-k.hX+k.ltw*.25,lz:k.lz-k.hZ,spin:k.spin,t});this.jw.swing((k.lx-k.hX)*-9+k.ltw*1.2+Math.sin(t*2.3)*.05,Math.sin(t*1.9)*.05)}}
  anchor(n){/* world position the camera can aim at */if(n==='upper'){return this.body.localToWorld(V(0,1.0,0))}const v=V();const at=(o)=>o.getWorldPosition(v);if(n==='feet'){at(this.feet[0]);const b=this.feet[1].getWorldPosition(V());v.lerp(b,.5);v.y+=.06}else if(n==='hem'){at(this.root);v.y+=.32}else if(n==='handL')at(this.arms[1].h.g);else if(n==='handR')at(this.arms[0].h.g);else if(n==='hands'){at(this.arms[0].h.g);v.lerp(this.arms[1].h.g.getWorldPosition(V()),.5)}else if(n==='chest'){this.chest.localToWorld(v.set(0,1.20,0))}else if(n==='body'){this.body.localToWorld(v.set(0,.85,0))}else this.fo.localToWorld(v.set(0,.005,.05));return v}
}
const k_lift=s=>Math.min(.16,Math.abs(s||0)*.0022);
function limb(m,a,b,r,L){const d=b.clone().sub(a),l=d.length();m.position.copy(a).addScaledVector(d,.5);m.quaternion.setFromUnitVectors(V(0,1,0),d.multiplyScalar(1/l));m.scale.set(L,l/(1+r*.9),L)}

// Named poses. Hands are wrist targets in body space (y=1.25 is shoulder height, z is forward).
export const POSES={
  idle:{},
  choti:{lh:[.150,1.075,.225],lf:[-.72,.42,.20],lp:[-.25,.10,-1],curlL:.62,rh:[-.02,.985,.235],rf:[.80,.22,.15],rp:[.15,.10,-1],curlR:.45},clasp:{lh:[.075,.955,.235],rh:[-.075,.945,.250],lf:[-.80,-.42,.12],rf:[.80,-.42,.12],lp:[-.1,.2,-1],rp:[.1,.2,-1],curl:.34},dil:{rh:[-.035,1.205,.215],rf:[.72,.50,.10],rp:[.12,.05,-1],curlR:.22},kamar:{lh:[.195,.965,.085],lf:[-.62,-.42,.62],lp:[-.62,.10,-.62],rh:[-.195,.965,.085],rf:[.62,-.42,.62],rp:[.62,.10,-.62],curl:.35},
  comb:{rh:[-.150,1.13,.30],rf:[.30,.95,.12],rp:[.25,-.05,1],curlR:.26},combing:{rh:[-.205,1.44,.16],rf:[.62,.55,.05],rp:[.45,-.35,.4],rpole:[-1,-.25,-.1],curlR:.40},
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
